# A. Three claims to check by hand

Purpose: check three claims from the initial data report against the raw file. These
are **your** checks. Agent-run checks do not count.

Rules for this file:

- Do not edit or save `data/raw/data_jobs.csv`. Open it read-only, or use the terminal
  commands, which only read.
- If your number differs from the expected number, record the difference. Do not change
  your observation to match the report.
- Fill only the fields marked **Your observation**. The "Expected" column is what the
  report says, not what you must find.

The raw file is about 220 MB. **Excel is the primary route.** The terminal commands
are optional cross-checks; they only read the file.

**Provenance.** The observation fields below were transcribed on 2026-12-02 from your
written report. You performed the checks in Excel; the agent only transcribed them. The
exact date you performed the checks is **not recorded**.

---

## Claim 1 — the raw file has 785,741 data rows and 17 columns

**Where the report says it:** `results/00_manifest.json` (`n_data_rows`, `n_columns`),
produced by `src/01_ingest.py`.

**Why it matters:** every count, percentage and filter in the project starts from this
shape. If the shape is wrong, the denominators are wrong.

### Primary route: Excel

1. Open `data/raw/data_jobs.csv` in Excel or Numbers. Choose **read-only** if offered.
2. Press `Ctrl+End` (Windows) or `Cmd+End` (Mac) to jump to the last used cell.
3. Record the last row number. The first row is the header, so subtract 1.
4. Record the last column letter. Column Q is the 17th column.
5. Close without saving.

### Optional cross-check: terminal (read-only)

From the project folder:

```bash
wc -l data/raw/data_jobs.csv
```

`wc -l` counts physical lines, not CSV records. It equals 785,742 only if every record
occupies one line. That condition has not been established and recorded for this file,
so do not treat `wc -l` alone as proof of the record count. If you use it, also run the
`csv.reader` count below and compare.

```bash
uv run python -c "import csv; f=open('data/raw/data_jobs.csv', newline=''); print(sum(1 for _ in csv.reader(f)))"
```

Expected: `785742` records including the header. `csv.reader` handles embedded line
breaks, so this counts records.

### Your observation

| Field | Your observation |
|---|---|
| Last row number in the spreadsheet | 785742 (A785742 is populated; A785743 is empty) |
| Data rows (last row minus 1) | 785741 |
| Last column letter | Q (Q1 is populated; R1 is empty) |
| `wc -l` output, if used | Not used |
| `csv.reader` record count, if used | Not used |
| Does this match 785,741 rows and 17 columns? (yes / no / not sure) | Yes — the checked boundaries match the reported dimensions |
| Anything unexpected | Nothing reported. This was a boundary check, not an exhaustive count of all rows and columns. |

---

## Claim 2 — 117,037 rows have an empty `job_skills`

**Where the report says it:** `results/01_profile/missingness.csv` and
`results/01_profile/skill_parse_summary.csv`, produced by `src/02_profile_raw.py`.
The derived table has 116,986 after 101 exact duplicate rows are removed.

**Why it matters:** rows with no skill list are excluded from skill frequencies and
scores. "Missing" is not the same as "the posting lists no skills".

### Primary route: Excel

1. `job_skills` is column **P**.
2. In an empty cell, enter:

   ```
   =COUNTBLANK(P2:P785742)
   ```

3. Record the result.
4. Alternative: select column P, turn on Filter, choose **Blanks**, and read the count
   in the status bar.

### Optional cross-check: terminal (read-only)

```bash
uv run python -c "import pandas as pd; d=pd.read_csv('data/raw/data_jobs.csv', low_memory=False); print(int(d['job_skills'].isna().sum()))"
```

Expected: `117037`.

### Your observation

| Field | Your observation |
|---|---|
| Spreadsheet count | 117,037 |
| Terminal output, if used | Not used |
| Does this match 117,037? (yes / no / not sure) | Yes |
| Did you check the raw file or a copy? | The CSV was opened in Excel. The exact path, and whether it was the original or a copy, were not independently confirmed. |
| Anything unexpected | Nothing reported |

