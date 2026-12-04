# Technical skill coverage in 2023 data postings — analysis

> **Submission version.** This is the analysis component of the 20595 project. It is
> deterministic and rule-based, and it does not predict hiring, salary or employability.
> Every quantitative claim cites a file in `results/` and the script that produced it.
> The error analysis is in `error_analysis.md`; the reflection is in `reflection.md`.

This is a deterministic, rule-based analysis. It is not an AI model, and it does not
predict hiring, salary or employability. Skills are called **listed skills** because the
dataset does not distinguish essential from preferred requirements (`codebook.md` §1).

---

## 1. Research question and scope

**Research question** (`plan.md` §Research question):

> For a user-specified role and location, how much of the role's ten most frequently
> listed technical skills does the user state, and which not-stated skills are the most
> frequent candidates for development?

### What technical skill coverage measures

Coverage is the share of a sample's ten most frequently listed technical skills that a
stated profile contains:

```
coverage = 100 × |stated skills ∩ top-K listed skills| / |top-K listed skills|
```

It measures **overlap between a stated list and a ranked list of listed skills in one
sample of postings**. It does not measure competence, years of experience, depth,
seniority, non-technical fit or the probability of being hired. A skill the profile does
not state is called **not stated**, never "missing" or "lacking" (`codebook.md` §1, §9).

### Why the fixed six-skill profile is used

All results here use one fixed profile: `sql, python, tableau, power bi, excel, r`. It is
the profile saved in the reproducible CLI example (`results/05_example/example_run.txt`)
and recorded in `plan.md` §Agent choices. Using one profile:

- makes the six country-level groups and the three K values directly comparable;
- lets the saved example (2,722 New York postings) be reproduced exactly;
- keeps the analysis about the **method** rather than about one person's CV.

It is a test profile, not a claim that these six skills are typical, sufficient or
optimal. A different stated list produces different coverage and different
recommendations by construction. No result here generalises from this profile to
applicants in general.

### Which questions the two analyses answer

`plan.md` §Questions the project answers lists five questions. This draft addresses all
five, using two analyses:

| Question | Where it is answered |
|---|---|
| Q1 Support: which groups clear 30 usable postings? | §2, `sample_support.csv` |
| Q2 Frequency: which ten skills are listed most often? | §3, `skill_frequency_top10.csv`, heatmap |
| Q3 Coverage: what share does the profile state, and what rating? | §5, §6, `recommendations.csv`, `top_k_results.csv` |
| Q4 Gaps: which frequent skills are not stated? | §5, `recommendations.csv` |
| Q5 Sensitivity: how do score and rating change with K? | §6, `top_k_results.csv` |

Q5 is answered for **top-K only**. The minimum-sample, duplicate, uncertain-location,
remote-pool and multi-profile sensitivity checks listed in `plan.md` §Sensitivity checks
were not run, and this draft does not claim them.

The **skill-frequency comparison** (`src/08_skill_frequency.py`) answers Q2 across roles
and countries. The **top-K sensitivity analysis** (`src/06_sensitivity.py`) answers Q5.
The coverage score and recommendations answer Q3 and Q4 within the same samples.

### Scope

- Roles: Data Analyst, Data Engineer, Business Analyst (exact `job_title_short`).
- Countries: United States and India, at country level (no city filter).
- Period: postings dated 2023-01-01 to 2023-12-31 (`data/README.md` §Source).
- Technical skills only. Salary, seniority, personality, culture fit and hiring outcomes
  are out of scope. Salary is unusable in any case: `salary_year_avg` is missing for
  97.2% of rows (`results/01_profile/salary_summary.csv`, `src/02_profile_raw.py`).

---

## 2. Data and sample construction

### The dataset

Source: Luke Barousse — Data Jobs Dataset (2023), downloaded from Hugging Face
(`data/README.md` §Source). The raw file is unchanged.

| Fact | Value | File | Script |
|---|---|---|---|
| Raw rows × columns | 785,741 × 17 | `results/00_manifest.json` | `src/01_ingest.py` |
| Raw SHA-256 | `635241ed09ccee18bdae1f83b45f26d6759e0aa2513c529f6190e9054062436c` | same | same |
| Exact duplicate rows removed | 101 | `results/02_cleaning/cleaning_counts.csv` | `src/03_build_skills.py` |
| Derived rows | 785,640 | same | same |
| Derived rows with no usable skill list | 116,986 | same | same |
| Derived rows usable for skill counts | 668,654 | same | same |

All skill counts in this draft use the derived table
(`data/derived/postings_clean.csv`), not the raw file. A raw and a derived count can
differ by the 101 duplicate rows and are not interchangeable (`data/README.md` §Shape).

### Role, country and location filters

- **Role:** exact match to one `job_title_short` category; no fuzzy matching, no merging
  senior and base roles (`codebook.md` §2).
- **Country:** exact `job_country` label. Countries are not inferred from city text.
- **Location classification:** each posting is classified from `job_location` as
  explicit, code-consistent, label-only, ambiguous, uncertain-contradictory, confirmed
  conflict, or unspecified/remote (`codebook.md` §5). Uncertain and ambiguous rows are
  included and flagged; uncertain-contradictory and confirmed-conflict rows are excluded
  and counted. Remote/unspecified rows form a separate pool and are excluded here.
- **City:** none here. The six groups are country-level. The New York example is a
  separate city-level run.

This matters because a country-level count is not a count of "postings that definitely
came from that country". Some included rows are label-only or ambiguous, and some
excluded rows are confirmed conflicts. The saved tables report the exclusions rather than
hiding them.

### Missing and unusable skill lists

A posting with no skill list cannot contribute to a skill frequency. Missing, invalid and
empty lists are excluded from the denominator and reported separately. In these six
groups, invalid and empty lists are zero; all excluded rows are missing lists.

This means each percentage is **"of postings that list at least one skill"**, not "of all
postings in the group". The missing share differs by group, so the denominators are not
equally precise: Business Analyst / India has 341 missing lists against 1,187 usable
postings, while Data Engineer / US has 1,541 missing against 26,871 usable.

### The six country-level groups

Source: `results/08_skill_frequency/sample_support.csv`
(`src/08_skill_frequency.py`). Counts are printed after each filter; the usable counts
also match `results/06_sensitivity/support_counts.csv` (`src/06_sensitivity.py`) and the
K=10 `n_usable` in `results/06_sensitivity/top_k_results.csv`.

| Group | Role | Country | Role postings | Location exclusions | Location-included | Missing skill lists | Usable | Distinct skills |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `da_us` | Data Analyst | United States | 196,050 | 8 | 62,444 | 9,833 | 52,611 | 214 |
| `da_in` | Data Analyst | India | 196,050 | 0 | 5,064 | 1,000 | 4,064 | 175 |
| `de_us` | Data Engineer | United States | 186,216 | 4 | 28,412 | 1,541 | 26,871 | 216 |
| `de_in` | Data Engineer | India | 186,216 | 0 | 17,178 | 1,026 | 16,152 | 206 |
| `ba_us` | Business Analyst | United States | 49,053 | 1 | 6,736 | 1,108 | 5,628 | 161 |
| `ba_in` | Business Analyst | India | 49,053 | 0 | 1,528 | 341 | 1,187 | 149 |

