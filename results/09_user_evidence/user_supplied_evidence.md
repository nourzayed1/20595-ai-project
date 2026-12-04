# User-supplied evidence

**Provenance.** This file records evidence supplied by the project author. It is **not**
agent-generated, no script produces it, and the agent did not perform these checks. The
20 location values below were supplied by the author and are reproduced in the order
given. The exact date the checks were performed is **not recorded**; this file was
created on 2026-12-02, and the CLI transcript was inserted on 2026-12-03.

Do not treat this file as a result of `src/`. It is an evidence record, not a computed
output.

## 1. CLI transcript

Supplied by the author as an image and inserted here on 2026-12-03. The content is
reproduced as given, as plain text. This is user-supplied evidence, not agent-generated.

```text
This tool compares your stated technical skills with skills listed in this dataset's 2023
postings. It is not a hiring prediction.

Supported roles (postings in this dataset):
  Data Analyst                     196,050
  Data Engineer                    186,216
  Data Scientist                   172,263
  Business Analyst                  49,053
  Software Engineer                 44,918
  Senior Data Engineer              44,561
  Senior Data Scientist             36,955
  Senior Data Analyst               29,214
  Machine Learning Engineer         14,079
  Cloud Engineer                    12,331

Desired role (exact name): Data Analyst

Countries with the most postings:
  United States                    206,287
  India                             51,080
  United Kingdom                    40,374
  France                            39,919
  Germany                           27,693
  Spain                             25,099
  Singapore                         23,693
  Sudan                             21,780
  Netherlands                       20,629
  Italy                             17,012
  Canada                            16,026
  Mexico                            15,131
  Poland                            14,791
  Portugal                          14,504
  Australia                         12,948
... 160 country labels in total.
Type a country name or a documented alias (US, USA, UK, UAE), or 'remote'.

Desired country: United States
City (optional; exact city name, Enter for country-level): New York
Background and experience (optional, free text): I am testing the sample profile . SQL,
Python, Tableau, Power BI, Excel, R

Technical skills, comma-separated (e.g. SQL, Python, Tableau): SQL, Python, Tableau, Power BI,
Excel, R
  Recognised: sql, python, tableau, power bi, excel, r
  Unrecognised (kept in profile, not matched): (none)
Proficiency (optional, skill=level; Enter to skip):
Include remote/unspecified postings as a separate result? [y/N]: no

Interpreted profile
  Role: Data Analyst
  Location: United States / New York
  Background: I am testing the sample profile . SQL, Python, Tableau, Power BI, Excel, R
  Skills: sql, python, tableau, power bi, excel, r
  Recognised: sql, python, tableau, power bi, excel, r
  Unrecognised: (none)
  Proficiency: (not provided; never weighted)
  Separate remote/unspecified result: no
Confirm? [Y]es / [e]dit skills / [r]estart / [q]uit: Y

Posting audit
  Role postings: 196,050
  Other country labels (not selected): 128,228
  Missing country label: 8
  Selected country label: 67,814
  Location classification:
    explicit match: 133
    code-consistent: 34,325
    label-only: 1,516
    ambiguous code: 26,470
    uncertain-contradictory (excluded): 0
    confirmed conflicts (excluded): 8
    unspecified/remote (separate): 5,362
  Location-included postings: 62,444
  City: New York
  City non-matches (excluded): 59,316
  Skill lists in the location sample:
    usable: 2,722
    missing: 406
    invalid: 0
    empty: 0
  Usable postings: 2,722
  Minimum 30 met: yes
  Potential duplicates in usable sample: 7

Location coverage result — 2,722 usable postings
  Skill                   Postings       %  Status
  sql                        1,759  64.62%  matched
  excel                      1,320  48.49%  matched
  python                     1,021  37.51%  matched
  tableau                      999  36.70%  matched
  r                            575  21.12%  matched
  power bi                     464  17.05%  matched
  powerpoint                   363  13.34%  not stated
  word                         320  11.76%  not stated
  sas                          243   8.93%  not stated
  oracle                       215   7.90%  not stated

Coverage score: 60.0%
Rating: Good
This is the share of the ten most frequently listed skills that you stated. It describes
technical skill coverage in this dataset's 2023 postings, not hiring chances or proof of
qualification.

Frequently listed skills you did not state
  Skill                   Postings       %
  powerpoint                   363  13.34%
  word                         320  11.76%
  sas                          243   8.93%
  oracle                       215   7.90%
  go                           210   7.71%
Do you already have powerpoint? [y/N]: n
Do you already have word? [y/N]: n
Do you already have sas? [y/N]: n
Do you already have oracle? [y/N]: n
Do you already have go? [y/N]: n
Potential learning gaps (you confirmed you do not have them): powerpoint, word, sas, oracle,
go

Notes
  Location checks are rule-based classifications, not verification.
  30 usable postings is a chosen minimum, not a guarantee of representativeness.
  Results describe technical skill coverage in this dataset's 2023 postings.
  They are not hiring probabilities or proof of qualification.
```

The agent-generated example transcript is a different file and is unchanged:
`results/05_example/example_run.txt` (and `example_run.md`). It is not a substitute for
this transcript.

## 2. Twenty inspected `job_location` values for `job_country = "Sudan"`

Supplied by the author, in this order. Summary as reported by the author: **16** end in a
two-letter US state code or DC; **1** is `United States`; **1** is `Texas`; **2** are
`Anywhere`.

| # | `job_location` |
|---:|---|
| 1 | Washington, DC |
| 2 | Austin, TX |
| 3 | Little Rock, AR |
| 4 | Arlington, VA |
| 5 | Ridgefield Park, NJ |
| 6 | Torrance, CA |
| 7 | Aurora, CO |
| 8 | Fairfax, VA |
| 9 | United States |
| 10 | Reston, VA |
| 11 | Anywhere |
| 12 | Enterprise, OR |
| 13 | San Jose, CA |
| 14 | Dallas, TX |
| 15 | Lewisville, TX |
| 16 | Denver, CO |
| 17 | Chicago, IL |
| 18 | Anywhere |
| 19 | Texas |
| 20 | Denver City, TX |

**Limit.** These are 20 inspected values out of 21,781 Sudan-labelled rows
(`results/01_profile/country_counts.csv`). They show inconsistencies in the inspected
records. They do not show that all Sudan-labelled rows are incorrect, and they do not
prove any individual row is wrong.
