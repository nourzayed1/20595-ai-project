# plan.md — Research and implementation plan

Status: **v1 approved; first working version implemented; top-K sensitivity complete.
Other sensitivity checks, the fresh-session run and comparison, and independent
verification of the data pipeline remain outstanding; your manual checks A and B are
recorded.**
This project is a descriptive analysis of skill coverage, not a hiring prediction.

## Purpose

Assess how well a user's stated technical skills cover the **listed skills** in this
dataset's 2023 postings for a chosen role and location.

- The dataset does not distinguish essential from preferred requirements. Skills are
  called **listed skills**, never "required skills".
- Scores describe technical skill coverage in these postings. They are not hiring
  probabilities, proof of qualification, or causal estimates.
- No skills are inferred from education, experience or background text.

## Research question

For a user-specified role and location, how much of the role's ten most frequently
listed technical skills does the user state, and which not-stated skills are the most
frequent candidates for development?

### Questions the project answers

1. **Support:** which role–location samples have at least 30 usable postings, and how
   many usable postings does each sample have?
2. **Frequency:** for a selected sample, which ten technical skills are listed most
   frequently, and in what share of postings?
3. **Coverage:** what percentage of those ten listed skills does a given profile state,
   and which rating band does that percentage fall in?
4. **Gaps:** which frequently listed skills did the profile not state, and which of
   those does the user confirm they do not already have?
5. **Sensitivity:** how much do the score and rating change when K is 5, 10 or 15, with
   the posting sample held fixed?

Minimum-sample, duplicate, location-uncertainty and multi-profile sensitivity remain
outstanding (`plan.md` §Sensitivity checks); question 5 is answered for top-K only.

### Chronology of the question and theory

The question and the descriptive theory were written on 2026-12-01 **after** the first
profiling outputs (`results/01_profile/`) had been produced and inspected, and before
the scoring code was written. They are therefore not a preregistration and not a
prediction recorded before the data were seen. The falsifiers in the next section are
conditions that would limit the interpretation; they were not used to select results.

The top-K design was approved on 2026-12-02 after a read-only preview of its results.
That sequence is recorded in `logs/runs/2026-12-02_sensitivity_topk.md`. No claim is
made that the top-K results were unseen before the design was approved.

## Theory (descriptive, not causal)

- A posting's `job_skills` list is a record of skills the employer listed.
- The share of usable postings listing a skill is a demand signal within the sample.
- A user's stated skill that appears among the most frequently listed skills is
  relevant to that sample; one that does not appear is not thereby "lacking".
- The design is observational and inputs are self-reported. Output is a description
  of a 2023 snapshot, not a prediction.

## What would contradict or limit the interpretation

- **Near-uniform skill lists:** if skills were almost randomly distributed within a
  role, coverage scores would not distinguish profiles.
- **Non-random missing skill lists:** missingness ranges from 6.58% to 27.26% by role
  (`results/01_profile/skill_missing_by_role.csv`), so skill shares are biased if
  missingness is related to the skills themselves.
- **Unreliable location labels:** the `Sudan` label contains US city/state locations
  (`results/01_profile/country_location_consistency.csv`). Location checks are
  rule-based classifications, not verification.
- **Alias undercounting:** spelling variants split counts unless normalised
  (`results/02_aliases/alias_unique_counts.csv`).
- **Small samples:** 30 usable postings is a **chosen minimum**, not a guarantee of
  representativeness or reliability.
- **Ambiguous vocabulary:** tokens such as `go`, `flow` and `word` may be extraction
  noise or broad terms. They are kept but flagged in `codebook.md`.

## Verified data facts

- 785,741 postings, 17 columns, all posted in 2023
  (`results/00_manifest.json`, `results/01_profile/date_range.csv`).
- 10 role categories; 160 named countries plus 49 rows with no country
  (`results/01_profile/role_counts.csv`, `results/01_profile/country_counts.csv`).
