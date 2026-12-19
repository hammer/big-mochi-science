# Can Mochi check a scientific result?

*Marin · Evidence for Big Mochi 2 · 19 December 2026*

A researcher hands Mochi a plot with a dip in training reward. Can the model tell whether the optimizer caused it? A good answer would predict what happens when we move the evaluation pause, then run a test. **Fund a matched comparison of three checkpoints first.** If the apparent RL gain disappears, start the next pilots from the stronger SFT evaluation settings. If a gain survives, test whether it transfers to a new problem.

## What went into Mochi?

During pre-training, the team used [Microsoft’s Harrier](https://huggingface.co/microsoft/harrier-oss-v1-0.6b) to embed documents. Marin grouped the 1,024-dimensional embeddings into 40 topic clusters. A separate classifier used the embedding and opening text to estimate quality. Natural science accounted for {astra:value col=value where="measure=available_tokens"}`outputs.coverage`% of the available tokens. [The sampling weights](https://github.com/hammer/big-mochi-science/blob/main/results/coverage.csv) changed over the run.

On held-out physics papers, perplexity fell from {astra:value col=first_ppl where="category=Physics"}`outputs.prediction` to {astra:value col=last_ppl where="category=Physics"}`outputs.prediction` at a fixed 4,096-token window. The model was getting better at predicting the next token. After long-context extension, we call step 393491 **Base**.

Supervised fine-tuning (**SFT**) added worked science answers and formal proofs. On a small GPQA check, Base got {astra:value col=correct where="arm=Base-393491"}`outputs.sft_checks` of 30 right and SFT step 400407 got {astra:value col=correct where="arm=SFT-400407"}`outputs.sft_checks`. The team then ran 200 updates of reinforcement learning (**RL**) and compared the two later checkpoints on Full Mini. There is no comparable Base score on that suite, so the two changes cannot be added.

## How big was the RL gain?

Against the original SFT evaluation, RL gained **{astra:value universe=universes.original}`outputs.gain` points**. Keep RL fixed and use a separate evaluation of the same SFT weights. The difference becomes **{astra:value universe=universes.rerun}`outputs.gain` points**.

:::{astra} outputs.comparison
:caption: Mean across seven science benchmarks. Each benchmark counts equally, regardless of the number of questions.
:::

:::{astra} outputs.sensitivity
:caption: A different evaluation of the same SFT checkpoint changes which model leads on several benchmarks.
:::

The evaluation code and judges varied. The original sampling settings are uncertain. The rerun shows how fragile the comparison is. To isolate one cause, we need a test where only sampling changes.

## How many more answers can the same model get right?

The team ran SFT four times on the same 100 GenomeQA questions at each temperature and top-p setting. Raw accuracy rose by **{astra:value}`outputs.sampling_gain` points**. The number of replies that reached the token limit fell sharply.

:::{astra} outputs.sampling
:caption: Counts across four runs per policy. The loop flags are a subset of the capped replies. Accuracy is a percentage.
:::

The comparison used three seeds, one of them twice. It counted each reply equally. Full Mini uses question weights for GenomeQA, so subtracting this change from the science score would mix two different measurements.

## When both models finished, who won?

In the [full chat audit](https://github.com/marin-community/marin/issues/13681#issuecomment-7858425548), RL scored higher on {astra:value col=wins where="pairs=All"}`outputs.ledger` trials and lower on {astra:value col=losses where="pairs=All"}`outputs.ledger`. Subtraction gives **{astra:value col=net where="pairs=All"}`outputs.ledger` net wins**. Among pairs where both models finished cleanly, that balance was **{astra:value col=net where="pairs=Clean"}`outputs.ledger`**.

:::{astra} outputs.ledger
:caption: All 740 paired chat trials, including the 270 science trials. The audit gives the total number of ties only.
:::

The audit classified {astra:value col=net where="pairs=Other"}`outputs.ledger` net wins outside the clean group. On all {astra:value col=wins where="pairs=Other"}`outputs.ledger` wins in that group, SFT reached the 65,536-token limit. We use the audit’s stop labels. Even a normal stop can leave a blank answer. The chat counts span other subjects and cannot divide the science gain between better completion and stronger reasoning.

A separate GPQA Diamond experiment offers a reason to keep worked science examples in SFT. With vendor science data the model got {astra:value col=correct where="arm=With-vendor"}`outputs.sft_checks` of 30 correct. Without it the model got {astra:value col=correct where="arm=Without-vendor"}`outputs.sft_checks`. Neither arm hit the cap. One run per recipe leaves substantial uncertainty.

## Does the skill survive a change of format?

[Marin logbook 152](https://github.com/marin-community/marin-logbooks/issues/152#issuecomment-7865920570) tested two proof curricula on **Snowball**. With Lean compiler feedback, the model benefited most from Goedel dialogues. In a single reply, Nemotron examples helped more.

:::{astra} outputs.transfer
:caption: Change in pass rate in percentage points compared with no extra SFT. Each treatment added 502 million tokens to Snowball.
:::

Mochi’s own proof pilot saw {astra:value col=positive}`outputs.pilot` positive grades in {astra:value col=attempts}`outputs.pilot` attempts on {astra:value col=prompts}`outputs.pilot` prompts. Four attempts had infrastructure errors. Try both curricula on Mochi at equal token budgets. Before scaling RL, check that some proofs pass and some fail both with and without feedback.

## What should we fund first?

**Run the same questions at Base, SFT and RL.** Fix prompts, tools, graders and budgets. Repeat both sampling policies with at least three seeds. Pair each checkpoint with its predecessor. Correct grading errors blind to checkpoint, then count gains and losses by the first applicable observation about the weaker reply. Check for loops, other cutoffs and invalid or blank answers in that order. Separate pairs with two usable answers from unresolved cases. Keep benchmark weights and partial credit. Estimate uncertainty by resampling questions.

That still leaves the researcher’s plot. In updates 60–149, the lowest mean reward and the most length stops occurred on updates ending in {astra:value col=lowest_reward_digit}`outputs.schedule`. The reward gap from updates ending in zero was {astra:value col=gap_from_zero}`outputs.schedule` points. Evaluation paused new requests every ten updates. Moving the pause in a simulator would test whether the dip follows it. Include a control where the optimizer really is at fault.

| Field | Proposed check |
|---|---|
| AI research | Move the evaluation pause and predict where the reward dip will fall. |
| Physics | Change a boundary condition and verify energy balance. |
| Mathematics | Prove a new theorem through a different Lean interface. |
| Biology | Predict flowering from rainfall at held-out field sites. |
| Chemistry | Decide whether a spectrum rules out a competing structure. |
| Materials science | Change the load on a battery simulation and check the voltage prediction. |
| Astronomy | Recover an injected transit and estimate false alarms on other stars. |

After the checkpoint comparison, start two small RL pilots from the same SFT weights. Reward one model for diagnosing run logs and the other for checking simulations. Hold out 200 new evaluation tasks per pilot. A verified rerun requires executable code that reproduces the predicted result on a hidden case and a conclusion consistent with it. For the log puzzle the model must also distinguish the optimizer control. Compare with SFT alone and with the existing RL recipe at equal RL cost. Scale only if the paired 95% interval for the gain in verified reruns over the existing RL recipe lies above zero and unsupported claims per 100 claims do not rise.

Reserve 120 other tasks per field for a final test after freezing the model. These are proposed experiments.

## Inspect the comparison

:::{astra} decisions.sft_evaluation
:::

[Original ten-page PDF](https://github.com/hammer/big-mochi-science/blob/main/original/Big-Mochi-2.pdf) · [Sources and limits](https://github.com/hammer/big-mochi-science/blob/main/SOURCES.md) · [Reproduce the results](https://github.com/hammer/big-mochi-science#reproduce-the-results)
