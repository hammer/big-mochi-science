# Can Mochi check a scientific result?

[Full ten-page report](../original/Big-Mochi-2.pdf) · [Evidence and limitations](../SOURCES.md) · [MySTRA source](../index.md)

**Repeat the comparison under matched conditions before funding another full run.** We have two evaluations of the same supervised fine-tuning (SFT) checkpoint. Each gives us a different estimate of the change after reinforcement learning (RL).

| Full Mini science | SFT 400407 | RL 200 | RL minus SFT |
| --- | ---: | ---: | ---: |
| Original evaluation | 45.2 | 52.4 | +7.2 |
| Separate SFT rerun | 53.7 | 52.4 | -1.3 |

![RL minus SFT for each science benchmark under both evaluations](sensitivity.svg)

The seven benchmarks count equally. The rerun changed evaluation conditions including the code and judges. We cannot isolate the contribution of training from this comparison.

## How much can the score move with fixed weights?

On the same 100 GenomeQA questions, the team sampled four replies per question under each policy. Changing temperature and top-p from 0.6/0.95 to 1.0/1.0 moved raw accuracy by **28.5 points**. Correct replies went from 87 to 201 and length stops from 243 to 9. The original benchmark weights questions differently.

## Where did the chat wins come from?

Across all paired chat trials, RL won 134, lost 53 and tied 553. That leaves **134 − 53 = 81 net wins**. When both replies finished cleanly the balance was 56 − 49 = 7. The other pairs contributed 74. These counts include other subjects and cannot apportion the science points.

## What should we keep?

On the small GPQA check, Base scored 36.7% and SFT scored 70.0%. A separate GPQA Diamond experiment saw 26/30 correct with the vendor science examples and 19/30 without them. Neither arm hit the cap. Keep those examples for the next controlled comparison. Base still needs a comparable score on Full Mini.

## What should we try next?

Run Base, SFT and RL on the same items, prompts, tools, graders and budgets. Pair each stage with its predecessor. Attribute changes after blind regrading to loops, other cutoffs, invalid replies, two usable answers or unresolved cases. Count losses too. Test transfer on new variants before making a claim about knowledge.

| Proposed field | A test a colleague could rerun |
| --- | --- |
| AI research | [Predict whether moving an evaluation pause shifts a reward dip. Include an optimizer fault as a control.](https://github.com/marin-community/marin/issues/12798#issuecomment-7819735365) |
| Physics | [Change a simulation boundary and verify the energy balance.](https://github.com/pdebench/PDEBench) |
| Mathematics | [Prove a held-out theorem through a different Lean interface.](https://github.com/trishullab/PutnamBench) |
| Biology | [Test whether rainfall predicts flowering at sites excluded from fitting.](https://www.neonscience.org/data) |
| Chemistry | [Check whether a spectrum rules out a competing structure.](https://arxiv.org/abs/2601.15763) |
| Materials science | [Rerun a battery model under a new load and check the voltage prediction.](https://huggingface.co/datasets/OpenMOSS-Team/SWE-bench-Science/blob/997408298e8e4d09978b1120b95c4540d1a71bcb/data/tasks.csv) |
| Astronomy | [Detect an injected transit and estimate false alarms on other stars.](https://archive.stsci.edu/missions-and-data/tess/data-products.html) |

These are proposals for Big Mochi 2. Reserve new studies for the final evaluation. Score reproduced results separately from the conclusions drawn from them.