Every group clears the 30-usable-posting minimum, so no score is suppressed. The two
countries were selected by the rule stated in `plan.md` §Agent choices made without
asking: the two largest country labels where all three roles clear 30 usable postings and
the label is not flagged unreliable. That is also why `Sudan` is not used, despite having enough
postings: 66.2% of its 21,781 raw rows end in a US state code or DC, and 0.0% mention
Sudan (`results/01_profile/country_location_consistency.csv`,
`src/02_profile_raw.py`).

### Where the New York example fits

The New York example is **not** one of the six groups. It is the saved CLI run used to
check that the tool reproduces a known result:

- Data Analyst / United States / New York, 2,722 usable postings.
- Profile `sql, python, tableau, power bi, excel, r`.
- Six of ten top skills matched, 60.0%, Good.

Sources: `results/05_example/example_run.txt` (`src/05_agent_cli.py`) and
`results/06_sensitivity/top_k_results.csv` (`src/06_sensitivity.py`). It is used in §6
to explain the K mechanism and in §7 as reproducibility evidence. It is not pooled with
the country-level groups and its percentages are not compared with them as if it were a
seventh country.

---

## 3. Which skills are listed by role

### How the skills were selected and counted

Each canonical skill is counted **once per posting**, using the per-posting skill sets
from `src/common.py`. A posting that names two variants of one alias group contributes
one count. Frequencies are then ranked by posting count, with ties broken alphabetically
(`codebook.md` §6). The table shows the top 10 per group; the full list is Appendix A.

The top 10 are a **selected head**, not the whole vocabulary: the six groups contain 149
to 216 distinct skills (`sample_support.csv`). A skill outside the top 10 is not
unimportant; it is simply less frequent in that sample.

This section follows the five findings in `results/08_skill_frequency/findings.md`. Every
figure below was re-checked against the saved tables, which are the evidence.

### The heatmap

![Heatmap of listed skills by role and country](results/08_skill_frequency/skill_frequency_heatmap.png)

**Figure 1.** Listed technical skills by role and country. **Row selection:** the union
of each group's top-five listed skills (ties alphabetical), ordered by the maximum
percentage across groups and then alphabetically. **Cells:** percentage of usable
postings listing the skill. **Denominators:** 52,611 / 4,064 / 26,871 / 16,152 / 5,628 /
1,187 for `da_us` / `da_in` / `de_us` / `de_in` / `ba_us` / `ba_in`
(`sample_support.csv`). **Source:** `results/08_skill_frequency/skill_frequency_heatmap.png`,
produced by `src/08_skill_frequency.py`. Values are also in
`results/08_skill_frequency/skill_frequency_top10.csv` where the skill is in that group's
top 10.

The chart is a reading aid. The table, not the colour, is the evidence.

### Data Analyst

`sql` leads in both countries: 59.40% in the US (31,252/52,611) and 63.39% in India
(2,576/4,064). The next skills are the analyst cluster: `excel` 47.98% / 42.69%,
`tableau` 33.36% / 33.22%, `python` 31.89% / 44.69%, `power bi` 20.28% / 25.76%, `r`
20.26% / 19.96%.

The two samples have the same six leading skills, in a slightly different order. The US
sample puts `excel` second and `python` fourth; the India sample puts `python` second and
`excel` third. `tableau` and `r` are almost identical across the two samples. The clear
country difference is `python`, discussed in §4.

### Data Engineer

`sql` (71.52% US, 72.46% India) and `python` (68.20%, 64.25%) lead. The rest is a
different cluster from the analysts: `aws` 44.96% / 38.55%, `spark` 34.12% / 40.27%,
`azure` 33.70% / 37.91%, `java` 25.95% / 22.60%, then `snowflake`, `hadoop`, `kafka`,
`scala`, `databricks` in the 16.7–24.2% range.

This is the clearest role signal in the data. `spark` appears in both Data Engineer
top-10 lists (34.12% US, 40.27% India) but only 7.2% of Data Analyst / India postings and
4.3% of Business Analyst / India postings list it, and it is outside the top 10 in all
four analyst groups (`skill_frequency_top10.csv` for the top-10 membership;
`skill_frequency_heatmap.png` for the 7.2% and 4.3% values). `snowflake` is in the US
top 10 (24.17%) but not the India top 10 (17.22%); `databricks` is the reverse (16.71%
US, 19.96% India, India top 10 only).

### Business Analyst

`sql` (57.36% US, 53.50% India) and `excel` (51.14%, 44.48%) lead, followed by
`tableau` (35.64%, 28.48%), `power bi` (25.20%, 21.74%) and `python` (22.87%, 26.54%).
The lower half differs more: the US list has `powerpoint`, `r`, `word`, `sas`, `sap`; the
India list has `r`, `powerpoint`, `azure`, `oracle`, `flow`.

Business Analyst is the closest of the three roles to Data Analyst in composition, but
it is not identical. In the US, the Data Analyst and Business Analyst top-10 lists share
nine of ten skills. They differ where `powerpoint` and `word` enter the Business Analyst
list (17.27% and 14.48% US) and neither is in the Data Analyst top 10
(`skill_frequency_top10.csv`).

### The Excel, Spark and Python patterns

- **Excel** is an analyst skill in these samples: 47.98% and 42.69% for Data Analyst,
  51.14% and 44.48% for Business Analyst, but 6.1% (US) and 4.8% (India) for Data
  Engineer (`skill_frequency_top10.csv` for the analyst values;
  `skill_frequency_heatmap.png` for the Data Engineer values, which are outside the
  Data Engineer top 10). It is the sharpest single separator between analyst and
  engineer postings.
- **Spark** is the mirror image: concentrated in Data Engineer postings and rare in
  analyst postings.
- **Python** sits between the two. It is a leading Data Engineer skill (68.20% US,
  64.25% India), a mid-table Data Analyst skill (31.89%, 44.69%) and a lower-table
  Business Analyst skill (22.87%, 26.54%). It is the one skill that is common everywhere
  but at very different levels.

Role differences are larger than country differences for these three skills. The largest
role gap for Excel (Business Analyst / US 51.14% vs Data Engineer / US 6.1%) is about 45
percentage points; the largest country gap for Excel is 6.66 points (Business Analyst,
US minus India). This is a description of these six samples, not a claim that role
"causes" a skill mix.

---

## 4. How US and India samples differ within each role

### How the comparison set was chosen

