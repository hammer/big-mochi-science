"""Build a plain Markdown reading copy for GitHub from the same artifacts as MySTRA."""

import sys
from pathlib import Path

from analyze import read


def build(
    comparison: str,
    figure: str,
    trials: str,
    gain: str,
    ledger: str,
    checks: str,
    proposals: str,
    out: str,
) -> None:
    original, rerun = read(comparison)
    first, second = read(trials)
    total, clean, other = read(ledger)
    arms = {r["arm"]: r for r in read(checks)}
    micro_base, micro_sft = arms["Base-393491"], arms["SFT-400407"]
    vendor, removed = arms["With-vendor"], arms["Without-vendor"]
    fields = "\n".join(
        f"| {r['field']} | [{r['proposed_test']}]({r['reference']}) |"
        for r in read(proposals)
    )
    image = Path(figure).relative_to(Path(out).parent)
    text = f"""# Can Mochi check a scientific result?

[Full ten-page report](../original/Big-Mochi-2.pdf) · [Evidence and limitations](../SOURCES.md) · [MySTRA source](../index.md)

**Repeat the comparison under matched conditions before funding another full run.** We have two evaluations of the same supervised fine-tuning (SFT) checkpoint. Each gives us a different estimate of the change after reinforcement learning (RL).

| Full Mini science | SFT 400407 | RL 200 | RL minus SFT |
| --- | ---: | ---: | ---: |
| Original evaluation | {original["SFT"]} | {original["RL"]} | {float(original["change"]):+.1f} |
| Separate SFT rerun | {rerun["SFT"]} | {rerun["RL"]} | {float(rerun["change"]):+.1f} |

![RL minus SFT for each science benchmark under both evaluations]({image})

The seven benchmarks count equally. The rerun changed evaluation conditions including the code and judges. We cannot isolate the contribution of training from this comparison.

## How much can the score move with fixed weights?

On the same 100 GenomeQA questions, the team sampled four replies per question under each policy. Changing temperature and top-p from {first["temperature"]}/{first["top_p"]} to {second["temperature"]}/{second["top_p"]} moved raw accuracy by **{Path(gain).read_text().strip()} points**. Correct replies went from {first["correct"]} to {second["correct"]} and length stops from {first["capped"]} to {second["capped"]}. The original benchmark weights questions differently.

## Where did the chat wins come from?

Across all paired chat trials, RL won {total["wins"]}, lost {total["losses"]} and tied {total["ties"]}. That leaves **{total["wins"]} − {total["losses"]} = {total["net"]} net wins**. When both replies finished cleanly the balance was {clean["wins"]} − {clean["losses"]} = {clean["net"]}. The other pairs contributed {other["net"]}. These counts include other subjects and cannot apportion the science points.

## What should we keep?

On the small GPQA check, Base scored {micro_base["accuracy"]}% and SFT scored {micro_sft["accuracy"]}%. A separate GPQA Diamond experiment saw {vendor["correct"]}/{vendor["attempts"]} correct with the vendor science examples and {removed["correct"]}/{removed["attempts"]} without them. Neither arm hit the cap. Keep those examples for the next controlled comparison. Base still needs a comparable score on Full Mini.

## What should we try next?

Run Base, SFT and RL on the same items, prompts, tools, graders and budgets. Pair each stage with its predecessor. Attribute changes after blind regrading to loops, other cutoffs, invalid replies, two usable answers or unresolved cases. Count losses too. Test transfer on new variants before making a claim about knowledge.

| Proposed field | A test a colleague could rerun |
| --- | --- |
{fields}

These are proposals for Big Mochi 2. Reserve new studies for the final evaluation. Score reproduced results separately from the conclusions drawn from them.
"""
    Path(out).write_text(text)


if __name__ == "__main__":
    build(*sys.argv[1:])
