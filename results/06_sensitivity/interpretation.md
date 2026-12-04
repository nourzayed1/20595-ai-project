# Top-K sensitivity — interpretation

Analysis: `src/06_sensitivity.py`. Results: `results/06_sensitivity/`.
Date of successful run: 2026-12-02.

## Status and provenance

This is the **guided workflow analysis**. The user reviewed the design and specified
five corrections before implementation; those corrections are applied here. It is
**not** a preregistered analysis, and the results were **not unseen** before approval:
a read-only inspection on 2026-12-02 had already produced the example scores, the
support counts, the six role–country scores, the 8-posting boundary gap and the
absence of boundary ties. Those previews are listed in
`logs/runs/2026-12-02_sensitivity_topk.md`. The saved files below are the authoritative
version because they are generated, checked and reproducible.

The separate agent-led comparison is **not** complete and is not claimed here.

## What was held fixed

- Profile: `sql, python, tableau, power bi, excel, r` — the saved example profile from
  `results/05_example/example_run.md`.
- Filtering: `filter_sample(..., include_remote=False)` on
  `data/derived/postings_clean.csv`; the same location rules as the CLI.
- The posting sample within each comparison. Only K changes.
- Rating bands and the 30-posting minimum: reused from `common.rate`, not redefined.

## Comparison groups and why

`results/06_sensitivity/support_counts.csv` lists usable postings for the three roles
against the eight largest country labels **before** any group was chosen. The rule was:
take the two largest labels where all three roles clear 30 usable postings and the label
is not flagged unreliable. That gives **United States and India**.

| Role | United States | India |
|---|---:|---:|
| Data Analyst | 52,611 | 4,064 |
| Data Engineer | 26,871 | 16,152 |
| Business Analyst | 5,628 | 1,187 |

Sudan is in the support table but not selected: under a Sudan search its label yields
only 165 / 180 / 115 usable postings after 1,294 / 4,835 / 569 location exclusions,
consistent with the documented label problem in `data/README.md`.

The profile is an **illustrative test case**, not a representative job seeker.

## Results

`results/06_sensitivity/top_k_results.csv`, 21 rows (7 samples × 3 K).

| Sample | n | K=5 | K=10 (primary) | K=15 |
|---|---:|---|---|---|
| Example: Data Analyst, New York | 2,722 | 100.0 Exceptional (5/5) | 60.0 Good (6/10) | 40.0 Moderate (6/15) |
| Data Analyst, US | 52,611 | 100.0 Exceptional (5/5) | 60.0 Good (6/10) | 40.0 Moderate (6/15) |
| Data Analyst, India | 4,064 | 100.0 Exceptional (5/5) | 60.0 Good (6/10) | 40.0 Moderate (6/15) |
| Data Engineer, US | 26,871 | 40.0 Moderate (2/5) | 20.0 Low (2/10) | 20.0 Low (3/15) |
| Data Engineer, India | 16,152 | 40.0 Moderate (2/5) | 20.0 Low (2/10) | 13.3 Low (2/15) |
| Business Analyst, US | 5,628 | 100.0 Exceptional (5/5) | 60.0 Good (6/10) | 40.0 Moderate (6/15) |
| Business Analyst, India | 1,187 | 100.0 Exceptional (5/5) | 60.0 Good (6/10) | 40.0 Moderate (6/15) |

The denominator is the actual number of compared skills. It equals K in every row
because the smallest `distinct_skills` value in `results/06_sensitivity/top_k_results.csv`
is 149, so the "fewer than K skills" rule never bound. `checks.csv` verifies
`denominator == min(K, distinct)` row by row. That minimum is over the seven fixed
samples in the saved table, not over every role–country cell in the dataset.

## Findings

**1. Every rating in this set changes at least once when K changes.** In the five
analyst cells the rating moves two bands: Exceptional → Good → Moderate. In the two
Data Engineer cells it moves once: Moderate → Low, then stays Low.