For each role, the comparison set is the **union of the top-10 skills in the US and the
top-10 skills in India**. This keeps India-specific skills that would be dropped by a
US-only ranking (for example `azure` and `aws` for Data Analyst), and vice versa. The
result is 12 Data Analyst skills, 11 Data Engineer skills and 13 Business Analyst
skills, 36 rows in total (`us_india_differences.csv`).

### What the sign means

`difference_pp = US percentage − India percentage`, in percentage points.

- **Positive:** a larger share of US postings in the sample lists the skill.
- **Negative:** a larger share of India postings in the sample lists the skill.
- **Near zero:** the two samples are close for that skill.

A percentage-point gap is not a ratio and not a claim about employers. A 6-point gap on a
skill listed in 20% of postings is a different statement from a 6-point gap on a skill
listed in 70%.

### Data Analyst

| Skill | US % | India % | Difference (pp) |
|---|---:|---:|---:|
| python | 31.89 | 44.69 | −12.80 |
| word | 13.60 | 6.25 | +7.35 |
| azure | 4.92 | 10.70 | −5.78 |
| power bi | 20.28 | 25.76 | −5.48 |
| excel | 47.98 | 42.69 | +5.29 |
| tableau | 33.36 | 33.22 | +0.14 |
| r | 20.26 | 19.96 | +0.30 |

The largest gap is `python` at **−12.80 pp**: 31.89% of US postings vs 44.69% of India
postings. `word` (+7.35), `azure` (−5.78), `power bi` (−5.48) and `excel` (+5.29) are
moderate. `tableau` (+0.14) and `r` (+0.30) are effectively the same in both samples,
and `sql` differs by −3.99 pp (59.40% vs 63.39%).

### Data Engineer

| Skill | US % | India % | Difference (pp) |
|---|---:|---:|---:|
| snowflake | 24.17 | 17.22 | +6.95 |
| aws | 44.96 | 38.55 | +6.41 |
| spark | 34.12 | 40.27 | −6.15 |
| azure | 33.70 | 37.91 | −4.21 |
| python | 68.20 | 64.25 | +3.95 |
| sql | 71.52 | 72.46 | −0.94 |
| kafka | 19.22 | 19.52 | −0.30 |

`snowflake` (+6.95), `aws` (+6.41) and `spark` (−6.15) are the largest gaps. `sql`
(−0.94) and `kafka` (−0.30) are close. The Data Engineer samples are large (26,871 and
16,152), so these are not small-sample artefacts, but they are still differences between
samples, not country effects.

### Business Analyst

| Skill | US % | India % | Difference (pp) |
|---|---:|---:|---:|
| tableau | 35.64 | 28.48 | +7.16 |
| word | 14.48 | 7.33 | +7.15 |
| excel | 51.14 | 44.48 | +6.66 |
| powerpoint | 17.27 | 11.96 | +5.31 |
| azure | 5.81 | 9.86 | −4.05 |
| sql | 57.36 | 53.50 | +3.86 |
| oracle | 8.03 | 8.26 | −0.23 |
| flow | 7.84 | 8.09 | −0.25 |

The US sample lists the office/visualisation cluster more often: `tableau` +7.16,
`word` +7.15, `excel` +6.66, `powerpoint` +5.31. The India sample lists `azure` more
often (−4.05 for the US). `oracle` (−0.23) and `flow` (−0.25) are close. Business
Analyst / India is the smallest group (1,187), so its percentages are the least precise
of the six.

### What these gaps do and do not mean

The gaps are real differences between two samples of postings. They are **not** evidence
that employers in one country require, prefer or value a skill more. Posting volume,
employer mix, industry mix, seniority mix and which job boards the data came from could
all produce the same pattern. The dataset is a 2023 snapshot with no sampling frame
documented in this project (`data/README.md` §Limitations). Nothing here supports a
causal or country-level claim.

---

## 5. What the score and recommendations tell us

### The score at K=10

For each group, the score is the share of the ten most frequently listed skills that the
fixed profile states. The rating applies the 80/60/40 bands to the unrounded score
(`codebook.md` §7). At K=10:

| Group | Usable postings | Matched / compared | Coverage | Rating |
|---|---:|---:|---:|---|
| `da_us` | 52,611 | 6 / 10 | 60.0 | Good |
| `da_in` | 4,064 | 6 / 10 | 60.0 | Good |
| `de_us` | 26,871 | 2 / 10 | 20.0 | Low |
| `de_in` | 16,152 | 2 / 10 | 20.0 | Low |
| `ba_us` | 5,628 | 6 / 10 | 60.0 | Good |
| `ba_in` | 1,187 | 6 / 10 | 60.0 | Good |

Source: `results/06_sensitivity/top_k_results.csv` (`src/06_sensitivity.py`), K=10 rows;
counts cross-checked against `results/08_skill_frequency/sample_support.csv`
(`src/08_skill_frequency.py`).

The split is by role, not by country: the Data Analyst and Business Analyst groups score
60.0 in both countries; both Data Engineer groups score 20.0. That is a statement about
the fixed profile's overlap with these samples, not a ranking of the countries or the
roles.

### The recommendations

Recommendations are up to five frequently listed skills the profile did **not** state,
ordered by frequency in the whole sample, with ties alphabetical (`codebook.md` §8).
They do not depend on K.

| Group | Rating (K=10) | Top-five recommendations |
|---|---|---|
| `da_us` | Good (60.0) | word, powerpoint, sas, oracle, sql server |
| `da_in` | Good (60.0) | azure, aws, sas, powerpoint, spark |
| `de_us` | Low (20.0) | aws, spark, azure, java, snowflake |
| `de_in` | Low (20.0) | spark, aws, azure, java, hadoop |
| `ba_us` | Good (60.0) | powerpoint, word, sas, sap, oracle |
| `ba_in` | Good (60.0) | powerpoint, azure, oracle, flow, alteryx |

Source: `results/08_skill_frequency/recommendations.csv`, copied from the K=10 rows of
`results/06_sensitivity/top_k_results.csv`. These are **candidates for development for
this profile**, not confirmed gaps and not advice for other applicants. A skill is only
labelled a potential learning gap after the user confirms they do not have it
(`codebook.md` §8); this analysis did not ask that question.

### What the overlap table reveals

`rating_overlap.csv` compares groups that share a K=10 rating. The full table is
Appendix C.

Four of the six country-level groups are rated Good (60.0): `da_us`, `da_in`, `ba_us`,
`ba_in`. They are not interchangeable:

- shared top-10 skills across pairs range from **7 to 9** of 10;
- shared recommendations range from **2 to 4** of 5.

A concrete example: `ba_us` and `da_us` are both Good (60.0), share 9 of 10 top-10
skills, and share 4 of 5 recommendations. They differ on one recommendation: `sap` for
`ba_us` and `sql server` for `da_us`. At the other end, `ba_in` and `ba_us` are both Good
but share only 7 of 10 top-10 skills and 2 of 5 recommendations.

