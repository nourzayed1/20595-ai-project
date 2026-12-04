# choices.md — agent-led top-K sensitivity run

This file records every analytical choice made in `src/07_agent_led_topk.py` that
is not already fixed by `plan.md`, `codebook.md` or the task brief. Rules that are
already fixed are cited, not restated.

## Reused inputs (disclosure)

- `src/common.py` is imported for skill normalisation, the alias map, location
  classification, filtering, top-K scoring, rating, score display and
  recommendations. The scoring logic is shared with the guided run, not
  independently reimplemented.
- `data/derived/postings_clean.csv` (produced by `src/03_build_skills.py`) is the
  posting table. The raw CSV was hashed for an integrity check but was not
  re-parsed into the analysis.
- Because both are reused, agreement with the guided run is an independent
  execution of the same rules on the same cleaned input. It is **not**
  independent validation of the shared scoring code.

## Choices

| # | Choice | Reason |
|---|---|---|
| 1 | Used the seven fixed samples exactly as named in the brief (`example_ny`, `da_us`, `da_in`, `de_us`, `de_in`, `ba_us`, `ba_in`). | The groups were fixed in advance. The support table checks the 30-posting minimum; it is not a group-selection step. |
| 2 | Computed the New York usable count twice: through `common.filter_sample` and through a separate explicit filter chain built from the same `common.py` primitives. | The brief requires an own count, not a precomputed target. The second path catches wiring mistakes; it is an internal consistency check, not independent validation of the shared rules. |
| 3 | Set `include_remote=False`. | Fixed by the brief and `codebook.md` section 5.3: remote/unspecified postings are a separate pool and are never merged into a country/city score. |
| 4 | Applied filters in the order role → country label → location category → city → skills status. | This is the order inside `common.filter_sample`; the script prints the count and reason at every step. |
| 5 | Used exact component matching for the New York city filter. | `codebook.md` section 5.2; `New York` does not match `New York City` or a partial string. |
| 6 | Compared K = 5, 10 and 15 only; K = 10 is the primary rule. | Fixed by the brief. No other sensitivity analysis was added. |
| 7 | Denominator = `min(K, distinct skills)`, never padded to K. | `codebook.md` section 6. Every sample here has more than 15 distinct skills, so the denominator is 5/10/15 in practice. |
| 8 | Selected top skills by frequency descending, then canonical skill name ascending. | `codebook.md` section 6. This is an arbitrary but deterministic tie-break. |
| 9 | Recorded K-boundary information in the results table: the K-th skill, the first excluded skill, the percentage gap, the tie flag, how many skills share the boundary count, and whether the first excluded skill is stated. | The K cut is the main arbitrary element of the design. Recording it makes the cut auditable without changing the score. A tie is an observation, not an error. |
| 10 | Computed a score only when `n_usable >= 30`; otherwise left the score blank and used `insufficient data`. | `codebook.md` section 7. All seven samples clear 30, so no cell is suppressed in this run. |
| 11 | Rated the **unrounded** score against 80/60/40; stored `coverage_pct` at 4 decimal places, `coverage_unrounded` at 10, and a `coverage_display` string from `common.format_score`. | `codebook.md` section 7: thresholds apply to the unrounded score, and the display must keep the number inside its band. Keeping both numeric forms makes the check reproducible. |
| 12 | Left skill percentages in recommendations at the 2-decimal rounding produced by `common.build_top_skills`. | Shared helper behaviour; the values are descriptive and are not used in the score. |
| 13 | Reported up to five not-stated skills from the **whole sample**, ordered by frequency then alphabetically, identical at every K. | `codebook.md` section 8. Changing K changes the compared set, not the recommendation rule. |
| 14 | Kept potential duplicates and reported their count. | `codebook.md` section 4: duplicates are flagged, not removed. Their effect is an outstanding sensitivity check, not part of this run. |
| 15 | Applied no extra filters beyond role, country label, location category, city and skills status. | The brief fixes the sample definition; adding filters would change the question. |
| 16 | Chart design: one line per sample, one value label per distinct score, dotted band lines at 40/60/80, y range 0–112, legend outside the plot. | Visual design only; it has no effect on any value. Overlapping lines are left visible rather than jittered, because identical scores are the actual result. |
| 17 | Recorded a SHA-1 signature of the sorted posting IDs for each sample and checked it is identical across K. | Demonstrates directly that the sample is held fixed, rather than only checking that `n_usable` is equal. |
| 18 | Generated `interpretation.md` and this `choices.md` from the script. | Keeps the write-up and the tables from drifting apart. The prose pattern is fixed; the numbers are inserted from the computed table. |
| 19 | Wrote the run log by hand after the script ran, including the command and the observed output. | The log must record what actually happened, including any error, which the script cannot know in advance. |
| 20 | Used `not stated` for skills the profile does not list, and avoided wording that implies the skill is absent. | `AGENTS.md` and `codebook.md` section 9. |
| 21 | Made no causal or predictive claim, and added no new sensitivity analysis beyond top-K. | `AGENTS.md`, `plan.md` and the brief. |

## Files deliberately not read

`src/06_sensitivity.py`, `results/06_sensitivity/`, the guided run log
`logs/runs/2026-12-02_sensitivity_topk.md`, `results/05_example/`, `handover/` and
`drafts/` were not read, imported or copied for this run. The script writes only
to `results/07_agent_led/`; the run log is the only file written under `logs/`.
