"""Reassemble the dated interactive edition, including its original PDF.

The prose, scales and checks belong to the December publication.
Use index.md and src/ for fresh analyses.
"""

import json
import re
import sys
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path

(
    prose,
    references,
    style,
    script,
    notices,
    pdf,
    figure_data,
    destination,
) = map(Path, sys.argv[1:])
ref = json.loads(references.read_text())
figures = json.loads(figure_data.read_text())
rows = figures["history"]
assert len(rows) == 90
curves = [
    ("Physics", "physics_ppl", "arXiv physics"),
    ("Computer science", "cs_ppl", "arXiv computer science"),
    ("Scientific papers", "s2orc_ppl", "S2ORC papers"),
]


def number(n):
    return f"{n:.1f}".replace("-", "−")


def diff(n):
    return ("+" if n > 0 else "") + number(n)


def tabs(label, names, group):
    return (
        '<div class="buttons" role="group" aria-label="'
        + label
        + '" data-choose="'
        + group
        + '">'
        + "".join(
            f'<button type="button" data-index="{k}" aria-pressed="{str(k == 0).lower()}">{x}</button>'
            for k, x in enumerate(names)
        )
        + "</div>"
    )


def alt(s, i):
    return (
        f'<div class="variant" data-index="{i}"'
        + (" hidden" if i else "")
        + ">"
        + s
        + "</div>"
    )


def fig(group, body):
    return f'<figure id="{group}">' + body + "</figure>"


def curveplot(i):
    _short, key, title = curves[i]
    scores = [float(t[key]) for t in rows]
    pts = [
        (
            9 + 582 * (int(t["step"]) - 56999) / (390000 - 56999),
            18 + (max(scores) - v) * 64 / 1.3,
        )
        for t, v in zip(rows, scores)
    ]
    path = "M" + " L".join("{:.2f} {:.2f}".format(*xy) for xy in pts)
    a, b = pts[0][1], pts[-1][1]
    ticks = "".join(
        f'<path d="M9 {yy}H591" stroke="#36515a" stroke-width="1" stroke-dasharray="3 5"/>'
        for yy in (a, b)
    )
    svg = f'''<svg aria-hidden="true" viewBox="0 0 600 104" class="trajectory">{ticks}
    <path d="{path} L591 102 L9 102Z" fill="url(#shine{i})"/><defs><linearGradient id="shine{i}" x2="0" y2="1"><stop stop-color="#92eacc" stop-opacity=".18"/><stop offset="1" stop-color="#92eacc" stop-opacity=".005"/></linearGradient></defs>
    <path d="{path}" fill="none" stroke="#99f0d6" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>
    <circle cx="9" cy="{a}" r="5" fill="#99f0d6"/><circle cx="591" cy="{b}" r="5.5" fill="#ffb288"/></svg>'''
    return f'''<div class="curvehead"><b>Pre-training &nbsp;/&nbsp; {title} perplexity</b><span>Lower is better</span></div>
    <div class="curveline"><span>{scores[0]:.2f}</span>{svg}<span>{scores[-1]:.2f}</span></div>
    <div class="axis"><a href="{rows[0]["url"]}" target="_blank" rel="noopener noreferrer">Step 56,999</a><a href="{rows[-1]["url"]}" target="_blank" rel="noopener noreferrer">Step 390,000</a></div>'''


def makecurve():
    return fig(
        "precurve",
        tabs("Held-out text", [c[0] for c in curves], "precurve")
        + "".join(alt(curveplot(i), i) for i in range(3))
        + """<figcaption>[hall|David Hall’s category evaluations] tracked text prediction during pre-training. Falling perplexity means better predictions on held-out text. All 90 measurements use a 4,096-token window.</figcaption>""",
    )


bench = figures["bench"]
assert sum(r[1] for r in bench) == 270


def scoretable(k):
    name = ["SFT", "SFT rerun"][k]
    ["Original SFT evaluation", "Same SFT weights, separate evaluation"][k]
    inner = f'<table class="results"><thead><tr><th>Full Mini <small>Science subset</small></th><th>{name}</th><th>RL 200</th><th>Change</th><th class="barcell"><span>Points</span></th></tr></thead><tbody>'
    sa = sb = 0
    for title, n, a, b, other in bench:
        before = (a, other)[k]
        sa += before
        sb += b
        d = b - before
        chart = f'<span class="deltas"><i style="left:{50 + min(0, d) * 2:.1f}%;width:{abs(d) * 2:.1f}%" class="{"neg" if d < 0 else "pos"}"></i></span>'
        inner += f'<tr><td>{title}</td><td>{number(before)}</td><td>{number(b)}</td><td class="{"positive" if d > 0 else "negative" if d < 0 else ""}">{diff(d)}</td><td class="barcell">{chart}</td></tr>'
    inner += f'<tr class="total"><td>Equal-weight mean</td><td>{sa / 7:.1f}</td><td>{sb / 7:.1f}</td><td>{diff((sb - sa) / 7)}</td><td class="barcell"></td></tr></tbody></table>'
    if k:
        inner += '<div class="compare">Only the SFT evaluation changed. The apparent RL gain flips from +7.2 to −1.3 points.</div>'
    return inner