The two Low (20.0) Data Engineer groups are tied with `ba_us` and `da_us` as the closest
pair in the table. `de_us` and `de_in` share 9 of 10 top-10 skills and 4 of 5
recommendations — the same overlap counts as `ba_us` and `da_us`. Their top-10 difference
is `databricks` in India versus `snowflake` in the US; their recommendation difference is
`hadoop` in India versus `snowflake` in the US. Both are Low because the fixed profile is
built around analyst tools, not because the samples are unusual.

The rating therefore measures **profile–sample overlap**, not similarity between groups.
Two groups can carry the same rating and point a learner at different skills.

### What the score means in practice

A coverage score is a compact summary of one comparison: how many of the ten most
frequently listed skills in one sample the profile states. 60.0% means **6 of 10** — not
60% of all skills in the dataset, not 60% competence, and not a 60% chance of being
hired. The denominator is the compared set and nothing else.

Its practical use is diagnostic, not evaluative:

- **It locates a profile against a role's listed skills.** The reader can see which
  frequent skills are already stated and which are not. That list is the actionable
  part; the percentage is only a headline for it.
- **It is read with the table, not instead of it.** Two groups can both score 60.0 and
  point at different skills (the overlap table above). A reader should look at the
  matched and unstated rows before acting.
- **"Not stated" is not "lacking".** The tool never infers a skill from background text,
  and a skill absent from the profile may still be held.
- **It depends on K.** The same profile scores 100.0 at K=5 and 40.0 at K=15 in the
  analyst samples (§6). A score is only meaningful with the K and the sample named.
- **The rating is a project convention.** The 80/60/40 bands are defined in
  `codebook.md` §7 and are not validated employability thresholds.

For a reader who sees 40%: at K=5 that is 2 of 5 in a Data Engineer sample; at K=15 it is
6 of 15 in an analyst sample. The number alone cannot say the person is unqualified, and
it cannot say which skills to learn. The useful next step is to read the ten rows: which
frequent skills are stated, which are not, and whether the not-stated ones matter for the
work they want. A low score is a prompt to read the list, not a verdict.

---

## 6. How the rating changes with K

### All seven samples at K = 5, 10 and 15

Source: `results/06_sensitivity/top_k_results.csv` (`src/06_sensitivity.py`). Each row
holds the posting sample fixed and changes only K. The New York example is included
because it is part of the saved sensitivity table.

| Sample | Usable | K=5 | K=10 (primary) | K=15 |
|---|---:|---|---|---|
| New York example | 2,722 | 100.0 Exceptional (5/5) | 60.0 Good (6/10) | 40.0 Moderate (6/15) |
| Data Analyst / US | 52,611 | 100.0 Exceptional (5/5) | 60.0 Good (6/10) | 40.0 Moderate (6/15) |
| Data Analyst / India | 4,064 | 100.0 Exceptional (5/5) | 60.0 Good (6/10) | 40.0 Moderate (6/15) |
| Data Engineer / US | 26,871 | 40.0 Moderate (2/5) | 20.0 Low (2/10) | 20.0 Low (3/15) |
| Data Engineer / India | 16,152 | 40.0 Moderate (2/5) | 20.0 Low (2/10) | 13.3 Low (2/15) |
| Business Analyst / US | 5,628 | 100.0 Exceptional (5/5) | 60.0 Good (6/10) | 40.0 Moderate (6/15) |
| Business Analyst / India | 1,187 | 100.0 Exceptional (5/5) | 60.0 Good (6/10) | 40.0 Moderate (6/15) |

Every rating changes at least once as K grows. Five samples change twice
(Exceptional → Good → Moderate); the two Data Engineer samples change once
(Moderate → Low, then stay Low on the rating scale). No score increases as K grows.

### Why: the numerator moves a little, the denominator moves a lot

**K=10 is the primary rule.** The other two values are shown so the reader can see how
much the choice of K moves the result; they are not alternative headline scores.

**New York example, all three K values together.** The sample is fixed at 2,722
postings; only the compared set changes.

| K | Compared skills | Matched | Coverage | Rating |
|---:|---:|---:|---:|---|
| 5 | 5 | 5 | 100.0 | Exceptional |
| 10 (primary) | 10 | 6 | 60.0 | Good |
| 15 | 15 | 6 | 40.0 | Moderate |

At K=5 all five compared skills are stated: `sql`, `excel`, `python`, `tableau`, `r`. At
K=10, `power bi` enters the compared set; it is stated, so the matched count rises from 5
to 6 while the denominator rises from 5 to 10. At K=15 no further stated skill enters, so
the matched count stays 6 while the denominator reaches 15. Coverage moves 100.0 → 60.0 →
40.0 with the matched count nearly flat. Source:
`results/06_sensitivity/top_k_results.csv` (`src/06_sensitivity.py`).

**Data Engineer / US.** At K=5 the top five are `sql`, `python`, `aws`, `spark`, `azure`;
only `sql` and `python` are stated, so coverage is 2/5 = 40.0%, Moderate. At K=10 the
matched count stays 2 (20.0%, Low). At K=15 `tableau` enters the compared set and is
stated, so the matched count rises to 3 — but the denominator is 15, so coverage stays
at 20.0%, Low. Equal percentages hide different counts: 2/10 and 3/15 both display as
20.0 (`top_k_results.csv`).

**Data Engineer / India.** The matched count stays 2 at every K, so coverage falls
40.0 → 20.0 → 13.3 (2/5, 2/10, 2/15).

The denominator is `min(K, distinct skills)`. It equals K in every row because the
smallest `distinct_skills` in the saved table is 149, well above 15, so the "fewer than
K" rule never bound (`results/06_sensitivity/checks.csv` verifies this row by row;
`sample_support.csv` reports distinct skills per group). In the Data Analyst and Business
Analyst samples, all six profile skills sit in the top 10, so adding tail skills dilutes
coverage. In the Data Engineer samples only `sql` and `python` are in the top 10, and
`tableau` enters at K=15 for the US sample; there the percentage falls because the
denominator grows while the matched count stays at 2, or rises to 3 once. This is a
property of the metric, not evidence that the profile became weaker.

The score gives every selected skill equal weight. Listing frequency decides which skills
enter the top K, but once inside, `sql` and `oracle` count the same. The dataset records
what was listed, not which skills employers treat as essential or how much weight they
give each one. The score can therefore overstate a match when a profile covers mostly
lower-priority skills, and understate it when a profile covers the skills employers value
most. This is a limitation of the metric, not a change to the calculation.

### What the fresh run found

`handover/D_comparison_template.md` compares the guided run above with the independent
fresh-session run in `results/07_agent_led/`. The fresh run used the same profile,
samples, K values and thresholds, and it reused `src/common.py` and
`data/derived/postings_clean.csv`.

It reproduced:

- all seven usable counts (2,722 / 52,611 / 4,064 / 26,871 / 16,152 / 5,628 / 1,187);
- all 21 score–rating cells (maximum coverage difference 0.0);
- the matched and unstated skill sets in all 21 rows;
- the same five recommendations in the same order in all 21 rows;
- the same boundary skill, next skill and no-tie result in all 21 rows.

The differences were not in the results:

- the fresh support table has 7 fixed-sample rows, while the guided table has 24 rows
  (3 roles × 8 candidate countries) because the guided design selected groups after a
  support table and the fresh prompt fixed them in advance;
- the output schema differs (delimiters, counts inside recommendation text, extra tie
  fields);
- the fresh run has 26 check rows and 26 distinct IDs (`C05` is split into seven
  sample-specific checks), against 9 guided checks;
- the fresh run's log name says 2026-12-02 but its files are timestamped 2026-12-03 and
  the log records no date;
- the fresh run logged five development errors that were fixed before its final run.

Sources: `handover/D_comparison_template.md`;
`results/07_agent_led/top_k_results.csv`; `results/07_agent_led/checks.csv`;
`logs/runs/2026-12-02_agent_led_topk.md`.

**What the agreement means.** Because both runs share the same scoring code and the same
cleaned table, agreement is an independent **execution** of the same rules on the same
input. It shows the pipeline is reproducible. It is **not** independent validation of
the scoring rule, the alias map, the location rules or the cleaning step; an error in
`src/common.py` or in the cleaning would appear in both runs. The fresh session also saw
some prior values in permitted files (`codebook.md` §6 and §11, `plan.md`), so the run
was not fully blinded; its log records those values.

---

## 7. Verification, limitations, and conclusion

### Automated checks

| Check set | Result | Source |
|---|---|---|
| Project verification | 55 passed, 0 failed | `results/04_verification/verification_results.csv`, `src/04_verify.py` |
| Guided sensitivity checks | 9 passed, 9/9 | `results/06_sensitivity/checks.csv`, `src/06_sensitivity.py` |
| Fresh-session checks | 26 rows, 26/26 passed | `results/07_agent_led/checks.csv`, `src/07_agent_led_topk.py` |
| Skill-frequency checks | run-time assertions passed | `src/08_skill_frequency.py` (usable counts, top-10 sets, ratings, raw hash); `logs/runs/2026-12-02_skill_frequency.md` |

These are **internal checks**. Reusing `common.rate` confirms consistency with the
existing implementation, not independent correctness of the thresholds. The raw hash
check confirms `data/raw/data_jobs.csv` is unchanged
(`635241ed09ccee18bdae1f83b45f26d6759e0aa2513c529f6190e9054062436c`).

### What the author checked personally

These were performed by the author, not the agent, and are transcribed in
`handover/A_manual_checks.md`, `handover/B_independent_calculation.md` and
`results/09_user_evidence/user_supplied_evidence.md`. The exact check date is not
recorded. Evidence A and B were transcribed on 2026-12-02; the CLI screenshot
transcription was inserted on 2026-12-03.

- **CLI reproduction.** The author launched the CLI and reproduced the New York result:
  2,722 usable postings, six matched skills of ten, 60.0%, Good. The full transcript is
  in `results/09_user_evidence/user_supplied_evidence.md`. This is reproducibility
  evidence; it does not independently validate the filters or counts.
- **Excel boundary checks.** Q1 is populated and R1 empty; A785742 is populated and
  A785743 empty. The checked boundaries match the reported 785,741 rows × 17 columns.
  This was not an exhaustive count. `COUNTBLANK` returned 117,037 for raw `job_skills`;
  `COUNTIF` returned 21,781 Sudan-labelled rows. The CSV was opened in Excel; the path
  and original-versus-copy status were not independently confirmed.
- **Sudan location inspection.** In the first 20 Sudan-labelled values inspected, 16
  ended in a US state code or DC; one said `United States`, one `Texas`, two `Anywhere`.
  This shows inconsistencies in those records, not that all Sudan rows are wrong.
- **Calculator arithmetic.** 1,759 / 2,722 ≈ 0.6462, approximately 64.62%; 6 / 10 = 60%
  exactly; 60% falls in the Good band. This does not validate posting filters, parsing
  or the underlying counts.

The fresh run adds a second execution of the pipeline and its own 26 checks
(`results/07_agent_led/`), with the shared-code limit described in §6.

### Limitations

The limitation that most changes how a reader should use the result comes first: every
percentage here is conditional on a posting listing at least one skill, and the size of
that condition differs by group. The rest follow in no particular order.

- **Missing skill lists.** 116,986 derived rows have no usable skill list
  (`02_cleaning/cleaning_counts.csv`), and the count differs by group (341 to 9,833 in
  these six). Every percentage is conditional on a posting listing at least one skill.
  If missingness is related to the skills themselves, the shares are biased
  (`plan.md` §What would contradict). This is the limitation that most changes how the
  numbers should be read: a group with a large missing share has less certain
  percentages, and the groups are not equally precise.
- **The dataset is a 2023 snapshot.** It does not describe the 2026 market. No time
  trend is estimated here; the data cover one year (`data/README.md`).
- **Location labels are not verified.** The `Sudan` label is the documented example:
  66.2% of its 21,781 raw rows end in a US state code or DC
  (`01_profile/country_location_consistency.csv`), and the author's 20-row inspection
  found 16 such values. Country-level groups include label-only and ambiguous rows and
  exclude confirmed conflicts; inclusion is a classification, not proof.
- **Listed is not required.** The dataset does not separate essential from preferred
  skills. A skill's share is the share of postings that listed it, not the share of
  employers that require it.
- **Coverage is not competence.** The score compares a self-reported list with a ranked
  list. It does not measure depth, years, seniority or ability, and it never labels an
  unstated skill as absent.
- **One profile.** All scores use `sql, python, tableau, power bi, excel, r`. A different
  profile produces different scores and recommendations; nothing here generalises to
  applicants.
- **Six groups, two countries.** The groups were chosen for sample size and label
  reliability, not representativeness. Other roles and countries are not covered.
- **No statistical inference.** These are fixed samples scored deterministically. No
  confidence intervals, hypothesis tests or causal estimates are reported, and none
  should be inferred from the gaps.
- **Duplicates are flagged, not removed.** 4 to 38 potential duplicates per sample
  remain in the scoring (`top_k_results.csv`); their effect is not tested.
- **Other sensitivity checks were not run.** Minimum sample size (20/30/50), duplicate
  inclusion, uncertain-location inclusion, the remote pool and multi-profile repetition
  remain outstanding (`plan.md` §Sensitivity checks).
- **The 30-posting minimum is a project choice**, not evidence of reliability.
- **The dataset licence is unverified** (`data/README.md` §Source).

### What matters most, and how to headline it