*Agent note, not your observation:* `results/01_profile/missingness.csv` records 117,037
missing raw `job_skills` (14.9%). The derived table records 116,986 after exact
de-duplication (`02_cleaning/cleaning_counts.csv`), which is 51 fewer. This record does
not establish why.

---

## Claim 3 — `job_country = "Sudan"` appears 21,781 times

**Where the report says it:** `results/01_profile/country_counts.csv`, produced by
`src/02_profile_raw.py`. The derived table has 21,780 after exact de-duplication.

**What the report also says:** across all 21,781 raw rows, 0.0% of `job_location`
values mention "Sudan" and 66.2% end in one of the 50 US state codes or DC
(`results/01_profile/country_location_consistency.csv`). The three example locations
in that file are `Washington, DC`, `Austin, TX` and `Little Rock, AR`.

**What this check is and is not:** it checks whether the label is consistent with the
location text. It does **not** establish that every Sudan-labelled posting is wrong,
and it does not prove any individual row is wrong. Report only what you inspect.

### Primary route: Excel

1. `job_country` is column **K**; `job_location` is column **C**.
2. Filter column K to `Sudan`.
3. Record the number of visible rows.
4. With the filter still on, look at the **first 20** `job_location` values in column C.
   Record how many end in a two-letter US state code (for example `, TX`, `, DC`,
   `, CA`).
5. Do not decide whether each posting is "right" or "wrong". Just record the pattern.

### Optional cross-check: terminal (read-only)

```bash
uv run python -c "import pandas as pd; d=pd.read_csv('data/raw/data_jobs.csv', low_memory=False); s=d[d['job_country']=='Sudan']; print(len(s)); print(s['job_location'].head(20).tolist())"
```

### Your observation

| Field | Your observation |
|---|---|
| Number of Sudan-labelled rows | 21,781 |
| First 20 `job_location` values (list them, or paste the terminal output) | Listed below |
| In those 20, how many end in a two-letter US state code? | 16 (including DC) |
| Does the count match 21,781? (yes / no / not sure) | Yes |
| Anything unexpected | 1 said `United States`, 1 said `Texas`, 2 said `Anywhere` |

The 20 inspected values, in the order you supplied them:

1. Washington, DC
2. Austin, TX
3. Little Rock, AR
4. Arlington, VA
5. Ridgefield Park, NJ
6. Torrance, CA
7. Aurora, CO
8. Fairfax, VA
9. United States
10. Reston, VA
11. Anywhere
12. Enterprise, OR
13. San Jose, CA
14. Dallas, TX
15. Lewisville, TX
16. Denver, CO
17. Chicago, IL
18. Anywhere
19. Texas
20. Denver City, TX

*Agent note, not your observation:* 21,781 matches `results/01_profile/country_counts.csv`
(2.77% of all postings). The same 20 values are preserved verbatim in
`results/09_user_evidence/user_supplied_evidence.md`.

Wording to use in your write-up: "In the first 20 rows I inspected, N ended in a US
state code." Do not write "all Sudan rows are wrong". The 66.2% figure comes from the
full 21,781 rows and is cited as the report's full-sample heuristic, not as your
observation.

---

## What these three checks do not cover

They check raw counts. They do **not** verify:

- the 101 exact duplicate rows removed in the derived table;
- the location rules or the 30-posting minimum;
- the skill parsing or the alias map;
- the score arithmetic (that is file B);
- the filters that produce a role–location sample.

Those remain separate. A correct row count does not make the analysis correct.

## When you are done

Record the date and the tool you used (Excel, Numbers, or terminal). If a number
differed, keep both numbers and describe what you inspected. Do not silently replace
the report's number with yours.

**Recorded:** transcription date 2026-12-02; tool Excel (the CSV opened in Excel); exact
check date not recorded; original-versus-copy status not independently confirmed.