def makescores():
    return fig(
        "scores",
        tabs(
            "Compare RL against a different SFT evaluation",
            ["Original SFT evaluation", "Separate SFT rerun"],
            "scores",
        )
        + "".join(alt(scoretable(i), i) for i in range(2))
        + """<figcaption>[chart|Original scores] and [experiment|SFT rerun], out of 100. Each counts equally. [genome|GenomeQA] and [pdb|PDBThink] weight questions. [methods|Selection] used SFT results, so treat these 270 trials as a development set.</figcaption>""",
    )


repeats = figures["repeats"]
totals = [
    [sum(trial[arm][metric] for trial in repeats) for metric in range(3)]
    for arm in range(2)
]
assert totals == [[87, 243, 240], [201, 9, 4]]


def repeatpair(i, rs):
    total = [400, 100][int(bool(i))]
    blocks = ""
    for idx, title in enumerate(
        ["Correct replies", "Replies at the length limit", "Of those, flagged as loops"]
    ):
        a, b = rs[0][idx], rs[1][idx]
        blocks += f'<div class="pair"><div class="pairlabel">{title}</div>'
        for n, lab in [(a, "a"), (b, "b")]:
            blocks += f'<span class="metric {lab}"><b>{n}</b><i><span style="width:{100 * n / total:.3f}%"></span></i></span>'
        blocks += "</div>"
    return (
        """<div class="pair hdr"><div>Temperature / top-p</div><b class="a">0.6 / 0.95</b><b class="b">1.0 / 1.0</b></div>"""
        + blocks
        + f"""<div class="pair raw"><div>Raw accuracy</div><span>{rs[0][0] * 100 / total:g}%</span><span>{rs[1][0] * 100 / total:g}%</span></div>
    <div class="under">SFT 400407 &nbsp;·&nbsp; {total} replies per setting &nbsp;·&nbsp; {["All runs", "Seed 0", "Seed 0 repeat", "Seed 1", "Seed 2"][i]} &nbsp;·&nbsp; +{rs[1][0] - rs[0][0]} correct</div>"""
    )


def makerepeat():
    return fig(
        "repeat",
        tabs(
            "Show the totals or a single run",
            ["All runs", "1", "2", "3", "4"],
            "repeat",
        )
        + "".join(alt(repeatpair(i, r), i) for i, r in enumerate([totals, *repeats]))
        + """<figcaption>[newseries|Repeated trials] with three seeds, one used twice. Each question counts equally here. The [#stages|original scores] weight questions.</figcaption>""",
    )


def ledger():
    return fig(
        "ledger",
        """<div class="sumline"><strong>134 <small>wins</small></strong><span>−</span><strong>53 <small>losses</small></strong><span>=</span><strong>81 <small>net wins</small></strong></div>
    <table><thead><tr><th>Paired chat trials</th><th>RL wins</th><th>RL losses</th><th>Net</th></tr></thead>
    <tbody><tr><td>Both finished cleanly</td><td>56</td><td>49</td><td>+7</td></tr>
    <tr><td>All other pairs</td><td>78</td><td>4</td><td>+74</td></tr></tbody></table>
    <figcaption>[pairs|Full Mini audit]. RL scored higher on 134 trials and lower on 53. The other 553 tied. A normal stop can still leave a [experiment|blank answer].</figcaption>""",
    )


leans = figures["leans"]


def leantable(i):
    title, n, vals = leans[i]
    table = f'<div class="subtitle"><strong>Snowball on {title}</strong><span>{n} problems</span></div><table class="proofscores"><thead><tr><th>Additional SFT</th><th>One reply</th><th>With Lean feedback</th></tr></thead><tbody>'
    for row, (tag, pair) in enumerate(
        zip(
            [
                "None",
                "[goedel|Goedel] dialogues",
                "[leanproof|Nemotron] single replies",
            ],
            vals,
        )
    ):
        table += "<tr><td>" + tag + "</td>"
        for k, v in enumerate(pair):
            best = v == max(x[k] for x in vals)
            table += f'<td class="{"best" if best else "rest"}"><span class="hbar" style="width:{v * 2}%"></span><b>{v:.2f}%</b></td>'
        table += "</tr>"
    return table + "</tbody></table>"


