# data/README.md — Dataset documentation

## Source

- **Name:** Luke Barousse — Data Jobs Dataset (2023)
- **URL:** https://huggingface.co/datasets/lukebarousse/data_jobs
- **Content period:** 2023-01-01 to 2023-12-31
- **Local file:** `data/raw/data_jobs.csv`
- **Local copy timestamp:** 2026-11-25 14:18 (file modification time)
- **Verified:** 2026-12-01 by `src/01_ingest.py` (`results/00_manifest.json`)
- **Size:** 231,152,089 bytes (about 220 MB)
- **SHA-256:** `635241ed09ccee18bdae1f83b45f26d6759e0aa2513c529f6190e9054062436c`
- **Integrity:** the copy in `data/raw/` is byte-identical to the original download
  (`copy_matches_original: true` in `results/00_manifest.json`).
- **Licence:** not verified. Check the Hugging Face dataset card before redistributing.
  This is an unresolved item.

The file is the original CSV, copied without conversion or cleaning.

## Shape

- **785,741 data rows** and **17 columns**
  (`results/00_manifest.json`, produced by `src/01_ingest.py`).
- 365 distinct posting dates, no unparseable dates
  (`results/01_profile/date_range.csv`, `src/02_profile_raw.py`).

All counts in this file are labelled **raw** or **derived**:

- **raw** = `data/raw/data_jobs.csv`, 785,741 rows, unchanged.
- **derived** = `data/derived/postings_clean.csv`, 785,640 rows after removing 101
  exact duplicate rows (`src/03_build_skills.py`).

The CLI scores the derived table. A raw count and a derived count can differ by a few
rows and are not interchangeable.

## Questions this dataset must answer

The five questions the project answers are stated in `plan.md` §Questions the project
answers. They cover sample support, skill frequencies, coverage, not-stated skills and
K-sensitivity.

## Columns

Meanings marked "inferred" come from the column name or observed values; the file
itself has no data dictionary. Confirm against the Hugging Face card before relying on them.

| Column | Type | Meaning | Units / values | Missing |
|---|---|---|---|---|
| `job_title_short` | text | Normalised role category | 10 categories (see below) | 0 |
| `job_title` | text | Original posting title | free text; 234,673 distinct | 1 |
| `job_location` | text | Location as written in the posting | free text; 17,217 distinct | 1,045 (0.13%) |
| `job_via` | text | Job board or source label | free text; 7,903 distinct | 8 |
| `job_schedule_type` | text | Schedule type | Full-time, Contractor, Internship, Part-time, etc.; 47 values incl. variants | 12,667 (1.61%) |
| `job_work_from_home` | boolean | Remote flag | True / False | 0 |
| `search_location` | text | Geography used for the search that collected the posting | 173 values | 0 |
| `job_posted_date` | timestamp | Posting date/time | 2023 only; second precision | 0 |
| `job_no_degree_mention` | boolean | Whether the posting mentions no degree requirement (inferred) | True / False | 0 |
| `job_health_insurance` | boolean | Whether health insurance is mentioned (inferred) | True / False | 0 |
| `job_country` | text | Country label | 160 named countries; known label errors | 49 (0.01%) |
| `salary_rate` | text | Salary period | `year` / `hour`; 95.79% missing | 752,674 (95.79%) |
| `salary_year_avg` | number | Annual salary (inferred average) | USD assumed, not documented; 97.2% missing | 763,738 (97.2%) |
| `salary_hour_avg` | number | Hourly salary (inferred average) | USD assumed, not documented; 98.64% missing | 775,079 (98.64%) |
| `company_name` | text | Employer name | 139,982 distinct | 18 |
| `job_skills` | text | Technical skills as a Python-literal list, e.g. `"['python', 'sql']"` | 252 distinct raw strings | 117,037 (14.9%) |
| `job_type_skills` | text | Python-literal dict grouping the same skills, e.g. `{'programming': ['python', 'sql']}` | category → list | 117,037 (14.9%) |

Source for counts and missingness: `results/01_profile/columns.csv`,
`results/01_profile/missingness.csv`, `results/01_profile/salary_summary.csv`
(all from `src/02_profile_raw.py`).

## Roles

`job_title_short` has 10 categories
(`results/01_profile/role_counts.csv`, `src/02_profile_raw.py`):

| Role | Raw postings | Raw share | Derived postings |
|---|---:|---:|---:|
| Data Analyst | 196,075 | 24.95% | 196,050 |
| Data Engineer | 186,241 | 23.70% | 186,216 |
| Data Scientist | 172,286 | 21.93% | 172,263 |
| Business Analyst | 49,063 | 6.24% | 49,053 |
| Software Engineer | 44,929 | 5.72% | 44,918 |
| Senior Data Engineer | 44,563 | 5.67% | 44,561 |
| Senior Data Scientist | 36,957 | 4.70% | 36,955 |
| Senior Data Analyst | 29,216 | 3.72% | 29,214 |
| Machine Learning Engineer | 14,080 | 1.79% | 14,079 |
| Cloud Engineer | 12,331 | 1.57% | 12,331 |