**2. All observed score changes are decreases, except one unchanged step.** No score
increased as K grew. Data Engineer / US went 40.0 → 20.0 → 20.0; the other six samples
decreased at both steps. Three K values cannot establish a trend, so this is described
only as what was observed.

**3. The cause is the denominator, not the person.** Matched counts barely move —
5 → 6 → 6 in the analyst cells, 2 → 2 → 2 for Data Engineer / India — while the
denominator goes 5 → 10 → 15. The profile's skills sit in the head of the frequency
distribution, so adding tail skills dilutes coverage. The user's skills are identical
in all three rows of every sample. Any rating change therefore reflects the choice of
K, a design decision, and not a change in ability.

**4. Equal percentages can hide different matched counts.** Data Engineer / US scores
20.0 at both K=10 and K=15, but from 2/10 and 3/15: `tableau` enters the matched set at
K=15, so the matched count rises by one while the percentage stays equal. This is **not** evidence
of non-monotonic coverage; it is a caution that the percentage alone is lossy.

**5. The 8-posting boundary gap belongs to the United States country-level Data Analyst
sample.** In that sample (`da_us`, n=52,611) the gap between the 5th skill (`power bi`)
and the 6th (`r`) is **8 postings, 0.0152 percentage points**
(`results/06_sensitivity/top_k_results.csv`, `boundary_gap_postings` and
`boundary_gap_pct_points`). Both skills are stated, so a swap would not change 5/5; the
fragility is in which skills are *listed* as compared, not in the score. The New York
sample is different: there `r` is 5th (575) and `power bi` 6th (464), a gap of 111
postings (4.08 points) (`results/05_example/example_run.txt` for the two counts;
`results/06_sensitivity/top_k_results.csv` for the gap). The top five differ by
one skill: New York's fifth is `r`, the US country-level fifth is `power bi`. Both
skills are stated, so both samples score 5/5. The two samples share the 100.0 score but
not the same composition evidence.

**6. No tie occurred at any K boundary.** 0 of 21 rows have `boundary_tie = true`, so
the alphabetical tie-break never decided membership here. Had one occurred, the
codebook rule would have applied and the row would have been kept — a tie is an
observed finding, not a failure. `checks.csv` includes a tie-order check that is
vacuous in this run and is labelled as such.

**7. Recommendations are unchanged across K.** `recommend_skills` does not take K, so
this is true by construction; the check confirms the algorithm was not accidentally
coupled to K. It is **not** evidence that recommendations are robust to design choices.
Recommendations do differ *between samples* because the samples differ — for example
`word|powerpoint|sas|oracle|sql server` for Data Analyst / US versus
`powerpoint|word|sas|oracle|go` for the New York example.

## Verification (internal)

`results/06_sensitivity/checks.csv`: 9 checks, 9 passed. These are **internal
verification**. Reusing `common.rate` confirms consistency with the existing
implementation, not independent correctness of the thresholds. The raw-file hash check
confirms `data/raw/data_jobs.csv` is unchanged
(`635241ed09ccee18bdae1f83b45f26d6759e0aa2513c529f6190e9054062436c`).

## Limitations

- Three K values only; no interpolation and no claim about other values of K.
- One illustrative profile. No distribution of profiles, so nothing here generalises
  to job seekers.
- Two countries chosen for sample size, not representativeness; results are not
  estimates for either labour market.
- Deterministic re-scoring of fixed samples: no confidence intervals, no hypothesis
  tests, no causal language. Differences between cells are descriptive.
- Location rules, uncertain-location inclusion and remote exclusion are unchanged.
  Included rows may still be mislabelled.
- Potential duplicates remain flagged, not removed: 4 to 38 per sample
  (`top_k_results.csv`), not varied in this experiment.
- The top-5 "Exceptional" rating rests on a profile whose six skills happen to sit in
  the five most frequent skills of the analyst cells; that is a property of this test
  case.

## Remaining checks

- Minimum sample size 20 / 30 / 50.
- With and without potential duplicates.
- With and without uncertain-location rows.
- With and without the remote/unspecified pool.
- Repetition across many profiles rather than one.
- Independent verification by the user (outstanding).