def makelean():
    return fig(
        "leantest",
        tabs("Choose the proof benchmark", [t[0] for t in leans], "leantest")
        + "".join(alt(leantable(i), i) for i in range(2))
        + """<figcaption>[snow|Marin logbook #152]. Each treatment added 502 million SFT tokens. Pass rates average eight attempts per problem, each capped at 32,768 tokens.</figcaption>""",
    )


def protocol():
    return fig(
        "checkpoints",
        """<div class="trainline"><div><b>Base</b>393491</div><i>→</i><div><b>After SFT</b>400407</div><i>→</i><div><b>After RL</b>Update 200</div></div>
    <figcaption>For all [mini|270 trials], fix prompts, tools, token budget and grading code. Log any Base prompt changes. Repeat both [#same|settings] with at least three seeds each.</figcaption>""",
    )


rhythm = figures["rhythm"]


def rewardplot(k):
    vals = rhythm[k]
    ticks = ([70, 75, 80], [0, 45, 90])[k]
    ymax = (82, 100)[k]
    ymin = (68, 0)[k]
    x = lambda i: 57 + 62 * i
    y = lambda v: 22 + 174 * (ymax - v) / (ymax - ymin)
    pct = "%" if not k else ""
    title = ["Mean training reward", "Replies at the length limit"][k]
    body = f'<div class="subtitle"><strong>{title}</strong><span>Updates 60–149</span></div>'
    desc = (
        title
        + " by last digit, zero through nine. "
        + ", ".join(format(t, "g") + pct for t in vals)
    )
    svg = f'<svg viewBox="0 0 650 237" class="rplot" role="img" aria-label="{desc}"><rect x="{x(7) - 23}" y="5" width="46" height="193" rx="2" fill="#f8e5d7"/>'
    for v in ticks:
        svg += f'<path d="M51 {y(v)}H626" stroke="#b9d0cd" stroke-dasharray="4 4"/><text x="0" y="{y(v) + 5}">{v}{pct}</text>'
    path = "M" + " L".join(f"{x(i)} {y(v):.1f}" for i, v in enumerate(vals))
    svg += f'<path d="{path}" stroke="#006960" stroke-width="3.7" fill="none" stroke-linejoin="round"/>'
    for i, v in enumerate(vals):
        svg += f'<circle cx="{x(i)}" cy="{y(v)}" r="{7 if i == 7 else 5}" fill="{"#b04414" if i == 7 else "#006960"}"/><text x="{x(i)}" y="223" text-anchor="middle">{i}</text>'
        if i in [0, 7]:
            svg += f'<text x="{x(i) + (-1 if i == 7 else 1) * 10}" y="{y(v) + (24 if i == 7 and k == 0 else -14)}" text-anchor="{"end" if i == 7 else "start"}" class="amt">{v}{pct}</text>'
    svg += "</svg>"
    return body + svg + '<div class="axisname">Last digit of the training update</div>'


def timing():
    return fig(
        "period",
        tabs("Show a different measure", ["Training reward", "Length stops"], "period")
        + "".join(alt(rewardplot(i), i) for i in range(2))
        + """<figcaption>[rhythm|Timing audit]. Each point groups nine updates. The first covers 60, 70 and so on through 140. Updates ending in 7 had the lowest mean reward and the most replies at the length limit.</figcaption>""",
    )


def fields():
    tasks = [
        (
            "AI research",
            "[scheduling|Ten-step pattern] in training reward. A possible diagnosis task.",
            "Predict whether moving the evaluation will shift the dip.",
        ),
        (
            "Physics",
            "[chart|21 → 22 of 30] on PHYSICS-Verified after RL.",
            "Change a [pde|simulation] boundary and verify the energy balance.",
        ),
        (
            "Mathematics",
            "[mathpacks|Lean proofs] in SFT. The pilot saw no passing proof.",
            "Prove a [putnam|new theorem] with a different tool interface.",
        ),
        (
            "Biology",
            "[newseries|GenomeQA] accuracy moved 28.5 points with the same weights.",
            "Test whether rainfall predicts flowering at new [neon|field sites].",
        ),
        (
            "Chemistry",
            "[items|10 chemistry items] among 20 Research questions.",
            "Decide whether a [nmr|spectrum] rules out a competing structure.",
        ),
        (
            "Materials science",
            "[swe|Battery simulation] task",
            "Rerun a battery model under a new load. Check the predicted voltage.",
        ),
        (
            "Astronomy",
            "[agents|Gamma-ray analysis] task",
            "Find an injected transit in a [tess|light curve]. Check false alarms on other stars.",
        ),
    ]

    def panel(k):
        label = ["Proposed test", "What the first run covered"][k]
        return (
            '<table class="domain"><thead><tr><th>Field</th><th>'
            + label
            + "</th></tr></thead><tbody>"
            + "".join(
                '<tr><th scope="row">'
                + title
                + "</th><td>"
                + [task, ev][k]
                + "</td></tr>"
                for title, ev, task in tasks
            )
            + "</tbody></table>"
        )

    return fig(
        "fields",
        tabs(
            "Choose the field comparison",
            ["Proposed tests", "Earlier evidence"],
            "fields",
        )
        + "".join(alt(panel(i), i) for i in range(2))
        + "<figcaption>Full Mini included a [swe|battery simulation] and a [agents|gamma-ray analysis] in SWE-bench Science. RL passed [chart|one of eight tasks]. The total tells us little about either field.</figcaption>",
    )


