# 20595 Individual AI Project — technical skill coverage in 2023 data postings

This repository contains the analysis, error analysis, reflection and supporting results
for the 20595 individual project. The delivered tool is a **deterministic, rule-based
Python CLI**. It compares a user's stated technical skills with the skills listed in the
2023 Data Jobs dataset and reports **technical skill coverage**. It is not an AI model
and does not predict hiring, salary or employability.

OpenCode was the **analysis agent** used to develop and audit the work. It is not part of
the delivered CLI. The CLI makes no model calls.

## Submission map

| File | What it is |
|---|---|
| [`analysis.md`](analysis.md) | The analysis: question, data, methods, results, figures, appendices and conclusion |
| [`error_analysis.md`](error_analysis.md) | All documented errors, how they were found, what they affected, and how they were corrected |
| [`reflection.md`](reflection.md) | One-page reflection on what I did, how, why, what I learned and how it connects |
| [`results/`](results/) | Every saved table, figure and check cited in the reports |
| [`results/README.md`](results/README.md) | Maps each results file to the script that produced it |
| [`src/`](src/) | The numbered analysis scripts and the CLI |
| [`AGENTS.md`](AGENTS.md) | The standing project rules and scope |
| [`.opencode/skills/check-analysis-results/SKILL.md`](.opencode/skills/check-analysis-results/SKILL.md) | The reusable checking skill |
| [`plan.md`](plan.md) | Research question, design, decisions and chronology |
| [`codebook.md`](codebook.md) | Skill normalisation, aliases, score, rating and location rules |
| [`data/README.md`](data/README.md) | Dataset source, columns, missingness, limitations |
| [`mistakes.md`](mistakes.md) | Full chronological error log |

The handover material is in [`handover/`](handover/). The working drafts in `drafts/`
are kept locally and are not part of the submission package.

## What the project does

For a chosen role and country, the CLI:

1. filters the cleaned postings by exact role, country and optional city;
2. counts each canonical skill once per posting;
3. ranks the ten most frequently listed technical skills;
4. reports the share of those ten that the user's stated skills cover;
5. applies a project-defined rating band; and
6. lists up to five frequently listed skills the profile did not state.

The score is `100 × |stated ∩ top-K| / |top-K|`. The primary K is 10. The rating bands
are 80/60/40, applied to the unrounded score. A sample needs at least 30 usable postings.
The analysis is descriptive: it reports overlap with **listed skills** in a 2023 sample,
not required skills, competence or hiring probability.

## Quick start

