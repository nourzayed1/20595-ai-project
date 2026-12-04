# Skill-frequency run — 2026-12-02

## Classification

**Bounded descriptive analysis.** The user approved the scope and five selection rules
before implementation. The new per-skill frequencies were first computed by
`src/08_skill_frequency.py` after that approval.

Not preregistered in the strict sense: the existing K=10 ratings, sample sizes and
recommendations were already known from `results/06_sensitivity/`, and I inspected those
files while planning so the new analysis could reuse them. That reuse was the point of
the approval, but it means the group ratings were not unseen when the design was written.

## Model calls

None. `src/08_skill_frequency.py` is deterministic Python with no network or model calls,
so there is no prompt, output or model identifier to record. OpenCode was used only to
write and run the code and to draft the findings from the saved tables.

## Sequence

1. Read-only inspection of `results/06_sensitivity/top_k_results.csv` and
   `support_counts.csv` to confirm which values could be reused.
2. Plan written and approved: six groups, top-10 frequency table, union-of-top-10
   comparison set, union-of-top-5 chart rows, existing K=10 ratings, documentation
   updates.
3. `src/08_skill_frequency.py` written and run.
4. One layout defect found: the chart subtitle overlapped the title. Title padding was
   increased from 16 to 30 points and the subtitle moved to `y=1.012`. Re-ran the script;
   all checks passed and the chart was re-inspected.
5. `results/08_skill_frequency/findings.md` written from the saved tables.
6. `results/README.md`, `plan.md` and this log updated.

## Command

```bash
uv run python src/08_skill_frequency.py
```

## Row counts printed by the script

| Group | Role postings | Location exclusions | Location-included | Missing skill lists | Usable |
|---|---:|---:|---:|---:|---:|
| `da_us` | 196,050 | 8 | 62,444 | 9,833 | 52,611 |
| `da_in` | 196,050 | 0 | 5,064 | 1,000 | 4,064 |
| `de_us` | 186,216 | 4 | 28,412 | 1,541 | 26,871 |
| `de_in` | 186,216 | 0 | 17,178 | 1,026 | 16,152 |
| `ba_us` | 49,053 | 1 | 6,736 | 1,108 | 5,628 |
| `ba_in` | 49,053 | 0 | 1,528 | 341 | 1,187 |

Invalid and empty skill lists: 0 in every group. All six usable counts are at or above
the 30-posting minimum.

## Outputs written

- `results/08_skill_frequency/sample_support.csv` (6 rows)
- `results/08_skill_frequency/skill_frequency_top10.csv` (60 rows)
- `results/08_skill_frequency/us_india_differences.csv` (36 rows)
- `results/08_skill_frequency/recommendations.csv` (6 rows)
- `results/08_skill_frequency/rating_overlap.csv` (7 rows)
- `results/08_skill_frequency/skill_frequency_heatmap.png`
- `results/08_skill_frequency/findings.md`

## Checks performed inside the script

- Each group's usable count matches `results/06_sensitivity/support_counts.csv` and the
  K=10 `n_usable` in `top_k_results.csv`.
- `skills_ok + missing + invalid + empty == location_included` for every group.
- The computed distinct-skill count matches the existing support table.
- The computed top-10 set matches `selected_skills` at K=10 for every group.
- Each group has exactly five existing recommendations and `recs_same_across_k` is true.
- The existing rating equals `rate(coverage_pct)` under the codebook bands.
- The raw file hash is unchanged:
  `635241ed09ccee18bdae1f83b45f26d6759e0aa2513c529f6190e9054062436c`.

All checks passed.

## Key numbers

| Group | Rating at K=10 | Top-five recommendations |
|---|---|---|
| `da_us` | Good (60.0%) | word, powerpoint, sas, oracle, sql server |
| `da_in` | Good (60.0%) | azure, aws, sas, powerpoint, spark |
| `de_us` | Low (20.0%) | aws, spark, azure, java, snowflake |
| `de_in` | Low (20.0%) | spark, aws, azure, java, hadoop |
| `ba_us` | Good (60.0%) | powerpoint, word, sas, sap, oracle |
| `ba_in` | Good (60.0%) | powerpoint, azure, oracle, flow, alteryx |

## What this run did not do

- No change to `src/common.py`, `src/05_agent_cli.py`, `src/06_sensitivity.py`, the
  scoring rule, the rating bands, the profile, the raw data or the derived data.
- No re-cleaning and no re-scoring.
- No statistical test and no causal claim.
- No claim that the fixed profile's recommendations apply to other applicants.
