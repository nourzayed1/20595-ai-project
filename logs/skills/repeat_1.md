# Check report — example New York, K=10

Generated (UTC): 2026-12-02T13:42:20Z
Input: "Check the example New York coverage at K=10."

## Verdict
PASS

## Checks
| # | Check | Expected | Observed | Source file | Result |
|---|---|---|---|---|---|
| 1 | Coverage arithmetic | 6/10 = 60.0000 | 60.0000 | results/06_sensitivity/top_k_results.csv, example_ny K=10 | PASS |
| 2 | Rating band | Good | Good | codebook.md section 7 | PASS |
| 3 | Sensitivity checks | 9 passed | 9 passed | results/06_sensitivity/checks.csv | PASS |
| 4 | Raw hash | 635241ed09ccee18bdae1f83b45f26d6759e0aa2513c529f6190e9054062436c | 635241ed09ccee18bdae1f83b45f26d6759e0aa2513c529f6190e9054062436c | results/00_manifest.json | PASS |

## Numbers traced
| Number | Value | File | Row / column | Script |
|---|---|---|---|---|
| Usable postings | 2,722 | results/06_sensitivity/top_k_results.csv | example_ny, K=10, n_usable | src/06_sensitivity.py |
| Matched / denominator | 6 / 10 | same | matched_n, denominator | src/06_sensitivity.py |
| Coverage | 60.0% | same | coverage_pct | src/06_sensitivity.py |
| Rating | Good | same | rating | src/06_sensitivity.py |

## Untraceable or unverified
- Location labels are rule-based classifications, not verified.
- The verification suite was not re-run for this report; checks.csv was read.

## Choices not recorded in plan.md
- none new for this input

## New mistakes logged
- none