- 668,704 postings (85.1%) have a usable skill list in the raw file; 117,037 (14.9%)
  are missing (`results/01_profile/skill_parse_summary.csv`). Counts after exact
  de-duplication are in `results/02_cleaning/cleaning_counts.csv`.
- 252 distinct raw skill strings; eight approved alias groups
  (`results/02_aliases/alias_unique_counts.csv`).
- Salary is out of scope: 97.2% missing
  (`results/01_profile/salary_summary.csv`).

## Approved design

### 1. Roles

- Exact match to one of the 10 `job_title_short` categories.
- Unsupported roles return the supported list. General management consulting may not
  be represented; it is not silently mapped to Business Analyst.
- Senior roles remain separate. Other roles are not described as entry-level.

### 2. Location

Country is required (or an explicit remote/unspecified mode). City is optional.

| Category | Evidence | Used in location score? |
|---|---|---|
| Explicit match | Selected country name/alias as a whole word/phrase | Yes |
| Code-consistent | US state code for a US search; Canadian province code for a Canada search | Yes, flagged uncertain |
| Label-only | No country/code evidence; country label matches | Yes, flagged uncertain |
| Ambiguous code | Two-letter code with several plausible meanings (`CA`, `IN`, `DE`, …) | Yes only if the selected country is plausible; flagged |
| Uncertain-contradictory | Evidence suggests another country but is not explicit (e.g. `Washington, DC` under a Sudan search) | No — excluded and counted |
| Confirmed conflict | Explicit different-country name/alias (e.g. `London, UK` for a US search) | No — excluded and counted |
| Unspecified / remote | Blank, `Anywhere`, `Remote`, `Worldwide` | Separate pool; excluded by default |
| Missing country label | `job_country` is null | Excluded and counted |

Rules:

- Word boundaries only; `US` must not match inside `AUSTRALIA`.
- A state suffix is supporting evidence, never proof. `CA` is treated as ambiguous
  (California / Canada).
- Sudan rows with US city/state locations are `uncertain-contradictory`, excluded from
  the Sudan score and reported; they are **not** relabelled as United States.
- Location checks are not verification. The CLI prints this limitation.
- City matching is **exact component matching only**: split on commas, normalise, and
  require equality. `London` does not match `Greater London`; `San Francisco` does not
  match `San Francisco Bay Area`.
- Remote/unspecified postings are kept in a separate pool. They are included only on
  request and never merged with a country/city score. "Anywhere" is not treated as
  available worldwide.
- No silent broadening. If a city sample is below 30, the CLI may offer a country-level
  run only with explicit confirmation. There is no global fallback.

### 3. User input

- Role, country, optional city, background, technical skills.
- Skills: comma-separated. Proficiency is optional and entered separately as
  `skill=level` (`beginner`, `intermediate`, `advanced`).
- Recognised and unrecognised skills are shown separately. Corrections are allowed
  before scoring. Unrecognised skills are kept in the profile and never described as
  skills the user lacks.
- Proficiency is recorded and displayed only; it is never weighted.
- Background is displayed but never parsed for skills.

### 4. Cleaning

1. Read raw data; never modify `data/raw/`.
2. Remove exact duplicate rows in derived data only; keep the first; print the count.
3. Flag potential duplicates on title + company + location + posted date; keep them and
   report the count.
4. Parse `job_skills` with `ast.literal_eval`; never `eval()`. Report missing, invalid
   and empty lists separately.
5. Normalise case and whitespace; apply the approved alias map.
6. Count each skill once per posting after normalisation.
7. Exclude missing, invalid or empty skill lists from scoring and report each count.

### 5. Primary score

```
frequency(skill) = usable postings listing the skill / usable postings
T = top 10 skills by frequency
    ties: frequency descending, then canonical skill name ascending
    if fewer than 10 distinct skills exist, use the actual count

score = 100 × |stated skills ∩ T| / |T|
```

- Show every top skill with posting count, percentage and status (`matched` or
  `not stated`).
- "Not stated" never means "the user lacks it".
- There is no second score. Score A was removed in v1.

