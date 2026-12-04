# B. Independent headline calculation

Purpose: recompute the reported headline number yourself, using numbers already printed
in a results file. This is **arithmetic on supplied numbers**, not an independent check
of the underlying data.

**What this verifies:** that the reported score follows from the reported table.
**What this does not verify:** the 2,722 usable postings, the filters, de-duplication,
skill parsing, the alias map, or the location rules. Those are separate checks.

Agent-written checks do not count as your independent work. This one is yours.

**Provenance.** Transcribed on 2026-12-02 from your written report. You performed the
calculations with Calculator; the agent only transcribed them. The exact date you
performed them is **not recorded**.

Source: `results/05_example/example_run.txt`, produced by `src/05_agent_cli.py`.

---

## The reported table (excerpt)

```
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
```

---

## Step 1 — check one percentage

Take the `sql` row: 1,759 postings out of 2,722 usable postings.

```
1,759 ÷ 2,722 ≈ 0.6462
```

Multiply by 100:

```
≈ 0.6462 × 100 ≈ 64.62 %
```

The report says 64.62%. Does your answer round to 64.62%? Record yes / no.

| Field | Your observation |
|---|---|
| 1,759 ÷ 2,722 (at least 4 decimals) | ≈ 0.6462 |
| As a percentage | ≈ 64.62% |
| Matches 64.62%? (yes / no) | Yes (both values are rounded) |

---

## Step 2 — count the matched skills

In the ten-row table above, count the rows whose Status is `matched`. Write the skill
names here:

```
1. sql
2. excel
3. python
4. tableau
5. r
6. power bi
```

| Field | Your observation |
|---|---|
| Number of `matched` rows | 6 |
| Number of rows in the table | 10 |

---

## Step 3 — compute the score

The score is the share of the ten most frequently listed skills that the profile states.

```
6 (matched) ÷ 10 (rows) = 0.6
```

As a percentage:

```
0.6 × 100 = 60 %
```

| Field | Your observation |
|---|---|
| Matched ÷ rows (decimal) | 0.6 (exact) |
| As a percentage | 60% (exact) |
| Matches the printed "Coverage score: 60.0%"? (yes / no) | Yes |

---

## Step 4 — check the rating

The codebook bands are:

| Rating | Score |
|---|---|
| Exceptional | 80.0 to 100 |
| Good | 60.0 to less than 80.0 |
| Moderate | 40.0 to less than 60.0 |
| Low | 0 to less than 40.0 |

Your percentage is 60.0. Which band contains it? A score exactly on 60.0 takes the
higher band, so the answer is **Good**.

| Field | Your observation |
|---|---|
| Band for your percentage | Good |
| Matches the printed "Rating: Good"? (yes / no) | Yes |

---

## Step 5 — optional second percentage

If you want a second data point, repeat step 1 for `excel`: 1,320 ÷ 2,722.

| Field | Your observation |
|---|---|
| 1,320 ÷ 2,722 as a percentage | Not performed |
| Matches 48.49%? (yes / no) | Not checked |

---

## What to record when you are done

| Field | Your answer |
|---|---|
| Date | Exact check date not recorded (transcribed 2026-12-02) |
| Tool used (calculator / spreadsheet / by hand) | Calculator |
| Did every number you computed match the report? (yes / no) | Yes |
| If no, which one differed, and by how much? | Not applicable |
| What this check does **not** prove (in your own words) | It does not independently validate the posting filters, skill parsing or the underlying counts. |

Write one sentence in your own words: "This check shows that __________, but it does
not show that __________."

That sentence belongs in your reflection. It is the difference between checking
arithmetic and checking data.