Of the three candidates a reader might weight — the dependence on K, the concentration of
the profile's skills in the head of the distribution, or the US–India similarity — the
**dependence on K** matters most for reading the score. The same profile moves from
Exceptional to Moderate in the analyst samples as K grows, with no change to the profile
or the postings. A bare percentage is therefore not interpretable unless K is named.

The concentration explains that pattern rather than competing with it: the profile's six
skills sit in the head of the distribution, so coverage is high at small K and falls as K
pulls in less frequent skills. It is the mechanism behind the K result, not a separate
finding.

For reading the **skill lists**, the **role difference** matters most: Excel and Spark
separate analyst from engineer postings far more sharply than country does.

The **US–India similarity** is the least consequential of the three for this profile.
Several skills differ by less than a point, and the larger gaps are concentrated in a few
skills. That is a statement about these samples, not about the countries.

**Headline choice.** K=10 is the primary value because it is the documented rule
(`codebook.md` §6). The K=5 and K=15 values belong beside it as sensitivity, not as
alternative headlines. A one-line summary: *at K=10 the fixed profile covers 6 of 10
listed skills in the Data Analyst and Business Analyst groups (60.0%, Good) and 2 of 10
in the Data Engineer groups (20.0%, Low); the rating falls as K grows.*

### Direct answer to the research question

At the primary K=10, the fixed profile `sql, python, tableau, power bi, excel, r` states
6 of the 10 most frequently listed technical skills in both Data Analyst samples and
both Business Analyst samples — 60.0%, rated Good — and 2 of 10 in both Data Engineer
samples — 20.0%, rated Low. The not-stated skills that are the most frequent candidates for
development differ by sample: for example `word, powerpoint, sas, oracle, sql server`
for Data Analyst / US and `aws, spark, azure, java, snowflake` for Data Engineer / US.

That answer is conditional on three things the analysis makes explicit:

1. **K.** The same profile scores 100.0% at K=5 and 40.0% at K=15 in the analyst samples,
   because the denominator grows faster than the matched count. The rating is a property
   of the profile–sample–K combination, not a fixed attribute of the person.
2. **The sample.** The score describes overlap with listed skills in 2023 postings for
   one role and country. It is not a hiring probability and does not establish that any
   skill is required.
3. **The profile.** The recommendations are candidates for this one stated list. They
   are not a universal curriculum.

Within these samples, role separates the skill mix more than country does: Excel is an
analyst skill (about 43–51%) and rare in Data Engineer postings (6.1% US, 4.8% India),
while Spark is the reverse (34.12% / 40.27% for Data Engineer). US–India differences are
uneven — `python` is 12.80 points higher in the India Data Analyst sample, while `tableau`
differs by 0.14 points — and they are differences between posting samples, not evidence
about employers or countries.

---

## Appendix A — Full top-10 listed skills per group

Source: `results/08_skill_frequency/skill_frequency_top10.csv`
(`src/08_skill_frequency.py`). Rank is by unique-posting count, ties alphabetical.
`da` = Data Analyst, `de` = Data Engineer, `ba` = Business Analyst; `us` = United
States, `in` = India.

| Group | Rank | Skill | Postings | Usable | % |
|---|---:|---|---:|---:|---:|
| `da_us` | 1 | sql | 31,252 | 52,611 | 59.40 |
| `da_us` | 2 | excel | 25,245 | 52,611 | 47.98 |
| `da_us` | 3 | tableau | 17,553 | 52,611 | 33.36 |
| `da_us` | 4 | python | 16,778 | 52,611 | 31.89 |
| `da_us` | 5 | power bi | 10,669 | 52,611 | 20.28 |
| `da_us` | 6 | r | 10,661 | 52,611 | 20.26 |
| `da_us` | 7 | word | 7,154 | 52,611 | 13.60 |
| `da_us` | 8 | powerpoint | 6,672 | 52,611 | 12.68 |
| `da_us` | 9 | sas | 6,084 | 52,611 | 11.56 |
| `da_us` | 10 | oracle | 4,745 | 52,611 | 9.02 |
| `da_in` | 1 | sql | 2,576 | 4,064 | 63.39 |
| `da_in` | 2 | python | 1,816 | 4,064 | 44.69 |
| `da_in` | 3 | excel | 1,735 | 4,064 | 42.69 |
| `da_in` | 4 | tableau | 1,350 | 4,064 | 33.22 |
| `da_in` | 5 | power bi | 1,047 | 4,064 | 25.76 |
| `da_in` | 6 | r | 811 | 4,064 | 19.96 |
| `da_in` | 7 | azure | 435 | 4,064 | 10.70 |
| `da_in` | 8 | aws | 369 | 4,064 | 9.08 |
| `da_in` | 9 | sas | 358 | 4,064 | 8.81 |
| `da_in` | 10 | powerpoint | 329 | 4,064 | 8.10 |
| `de_us` | 1 | sql | 19,218 | 26,871 | 71.52 |
| `de_us` | 2 | python | 18,326 | 26,871 | 68.20 |
| `de_us` | 3 | aws | 12,082 | 26,871 | 44.96 |
| `de_us` | 4 | spark | 9,168 | 26,871 | 34.12 |
| `de_us` | 5 | azure | 9,056 | 26,871 | 33.70 |
| `de_us` | 6 | java | 6,973 | 26,871 | 25.95 |
| `de_us` | 7 | snowflake | 6,496 | 26,871 | 24.17 |
| `de_us` | 8 | hadoop | 5,415 | 26,871 | 20.15 |
| `de_us` | 9 | kafka | 5,164 | 26,871 | 19.22 |
| `de_us` | 10 | scala | 5,074 | 26,871 | 18.88 |
| `de_in` | 1 | sql | 11,704 | 16,152 | 72.46 |
| `de_in` | 2 | python | 10,377 | 16,152 | 64.25 |
| `de_in` | 3 | spark | 6,504 | 16,152 | 40.27 |
| `de_in` | 4 | aws | 6,226 | 16,152 | 38.55 |
| `de_in` | 5 | azure | 6,123 | 16,152 | 37.91 |
| `de_in` | 6 | java | 3,650 | 16,152 | 22.60 |
| `de_in` | 7 | hadoop | 3,639 | 16,152 | 22.53 |
| `de_in` | 8 | scala | 3,334 | 16,152 | 20.64 |
| `de_in` | 9 | databricks | 3,224 | 16,152 | 19.96 |
| `de_in` | 10 | kafka | 3,153 | 16,152 | 19.52 |
| `ba_us` | 1 | sql | 3,228 | 5,628 | 57.36 |
| `ba_us` | 2 | excel | 2,878 | 5,628 | 51.14 |
| `ba_us` | 3 | tableau | 2,006 | 5,628 | 35.64 |
| `ba_us` | 4 | power bi | 1,418 | 5,628 | 25.20 |
| `ba_us` | 5 | python | 1,287 | 5,628 | 22.87 |
| `ba_us` | 6 | powerpoint | 972 | 5,628 | 17.27 |
| `ba_us` | 7 | r | 856 | 5,628 | 15.21 |
| `ba_us` | 8 | word | 815 | 5,628 | 14.48 |
| `ba_us` | 9 | sas | 487 | 5,628 | 8.65 |
| `ba_us` | 10 | sap | 462 | 5,628 | 8.21 |
| `ba_in` | 1 | sql | 635 | 1,187 | 53.50 |
| `ba_in` | 2 | excel | 528 | 1,187 | 44.48 |
| `ba_in` | 3 | tableau | 338 | 1,187 | 28.48 |
| `ba_in` | 4 | python | 315 | 1,187 | 26.54 |
| `ba_in` | 5 | power bi | 258 | 1,187 | 21.74 |
| `ba_in` | 6 | r | 151 | 1,187 | 12.72 |
| `ba_in` | 7 | powerpoint | 142 | 1,187 | 11.96 |
| `ba_in` | 8 | azure | 117 | 1,187 | 9.86 |
| `ba_in` | 9 | oracle | 98 | 1,187 | 8.26 |
| `ba_in` | 10 | flow | 96 | 1,187 | 8.09 |