Raw counts and shares: `results/01_profile/role_counts.csv` (`src/02_profile_raw.py`).
Derived counts: `results/05_example/example_run.txt` (`src/05_agent_cli.py`, reading
`data/derived/postings_clean.csv`). The difference is the 101 exact duplicate rows
removed in the derived table.

## Geographic coverage (raw file)

- 160 named countries plus 49 rows with no country
  (`results/01_profile/country_counts.csv`).
- Top countries by postings: United States 206,292 (26.25%), India 51,088 (6.50%),
  United Kingdom 40,375 (5.14%), France 39,922 (5.08%), Germany 27,694 (3.52%),
  Spain 25,100 (3.19%), Singapore 23,696 (3.02%), Sudan 21,781 (2.77%),
  Netherlands 20,631 (2.63%), Italy 17,013 (2.17%).
- After removing 101 exact duplicates the CLI reports United States 206,287, India
  51,080, United Kingdom 40,374, France 39,919, Germany 27,693, Spain 25,099,
  Singapore 23,693, Sudan 21,780 (`results/05_example/example_run.txt`). Missing
  country labels remain 49 after exact de-duplication.
- Coverage is very uneven by role and country. Example: Data Analyst has 67,816 US
  postings but Cloud Engineer has 421; some role–country cells have a single posting
  (`results/01_profile/role_country_counts.csv`). A minimum-support rule is required
  before scoring; the threshold is **30 usable postings** (`plan.md`, `codebook.md`
  section 7).

### Location checks are not verification

The CLI classifies locations with documented rules: explicit country names, state or
province codes, and a separate uncertain category. A state suffix alone is never
treated as proof of a conflict, and a location passing the checks is not verified as
correct. See `codebook.md` section 5.

### Known location-label problem

`job_country = "Sudan"` has 21,781 rows in the raw file (21,780 after exact
de-duplication). The three example `job_location` values shown in
`results/01_profile/country_location_consistency.csv` are `Washington, DC`,
`Austin, TX` and `Little Rock, AR`. Across all 21,781 raw rows, 0.0% of locations
mention "Sudan" and 66.2% end in one of the 50 US state codes or DC, compared with
83.53% for the United States (`src/02_profile_raw.py`).

This makes the `Sudan` **country label** unreliable for country-level analysis. It
does not establish that every Sudan-labelled posting is wrong, and individual rows
were not inspected. The check is a heuristic: it flags suspicious labels, it does not
prove a label is correct. A low "mentions country" share is normal for the US because
postings use state abbreviations.

## Skill storage format

- `job_skills` is a **string containing a Python list**: `"['r', 'python', 'sql']"`.
- `job_type_skills` is a **string containing a Python dict**:
  `"{'analyst_tools': ['power bi', 'tableau'], 'programming': ['r', 'python', 'sql']}"`.
- Both columns are present for the same 668,704 rows and missing for the same
  117,037 rows **in the raw file** (`results/01_profile/skill_parse_summary.csv`).
  After removing 101 exact duplicate rows, the derived table has 668,654 usable and
  116,986 missing skill lists (`results/02_cleaning/cleaning_counts.csv`).
- All non-missing values parse successfully; there are 0 parse failures
  (`results/01_profile/skill_parse_summary.csv`).
- 252 distinct raw skill strings; median 5 skills per posting, mean 5.47, maximum 53.
- Categories in `job_type_skills` (observed): `programming`, `cloud`, `libraries`,
  `analyst_tools`, `databases`, `other`, `os`, `webframeworks`, `async`, `sync`.
- The same skill appears under multiple spellings. Eight groups collapse under a
  conservative normalisation, e.g. `power bi` / `powerbi`, `sql server` / `sqlserver`,
  `no-sql` / `nosql`. Two different counts exist and are not interchangeable:
  - `results/01_profile/skill_alias_candidates.csv` (raw profiling) counts **raw rows**
    containing any variant, before exact de-duplication: `power bi` 98,317,
    `sql server` 40,225, `nosql` 47,911.
  - `results/02_aliases/alias_unique_counts.csv` (derived, authoritative) counts
    **distinct postings after exact de-duplication**: `power bi` 98,277,
    `sql server` 40,212, `nosql` 47,597. It also shows the variant sum, which is larger
    because some postings list two variants of the same skill.
- Other likely variants such as `mongo` / `mongodb` and `node` / `node.js` need manual
  review and are not merged.


## Missing values

- `job_skills` and `job_type_skills`: 117,037 missing (14.9%) in the raw file;
  116,986 after exact de-duplication (`results/02_cleaning/cleaning_counts.csv`).
  Missingness differs by role, from 6.58% (Senior Data Engineer) to 27.26% (Cloud
  Engineer) (`results/01_profile/skill_missing_by_role.csv`). This is large enough to
  bias comparisons if ignored.
