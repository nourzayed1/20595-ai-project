---
name: check-analysis-results
description: Checks this project's analysis results before a number is reported. Use when asked to check, verify, audit or re-run the results; to confirm a number in a write-up against results/; or to check the top-K sensitivity outputs. Reuses src/04_verify.py, results/06_sensitivity/checks.csv and the rules in data/README.md and codebook.md. Do not use for explaining a concept, resizing a chart, or discussing a known data-label issue.
---

# Check analysis results

## Scope

Checks existing outputs. It does not change the score, the data, the CLI or the rating
bands.

This project has **no treatment**, so there is no treatment-shuffle step. The
equivalent check is recomputing the reported number from the stored counts (step 4).
The omission is deliberate, not an oversight.

## Before you start

Run from the project root.

- Read `results/README.md` to map a number to its producing script.
- Read `data/README.md` for column meanings, units and raw-versus-derived counts.
- Read `codebook.md` for the score, rating bands, aliases and exclusions.

Do not restate a rule from memory when one of these files defines it.

## Steps

1. **State the claim.** Write down the exact number, the sample and the K. If you
   cannot name the file that should contain it, stop and report `untraceable`.
2. **Map it.** Find the row in `results/README.md` and note the script that produced
   the file.
3. **Run the project verification.** Run `uv run python src/04_verify.py` and read
   `results/04_verification/verification_results.csv`. Report the passed and failed
   counts, not just "ok". This rewrites the verification outputs; that is expected.
4. **Recompute the number.** For coverage, read the row in
   `results/06_sensitivity/top_k_results.csv` and compute
   `100 * matched_n / denominator`. Compare with `coverage_pct` using a tolerance of
   0.001. Apply the `codebook.md` bands to the **exact fraction**, not the rounded
   column: at a boundary the displayed value can differ from the band (79.96 is Good,
   not Exceptional). Do not re-run `src/06_sensitivity.py` unless reproducibility is
   the question; it rewrites the guided outputs. If you do re-run it, say so.
5. **Check the raw file.** Run `shasum -a 256 data/raw/data_jobs.csv` and compare with
   `raw_sha256` in `results/00_manifest.json`.
6. **Trace the written number.** Report the file, row and column. If the number is a
   percentage, show the numerator and denominator.
7. **Report and record.** List every choice not recorded in `plan.md`. If you find a
   genuine error, add it to `mistakes.md` with detection, consequence, correction and
   prevention. A tie or a failed hypothesis is an observation, not an error.

## Output format

Use this structure. Do not replace it with prose.

```markdown
## Verdict
PASS | FAIL | INCONCLUSIVE

## Checks
| # | Check | Expected | Observed | Source file | Result |

## Numbers traced
| Number | Value | File | Row / column | Script |

## Untraceable or unverified
- ...

## Choices not recorded in plan.md
- ...

## New mistakes logged
- none | entry title
```

Verdict rules:

- **PASS**: every check passed, every number traced, no unexplained choice.
- **FAIL**: a check failed, or a number cannot be reproduced from its file.
- **INCONCLUSIVE**: a required file is missing, or the check depends on an unverified
  assumption such as a location label. Never write "looks fine".

## Example

Input: "Check the example New York coverage at K=10."

Output (abridged):

```markdown
## Verdict
PASS

## Checks
| # | Check | Expected | Observed | Source file | Result |
|---|---|---|---|---|---|
| 1 | Verification suite | 55 passed, 0 failed | 55 passed, 0 failed | results/04_verification/verification_results.csv | PASS |
| 2 | Coverage arithmetic | 6 / 10 = 60.0 | 60.0 | results/06_sensitivity/top_k_results.csv, example_ny K=10 | PASS |
| 3 | Rating band | 60.0 is Good | Good | codebook.md section 7 | PASS |
| 4 | Raw hash | 635241ed...2436c | 635241ed...2436c | results/00_manifest.json | PASS |

## Numbers traced
| Number | Value | File | Row / column | Script |
|---|---|---|---|---|
| Usable postings | 2,722 | results/06_sensitivity/top_k_results.csv | example_ny, K=10, n_usable | src/06_sensitivity.py |
| Coverage | 60.0% | same | coverage_pct | src/06_sensitivity.py |
```

This example is a format illustration. It is not a new finding and it does not replace
the user's independent check.

## Known failure modes

| Failure | What to look for |
|---|---|
| A chart series has more rows than x positions | Assert one row per K before plotting (real error, 2026-12-02) |
| Alias frequency sums variants instead of counting postings | Compare `unique_postings` with `sum_variant_counts` (real error, 2026-12-01) |
| Raw count quoted as a derived count | Data Analyst 196,075 raw vs 196,050 derived; Sudan 21,781 vs 21,780 |
| Stale "TBD" or "planned" text | Search the docs before trusting a status |
| Rounding at a band boundary | Apply bands to the exact fraction, not the displayed percentage |
| Internal consistency presented as independent proof | Reusing `common.rate` checks the implementation against itself |
| A tie treated as a failure | Ties are recorded observations; the alphabetical tie-break applies |

## What this skill does not do

- It does not replace the user's independent verification.
- It does not verify location labels, which are rule-based classifications.
- It does not re-derive the cleaned data from raw.
- It does not add a new sensitivity analysis.
