"""Compute the published comparisons from aggregate records. Scores use a 0–100 scale."""

import csv
import json
import sys
from decimal import Decimal
from pathlib import Path
from statistics import mean


def read(path: str) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def table(path: str, columns: str, rows: list) -> None:
    with open(path, "w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(columns.split())
        writer.writerows(rows)


def scorecard(source: str, evaluation: str, out: str) -> None:
    """Weight benchmarks equally after applying their own published scoring conventions."""
    rows = read(source)
    if len({r["benchmark"] for r in rows}) != len(rows) or not rows:
        raise ValueError("Expected one row per science benchmark")
    scores = []
    for r in rows:
        before, after = Decimal(r["sft_" + evaluation]), Decimal(r["rl200"])
        if not (0 <= before <= 100 and 0 <= after <= 100):
            raise ValueError(f"Out of range score for {r['benchmark']}")
        scores.append((r["benchmark"], int(r["trials"]), before, after, after - before))
    table(out, "benchmark trials SFT RL change", scores)


def average(rows: list[dict[str, str]], column: str) -> Decimal:
    return mean(Decimal(r[column]) for r in rows).quantize(Decimal("0.1"))


def gain(source: str, out: str) -> None:
    """Average unrounded differences before rounding once to one decimal place."""
    Path(out).write_text(f"{average(read(source), 'change')}\n")


def comparison(original: str, rerun: str, out: str) -> None:
    rows = [read(original), read(rerun)]
    if [(r["benchmark"], r["trials"], r["RL"]) for r in rows[0]] != [
        (r["benchmark"], r["trials"], r["RL"]) for r in rows[1]
    ]:
        raise ValueError(
            "The baseline comparison must hold the RL evaluation and tasks fixed"
        )
    table(
        out,
        "evaluation SFT RL change",
        [
            (label, *(average(data, col) for col in ("SFT", "RL", "change")))
            for label, data in zip(("Original", "Rerun"), rows, strict=True)
        ],
    )


def repeats(source: str, out: str) -> None:
    """Group repetitions by sampling policy, counting a reused seed as a separate run."""
    trials = read(source)
    rows = []
    for temp, top_p in sorted({(r["temperature"], r["top_p"]) for r in trials}):
        group = [r for r in trials if (r["temperature"], r["top_p"]) == (temp, top_p)]
        for r in group:
            if not 0 <= int(r["looping"]) <= int(r["capped"]) <= int(r["responses"]):
                raise ValueError("Loop flags must be a subset of length stops")
        n, correct, capped, loops = [
            sum(int(r[key]) for r in group)
            for key in ("responses", "correct", "capped", "looping")
        ]
        rows.append(
            (temp, top_p, n, correct, capped, loops, f"{100 * correct / n:.2f}")
        )
    table(out, "temperature top_p replies correct capped loops accuracy", rows)


def sampling_gain(source: str, out: str) -> None:
    first, second = read(source)
    if first["replies"] != second["replies"]:
        raise ValueError("Sampling arms have different reply counts")
    delta = int(second["correct"]) - int(first["correct"])
    Path(out).write_text(
        json.dumps(round(100 * delta / int(first["replies"]), 2)) + "\n"
    )


def ledger(source: str, out: str) -> None:
    """Only the pooled trial count is known. Do not allocate ties to subsets."""
    (record,) = read(source)
    counts = {k: int(v) for k, v in record.items()}
    w, l = counts["rl_wins"], counts["rl_losses"]
    cw, cl = counts["both_clean_wins"], counts["both_clean_losses"]
    if not (
        0 <= counts["wins_sft_looping"] <= counts["wins_sft_capped"] <= w - cw
        and 0 <= cl <= l
    ):
        raise ValueError("Inconsistent counts in the paired chat audit")
    ties = counts["trials"] - w - l
    if ties < 0:
        raise ValueError("More discordant pairs than chat trials")
    table(
        out,
        "pairs wins losses net ties",
        [
            ("All", w, l, w - l, ties),
            ("Clean", cw, cl, cw - cl, ""),
            ("Other", w - cw, l - cl, (w - cw) - (l - cl), ""),
        ],
    )


def gpqa(source: str, out: str) -> None:
    rows = read(source)
    table(
        out,
        "study arm attempts correct accuracy capped blank",
        [
            (
                r["study"],
                r["arm"],
                r["attempts"],
                r["correct"],
                f"{100 * int(r['correct']) / int(r['attempts']):.1f}",
                r["capped"],
                r["blank"],
            )
            for r in rows
        ],
    )


def training(mixture: str, packs: str, out: str) -> None:
    rows = read(mixture)
    stores = read(packs)
    science = [r for r in rows if r["group"].startswith("c30q")]
    result = []
    for key in ("available_tokens", "initial", "main", "cooldown"):
        total = sum(Decimal(r[key]) for r in rows)
        if key != "available_tokens" and abs(total - 1) > Decimal("0.000001"):
            raise ValueError(f"Unnormalized phase {key}")
        percent = 100 * sum(Decimal(r[key]) for r in science) / total
        result.append(("Pre-training", key, f"{percent:.2f}", "percent"))
    for key, pattern in (
        ("Lean", "/math_proofs_v1/lean"),
        ("Science_v2", "/science_v2/"),
        ("Vendor", "/science_v2/vendor"),
    ):
        count = sum(int(r["packed_sequences"]) for r in stores if pattern in r["store"])
        result.append(("SFT", key, count, "packs"))
    table(out, "stage measure value unit", result)


def text_prediction(history: str, extension: str, out: str) -> None:
    steps = [r for r in read(history) if 56999 <= int(r["step"]) <= 390000]
    steps.sort(key=lambda r: int(r["step"]))
    extension_rows = {r["category"]: r for r in read(extension)}
    values = []
    for subject, key in (
        ("Physics", "physics_ppl"),
        ("Computer science", "cs_ppl"),
        ("S2ORC", "s2orc_ppl"),
    ):
        a, b = (Decimal(r[key]) for r in (steps[0], steps[-1]))
        extra = extension_rows[subject]
        start, end = Decimal(extra["merged_390251"]), Decimal(extra["base_393491"])
        values.append(
            (subject, len(steps), f"{a:.2f}", f"{b:.2f}", start, end, end - start)
        )
    table(out, "category steps first_ppl last_ppl start_bpb end_bpb change_bpb", values)


def lean(source: str, out: str) -> None:
    """Compute Snowball's pass rate changes against the no-additional-SFT arm."""
    rows = read(source)
    base = {r["benchmark"]: r for r in rows if r["extra_sft"] == "None"}
    result = []
    for row in rows:
        if row["extra_sft"] == "None":
            continue
        b = base[row["benchmark"]]
        result.append(
            (
                row["benchmark"],
                row["extra_sft"],
                *(
                    Decimal(row[key]) - Decimal(b[key])
                    for key in ("single_pct", "feedback_pct")
                ),
            )
        )
    table(out, "benchmark training single feedback", result)


def proof_pilot(source: str, out: str) -> None:
    (r,) = read(source)
    n = int(r["prompts"]) * int(r["schedules"]) * int(r["replies_per_prompt"])
    table(
        out,
        "prompts attempts positive errors",
        [(r["prompts"], n, r["positive_grades"], r["infrastructure_errors"])],
    )


def schedule(source: str, pauses: str, out: str) -> None:
    rows = read(source)
    low = min(rows, key=lambda r: Decimal(r["mean_reward_pct"]))
    peak = max(rows, key=lambda r: int(r["length_stops"]))
    zero = next(r for r in rows if r["digit"] == "0")
    (pauses_row,) = read(pauses)
    drop = int(pauses_row["polaris_mean_tokens_at_7"]) - int(
        pauses_row["polaris_mean_tokens_at_8"]
    )
    gap = Decimal(zero["mean_reward_pct"]) - Decimal(low["mean_reward_pct"])
    table(
        out,
        "lowest_reward_digit most_stops_digit gap_from_zero polaris_token_drop",
        [(low["digit"], peak["digit"], gap, drop)],
    )


if __name__ == "__main__":
    commands = {
        "scorecard": scorecard,
        "gain": gain,
        "comparison": comparison,
        "repeats": repeats,
        "sampling_gain": sampling_gain,
        "ledger": ledger,
        "gpqa": gpqa,
        "training": training,
        "text_prediction": text_prediction,
        "lean": lean,
        "proof_pilot": proof_pilot,
        "schedule": schedule,
    }
    commands[sys.argv[1]](*sys.argv[2:])