---

## Appendix B — Full US–India comparison

Source: `results/08_skill_frequency/us_india_differences.csv`
(`src/08_skill_frequency.py`). Difference = US percentage − India percentage, in
percentage points. The comparison set is the union of each role's US and India top 10,
sorted by absolute difference within role.

| Role | Skill | US postings | US % | India postings | India % | Difference (pp) | US top 10 | India top 10 |
|---|---|---:|---:|---:|---:|---:|---|---|
| Data Analyst | python | 16,778 | 31.89 | 1,816 | 44.69 | −12.80 | yes | yes |
| Data Analyst | word | 7,154 | 13.60 | 254 | 6.25 | +7.35 | yes | no |
| Data Analyst | azure | 2,591 | 4.92 | 435 | 10.70 | −5.78 | no | yes |
| Data Analyst | power bi | 10,669 | 20.28 | 1,047 | 25.76 | −5.48 | yes | yes |
| Data Analyst | excel | 25,245 | 47.98 | 1,735 | 42.69 | +5.29 | yes | yes |
| Data Analyst | powerpoint | 6,672 | 12.68 | 329 | 8.10 | +4.58 | yes | yes |
| Data Analyst | sql | 31,252 | 59.40 | 2,576 | 63.39 | −3.99 | yes | yes |
| Data Analyst | aws | 3,013 | 5.73 | 369 | 9.08 | −3.35 | no | yes |
| Data Analyst | sas | 6,084 | 11.56 | 358 | 8.81 | +2.75 | yes | yes |
| Data Analyst | oracle | 4,745 | 9.02 | 286 | 7.04 | +1.98 | yes | no |
| Data Analyst | r | 10,661 | 20.26 | 811 | 19.96 | +0.30 | yes | yes |
| Data Analyst | tableau | 17,553 | 33.36 | 1,350 | 33.22 | +0.14 | yes | yes |
| Data Engineer | snowflake | 6,496 | 24.17 | 2,782 | 17.22 | +6.95 | yes | no |
| Data Engineer | aws | 12,082 | 44.96 | 6,226 | 38.55 | +6.41 | yes | yes |
| Data Engineer | spark | 9,168 | 34.12 | 6,504 | 40.27 | −6.15 | yes | yes |
| Data Engineer | azure | 9,056 | 33.70 | 6,123 | 37.91 | −4.21 | yes | yes |
| Data Engineer | python | 18,326 | 68.20 | 10,377 | 64.25 | +3.95 | yes | yes |
| Data Engineer | java | 6,973 | 25.95 | 3,650 | 22.60 | +3.35 | yes | yes |
| Data Engineer | databricks | 4,489 | 16.71 | 3,224 | 19.96 | −3.25 | no | yes |
| Data Engineer | hadoop | 5,415 | 20.15 | 3,639 | 22.53 | −2.38 | yes | yes |
| Data Engineer | scala | 5,074 | 18.88 | 3,334 | 20.64 | −1.76 | yes | yes |
| Data Engineer | sql | 19,218 | 71.52 | 11,704 | 72.46 | −0.94 | yes | yes |
| Data Engineer | kafka | 5,164 | 19.22 | 3,153 | 19.52 | −0.30 | yes | yes |
| Business Analyst | tableau | 2,006 | 35.64 | 338 | 28.48 | +7.16 | yes | yes |
| Business Analyst | word | 815 | 14.48 | 87 | 7.33 | +7.15 | yes | no |
| Business Analyst | excel | 2,878 | 51.14 | 528 | 44.48 | +6.66 | yes | yes |
| Business Analyst | powerpoint | 972 | 17.27 | 142 | 11.96 | +5.31 | yes | yes |
| Business Analyst | azure | 327 | 5.81 | 117 | 9.86 | −4.05 | no | yes |
| Business Analyst | sql | 3,228 | 57.36 | 635 | 53.50 | +3.86 | yes | yes |
| Business Analyst | python | 1,287 | 22.87 | 315 | 26.54 | −3.67 | yes | yes |
| Business Analyst | power bi | 1,418 | 25.20 | 258 | 21.74 | +3.46 | yes | yes |
| Business Analyst | sas | 487 | 8.65 | 73 | 6.15 | +2.50 | yes | no |
| Business Analyst | r | 856 | 15.21 | 151 | 12.72 | +2.49 | yes | yes |
| Business Analyst | sap | 462 | 8.21 | 89 | 7.50 | +0.71 | yes | no |
| Business Analyst | flow | 441 | 7.84 | 96 | 8.09 | −0.25 | no | yes |
| Business Analyst | oracle | 452 | 8.03 | 98 | 8.26 | −0.23 | no | yes |

---

## Appendix C — Full identical-rating overlap table

Source: `results/08_skill_frequency/rating_overlap.csv`
(`src/08_skill_frequency.py`). Ratings are the existing K=10 ratings. `shared_top10` and
`shared_recommendations` are counts; the other columns list the items unique to each
group, joined by commas.

| Rating | Group A | Group B | Shared top-10 | Only A | Only B | Shared recs | Recs only A | Recs only B |
|---|---|---|---:|---|---|---:|---|---|
| Good | `ba_in` | `ba_us` | 7 | azure, flow, oracle | sap, sas, word | 2 | alteryx, azure, flow | sap, sas, word |
| Good | `ba_in` | `da_in` | 8 | flow, oracle | aws, sas | 2 | alteryx, flow, oracle | aws, sas, spark |
| Good | `ba_in` | `da_us` | 8 | azure, flow | sas, word | 2 | alteryx, azure, flow | sas, sql server, word |
| Good | `ba_us` | `da_in` | 8 | sap, word | aws, azure | 2 | oracle, sap, word | aws, azure, spark |
| Good | `ba_us` | `da_us` | 9 | sap | oracle | 4 | sap | sql server |
| Good | `da_in` | `da_us` | 8 | aws, azure | oracle, word | 2 | aws, azure, spark | oracle, sql server, word |
| Low | `de_in` | `de_us` | 9 | databricks | snowflake | 4 | hadoop | snowflake |

