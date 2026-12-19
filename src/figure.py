"""Plot both comparisons on one signed scale using only Python's standard library."""

import sys
from html import escape
from pathlib import Path

from analyze import read


def draw(original: str, rerun: str, out: str) -> None:
    a, b = read(original), read(rerun)
    scale = max(25, max(abs(float(r["change"])) for r in a + b))
    ink, green, rust = "#14363b", "#007667", "#b64928"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 478" role="img" aria-labelledby="title desc">',
        '<title id="title">RL score minus each SFT score</title>',
        '<desc id="desc">Each row compares the same RL checkpoint with two evaluations of SFT. Positive bars favor RL.</desc>',
        '<rect width="900" height="478" fill="#f6f8f6" rx="10"/>',
        f'<g font-family="Arial, Helvetica, sans-serif" fill="{ink}" font-size="16">',
    ]

    def label(
        x: float,
        y: float,
        name: str,
        align: str = "start",
        size: int = 16,
        color: str = ink,
        bold: bool = False,
    ) -> None:
        weight = "bold" if bold else "normal"
        svg.append(
            f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(name)}</text>'
        )

    label(26, 40, "Where did RL score higher?", size=25, bold=True)
    label(
        26,
        68,
        "Difference in points per benchmark. Bars to the right of zero favor RL.",
        size=17,
    )
    origins = (416, 720)
    for x, title in zip(origins, ["Original SFT", "SFT rerun"], strict=True):
        label(x, 108, title, "middle", 18, bold=True)
        svg.append(f'<path d="M{x},123 v301" stroke="#799393" stroke-width="1.4"/>')
    for i, (first, second) in enumerate(zip(a, b, strict=True)):
        if first["benchmark"] != second["benchmark"]:
            raise ValueError("Mismatched benchmark order")
        y = 146 + 43 * i
        label(26, y + 6, first["benchmark"])
        for x, row in zip(origins, (first, second), strict=True):
            v = float(row["change"])
            dx = round(v * 96 / scale, 2)
            color = green if v > 0 else rust if v < 0 else ink
            if v:
                svg.append(
                    f'<rect x="{min(x, x + dx)}" y="{y - 8}" width="{abs(dx)}" height="16" fill="{color}" rx="2"/>'
                )
            label(
                x + dx + (7 if v >= 0 else -7),
                y + 5,
                f"{v:+.1f}" if v else "0.0",
                "start" if v >= 0 else "end",
                15,
                color,
                True,
            )
    label(
        26,
        454,
        "Full Mini science subset   /   Each benchmark contributes equally to the mean.",
        size=15,
        color="#3b5b60",
    )
    svg.append("</g></svg>")
    Path(out).write_text("\n".join(svg) + "\n")


if __name__ == "__main__":
    draw(*sys.argv[1:])
