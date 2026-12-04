# codebook.md — Definitions, matching rules and rating categories

Version: **1.1** (2026-12-02). Project-defined rules, not validated hiring measures.

## 1. Scope and terminology

- The unit is a **job posting** in the 2023 Data Jobs dataset.
- Skills are **listed skills**. The dataset does not distinguish essential from
  preferred requirements, so "required skill" is not used.
- The output describes **technical skill coverage** in the selected postings.
- It is not a hiring probability, a qualification, or a causal estimate.
- No skill is inferred from education, experience or background text.

## 2. Roles

Supported `job_title_short` categories (exact match only):

`Data Analyst`, `Data Engineer`, `Data Scientist`, `Business Analyst`,
`Software Engineer`, `Senior Data Engineer`, `Senior Data Scientist`,
`Senior Data Analyst`, `Machine Learning Engineer`, `Cloud Engineer`.

- Senior categories are separate. Selecting `Data Analyst` does not include
  `Senior Data Analyst`.
- Other categories are not described as entry-level.
- Unsupported roles return the list above. General management consulting may not be
  represented and is not mapped to Business Analyst.

## 3. Skills

### 3.1 Storage

- `job_skills`: string containing a Python-literal list, e.g. `"['python', 'sql']"`.
- `job_type_skills`: string containing a Python-literal dict of categories.
- Parsing uses `ast.literal_eval` only. `eval()` is never used.

### 3.2 Normalisation

Applied to posting skills and user skills:

1. Convert to text, trim, lowercase.
2. Collapse internal whitespace runs to one space.
3. Apply the alias map in 3.3.
4. Keep meaning-changing punctuation: `c`, `c#`, `c++`, `t-sql`, `.net` remain distinct.
5. Match exact strings after normalisation. No fuzzy matching, stemming or embeddings.

Each skill is counted **once per posting** after normalisation. A posting listing both
`power bi` and `powerbi` contributes one count for `power bi`.

### 3.3 Approved alias map (v1)

| Canonical | Variants merged | Unique postings | Sum of variant counts | Overcount |
|---|---|---|---|---|
| `power bi` | `power bi`, `powerbi` | 98,277 | 98,311 | 34 |
| `nosql` | `nosql`, `no-sql` | 47,597 | 47,909 | 312 |
| `sql server` | `sql server`, `sqlserver` | 40,212 | 40,222 | 10 |
| `ms access` | `ms access`, `msaccess` | 2,878 | 2,879 | 1 |
| `visual basic` | `visual basic`, `visualbasic` | 2,216 | 2,216 | 0 |
| `hugging face` | `hugging face`, `huggingface` | 984 | 987 | 3 |
| `ruby on rails` | `ruby on rails`, `rubyon rails` | 617 | 617 | 0 |
| `asp.net core` | `asp.net core`, `asp.netcore` | 186 | 187 | 1 |

Counts come from `results/02_aliases/alias_unique_counts.csv` (`src/03_build_skills.py`).

These are the only merges in v1. Combined frequencies are **unique postings containing
any variant**, not the sum of variant counts. The overcount column shows how many
postings would be double-counted by summing variants; it is non-zero only because some
postings list two variants of the same skill.

**Explicitly not merged:** SQL / SQL Server, Java / JavaScript, C / C# / C++,
Node / Node.js, React / React.js, Angular / Angular.js, Vue / Vue.js,
Mongo / MongoDB, Go / Golang, T-SQL / SQL Server, Shell / Bash,
Spreadsheet / Sheets.

Uncertain variants remain separate. `Postgres` is not in the dataset vocabulary and is
reported as unrecognised, not silently mapped to `postgresql`.

### 3.4 Tokens flagged for review (kept, not dropped)

`colocation`, `wire`, `flow`, `planner`, `unify`, `gtx`, `nuix`, `symphony`,
`gdpr`, `arch`, `word`, `sheets`, `go`.

These may be extraction noise or broad terms. They remain in the vocabulary in v1 and
are disclosed as a limitation.

## 4. Cleaning and exclusions

