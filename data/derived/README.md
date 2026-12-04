# data/derived/ — Generated data

Cleaned and reshaped datasets live here. Nothing here is source data. The raw file in
`data/raw/` is never modified. All files are produced by
`uv run python src/03_build_skills.py` and are gitignored because of size.

## Files

| File | Rows | Columns | Contents |
|---|---:|---:|---|
| `postings_clean.csv` | 785,640 | 9 | One row per de-duplicated posting: `posting_id`, `job_title_short`, `job_country`, `job_location`, `search_location`, `job_work_from_home`, `skills_status`, `skills_norm`, `potential_duplicate` |
| `posting_skills.csv` | 3,594,339 | 2 | One row per posting–skill pair: `posting_id`, normalised `skill` |
| `skill_vocabulary.csv` | 244 | 3 | Normalised skill vocabulary: `skill`, `postings`, `pct_of_usable_postings` |

## Row counts and what changed

- Raw input: 785,741 rows, 17 columns.
- Removed 101 exact duplicate rows (all 17 columns identical; first kept).
- Derived output: 785,640 rows, 9 columns. Seven raw columns are dropped because they
  are not used by the matcher (free-text title, company, salary, posting metadata).
- 116,986 rows have a missing skill list and 668,654 have a usable list
  (`results/02_cleaning/cleaning_counts.csv`).
- 1,419 rows belong to a potential-duplicate group; they are flagged, not removed.
- The long skill table has more rows than postings because a posting can list several
  skills.

Every script that writes here must print the row count before and after, with the
reason. `src/03_build_skills.py` does so; its counts are stored in
`results/02_cleaning/cleaning_counts.csv`.

## Not produced

No `skill_alias_map.csv` or `supported_role_locations.csv` exists. The alias map lives
in `src/common.py` and is documented in `codebook.md` section 3.3. Supported
role–location cells are computed at run time from the 30-posting rule, not stored as a
separate table.
