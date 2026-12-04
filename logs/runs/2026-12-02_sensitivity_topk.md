# Top-K sensitivity run — 2026-12-02

## Classification

**Guided workflow analysis.** The user reviewed the proposed design and specified five
corrections before implementation. This log records that sequence honestly, including
the fact that some results were inspected before the plan was approved.

The separate agent-led comparison is not complete and is not claimed here.

## Model calls

None. `src/06_sensitivity.py` is deterministic Python with no network or model calls,
so there is no prompt, output or model identifier to record. OpenCode was used only to
write and run the code.

## Sequence

1. **Read-only inspection (before approval).** While planning, I ran a read-only
   Python session against `data/derived/postings_clean.csv` and printed:
   - the saved example at K=5/10/15 → 100.0 / 60.0 / 40.0, matched 5 / 6 / 6;
   - distinct skills in the New York sample (155);
   - usable counts for 3 roles × 10 candidate countries;
   - the six role–country scores at K=5/10/15;
   - the rank ordering, boundary gaps and the absence of boundary ties.

   These previews were known before the design was approved. The analysis is therefore
   **not preregistered** and the results were **not unseen**. The saved outputs below
   are authoritative because they are generated, checked and reproducible.

2. **User review.** The user approved the design with five corrections: ties are an
   observation not a failure; describe only observed score changes rather than
   non-monotonicity; attribute the 8-posting gap to the US country-level Data Analyst
   sample; record the previews and selection decisions honestly; describe automated
   checks as internal verification.

3. **Implementation** of `src/06_sensitivity.py` with those corrections.

4. **Execution and verification.**

```bash
uv run python src/06_sensitivity.py
```

Output:

```
derived rows loaded: 785,640
selected countries: United States, India
wrote results/06_sensitivity/support_counts.csv (24 rows)
wrote results/06_sensitivity/top_k_results.csv (21 rows)
wrote results/06_sensitivity/checks.csv (9 checks)
wrote results/06_sensitivity/top_k_comparison.png
rows: 21; ties observed: 0
checks passed: 9/9
```

## Group selection

Support table covers 3 roles × the 8 largest country labels (24 rows) **before**
selection. Rule: two largest labels where all three roles clear 30 usable postings and
the label is not flagged unreliable → United States, India. Sudan appears in the table
with 1,294 / 4,835 / 569 location exclusions and is not selected.

## Error encountered

The first execution of the chart crashed: panels B–D filtered by role only, and the New
York example shares the role `Data Analyst`, so panel B received six rows against three
x positions (`ValueError: shape mismatch`). The script exited non-zero after writing
`top_k_results.csv` and `checks.csv`, so the directory briefly held tables without a
chart. No table value was wrong; the run was corrected, a row-count guard was added to
the plotting loop, and the analysis was marked complete only after the successful rerun.
Recorded in `mistakes.md`.

## Status after this run

- Top-K sensitivity: **complete** (script, tables, chart, interpretation, 9/9 internal
  checks).
- Other sensitivity checks (minimum sample size, duplicates, uncertain locations,
  remote pool, multi-profile repetition): **outstanding**.
- Independent verification by the user: **outstanding**.
- Final assignment report: **not written**.
- Agent-led comparison: **not complete**.
