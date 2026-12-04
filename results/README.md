# results/ — Generated outputs

Do not edit these files by hand. Regenerate them by running the scripts in order.
Every number quoted in a write-up must point to a file here and the script that made it.

| File | Made by | Contents |
|---|---|---|
| `00_env.txt` | `src/00_env.py` | Python, uv and package versions |
| `00_manifest.json` | `src/01_ingest.py` | Raw file hash, size, row count, copy verification |
| `01_profile/columns.csv` | `src/02_profile_raw.py` | Column types, non-null counts, unique counts, examples |
| `01_profile/missingness.csv` | `src/02_profile_raw.py` | Missing counts and percentages per column |
| `01_profile/role_counts.csv` | `src/02_profile_raw.py` | Postings per role category |
| `01_profile/country_counts.csv` | `src/02_profile_raw.py` | Postings per country label |
| `01_profile/role_country_counts.csv` | `src/02_profile_raw.py` | Postings per role–country cell |
| `01_profile/date_range.csv` | `src/02_profile_raw.py` | First/last posting date, days covered |
| `01_profile/monthly_counts.csv` | `src/02_profile_raw.py` | Postings per month |
| `01_profile/salary_summary.csv` | `src/02_profile_raw.py` | Salary coverage and distribution |
| `01_profile/duplicates.csv` | `src/02_profile_raw.py` | Exact and near-duplicate counts |
| `01_profile/skill_parse_summary.csv` | `src/02_profile_raw.py` | Skill list availability and parse results |
| `01_profile/skill_counts.csv` | `src/02_profile_raw.py` | Postings per raw skill string |
| `01_profile/top_skills_by_role.csv` | `src/02_profile_raw.py` | Skill counts and shares within each role |
| `01_profile/skill_missing_by_role.csv` | `src/02_profile_raw.py` | Missing skill-list rate by role |
| `01_profile/skill_alias_candidates.csv` | `src/02_profile_raw.py` | Spelling variants that collapse under a conservative key |
| `01_profile/country_location_consistency.csv` | `src/02_profile_raw.py` | Location-label sanity checks by country |
| `02_cleaning/cleaning_counts.csv` | `src/03_build_skills.py` | Row counts after each cleaning step, with reasons |
| `02_cleaning/skill_status_by_role.csv` | `src/03_build_skills.py` | Usable / missing / invalid / empty skill lists per role |
| `02_aliases/alias_unique_counts.csv` | `src/03_build_skills.py` | Unique-posting counts for the eight approved alias groups, variant sums and overcounts |
| `04_verification/verification_results.csv` | `src/04_verify.py` | One row per check: expected, actual, pass/fail |
| `04_verification/verification_summary.md` | `src/04_verify.py` | Readable verification summary |
| `05_example/example_run.txt` | `src/05_agent_cli.py` | Raw transcript of one completed CLI run |
| `05_example/example_run.md` | `src/05_agent_cli.py` (transcript) | Same run with the typed inputs annotated |
| `06_sensitivity/support_counts.csv` | `src/06_sensitivity.py` | Usable postings per role × candidate country, written before group selection |
| `06_sensitivity/top_k_results.csv` | `src/06_sensitivity.py` | Top-5/10/15 coverage, denominator, matched skills, boundary gap and tie flag |
| `06_sensitivity/checks.csv` | `src/06_sensitivity.py` | Internal verification checks for the sensitivity run |
| `06_sensitivity/top_k_comparison.png` | `src/06_sensitivity.py` | Labelled comparison chart (example plus three roles × two countries) |
| `06_sensitivity/interpretation.md` | OpenCode agent; user-reviewed and corrected | Interpretation citing the files above |
| `08_skill_frequency/sample_support.csv` | `src/08_skill_frequency.py` | Six groups: role postings, location exclusions, missing skill lists, usable denominator, distinct skills, minimum check |
| `08_skill_frequency/skill_frequency_top10.csv` | `src/08_skill_frequency.py` | Top-10 listed skills per group with posting counts, usable denominator and percentage |
| `08_skill_frequency/us_india_differences.csv` | `src/08_skill_frequency.py` | US-minus-India percentage-point differences per role, over the union of each role's US and India top-10 |
| `08_skill_frequency/recommendations.csv` | `src/08_skill_frequency.py` (copied from `06_sensitivity/top_k_results.csv`) | Existing top-five recommendations and K=10 rating per group |
| `08_skill_frequency/rating_overlap.csv` | `src/08_skill_frequency.py` | Pairs of groups sharing a K=10 rating: shared and unique top-10 skills and recommendations |
| `08_skill_frequency/skill_frequency_heatmap.png` | `src/08_skill_frequency.py` | Heatmap of the union of each group's top-five listed skills |
| `08_skill_frequency/findings.md` | OpenCode agent; drafted from the saved tables, awaiting user review | Five findings with exact numbers, selection rules and limitations |
| `09_user_evidence/user_supplied_evidence.md` | User-supplied; not script-generated | Your evidence record: CLI transcript and 20 inspected Sudan-labelled location values, verbatim. See its provenance header |

## Verified counts used in documentation

- Raw rows: 785,741. Exact duplicates removed: 101. Rows retained: 785,640
  (`02_cleaning/cleaning_counts.csv`).
- Missing skill lists: 116,986. Invalid: 0. Empty: 0. Usable: 668,654
  (`02_cleaning/cleaning_counts.csv`).
- Potential duplicates flagged (kept): 1,419 (`02_cleaning/cleaning_counts.csv`).
- Canonical skills: 244 (`data/derived/skill_vocabulary.csv`, `src/03_build_skills.py`).
- Alias overcounts: `power bi` 34, `nosql` 312, `sql server` 10, `ms access` 1,
  `visual basic` 0, `hugging face` 3, `ruby on rails` 0, `asp.net core` 1
  (`02_aliases/alias_unique_counts.csv`).

## Planned outputs (not yet produced)

- `06_sensitivity/` — remaining checks: minimum sample size 20/30/50, with/without
  potential duplicates, with/without uncertain-location rows, with/without the
  remote pool, and repetition across many profiles (`src/06_sensitivity.py`). The
  top-K comparison is already in that directory.

## Traceability rule

Every number in a write-up must cite a file here and the script that produced it.
