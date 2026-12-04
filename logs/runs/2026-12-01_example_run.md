# Example run — 2026-12-01

## Purpose

Record one completed end-to-end CLI run for the assignment hand-in, with the exact
command, inputs and output location.

## Model calls

None. The CLI is deterministic Python and makes no network or model calls. No prompt,
output or model identifier exists to log for this run. OpenCode was used only to write
and execute the code.

## Command

```bash
cd "/Users/nourzayed/Downloads/career_agent "
uv run python src/05_agent_cli.py
```

For the saved transcript the inputs were piped, so the raw file does not echo them:

```bash
printf '%s\n' \
  "Data Analyst" "United States" "New York" \
  "BSc Economics; 2 years as a reporting analyst; built Tableau dashboards for a retail team." \
  "SQL, Python, Tableau, Power BI, Excel, R" \
  "SQL=advanced, Python=intermediate, Tableau=intermediate" \
  "n" "y" "n" "n" "n" "n" "n" \
| uv run python src/05_agent_cli.py > results/05_example/example_run.txt 2>&1
```

## Outputs

- `results/05_example/example_run.txt` — raw transcript, 107 lines.
- `results/05_example/example_run.md` — the same run with inputs annotated and the
  filtering trail tabulated.

## Result

- 2,722 usable postings; minimum 30 met.
- 6 of the top 10 skills stated → 60.0% → Good.
- Matched: sql, excel, python, tableau, r, power bi.
- Not stated: powerpoint, word, sas, oracle.
- Five recommendations, all confirmed as not held: powerpoint, word, sas, oracle, go.

## Additional CLI paths exercised manually

- Empty skills, same role and location: 0.0% / Low, with all ten top skills marked
  "not stated".
- City below the minimum (`Bozeman`): 1 usable posting, offered a country-level run,
  declined → "No broadening performed. Insufficient data for a rating."
- Remote mode (`Data Engineer`, country `remote`): 20,856 usable remote/unspecified
  postings, scored separately from any country result.