Order of operations in `src/03_build_skills.py`:

1. Read `data/raw/data_jobs.csv` (read-only).
2. Remove exact duplicate rows in derived data only; keep the first occurrence; print
   the removed count.
3. Flag potential duplicates on title + company + location + posted date; keep them;
   print the flagged count.
4. Parse skill lists; classify each row as `ok`, `missing`, `invalid` or `empty`.
5. Normalise skills and remove duplicates within each posting.
6. Write derived data.

Exclusion rules:

- `missing`: `job_skills` is null.
- `invalid`: not a string, parse failure, or parsed value is not a list.
- `empty`: an empty list, or a list with no non-empty skill after normalisation.
- Missing/invalid/empty rows are excluded from all skill frequencies and scores.
- Each exclusion count is printed and stored in
  `results/02_cleaning/cleaning_counts.csv`.
- Potential duplicates are **not** deleted; their count is reported and their effect
  remains an outstanding sensitivity check.

## 5. Location matching

Country is required, or the user explicitly chooses remote/unspecified mode. City is
optional.

### 5.1 Classification

| Category | Rule | In location score |
|---|---|---|
| `explicit_match` | Selected country name or alias appears as a whole word/phrase | Yes |
| `code_consistent` | US state code for a US search, or Canadian province code for a Canada search | Yes, flagged |
| `label_only` | No country/code evidence; `job_country` matches | Yes, flagged |
| `ambiguous_code` | Two-letter code with several plausible meanings and the selected country is plausible | Yes, flagged |
| `uncertain_contradictory` | Code suggests another country but is not explicit; selected country not plausible | No |
| `confirmed_conflict` | Explicit different-country name/alias | No |
| `unspecified_remote` | Blank, `Anywhere`, `Remote`, `Worldwide` | Separate pool |
| `missing_country` | `job_country` is null | No |

- Word boundaries are required: `US` does not match inside `AUSTRALIA`; `IN` does not
  match inside `INDIA`.
- A state suffix alone never creates a **confirmed conflict**. `CA` is ambiguous
  (California / Canada).
- `uncertain_contradictory` rows are excluded from location-specific scoring and
  counted. This is not a claim that the country label is wrong.
- Sudan rows with US city/state locations are `uncertain_contradictory` under a Sudan
  search and are not relabelled.
- Location checks are **not verification**. Included rows may still have incorrect
  labels. The CLI prints this limitation.

### 5.2 City matching

- Split `job_location` on commas; trim, lowercase, collapse whitespace.
- Require the city to equal one component exactly.
- `London` matches `London, UK`; it does not match `Greater London`.
- `San Francisco` matches `San Francisco, CA`; it does not match
  `San Francisco Bay Area`.
- No prefix or fuzzy matching. This is conservative and may miss valid postings.

### 5.3 Remote/unspecified

- Kept in a separate pool; excluded by default.
- Included only on request, and reported separately with its own counts and rating.
- Never merged with a country or city score.
- "Anywhere" is not interpreted as available worldwide.

### 5.4 No silent broadening

If a city sample has fewer than 30 usable postings, the CLI may offer a country-level
run only with explicit confirmation. If the country sample is also too small, the
result is `insufficient data`. There is no global fallback.

## 6. Primary score

For the filtered, usable postings:

```
frequency(skill) = postings listing the skill / usable postings

T = top 10 skills by frequency
    ties: frequency descending, then canonical skill name ascending
    if fewer than 10 distinct skills exist, use the actual count

score = 100 × |stated skills ∩ T| / |T|
```

- `stated skills` are the normalised skills the user entered and confirmed.
- The table shows every skill in `T` with posting count, percentage and status
  (`matched` / `not stated`).
- "Not stated" does not mean the user lacks the skill.
- Ties at the K-th position are broken alphabetically. This is arbitrary but
  deterministic. Top-K sensitivity at K = 5, 10 and 15 is complete
  (`results/06_sensitivity/`); ties are recorded as observations, not failures.