---

## Appendix D — Methods and source notes

### What each script does

| Script | Role in this draft |
|---|---|
| `src/01_ingest.py` | Raw file hash, shape and copy check (`00_manifest.json`) |
| `src/02_profile_raw.py` | Raw profiling: missingness, role/country counts, location consistency, salary |
| `src/03_build_skills.py` | Cleaning, de-duplication, skill parsing, alias map, derived table |
| `src/04_verify.py` | 55 project checks |
| `src/05_agent_cli.py` | The CLI and the saved New York example |
| `src/06_sensitivity.py` | Top-K sensitivity at K = 5/10/15 for seven fixed samples |
| `src/07_agent_led_topk.py` | Fresh-session re-run of the top-K analysis (26 checks) |
| `src/08_skill_frequency.py` | Bounded skill-frequency analysis: six groups, top-10 tables, US–India gaps, rating overlap, heatmap |

`src/08_skill_frequency.py` is the source of the frequency, difference and overlap
tables and the heatmap. It does not re-clean or re-score: it reads
`data/derived/postings_clean.csv`, reuses the location/skill rules in `src/common.py`,
and copies the K=10 ratings and recommendations from
`results/06_sensitivity/top_k_results.csv`. Its run-time assertions check that its usable
counts, distinct-skill counts and top-10 sets match the existing outputs, and that the
raw hash is unchanged.

### Files cited

| File | Produced by | Used for |
|---|---|---|
| `results/00_manifest.json` | `src/01_ingest.py` | Shape, hash |
| `results/01_profile/*.csv` | `src/02_profile_raw.py` | Counts, missingness, location consistency, salary |
| `results/02_cleaning/cleaning_counts.csv` | `src/03_build_skills.py` | De-duplication and usable rows |
| `results/02_aliases/alias_unique_counts.csv` | `src/03_build_skills.py` | Alias unique counts |
| `results/04_verification/verification_results.csv` | `src/04_verify.py` | 55 checks |
| `results/05_example/example_run.txt` | `src/05_agent_cli.py` | Saved New York example |
| `results/06_sensitivity/support_counts.csv` | `src/06_sensitivity.py` | Sample sizes, candidate countries |
| `results/06_sensitivity/top_k_results.csv` | `src/06_sensitivity.py` | K=5/10/15 scores, matched skills, boundary gaps, recommendations |
| `results/06_sensitivity/checks.csv` | `src/06_sensitivity.py` | 9 sensitivity checks |
| `results/07_agent_led/*` | `src/07_agent_led_topk.py` | Fresh-session outputs and 26 checks |
| `results/08_skill_frequency/sample_support.csv` | `src/08_skill_frequency.py` | Six-group sample construction |
| `results/08_skill_frequency/skill_frequency_top10.csv` | `src/08_skill_frequency.py` | Top-10 frequencies (Appendix A) |
| `results/08_skill_frequency/us_india_differences.csv` | `src/08_skill_frequency.py` | US–India gaps (Appendix B) |
| `results/08_skill_frequency/recommendations.csv` | `src/08_skill_frequency.py` | Recommendations per group |
| `results/08_skill_frequency/rating_overlap.csv` | `src/08_skill_frequency.py` | Identical-rating overlap (Appendix C) |
| `results/08_skill_frequency/skill_frequency_heatmap.png` | `src/08_skill_frequency.py` | Figure 1 |
| `results/09_user_evidence/user_supplied_evidence.md` | Author-supplied; not script-generated | CLI transcript and 20 inspected location values |
| `logs/runs/2026-12-02_skill_frequency.md` | Agent run log | Commands, row counts and checks for `src/08_skill_frequency.py` |
| `handover/A_manual_checks.md`, `handover/B_independent_calculation.md` | Author-performed; agent transcribed | Manual checks |
| `handover/D_comparison_template.md` | Agent, from both runs; author's judgement | Guided vs fresh comparison |
| `codebook.md`, `plan.md`, `data/README.md` | OpenCode agent; user-reviewed and corrected | Rules and definitions |

### Reproducing the numbers

```bash
cd "/Users/nourzayed/Downloads/career_agent "
uv run python src/08_skill_frequency.py
uv run python src/06_sensitivity.py
uv run python src/04_verify.py
```

---

## Appendix E — Claims the saved outputs cannot support

Each claim below is **not** supported by the files cited in this draft. Where a nearby
supported claim exists, it is given in brackets.

1. **"X% of data analysts need SQL."** The outputs give the share of sampled postings
   that *list* a skill, not the share of employers that require it. The dataset does not
   distinguish essential from preferred requirements.
2. **"US employers value `python` less than Indian employers."** The gap is a difference
   between two posting samples. Employer, industry, seniority and sampling composition
   are not controlled, and no causal design exists. [Supported: the US Data Analyst
   sample lists `python` 12.80 pp less often than the India sample.]
3. **"The score predicts hiring, salary or employability."** No outcome data are used;
   salary is 97.2% missing and out of scope.
4. **"A low rating means the profile is weak."** The Data Engineer groups are Low
   because the fixed profile is analyst-oriented. The rating is profile–sample overlap,
   not a judgement of the person.
5. **"These recommendations are the best skills to learn."** They are the most frequent
   *not-stated* skills for one fixed profile in one sample. They are not ranked by
   return, difficulty or demand growth, and they are not confirmed gaps.
6. **"Skills outside the top 10 do not matter."** The top 10 is a selected head of 149–
   216 distinct skills per group. `spark` is outside the Data Analyst top 10 but appears
   in 7.2% of India Data Analyst postings (Figure 1).
7. **"K=10 is the correct cutoff."** K is a project choice. The same profile scores 100.0
   at K=5 and 40.0 at K=15 in the analyst samples.
8. **"The US and India results are the same (or different) in general."** Only these six
   samples, this profile and this year are described. No significance test was run.
9. **"The two runs validate the analysis code."** They share `src/common.py` and the
   cleaned table. Agreement is reproducibility, not independent validation.
10. **"A missing skill list means the posting lists no skills."** Missing lists are
    excluded and counted; 116,986 derived rows have none.
11. **"Sudan-labelled rows are wrong."** The label is unreliable as a country label
    (66.2% of raw rows end in a US state code or DC), but individual rows were not
    verified beyond the 20 inspected.
12. **"The 2023 results describe the current market."** The data are a 2023 snapshot.
13. **"The dataset represents all 2023 data postings."** No sampling frame is documented
    in this project; the source is a public dataset of unknown coverage.
14. **"The percentages in a top-10 table sum to 100."** They do not; a posting can list
    several skills.
