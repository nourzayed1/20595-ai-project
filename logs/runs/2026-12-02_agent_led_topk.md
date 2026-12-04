# Run log — agent-led top-K sensitivity analysis

Status: **complete**. `src/07_agent_led_topk.py` ran successfully, all 26 checks
passed, and every required output exists under `results/07_agent_led/`.

## Model identifier

- Provider: `opencode`
- Model name: **DeepSeek V4.1 Flash Free**
- Model ID: `deepseek-v4.1-flash-free`
- Full identifier used for this run: **`opencode/deepseek-v4.1-flash-free`**

## Command

From the project root (note the trailing space in the folder name):

```bash
cd "/Users/nourzayed/Downloads/career_agent " && uv run python src/07_agent_led_topk.py
```

The final run exited 0. No warnings, errors or tracebacks appeared in the final
run.

## Inputs and reuse (disclosure)

This is not a from-raw reimplementation. It reuses:

- `src/common.py` for skill normalisation, the alias map, location
  classification, filtering, top-K scoring, rating, score display and
  recommendations.
- `data/derived/postings_clean.csv` (785,640 rows, produced by
  `src/03_build_skills.py`) as the cleaned posting table.

Because both are shared with the guided run, agreement with the guided run is an
independent **execution** of the same rules on the same cleaned input. It is
**not** independent validation of the shared scoring code.

The raw file was hashed for an integrity check but was not re-parsed. Raw
SHA-256:
`635241ed09ccee18bdae1f83b45f26d6759e0aa2513c529f6190e9054062436c`,
identical to `results/00_manifest.json`.

## Files read for methodology

Permitted only:

- `AGENTS.md`, `plan.md`, `codebook.md`, `data/README.md`, `results/README.md`
- `results/00_manifest.json`
- `data/derived/postings_clean.csv`
- `src/common.py`

Not read, imported or copied: `src/06_sensitivity.py`,
`results/06_sensitivity/`, `logs/runs/2026-12-02_sensitivity_topk.md`,
`results/05_example/`, `handover/`, `drafts/`.

## What the script did

1. Read the cleaned table; printed 785,640 rows and the load reason.
2. Verified the raw SHA-256 against the manifest.
3. For each of the seven fixed samples, printed the row count and reason after
   role, country-label, location-category, city and skills-status filtering.
4. Scored the fixed profile (`sql`, `python`, `tableau`, `power bi`, `excel`,
   `r`) at K = 5, 10 and 15 on the same sample.
5. Recorded the K-boundary skill, the first excluded skill, the percentage gap,
   tie flags and whether the first excluded skill is stated.
6. Wrote the five required outputs and generated `interpretation.md` and
   `choices.md` from the computed values.

No merge was performed: the analysis uses one table.

## New York count (calculated in this run)

`Data Analyst` / `United States` / `New York`, exact city-component match:

| Step | Rows | Reason |
|---|---:|---|
| Cleaned table | 785,640 | loaded; no rows dropped |
| Role filter | 196,050 | `job_title_short == 'Data Analyst'` |
| Country label filter | 67,814 | `job_country == 'United States'`; 128,228 other-country and 8 missing labels dropped |
| Location inclusion | 62,444 | kept `explicit_match` 133, `code_consistent` 34,325, `label_only` 1,516, `ambiguous_code` 26,470; excluded `confirmed_conflict` 8 and `unspecified_remote` 5,362 |
| City filter | 3,128 | exact component `new york`; 59,316 non-matching rows dropped |
| Skills status | **2,722** | 406 missing skill lists dropped; 0 invalid, 0 empty |

The second filter path in the script (same `common.py` primitives, explicit
chain) also returns 2,722. This is an internal consistency check, not
independent validation of the shared rules.

`plan.md` mentions a 2,722-posting example run. The count computed here agrees.

## Usable counts for the seven samples

| Sample | Role | Country | City | Usable | Distinct skills |
|---|---|---|---:|---:|---:|
| `example_ny` | Data Analyst | United States | New York | 2,722 | 155 |
| `da_us` | Data Analyst | United States | — | 52,611 | 214 |
| `da_in` | Data Analyst | India | — | 4,064 | 175 |
| `de_us` | Data Engineer | United States | — | 26,871 | 216 |
| `de_in` | Data Engineer | India | — | 16,152 | 206 |
| `ba_us` | Business Analyst | United States | — | 5,628 | 161 |
| `ba_in` | Business Analyst | India | — | 1,187 | 149 |

All seven clear the fixed 30-posting minimum. No score was suppressed.

## Scores and ratings

| Sample | K=5 | K=10 | K=15 |
|---|---|---|---|
| `example_ny` | 100.0% Exceptional | 60.0% Good | 40.0% Moderate |
| `da_us` | 100.0% Exceptional | 60.0% Good | 40.0% Moderate |
| `da_in` | 100.0% Exceptional | 60.0% Good | 40.0% Moderate |
| `de_us` | 40.0% Moderate | 20.0% Low | 20.0% Low |
| `de_in` | 40.0% Moderate | 20.0% Low | 13.3% Low |
| `ba_us` | 100.0% Exceptional | 60.0% Good | 40.0% Moderate |
| `ba_in` | 100.0% Exceptional | 60.0% Good | 40.0% Moderate |

