# Can Mochi check a scientific result?

Big Mochi scored 52.4 on the seven Full Mini science benchmarks. Its predecessor scored 45.2 in one evaluation and 53.7 in another. With the same RL result, the apparent gain moves from **+7.2 to −1.3 points**. A matched comparison of Base, SFT and RL comes first in the proposed Big Mochi 2 plan.

[Read the short report](results/brief.md) · [Open the original PDF](original/Big-Mochi-2.pdf) · [Download the interactive editions](https://github.com/hammer/big-mochi-science/releases/tag/v0.1.0) · [Trace the evidence](SOURCES.md)

![The same RL checkpoint compared against two evaluations of SFT](results/sensitivity.svg)

## Explore the analysis

The [ASTRA 0.1.0 analysis](astra.yaml) records a choice of SFT evaluation. Each choice defines a *universe*, a complete set of decisions for running the analysis. Both use SFT step 400407 and RL update 200. Compare the [original scorecard](results/original/scorecard.csv) with the [rerun](results/rerun/scorecard.csv). The [comparison record](.astra/records/comparison.csv.json) names the source commit and hashes both scorecards.

| Question | Evidence |
| --- | --- |
| How did the science mean change? | [Both evaluations](results/comparison.csv) and [benchmark scores](inputs/scores.csv) |
| What changed with sampling alone? | [Eight GenomeQA runs](inputs/genomeqa.csv) and [policy totals](results/sampling.csv) |
| Where did 81 net wins come from? | [All chat pairs and clean stops](results/ledger.csv) |
| What did SFT contribute? | [Two separate GPQA comparisons](results/sft_checks.csv) |
| What science data did the model see? | [Sampling weights and packs](results/coverage.csv) and [held-out text metrics](results/prediction.csv) |
| Does a proof skill transfer? | [Snowball’s two interfaces](results/transfer.csv) and [Mochi’s proof pilot](results/pilot.csv) |
| What should the next model be able to check? | [Reward timing](results/schedule.csv) and [seven proposed tests](inputs/proposals.csv) |

The [inputs](inputs/) are small aggregate extracts and transcriptions. Replaying the recipes recomputes the comparisons from those records. The archive excludes model weights, training corpora, individual prompts, completions and grader traces. New model evaluations and item-level attribution require those upstream resources. The [source guide](SOURCES.md) documents every extract and its limits.

## Read the MySTRA report

The [release](https://github.com/hammer/big-mochi-science/releases/tag/v0.1.0) includes the built site, the standalone original HTML and its ten-page PDF. For the MySTRA site, unzip `Big-Mochi-MySTRA.zip`, enter the folder containing `index.html` and run the following command. Then open [localhost on port 8000](http://127.0.0.1:8000/).

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open **Provenance** below a figure or table to inspect its inputs. **ASTRA Inventory** lists the decisions, results and findings. The original `Big-Mochi-2.html` also opens directly in a browser without a server.

## Reproduce the results

Clone the repository with its history. ASTRA reads the commits named in the provenance records. Use [uv](https://docs.astral.sh/uv/) for the locked Python environment.

```sh
git clone https://github.com/hammer/big-mochi-science.git
cd big-mochi-science
uv sync --frozen
uv run --frozen astra validate
uv run --frozen astra status --all
uv run --frozen python run.py --verify
```

The verifier builds all 17 results in a temporary local clone. It compares the bytes against both the checked-out results and their recorded SHA-256 hashes. It leaves your checkout untouched. A successful check proves that the recorded aggregates produce the reported arithmetic. The original PDF is an archived input. The interactive HTML is rebuilt and checked against the published file.

## Edit the report

[MySTRA](https://github.com/astra-project/MySTRA) supplies the live metrics, table cells, figures and provenance panels in [index.md](index.md). [myst.yml](myst.yml) pins the plugin and ASTRA theme to v0.1.0. With Node.js 24 and npm installed, build the site from the checked-in results.

```sh
npm ci
npm run build -- --strict
python3 -m http.server 8000 --bind 127.0.0.1 --directory _build/html
```

The first build downloads the plugin and theme from their GitHub releases. Use `npm start` for a local editing preview. Review the prose and the claims in `astra.yaml` whenever the numbers change. MySTRA resolves the values at build time.

To change a measurement or analysis choice, edit [inputs/](inputs/), [src/](src/) or [astra.yaml](astra.yaml) and commit the change first. The [runner](run.py) accepts local Python recipes from a clean commit. Run the following commands, inspect the changes and commit the results with their records. Keep the generating commit in the branch history.

```sh
uv run --frozen python run.py
uv run --frozen astra status --all
npm run build -- --strict
git diff -- results .astra/records
```

The [original/](original/) directory preserves the dated edition separately. New measurements belong under `inputs/`. For more on the format, see [Lightcone’s ASTRA introduction](https://www.lightconeresearch.org/blog/astra-v0-1) and the [ASTRA specification](https://github.com/astra-project/astra-spec).