- Salary fields: 95.79% to 98.64% missing. Salary is out of scope.
- `job_location`: 1,045 missing (0.13%); `job_country`: 49 missing (0.01%).
- `job_schedule_type`: 12,667 missing (1.61%).
- All other columns have at most 18 missing values.

## Duplicates

- **101 exact duplicate rows** across all 17 columns (0.01%) in the raw file. They are
  removed from the derived table, which leaves 785,640 rows (`src/03_build_skills.py`).
- **844 rows** are duplicates on `job_title` + `company_name` + `job_location` +
  `job_posted_date` when counting rows **beyond the first** in the raw file. These are
  flagged, not removed (`results/01_profile/duplicates.csv`, `src/02_profile_raw.py`).
- The number **1,419** in `results/02_cleaning/cleaning_counts.csv` is a different
  count: rows that belong to a duplicate group (first row included) **after** the 101
  exact duplicates are removed. Verified arithmetic: the raw file has 1,611 rows in
  such groups and 844 beyond the first; after exact de-duplication the derived data has
  1,419 rows in groups and 743 beyond the first.
- Duplicates have **not** been removed from the raw file. Exact duplicates are removed
  only in the derived table, and the removed count is printed.

## Things, properties, relations and rules

This is the project's ontology, written in plain Markdown so the agent and the reader
use the same names, units and rules (lecture slides 32–33).

### Things

| Thing | What it is |
|---|---|
| Posting | One row of the raw dataset; the unit of analysis |
| Role | A `job_title_short` category |
| Location | The country label plus the free-text `job_location` |
| Skill | A normalised technical skill string |
| Alias group | A canonical skill plus its approved spelling variants |
| Profile | The user's stated skills, role, location and optional background |
| Sample | The usable postings selected by role and location for one score |

### Properties

| Thing | Property | Meaning / unit |
|---|---|---|
| Posting | `posting_id` | Integer identifier in the derived table |
| Posting | `job_title_short` | One of 10 role categories |
| Posting | `job_country` | Country label; 49 missing |
| Posting | `job_location` | Free-text location, not normalised |
| Posting | `job_skills` | Python-literal list of raw skill strings |
| Posting | `skills_status` | `ok`, `missing`, `invalid` or `empty` |
| Posting | `potential_duplicate` | Boolean flag; the row is kept |
| Skill | `postings` | Count of distinct usable postings listing it |
| Skill | `pct_of_usable_postings` | Percentage of usable postings; 0–100 |
| Profile | stated skills | Normalised strings; self-reported |
| Sample | `n_usable` | Count of postings with a usable skill list |
| Score | `K` | Number of top skills compared; 10 in the primary rule |

### Relations

- A posting has exactly one role and one country label.
- A posting lists zero or more skills; a skill can appear in many postings.
- A skill belongs to at most one approved alias group.
- A profile states zero or more skills.
- A sample is a subset of postings selected by role and location.
- A score compares one profile with one sample at one K.

### Rules (each is a check)

| Rule | Checked by |
|---|---|
| One derived row is one posting; `posting_id` is unique | `src/04_verify.py` |
| Only `skills_status = ok` rows enter frequencies and scores | `src/03_build_skills.py`, `src/04_verify.py` |
| Each canonical skill is counted once per posting, even if two variants are listed | `src/04_verify.py` |
| The score denominator is `min(K, distinct skills)`; K = 10 in the primary rule | `src/04_verify.py`, `src/06_sensitivity.py` |
| A sample needs at least 30 usable postings before a score is shown | `src/04_verify.py` |
| No skill is inferred from background, education or experience text | design rule; `codebook.md` section 1 |
| A missing skill list is excluded, never read as "no skills" | `src/03_build_skills.py` |
| The raw file is byte-identical to the verified copy | `src/04_verify.py`, `results/00_manifest.json` |

## Relationships in the data

- One row is one job posting. Uniqueness is not guaranteed (see duplicates).
- `job_title_short` groups the free-text `job_title` into 10 categories.
- `job_type_skills` is a categorised view of the same skills as `job_skills`.
- `search_location` is the geography used to collect the posting; `job_location` is
  the location written in the posting; `job_country` is a country label. These three
  can disagree.
- `salary_rate` indicates whether the salary columns are annual or hourly.

## What the dataset can support

- Describing which technical skills are requested for a role, overall and by country,
  where enough postings exist.
- Comparing a user's stated skills with those requested skills.
- Ranking frequently requested skills that the user did not state.
- A **2023 snapshot** of stated demand in this dataset.

## What the dataset cannot support

- Predicting hiring success, interviews or offers.
- Causal claims about which skills cause employment.
- Salary comparisons across most postings (97.2% missing).
- Roles outside the 10 categories, or years outside 2023.
- City-level precision beyond string matching of free-text locations.
- Treating a missing skill mention as proof that the skill is not wanted.
- Generalising to the 2026 job market.
- Reliable country-level results where labels are wrong (e.g. Sudan).