### 6. Rating

Thresholds apply to the **unrounded** score.

| Rating | Exact score |
|---|---|
| Exceptional | 80.0 ≤ score ≤ 100 |
| Good | 60.0 ≤ score < 80.0 |
| Moderate | 40.0 ≤ score < 60.0 |
| Low | 0 ≤ score < 40.0 |

- Display uses the fewest decimals (1–4) that keep the displayed value in the same
  band; otherwise the exact fraction is shown with an explanation.
- At least 30 usable postings are required. Below 30 the result is **insufficient
  data**, with counts and exclusions.
- These are project-defined categories, not validated employability thresholds.

### 7. Recommendations

- Up to five not-stated skills, ordered by frequency in the filtered sample; ties are
  broken alphabetically.
- Show posting count and percentage for each.
- Ask whether the user already has each skill. Only confirmed "no" answers are labelled
  potential learning gaps. Confirmed "yes" answers update the profile and score.

### 8. Interpretation

- Missing skills are described as **not stated**.
- 30 postings is a chosen minimum, not a guarantee of representativeness or reliability.
- Output states that results describe technical skill coverage in this dataset's 2023
  postings, not hiring chances.

## Implementation

| Step | Script | Output | Status |
|---|---|---|---|
| 0. Environment | `src/00_env.py` | `results/00_env.txt` | done |
| 1. Raw verification | `src/01_ingest.py` | `results/00_manifest.json` | done |
| 2. Raw profiling | `src/02_profile_raw.py` | `results/01_profile/*.csv` | done |
| 3. Derived cleaning | `src/03_build_skills.py` | `data/derived/*`, `results/02_*` | done |
| 4. Verification | `src/04_verify.py` | `results/04_verification/*` | done |
| 5. CLI | `src/05_agent_cli.py` | `results/05_example/*` | done |
| 6. Sensitivity checks | `src/06_sensitivity.py` | `results/06_sensitivity/*` | top-K done; others outstanding |

## Verification

Implemented in `src/04_verify.py`; results in `results/04_verification/`:

- Approved aliases behave identically.
- Repeating or reordering user skills does not change the score.
- SQL and SQL Server remain distinct; Java and JavaScript remain distinct.
- Empty user skills produce zero coverage when data are sufficient.
- Missing, invalid and empty posting skill lists are excluded with counts.
- Rating boundaries and the 30-posting minimum behave correctly.
- Unsupported roles and locations return clear messages.
- Exact city matching rejects partial matches.
- Alias frequencies count each posting once.
- The raw dataset hash is unchanged.

## Sensitivity checks

Top-K sensitivity is complete: `src/06_sensitivity.py`,
`results/06_sensitivity/` (`support_counts.csv`, `top_k_results.csv`, `checks.csv`,
`top_k_comparison.png`, `interpretation.md`). It re-scores fixed samples at K = 5, 10
and 15 for one illustrative profile across three roles and two countries. Coverage
falls as K rises because the denominator grows while the matched count barely changes;
the rating therefore depends on the chosen K. This is a property of the metric, not of
the person. The main CLI rule is unchanged.

Still outstanding in `src/06_sensitivity.py`:

- minimum sample sizes 20, 30 and 50;
- with and without potential duplicates;
- with and without the remote/unspecified pool;
- with and without uncertain-location rows;
- repetition across many profiles rather than one.

Results will be reported alongside the primary score, never silently substituted.

### Additional descriptive analysis of listed skills

`src/08_skill_frequency.py` adds one bounded descriptive analysis, separate from the
score. It uses the same six country-level samples as the top-K analysis — Data Analyst,
Data Engineer and Business Analyst, each in the United States and India — and the same
cleaning, location and exclusion rules. It reuses `data/derived/postings_clean.csv`, the
existing K=10 ratings, selected skills and recommendations, and it does not change the
CLI, scoring thresholds, rating bands or the fixed profile.