Requirements: Python 3.12 and [uv](https://docs.astral.sh/uv/).

The raw dataset is **not included** in this repository (about 220 MB). Download it
before running any script that reads it:

- **Dataset:** Luke Barousse — Data Jobs Dataset (2023)
- **URL:** <https://huggingface.co/datasets/lukebarousse/data_jobs>
- **Put it at:** `data/raw/data_jobs.csv`
- **SHA-256:**
  `635241ed09ccee18bdae1f83b45f26d6759e0aa2513c529f6190e9054062436c`

Then, from the project root, rebuild the derived table and verify it:

```bash
uv sync --locked
uv run python src/01_ingest.py
uv run python src/02_profile_raw.py
uv run python src/03_build_skills.py
uv run python src/04_verify.py
```

`src/04_verify.py` rewrites the verification outputs and should finish with
`55 passed, 0 failed`.

To run the CLI:

```bash
uv run python src/05_agent_cli.py
```

The CLI reads the cleaned table built by `src/03_build_skills.py`. The optional top-K and
skill-frequency scripts (`src/06_sensitivity.py`, `src/07_agent_led_topk.py` and
`src/08_skill_frequency.py`) can be run after this; they rewrite the saved results.

## The dataset

The raw dataset is **not included** in this repository. It is about 220 MB and is
excluded by `.gitignore`; the cleaned table is about 85 MB and is also excluded.

- **Dataset:** Luke Barousse — Data Jobs Dataset (2023)
- **URL:** <https://huggingface.co/datasets/lukebarousse/data_jobs>
- **Local path expected by the scripts:** `data/raw/data_jobs.csv`
- **Shape:** 785,741 data rows × 17 columns
- **SHA-256:**
  `635241ed09ccee18bdae1f83b45f26d6759e0aa2513c529f6190e9054062436c`

After downloading the CSV into `data/raw/`, rebuild the derived table and results:

```bash
uv sync --locked
uv run python src/01_ingest.py
uv run python src/02_profile_raw.py
uv run python src/03_build_skills.py
uv run python src/04_verify.py
uv run python src/06_sensitivity.py
uv run python src/07_agent_led_topk.py
uv run python src/08_skill_frequency.py
```

`src/05_agent_cli.py` is interactive. The saved example in
[`results/05_example/`](results/05_example/) records one completed run.

These commands rewrite the saved outputs. The files in `results/` are the reference
copies used by the reports; copy the directory before rerunning if you want to compare.

If the raw file is not the expected version, `src/01_ingest.py` and
`src/04_verify.py` will report a hash mismatch. The dataset licence has **not** been
verified; check the Hugging Face dataset card before redistributing the data.

## Code map

| Script | Purpose |
|---|---|
| `src/00_env.py` | Records the Python, uv and package versions |
| `src/01_ingest.py` | Hashes, copies and profiles the raw file |
| `src/02_profile_raw.py` | Raw profiling: counts, missingness, location consistency, salary |
| `src/03_build_skills.py` | Cleans, de-duplicates, parses and normalises skills; builds `postings_clean.csv` |
| `src/04_verify.py` | 55 project checks |
| `src/05_agent_cli.py` | The deterministic CLI and the saved New York example |
| `src/06_sensitivity.py` | Guided top-K sensitivity at K = 5/10/15 |
| `src/07_agent_led_topk.py` | Fresh-session re-run of the top-K analysis |
| `src/08_skill_frequency.py` | Bounded skill-frequency analysis: six groups, US–India gaps, overlap, heatmap |
| `src/common.py` | Shared rules for normalisation, location, scoring, rating and recommendations |

## Results

Start with [`results/README.md`](results/README.md). The main entry points are:

- `results/06_sensitivity/top_k_results.csv` — K = 5/10/15 scores, matched skills,
  recommendations and K-boundary details.
- `results/07_agent_led/top_k_results.csv` — the fresh-session re-run.
- `results/08_skill_frequency/skill_frequency_top10.csv` — top-10 listed skills per group.
- `results/08_skill_frequency/us_india_differences.csv` — US-minus-India percentage-point
  gaps.
- `results/08_skill_frequency/rating_overlap.csv` — groups sharing a rating, and how their
  skill sets differ.
- `results/08_skill_frequency/skill_frequency_heatmap.png` — the figure used in
  `analysis.md`.
- `results/09_user_evidence/user_supplied_evidence.md` — the CLI transcript and the 20
  inspected Sudan-labelled locations, supplied by the author.

## Verification

| Check set | Result | Source |
|---|---|---|
| Project checks | 55/55 | `results/04_verification/verification_results.csv` |
| Guided sensitivity checks | 9/9 | `results/06_sensitivity/checks.csv` |
| Fresh-session checks | 26/26 | `results/07_agent_led/checks.csv` |

The author also ran the CLI, checked the raw file in Excel and recomputed the headline
arithmetic with a calculator. Those checks are recorded in
`handover/A_manual_checks.md`, `handover/B_independent_calculation.md` and
`results/09_user_evidence/user_supplied_evidence.md`.

These are internal and reproducibility checks. They do not independently validate the
location labels, the cleaning pipeline or the skill parser.

## Scope and limitations

- The dataset is a 2023 snapshot and does not describe the current market.
- The dataset does not distinguish essential from preferred skills. Skills are **listed
  skills**, not requirements.
- Missing skill lists are excluded and reported; percentages are of postings that list at
  least one skill.
- Location labels are rule-based classifications, not verified ground truth. The `Sudan`
  label is the documented example.
- The score measures overlap between a stated list and a ranked list. It does not measure
  competence, seniority or hiring chances.
- One fixed profile is used; the recommendations apply only to that profile.
- No statistical inference or causal claim is made.
- The dataset licence is unverified.

## Repository size and exclusions

The files needed to read the reports are small (the `results/` directory is under 1 MB).
The following are deliberately **not** part of the submission:

| Item | Why excluded |
|---|---|
| `data/raw/data_jobs.csv` (about 220 MB) | Too large to submit; download from the URL above |
| `data/derived/*.csv` (about 130 MB) | Regenerated by `src/03_build_skills.py` |
| `.venv/` (about 298 MB) | Local environment; recreate with `uv sync --locked` |
| `.DS_Store` | OS metadata |
| `logs/user_inputs/` | Private profiles; ignored by `.gitignore` |

No `.env`, keys or credentials are present. The raw and derived data are excluded by
`.gitignore`, so a submission package made from the tracked files contains code, results,
figures and documentation only.

## Agent instructions and skill

- [`AGENTS.md`](AGENTS.md) records the standing rules: never modify `data/raw/`, report
  row counts after every filter, cite saved results, follow `plan.md`, log model calls,
  and avoid causal claims.
- [`.opencode/skills/check-analysis-results/SKILL.md`](.opencode/skills/check-analysis-results/SKILL.md)
  is the reusable checking skill. It maps a claim to a results file, runs the verification
  suite, recomputes the number and reports a verdict.
- The error log is [`mistakes.md`](mistakes.md); the readable account is
  [`error_analysis.md`](error_analysis.md).