Matched counts: 5/5/5 at K=5 and 6/10 at K=10 for the analyst and
business-analyst samples, then 6/15 at K=15. `de_us` is 2/5, 2/10, 3/15;
`de_in` is 2/5, 2/10, 2/15.

The denominator changed because it is `min(K, distinct skills)` and every sample
has at least 149 distinct skills. The matched count changed only when a stated
skill entered the compared set: `power bi` for `example_ny` at K=10, `r` for the
other analyst/BA samples at K=10, and `tableau` for `de_us` at K=15.

No K-boundary tie occurred in the 21 rows. The smallest boundary gaps were
`de_us` K=15 (3,580 vs 3,577, 0.01 pp), `da_us` K=5 (10,669 vs 10,661, 0.02 pp)
and `da_in` K=15 (219 vs 217, 0.05 pp). These are observations, not errors.

## Checks

`results/07_agent_led/checks.csv` has 26 checks and all passed:

- raw hash unchanged;
- New York count calculated and cross-checked by a second filter path;
- `denominator == min(K, distinct_skills)` in all 21 rows;
- sample constant across K (same `n_usable`, distinct count and posting-ID
  signature);
- coverage arithmetic, matched/unstated partition, matched skills stated;
- rating bands and displayed value;
- frequency-then-alphabetical top-K order;
- K set and row count;
- 30-posting minimum;
- support table agrees with results table;
- no remote/unspecified row inside any usable sample (21,325 such rows were
  excluded across the seven samples);
- no un-normalised alias variant;
- boundary tie logic and `distinct_skills >= denominator`.

## Prior result values encountered in permitted files

The run was **not fully blinded**. These prior values were seen while reading
permitted methodology files:

1. `codebook.md` section 6: "the same profile scores 100.0 / 60.0 / 40.0 at
   K = 5 / 10 / 15 in the analyst samples".
2. `codebook.md` section 11: symbolic worked example `6/10 = 60.0% → Good`.
3. `plan.md` section "Agent choices made without asking": "The saved example has
   a reproducible 2,722-posting run".
4. `plan.md` section "Sensitivity checks": "Coverage falls as K rises because the
   denominator grows while the matched count barely changes; the rating therefore
   depends on the chosen K."
5. `results/README.md` lists the guided output file names and a one-line
   description of each, but no score values.

The values in this run were computed from the cleaned table by
`src/07_agent_led_topk.py`. Agreement with items 1–4 is reported as an
observation, not as independent validation.

## Errors and unexpected events (during development)

These are recorded here, not in `mistakes.md`, to keep the comparison clean.

1. **Matplotlib keyword error.** The first run wrote the three CSV files and then
   crashed at the chart with
   `AttributeError: Line2D.set() got an unexpected keyword argument 'colour'`.
   Cause: British spelling of the Matplotlib `color` keyword. Fix: renamed the
   keyword and the local palette variable, then reran from the start. The partial
   CSVs were overwritten by the successful run; no stale output remains.
2. **Truncated/overlapping chart labels.** The first successful chart annotated
   every sample at every K. Because several samples have identical scores, labels
   overlapped and one was clipped at the right edge. Fix: one label per distinct
   score, band labels moved inside the axes, y range extended to 112, and
   linestyles/markers varied. The chart now states that overlapping lines mean
   identical scores.
3. **Inaccurate first-draft interpretation sentence.** The draft said the five
   skills `sql`, `excel`, `python`, `tableau`, `power bi` occupy the first five
   positions in every analyst sample. That is false for `example_ny`, where `r`
   is fifth and `power bi` sixth. Fix: the interpretation now lists, per sample,
   which stated skill enters at each K, generated from the results table.
4. **Placeholder dead code in a check.** An early draft of the remote-exclusion
   check contained an unused placeholder loop. Fix: replaced it with a direct
   count of unspecified/remote rows inside each usable sample.
5. **Misleading load line.** An early print showed `0 -> 785,640 (dropped
   -785,640)` for the load step. Fix: the load line now prints the row count and
   reason without a negative "dropped" value.

None of these changed a score, rating, denominator or sample count.

## Files written

- `src/07_agent_led_topk.py`
- `results/07_agent_led/support_counts.csv` (7 rows)
- `results/07_agent_led/top_k_results.csv` (21 rows)
- `results/07_agent_led/checks.csv` (26 rows)
- `results/07_agent_led/top_k_comparison.png`
- `results/07_agent_led/interpretation.md`
- `results/07_agent_led/choices.md`
- `logs/runs/2026-12-02_agent_led_topk.md` (this file)

No file outside these paths was modified. `data/raw/`, `data/derived/`,
`src/common.py`, `plan.md`, `codebook.md`, `data/README.md`, `AGENTS.md` and
`mistakes.md` were not changed.

## Remaining uncertainty

- The analysis uses one fixed profile and seven fixed samples; it does not
  generalise to other profiles or groups.
- `src/common.py` and the cleaned table are shared, so this run does not
  independently verify the scoring code or the cleaning pipeline.
- Location classification is rule-based, not verification.
- The 30-posting minimum is a project choice, not evidence of reliability.
- Only top-K sensitivity was analysed. Sample size, duplicates, the remote pool,
  uncertain locations and multi-profile repetition remain outstanding.