def plots():
    return {
        "curve": makecurve(),
        "scores": makescores(),
        "repeat": makerepeat(),
        "ledger": ledger(),
        "lean": makelean(),
        "protocol": protocol(),
        "timing": timing(),
        "fields": fields(),
    }


def link(m):
    key, label = m.group(1, 2)
    url = escape(key if key.startswith("#") else ref[key], quote=True)
    attrs = "" if key.startswith("#") else ' target="_blank" rel="noopener noreferrer"'
    if not key.startswith("#") and "#" in url:
        attrs += f' data-source="{url}"'
    return f'<a href="{url}"{attrs}>{label}</a>'


def links(s):
    return re.sub(r"\[([#\w-]+)\|(.+?)\]", link, s)


def build():
    charts = plots()
    doc = prose.read_text().strip()
    for k, c in charts.items():
        assert doc.count("{{" + k + "}}") == 1
        doc = doc.replace("{{" + k + "}}", c)
    pages = [t.strip().split("\n", 1) for t in doc.split("%%")[1:]]
    toc = []
    clauses = []
    for i, (title, body) in enumerate(pages):
        id, short, cat, heading = title.split("|")
        toc.append(f'<a href="#{id}"><span>{i + 1:02d}</span>{short}</a>')
        start = (
            ""
            if i == 0
            else f'<div class="runner"><a href="#brief">MARIN &nbsp; / &nbsp; BIG MOCHI 2</a><span>{i + 1:02d} &nbsp; / &nbsp; {cat}</span></div><h2>{heading}</h2>'
        )
        c = links(body)
        nextid, sub = pages[(i + 1) % len(pages)][0].split("|")[:2]
        foot = f'<footer><a href="#{nextid}">{"Next" if i != len(pages) - 1 else "Return"} &nbsp; / &nbsp; {sub}</a><span>{i + 1:02d} &nbsp; / &nbsp; {len(pages):02d}</span></footer>'
        clauses.append(
            f'<section id="{id}" class="leaf" aria-label="{escape(short)}"><div class="pagebody">{start}{c}</div>{foot}</section>'
        )
    nav = (
        """<nav aria-label="Report navigation"><div class="topnav"><a class="mark" href="#brief"><span class="vismark"></span><span>MARIN<br><b>Big Mochi 2</b></span></a>
    <button class="getpdf" title="Download the 10-page report" type="button"><svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M10 1V13M5 8L10 13L15 8M2 13V18H18V13"/></svg><span>Download </span>PDF</button></div><button class="contents" aria-expanded="false" aria-controls="sections">Contents<span>+</span></button><div id="sections">"""
        + "".join(toc)
        + """</div>
    <div class="info">MARIN RESEARCH<br>19 DEC 2026</div><progress aria-label="Reading progress" max="100" value="0"></progress></nav>"""
    )
    head = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0e3039"><meta name="referrer" content="no-referrer"><title>Big Mochi 2 · Can Mochi check a scientific result? · Marin</title><meta name="description" content="What changed in Mochi’s science scores, and how Marin can test whether the next model can check a researcher’s result.">"""
    body = (
        head
        + "<style>"
        + style.read_text()
        + '</style></head><body><div class="book">'
        + nav
        + "<main>"
        + "".join(clauses)
        + "</main></div>"
    )
    target = (
        body
        + '<template id="paperdata">@@PDF@@</template><script>'
        + script.read_text()
        + "</script></body></html>\n<!-- Embedded font license notices\n"
        + notices.read_text()
        + "\n-->"
    )

    return target


if __name__ == "__main__":
    rendered = (
        build().replace("@@PDF@@", b64encode(pdf.read_bytes()).decode("ascii")).encode()
    )
    if (
        sha256(rendered).hexdigest()
        != "37f1462f84ca5064c903a80da3885df5c23212f8d9e15288b5682c4762ab8a67"
    ):
        raise ValueError(
            "The archived report must match the original Gist byte for byte."
        )
    destination.write_bytes(rendered)
