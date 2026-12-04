# Example run — Data Analyst, United States, New York

Source: `results/05_example/example_run.txt` (raw transcript, produced by
`uv run python src/05_agent_cli.py` on 2026-12-01). This file adds the typed inputs,
which the raw transcript cannot show because the prompts were piped from a file.

## Inputs typed

| Prompt | Answer |
|---|---|
| Desired role | `Data Analyst` |
| Desired country | `United States` |
| City | `New York` |
| Background | `BSc Economics; 2 years as a reporting analyst; built Tableau dashboards for a retail team.` |
| Technical skills | `SQL, Python, Tableau, Power BI, Excel, R` |
| Proficiency | `SQL=advanced, Python=intermediate, Tableau=intermediate` |
| Include remote as a separate result | `n` |
| Confirm | `y` |
| Do you already have powerpoint / word / sas / oracle / go | `n` for each |

## Result

- Usable postings: **2,722** (minimum of 30 met).
- Coverage score: **60.0%**, rating **Good**.
- Matched six of the top ten: `sql`, `excel`, `python`, `tableau`, `r`, `power bi`.
- Not stated: `powerpoint`, `word`, `sas`, `oracle`.
- Recommended candidates: `powerpoint` 13.34%, `word` 11.76%, `sas` 8.93%,
  `oracle` 7.90%, `go` 7.71%. All five were confirmed as not held, so the run labels
  them potential learning gaps.

## Filtering trail (from the transcript)

| Step | Postings | Reason |
|---|---|---|
| Data Analyst postings | 196,050 | role match |
| Other country label | 128,228 | excluded, country is not United States |
| Missing country label | 8 | excluded, cannot place |
| United States label | 67,814 | location rules applied |
| explicit match | 133 | kept |
| code-consistent (state code) | 34,325 | kept, flagged uncertain |
| label-only | 1,516 | kept, flagged uncertain |
| ambiguous code | 26,470 | kept, flagged uncertain |
| confirmed conflicts | 8 | excluded |
| unspecified / remote | 5,362 | separate pool, not used |
| location-included | 62,444 | after location rules |
| city non-matches | 59,316 | excluded, exact city component required |
| usable skill lists | 2,722 | scoring sample |
| missing skill lists | 406 | excluded |

## Reading the score

The score is the share of the ten most frequently listed skills that the user stated:
6 of 10 = 60.0%, which falls in the Good band (60 ≤ score < 80). It is a description of
technical skill coverage in this dataset's 2023 postings, not a hiring probability.

`go` is a vocabulary token flagged in `codebook.md` section 3.4 as possibly extraction
noise. It is reported because the approved rules keep it, and this is a stated
limitation.