- **Counting rule:** each canonical skill is counted once per posting, using the
  per-posting skill sets from `src/common.py`. Missing skill lists are excluded and shown.
- **Frequency table:** top 10 listed skills per group by unique-posting count, ties
  alphabetical.
- **Country comparison:** US-minus-India percentage-point differences over the union of
  the top-10 skills in each country for that role.
- **Chart:** rows are the union of each group's top-five listed skills, ordered by the
  maximum percentage across groups, then alphabetically.
- **Ratings:** the existing K=10 rating is used; nothing is re-scored.

Limitation: these are differences between samples of postings, not evidence that a
country or role requires a skill. Employer, industry and sampling composition may explain
them, and the recommendations apply only to the one fixed profile. Outputs and findings
are in `results/08_skill_frequency/`.

## Decisions log

| Date | Decision | Source |
|---|---|---|
| 2026-12-01 | Eight alias groups approved | user |
| 2026-12-01 | Top-10 coverage is the only score; Score A removed | user |
| 2026-12-01 | Rating bands: 80/60/40; minimum 30 usable postings | user |
| 2026-12-01 | Rating uses unrounded score; display precision protects boundaries | user |
| 2026-12-01 | Location checks distinguish confirmed, uncertain and contradictory; no relabelling | user |
| 2026-12-01 | City matching uses exact components only | user |
| 2026-12-01 | Alias frequencies count unique postings, not variant sums | user |
| 2026-12-01 | Remote/unspecified results are separate | user |
| 2026-12-02 | Top-K sensitivity analysed at K=5/10/15; rating reported as conditional on K | user (guided workflow) |
| 2026-12-02 | Boundary ties recorded, not treated as failures | user correction |
| 2026-12-02 | Sensitivity checks described as internal verification | user correction |
| 2026-12-02 | Added one bounded descriptive skill-frequency analysis on the same six samples; no change to the CLI, thresholds or profile | user |

### Agent choices made without asking

These are choices the agent made that the user did not explicitly request. "Later
review" records what happened, not whether the choice was correct.

| Choice | Why it was made | Later review |
|---|---|---|
| Limited the support table to the 8 largest country labels | Keeps the table readable; the 30-posting rule is applied to every cell shown | Approved with the plan |
| Selected comparison countries by "two largest labels where all three roles clear 30 and the label is not flagged" | Rule stated before selection; avoids choosing countries by their scores | Approved with corrections |
| Reused the saved example profile (`sql, python, tableau, power bi, excel, r`) instead of inventing a new profile | The saved example has a reproducible 2,722-posting run | Approved with the plan |
| Kept `Sudan` in the support table as a visible exclusion | Makes the location-label problem auditable instead of silently dropping it | Approved with the plan |
| Chose the chart layout, band colours and panel order | Visual design only; no effect on values | Not specifically reviewed |
| Added a row-count guard in the plotting loop after the chart crash | Prevents a silent series/position mismatch | Not specifically reviewed |
| Chose which boundary gaps to describe in the interpretation | Keeps the write-up focused on the largest and most fragile cuts | Not specifically reviewed |
| Reported recommendations at `k=5` | Follows `codebook.md` section 8; not a new rule | Not specifically reviewed |

No change was made to the primary score, the rating bands or the 30-posting minimum
after any result was seen. The top-K analysis changed the **reported K**, not the
scoring rule; it is reported as a sensitivity result alongside the primary K=10 score.

## Remaining limitations and unfinished work

- Top-K sensitivity is complete; the remaining sensitivity checks (minimum sample size,
  duplicates, uncertain locations, remote pool, multi-profile repetition) are
  outstanding.
- Location classification is rule-based and not exhaustive; some postings will be
  excluded or retained imperfectly.
- The dataset is a 2023 snapshot and does not represent the current market.
- Salary, hiring outcomes and non-technical fit are out of scope.
- Potential duplicates are flagged, not removed; their effect is untested.
- The 30-posting minimum is a project choice, not evidence of reliability.
- Licence and redistribution terms of the dataset are unverified.
