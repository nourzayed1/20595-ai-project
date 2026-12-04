# Top-K sensitivity — agent-led run

Produced by `src/07_agent_led_topk.py`. It reuses the frozen rules in
`src/common.py` and the cleaned posting table `data/derived/postings_clean.csv`
(produced by `src/03_build_skills.py`). It does not read or overwrite the guided
outputs in `results/06_sensitivity/`.

## Question and design

For the fixed profile `sql, python, tableau, power bi, excel, r`, how do the
coverage score and rating change when K is 5, 10 and 15, with the posting sample
held fixed?

- The seven samples are fixed in advance: `example_ny`, `da_us`, `da_in`,
  `de_us`, `de_in`, `ba_us`, `ba_in`.
- Remote/unspecified postings are excluded (`include_remote=False`).
- The minimum is 30 usable postings. All seven samples clear it, so every cell
  below has a score.
- The denominator is `min(K, distinct skills)`, never a padded K.
- The score is `100 × matched / denominator`. Ratings use the unrounded score
  with the codebook bands (80/60/40).

## Results

| Sample | Role | Country | City | n usable | K=5 | K=10 | K=15 |
|---|---|---|---|---:|---|---|---|
| `example_ny` | Data Analyst | United States | New York | 2,722 | 100.0% (Exceptional) | 60.0% (Good) | 40.0% (Moderate) |
| `da_us` | Data Analyst | United States | — | 52,611 | 100.0% (Exceptional) | 60.0% (Good) | 40.0% (Moderate) |
| `da_in` | Data Analyst | India | — | 4,064 | 100.0% (Exceptional) | 60.0% (Good) | 40.0% (Moderate) |
| `de_us` | Data Engineer | United States | — | 26,871 | 40.0% (Moderate) | 20.0% (Low) | 20.0% (Low) |
| `de_in` | Data Engineer | India | — | 16,152 | 40.0% (Moderate) | 20.0% (Low) | 13.3% (Low) |
| `ba_us` | Business Analyst | United States | — | 5,628 | 100.0% (Exceptional) | 60.0% (Good) | 40.0% (Moderate) |
| `ba_in` | Business Analyst | India | — | 1,187 | 100.0% (Exceptional) | 60.0% (Good) | 40.0% (Moderate) |

Matched count and denominator:

| Sample | K=5 matched/denominator | K=10 matched/denominator | K=15 matched/denominator |
|---|---|---|---|
| `example_ny` | 5/5 | 6/10 | 6/15 |
| `da_us` | 5/5 | 6/10 | 6/15 |
| `da_in` | 5/5 | 6/10 | 6/15 |
| `de_us` | 2/5 | 2/10 | 3/15 |
| `de_in` | 2/5 | 2/10 | 2/15 |
| `ba_us` | 5/5 | 6/10 | 6/15 |
| `ba_in` | 5/5 | 6/10 | 6/15 |

## What changed and why

The denominator grows from 5 to 10 to 15 in every sample, because every sample
has at least 15 distinct skills (the smallest is 149). That is mechanical: a
larger K compares the profile with more of the role's frequently listed skills.

The matched count changes only when a stated skill enters the top-K set. The
per-sample detail is:
- `example_ny`: K=5 matches 5 (sql, excel, python, tableau, r); K=10 adds power bi (matched 6); K=15 adds no stated skill (matched 6).
- `da_us`: K=5 matches 5 (sql, excel, tableau, python, power bi); K=10 adds r (matched 6); K=15 adds no stated skill (matched 6).
- `da_in`: K=5 matches 5 (sql, python, excel, tableau, power bi); K=10 adds r (matched 6); K=15 adds no stated skill (matched 6).
- `de_us`: K=5 matches 2 (sql, python); K=10 adds no stated skill (matched 2); K=15 adds tableau (matched 3).
- `de_in`: K=5 matches 2 (sql, python); K=10 adds no stated skill (matched 2); K=15 adds no stated skill (matched 2).
- `ba_us`: K=5 matches 5 (sql, excel, tableau, power bi, python); K=10 adds r (matched 6); K=15 adds no stated skill (matched 6).
- `ba_in`: K=5 matches 5 (sql, excel, tableau, python, power bi); K=10 adds r (matched 6); K=15 adds no stated skill (matched 6).

