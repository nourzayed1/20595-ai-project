# Implementation run — 2026-12-01

## Purpose

Build and verify the first working version of the rule-based skill coverage CLI
described in `plan.md` and `codebook.md` version 1.0.

No model calls were made. The CLI is deterministic Python; OpenCode was used only to
write and run the code.

## What was built

| File | Purpose |
|---|---|
| `src/common.py` | Shared rules: normalisation, alias map, location classification, scoring, rating, recommendations, filtering |
| `src/03_build_skills.py` | Derived cleaning, skill vocabulary, alias counts |
| `src/05_agent_cli.py` | Interactive CLI |
| `src/04_verify.py` | Verification suite (55 checks) |

Existing files were preserved. `data/raw/data_jobs.csv` was opened read-only.

## Commands and results

```bash
uv run python src/03_build_skills.py
uv run python src/04_verify.py
uv run python src/05_agent_cli.py     # inputs listed in results/05_example/example_run.md
```

`03_build_skills.py` output (abridged):

```
raw rows: 785,741
removed 101 exact duplicate rows (0.01%): all 17 columns identical; kept first
flagged 1,419 potential duplicate rows (same title+company+location+posted date); kept for inspection, not deleted
excluded 116,986 rows from scoring: job_skills is missing (14.89% of de-duplicated rows)
excluded 0 rows from scoring: job_skills is invalid (0.00% of de-duplicated rows)
excluded 0 rows from scoring: job_skills is empty (0.00% of de-duplicated rows)
usable rows with at least one normalised skill: 668,654
wrote data/derived/postings_clean.csv (785,640 rows)
wrote data/derived/posting_skills.csv (3,594,339 posting-skill rows)
wrote data/derived/skill_vocabulary.csv (244 skills)
```

`04_verify.py` result: **55 passed, 0 failed**
(`results/04_verification/verification_results.csv`,
`results/04_verification/verification_summary.md`).

## Verified properties

- The eight approved alias groups behave identically on input.
- Repeating or reordering user skills leaves the score unchanged.
- `SQL` and `SQL Server` stay distinct; `Java` and `JavaScript` stay distinct.
- Empty user skills give 0.0% / Low when the sample is at least 30.
- Missing, invalid and empty posting skill lists are excluded with separate counts.
- Rating boundaries 40 / 60 / 80 apply to the unrounded score, and the display never
  rounds across a boundary (79.96 stays `79.96%`, not `80.0%`).
- 29 usable postings give `insufficient data`; 30 give a rating.
- Unsupported roles and countries produce clear messages and no silent substitution.
- City matching is exact-component only (`York` rejects `New York, NY`,
  `London` rejects `Greater London`).
- Alias frequencies count distinct postings; the variant sum and overcount are reported
  separately.
- Raw dataset SHA-256 is unchanged:
  `635241ed09ccee18bdae1f83b45f26d6759e0aa2513c529f6190e9054062436c`.

## Errors found during implementation

Two code faults were found and fixed while testing, plus one counting error:

1. `classify_locations` applied conditions in sequence with `Series.mask`, so a later
   condition could overwrite an earlier one. Replaced with `numpy.select`, which keeps
   the first match so `unspecified_remote` wins.
2. The remote regex `\b(anywhere|remote|worldwide)\b` produced a pandas `UserWarning`
   about a capture group. Changed to the non-capturing form `(?:...)`.
3. Alias frequencies were derived by summing variant counts, which double-counts
   postings listing two variants. Corrected to unique-posting counts; logged in
   `mistakes.md` with original and corrected values.

## Limits of this run

- Sensitivity checks (`src/06_sensitivity.py`) are not written yet.
- The example run is one profile, not an evaluation of the tool's accuracy.
- Independent verification by the user has not been performed.