- Coverage is **conditional on K**. Because the denominator grows with K while the
  matched count changes little, the same profile scores 100.0 / 60.0 / 40.0 at
  K = 5 / 10 / 15 in the analyst samples
  (`results/06_sensitivity/top_k_results.csv`). Report the K alongside any score.
- There is no second score. Score A was removed in v1.

## 7. Rating

Thresholds apply to the **unrounded** score.

| Rating | Exact score |
|---|---|
| Exceptional | 80.0 ≤ score ≤ 100 |
| Good | 60.0 ≤ score < 80.0 |
| Moderate | 40.0 ≤ score < 60.0 |
| Low | 0 ≤ score < 40.0 |

- Display uses the fewest decimals (1–4) that keep the displayed value in the same
  band. If no rounded display is safe, the exact fraction is shown with an explanation.
  Example: 79.96% is Good and displayed as 79.96%, not 80.0%.
- At least **30 usable postings** are required. Below 30 the result is
  `insufficient data`, with the count and exclusion breakdown.
- The 30-posting minimum is a project choice, not evidence of representativeness or
  reliability.
- The bands are project-defined categories, not validated employability thresholds.

### 7.1 Rating labels: definition, example and non-example

The lecture requires every label to have a definition, an example and a non-example
(slide 10). The non-example shows where the label ends and the next begins. The
examples below are **formula illustrations**, not new results.

| Rating | Definition | Example | Non-example |
|---|---|---|---|
| Exceptional | 80.0 ≤ score ≤ 100 | 6/6 = 100.0 | 7/10 = 70.0 is Good |
| Good | 60.0 ≤ score < 80.0 | 6/10 = 60.0 | 5/10 = 50.0 is Moderate |
| Moderate | 40.0 ≤ score < 60.0 | 2/5 = 40.0 | 3/5 = 60.0 is Good |
| Low | 0 ≤ score < 40.0 | 2/10 = 20.0 | 4/10 = 40.0 is Moderate |

- A score just below a boundary keeps the lower band: 79.96% is Good, not Exceptional,
  and is displayed as 79.96%, not 80.0%.
- A score exactly on a boundary takes the higher band: 60.0 is Good, 40.0 is Moderate.
- These are project-defined categories, not validated employability thresholds.

## 8. Recommendations

- Rank all skills in the filtered sample by frequency; ties alphabetical.
- Exclude skills the user stated.
- Take up to five.
- Show the posting count and percentage for each.
- Ask whether the user already has each skill.
  - Yes: add it to the profile and show the updated score.
  - No: label it a **potential learning gap**.
- No skill is called a gap before the user confirms they do not have it.

## 9. Interpretation rules

- Use "not stated", not "missing" or "lacks".
- State the number of usable postings and the main exclusions.
- State that 30 is a chosen minimum, not a guarantee.
- State that results describe technical skill coverage in this dataset's 2023 postings,
  not hiring chances or qualification.
- Do not make causal claims.

## 10. Verification checks

Implemented in `src/04_verify.py`; results in `results/04_verification/`:

- Approved aliases behave identically.
- Repeating or reordering user skills does not change the score.
- SQL and SQL Server remain distinct; Java and JavaScript remain distinct.
- Empty user skills produce zero coverage when data are sufficient.
- Missing, invalid and empty posting skill lists are excluded with counts.
- Rating boundaries (80/60/40) and the 30-posting minimum behave correctly.
- Unsupported roles and locations return clear messages.
- Exact city matching rejects partial matches.
- Alias frequencies count each posting once.
- The raw dataset hash is unchanged.

## 11. Worked example (symbolic)

```
T = {sql, python, excel, tableau, power bi, r, sas, word, powerpoint, azure}
stated = {sql, python, excel, tableau, power bi, r}
score = 100 × 6 / 10 = 60.0%  →  Good
```

This is a formula illustration. Actual example output is in `results/05_example/`.

## 12. Version history

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-01 | Approved first working design: top-10 only, 30 minimum, revised location rules, unique alias counts |
| 1.1 | 2026-12-02 | Documentation: top-K complete, rating examples and non-examples added; no rule changed |
