# Listed technical skills by role and country

Bounded descriptive analysis. Six country-level samples: Data Analyst, Data Engineer
and Business Analyst, each in the United States and India.

Produced by `src/08_skill_frequency.py`. Every number below comes from a file in
`results/08_skill_frequency/`.

## What this is and is not

- It counts **listed skills**: skills that appear in a posting's skill list. The dataset
  does not distinguish essential from preferred requirements, so no skill here is
  described as required.
- Each canonical skill is counted **once per posting**, using the per-posting skill
  sets from `src/common.py`. A posting that names two variants of one alias group
  contributes one count.
- It reuses the existing cleaned table (`data/derived/postings_clean.csv`), the existing
  location and exclusion rules, and the existing K=10 ratings, selected skills and
  recommendations (`results/06_sensitivity/top_k_results.csv`). It does not re-clean,
  re-score or change the CLI, thresholds or profile.
- It is **not** causal. Differences between the US and India samples are differences
  between two sets of postings. Employer mix, industry mix and sampling composition may
  explain them. Nothing here says a country "requires" a skill.
- Recommendations apply only to the one fixed profile used in the sensitivity analysis
  (`sql, python, tableau, power bi, excel, r`). They are not advice for all applicants.

## Selection rules

| Output | Rule |
|---|---|
| `skill_frequency_top10.csv` | Top 10 skills per group by unique-posting count; ties alphabetical, matching `common.build_top_skills` |
| `us_india_differences.csv` | Union of the top-10 skills in the US and India for each role |
| `skill_frequency_heatmap.png` | Rows = union of each group's top-five skills; ordered by maximum percentage across groups, then alphabetically; cells = % of usable postings |
| Ratings | Existing primary K=10 rating; not recomputed |
| `recommendations.csv` | Existing top-five recommendations; copied, not recomputed |

## Samples and exclusions

Source: `sample_support.csv`.

| Group | Role | Country | Role postings | Location exclusions | Location-included | Missing skill lists | Usable | Distinct skills |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `da_us` | Data Analyst | United States | 196,050 | 8 | 62,444 | 9,833 | 52,611 | 214 |
| `da_in` | Data Analyst | India | 196,050 | 0 | 5,064 | 1,000 | 4,064 | 175 |
| `de_us` | Data Engineer | United States | 186,216 | 4 | 28,412 | 1,541 | 26,871 | 216 |
| `de_in` | Data Engineer | India | 186,216 | 0 | 17,178 | 1,026 | 16,152 | 206 |
| `ba_us` | Business Analyst | United States | 49,053 | 1 | 6,736 | 1,108 | 5,628 | 161 |
| `ba_in` | Business Analyst | India | 49,053 | 0 | 1,528 | 341 | 1,187 | 149 |

Every group clears the 30-usable-posting minimum. Missing skill lists are excluded from
the denominator, not counted as "no skill". Invalid and empty skill lists are 0 in every
group. All six usable counts match `results/06_sensitivity/support_counts.csv` and the
K=10 `n_usable` in `results/06_sensitivity/top_k_results.csv`.

## Findings

### 1. Role differences within a country are larger than country differences within a role

Source: `skill_frequency_top10.csv`, `skill_frequency_heatmap.png`.

The same skill separates the roles far more than the two countries do:

- **Excel** is common in both analyst roles and rare in Data Engineer postings:
  Data Analyst 48.0% US / 42.7% India, Business Analyst 51.1% / 44.5%,
  Data Engineer 6.1% / 4.8%.
- **Spark** is a Data Engineer skill in these samples: 34.1% US / 40.3% India,
  against 2.3% / 7.2% for Data Analyst and 1.8% / 4.3% for Business Analyst.
- **Tableau** is listed in about a third of analyst postings (Data Analyst 33.4% / 33.2%,
  Business Analyst 35.6% / 28.5%) but in 15.3% / 11.3% of Data Engineer postings.
- **Python** is 68.2% / 64.2% for Data Engineer but 22.9% / 26.5% for Business Analyst.

For a reader choosing between roles, role membership changes the expected skill mix more
than the country does in these six samples.

### 2. Country differences within a role are real but uneven, and a few skills are near-identical

Source: `us_india_differences.csv` (percentage-point difference = US − India).

The largest differences in each role:

| Role | Skill | US % | India % | Difference (pp) |
|---|---|---:|---:|---:|
| Data Analyst | python | 31.89 | 44.69 | −12.80 |
| Data Analyst | word | 13.60 | 6.25 | +7.35 |
| Data Analyst | azure | 4.92 | 10.70 | −5.78 |
| Data Engineer | snowflake | 24.17 | 17.22 | +6.95 |
| Data Engineer | aws | 44.96 | 38.55 | +6.41 |
| Data Engineer | spark | 34.12 | 40.27 | −6.15 |
| Business Analyst | tableau | 35.64 | 28.48 | +7.16 |
| Business Analyst | word | 14.48 | 7.33 | +7.15 |
| Business Analyst | excel | 51.14 | 44.48 | +6.66 |

The differences are not uniform across the board. Some skills are almost the same in both
samples: Tableau for Data Analyst (+0.14 pp), `r` for Data Analyst (+0.30 pp), `sql` for
Data Engineer (−0.94 pp) and `kafka` for Data Engineer (−0.30 pp). The US sample is not
uniformly "more" of anything.

These are differences between two samples of postings. They are not evidence that
employers in one country require or prefer a skill. Posting volume, employer mix,
industry mix and which boards the postings came from could all produce the same pattern.

### 3. Identical coverage ratings do not imply identical skill sets or recommendations

Source: `rating_overlap.csv`, `recommendations.csv`.

Four of the six country-level groups are rated **Good (60.0%)** at K=10: `da_us`, `da_in`, `ba_us`, `ba_in`.
They are not interchangeable:

- Shared top-10 skills across pairs of these four groups range from **7 to 9** of 10.
- Shared recommendations range from **2 to 4** of 5.
- The closest pair is `ba_us` and `da_us`: 9 of 10 top-10 skills shared and 4 of 5
  recommendations shared (both list `word`, `powerpoint`, `sas`; they differ on `sap`
  versus `sql server`).
- The least similar pair is `ba_in` and `ba_us`: 7 of 10 top-10 skills shared, the
  fewest of the four Good groups, and 2 of 5 recommendations shared. Several pairs share
  only 2 of 5 recommendations.

The rating measures how much of the top-10 overlaps the fixed profile. It does not
measure how similar two groups' skill mixes are. Two groups can share a rating and
still point a learner at different skills.

### 4. The two Low-rated Data Engineer groups are tied as the closest pair, and still differ

Source: `rating_overlap.csv`, `recommendations.csv`.

`de_us` and `de_in` are both rated **Low (20.0%)** at K=10. They share 9 of 10 top-10
skills and 4 of 5 recommendations (`aws`, `spark`, `azure`, `java`) — the same overlap
counts as `ba_us` and `da_us`. They differ on one top-10 skill: `databricks` in the
India sample versus `snowflake` in the US sample. They differ on one recommendation:
`hadoop` for the India sample (22.53%) versus `snowflake` for the US sample (24.17%).

A low rating here reflects the fixed profile, not an unusual sample. Both Data Engineer
samples are dominated by skills the profile does not list, so a profile built around
analyst tools scores low in both. The rating is a property of the profile–sample pair,
not a verdict on the sample.

### 5. Missing skill lists shrink the denominators unevenly

Source: `sample_support.csv`.

Postings with no skill list are excluded from every percentage. The excluded share
differs by group: 9,833 of 62,444 location-included US Data Analyst rows (15.7%) have no
skill list, against 341 of 1,528 India Business Analyst rows (22.3%). Every percentage in
this analysis is therefore "of postings that list at least one skill", not "of all
postings". Groups with larger missing shares have less certain percentages, and the
denominators (1,187 to 52,611) are not comparable in precision.

## What this analysis does not show

- It does not show that any listed skill is required, preferred or sufficient.
- It does not show that country causes a difference in skill demand.
- It does not predict hiring, salary or employability. Salary is out of scope in this
  project (`results/01_profile/salary_summary.csv`).
- It does not generalise the fixed profile's recommendations to other applicants. A
  different stated-skill set produces different recommendations by construction.
- It does not test whether the six groups differ statistically. The counts are
  descriptive; no significance test was run and none is implied.
- `sql` and `sql server` are separate canonical skills under the existing vocabulary,
  so a posting can contribute to both. That is the existing normalisation rule, not a
  choice made here.