In the analyst and business-analyst samples the K=5 set already contains five
stated skills, so the score is 100.0%. At K=10 either `r` or `power bi` enters,
giving 6/10 = 60.0%. At K=15 no further stated skill enters, so 6/15 = 40.0%.
In the Data Engineer samples only `sql` and `python` are stated among the top
five, so K=5 gives 2/5 = 40.0%. At K=10 no further stated skill enters (20.0%).
At K=15 `tableau` enters the US sample and raises it to 3/15 = 20.0%, while the
India sample stays at 2/15 = 13.3%. These are low scores because most of the
listed engineering skills (`aws`, `spark`, `azure`, `java`, `snowflake`,
`hadoop`, `kafka`, `scala`) are not stated in this profile.

Ratings that changed:
- `example_ny`: Exceptional → Good → Moderate
- `da_us`: Exceptional → Good → Moderate
- `da_in`: Exceptional → Good → Moderate
- `de_us`: Moderate → Low → Low
- `de_in`: Moderate → Low → Low
- `ba_us`: Exceptional → Good → Moderate
- `ba_in`: Exceptional → Good → Moderate

No rating increased as K rose. The pattern is a falling or flat rating because
the denominator grows while the matched count grows slowly or not at all.

## Boundary observations

No K-boundary tie occurred in any of the 21 rows: the K-th and (K+1)-th skills always had different posting counts. The alphabetical tie-break was therefore not needed, but it is applied by `src/common.py` and its logic was checked (`checks.csv`, C19).

The three smallest K-boundary gaps in this run were:

- `de_us` at K=15: sql server (3,580) vs airflow (3,577), gap 0.01 pp
- `da_us` at K=5: power bi (10,669) vs r (10,661), gap 0.02 pp
- `da_in` at K=15: snowflake (219) vs sql server (217), gap 0.05 pp

A small gap means the composition of the compared set is sensitive to a few
postings, even though the rule itself is deterministic. It does not mean the
score is wrong; it means the K-th and (K+1)-th skills are close in frequency.

## Agreement with the guided run and prior values

The analyst and business-analyst samples reproduce the `100.0 / 60.0 / 40.0`
pattern at K = 5 / 10 / 15 that is stated in `codebook.md` section 6. This is an
independent execution of the same rules on the same cleaned table, using the same
shared `src/common.py` scoring code. It is **not** independent validation of that
shared code. The New York usable count calculated in this run is
2,722; `plan.md` mentions a 2,722-posting example run, which
agrees with the count computed here.

## Limitations

- **K is a reporting choice, not a property of the person.** The same profile is
  Exceptional at K=5 in the analyst samples and Moderate at K=15. Any score must
  be reported with its K.
- **Shared code and shared input.** `src/common.py` and
  `data/derived/postings_clean.csv` are reused. Agreement with the guided run is
  expected and is not independent validation.
- **Descriptive only.** The scores describe technical skill coverage in this
  dataset's 2023 postings. They are not hiring probabilities, qualification
  evidence or causal estimates.
- **"Not stated" does not mean the skill is absent.** An unstated skill may be
  present but not entered in the profile, and a skill outside the top K may still
  be listed in the sample.
- **30 postings is a chosen minimum**, not a guarantee of representativeness.
- **Location classification is rule-based**, not verification. Some postings are
  excluded or retained imperfectly, and country labels can be wrong.
- **Missing skill lists** (14.9% of raw rows) are excluded; if missingness is
  related to the skills themselves, the shares are biased.
- **Alias undercounting** remains possible for variants that were not approved
  for merging (`mongo`/`mongodb`, `node`/`node.js`, and others).
- **One profile only.** These results do not generalise to other profiles, and no
  additional sensitivity analysis (sample size, duplicates, remote pool,
  uncertain locations, multi-profile) was added in this run.
