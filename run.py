"""Run this repository's local Python recipes or verify their bytes in a fresh checkout."""

import argparse
import hashlib
import platform
import shlex
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from astra import api

ROOT = Path(__file__).resolve().parent
REPOSITORY = "https://github.com/hammer/big-mochi-science"


def digest(path: Path) -> tuple[str, int]:
    data = path.read_bytes()
    return "sha256:" + hashlib.sha256(data).hexdigest(), len(data)


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def git(folder: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=folder, text=True).strip()


def check_tree(folder: Path, head: str, allowed: set[str]) -> None:
    """Refuse to use changes beyond the outputs and records created during this run."""
    if git(folder, "rev-parse", "HEAD") != head:
        raise RuntimeError("Checkout changed during the build")
    changes = git(
        folder, "status", "--porcelain", "--untracked-files=all", "--no-renames"
    )
    for line in changes.splitlines():
        if line.split(maxsplit=1)[1] not in allowed:
            raise RuntimeError(
                f"Commit or set aside this change before running recipes: {line}"
            )


def build(folder: Path) -> list[str]:
    """Run the complete local graph resolved by astra-tools, including both SFT evaluations."""
    analysis = api.resolve(folder)
    if not analysis.head or len(analysis.analyses) != 1:
        raise ValueError("This runner expects a committed, single-analysis repository")
    files = {i.ref: i.path for i in analysis.analyses[0].inputs}
    results: dict[str, str] = {}
    generated: set[str] = set()
    python = platform.python_version()
    environment = api.Environment(
        f"{REPOSITORY}/blob/{analysis.head}/uv.lock#cpython-{python}"
    )
    for result in analysis.results:
        check_tree(folder, analysis.head, generated)
        if result.commit or not result.command or len(result.places) != 1:
            raise ValueError(f"Expected one local result at {result.id}")
        place = result.places[0]
        destination = folder / place.file_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        sources = []
        for item in result.inputs:
            filename = files[item.input] if item.input else results[item.result]
            sources.append(api.RecordedInput(item.entry, *digest(folder / filename)))
        command = shlex.split(result.command)
        if command[0] != "python" or command[-1] != place.file_path:
            raise ValueError(f"Unsupported recipe for {result.id}")
        started = now()
        subprocess.run([sys.executable, *command[1:]], cwd=folder, check=True)
        generation = api.Generation(
            commit=analysis.head,
            environment=environment,
            runner=api.Runner("big-mochi-science", "0.1.0"),
            inputs=tuple(sources),
            started=started,
            finished=now(),
        )
        api.write_records(folder, result, *digest(destination), generation, at_top=True)
        results[result.id] = place.file_path
        generated.update((place.file_path, place.record_path))
        print(f"{result.id}  {place.file_path}")
    check_tree(folder, analysis.head, generated)
    return list(results.values())


def verify() -> None:
    """Compare a clean rebuild with both the tracked bytes and the recorded hashes."""
    report = api.status(ROOT)
    if not report.head:
        raise ValueError("No committed analysis")
    check_tree(ROOT, report.head, set())
    for name, status in report.statuses.items():
        if status.state != "unchanged" or not status.record:
            raise RuntimeError(f"Missing or stale provenance for {name}")
    with TemporaryDirectory() as work:
        clone = Path(work) / "replay"
        git(ROOT, "clone", "--quiet", "--no-hardlinks", str(ROOT), str(clone))
        check_tree(clone, report.head, set())
        paths = build(clone)
        for result in api.resolve(ROOT).results:
            path = result.places[0].file_path
            record = report.statuses[result.id].record
            expected = record.content_hash, record.size
            if not (digest(clone / path) == digest(ROOT / path) == expected):
                raise RuntimeError(f"Bytes disagree for {path}")
        print(
            f"Verified all {len(paths)} results against the checkout and ASTRA records."
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Rebuild in a temporary clone and leave the repository unchanged",
    )
    if parser.parse_args().verify:
        verify()
    else:
        build(ROOT)
