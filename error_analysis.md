# Error analysis

This is the complete record of the errors documented in `mistakes.md`. That file has
thirteen entries; the development note contains two separate issues, so fourteen items
are covered below. The two errors that matter most are explained in full in §1.1 and
§1.2; the remaining twelve each have their own row in §1.3.

The project separates three kinds of problem:

- **Implementation errors** — the code or the pipeline did the wrong thing.
- **Claim errors** — the prose asserted something the saved tables do not support.
- **Interpretation errors** — a proposed explanation was wrong before the analysis was
  finalised.

Each entry records where the problem occurred, what went wrong, how it was checked or discovered, what it
affected and how it was corrected. The discovery method is described in the entry; credit
is not assigned.

## 1. Complete record of documented errors

### 1.1 Alias frequencies double-counted postings

**Documented entry:** `mistakes.md` — “alias frequencies summed variant counts instead of
counting postings once”.

- **Where it occurred:** the first version of the alias summary produced by
  `src/03_build_skills.py`. The code added up each spelling variant's posting count for
  the eight approved alias groups.
- **What went wrong:** a posting that listed two variants of the same skill, such as
  `power bi` and `powerbi`, was counted twice. "How many postings list this skill?"
  became "how many variant occurrences are there?".
- **How it was discovered:** by comparing two counts, not by a crash. The variant sum was
  compared with the number of distinct postings containing any variant, and the
  difference was positive in six of the eight groups.
- **What it affected:** the alias summary table and the text derived from it. Combined
  frequencies were too high by 34 (`power bi`), 312 (`nosql`), 10 (`sql server`), 1
  (`ms access`), 3 (`hugging face`) and 1 (`asp.net core`). No score or rating changed,
  because the CLI counts canonical skills from per-posting sets, where each skill is
  already counted once.
- **How it was corrected:** count distinct postings containing any variant, keep the
  variant sum and overcount visible beside the corrected count, and add the verification
  identities `unique_postings + overcount == sum_variant_counts` and
  `overcount == postings_with_both_variants`. Checked by the `src/04_verify.py` identity.
- **Evidence:** `mistakes.md` entry “alias frequencies summed variant counts instead of
  counting postings once”; `results/02_aliases/alias_unique_counts.csv`;
  `src/04_verify.py`; `codebook.md` §3.3.

### 1.2 The “most similar pair” claim was false as a unique claim

**Documented entry:** `mistakes.md` — “same-score comparison called the Data Engineer
pair uniquely closest”.

- **Where it occurred:** the analysis draft (now `analysis.md`) §5 and
  `results/08_skill_frequency/findings.md` finding 4. The text called `de_us` and `de_in`
  “the most similar pair” among same-rating groups, and the draft said they differed
  “only on `snowflake` vs `hadoop`”.
- **What went wrong:** the pair is not unique. `ba_us` and `da_us` have the same overlap
  counts: 9 of 10 top-10 skills and 4 of 5 recommendations. The “only” also conflated
  two different differences: the top-10 sets differ on `databricks` (India) vs
  `snowflake` (US), while the recommendations differ on `hadoop` vs `snowflake`.
- **How it was checked / discovered:** a table audit compared every row of `rating_overlap.csv`
  and found the tied pair and the omitted top-10 difference.
- **What it affected:** one sentence in the analysis draft and the heading and first
  paragraph of finding 4. No count, score, rating or recommendation changed.
- **How it was corrected:** the text now describes the pair as tied with `ba_us` and
  `da_us`, and separates the top-10 difference (`databricks` vs `snowflake`) from the
  recommendation difference (`hadoop` vs `snowflake`). Checked against the two rows of
  `rating_overlap.csv`.
- **Evidence:** `mistakes.md` entry “same-score comparison called the Data Engineer pair
  uniquely closest”; `results/08_skill_frequency/rating_overlap.csv`;
  `results/08_skill_frequency/findings.md`; `analysis.md` §5.

### 1.3 Remaining documented errors

Each row below is one `mistakes.md` entry, except rows 7 and 8, which split the two
issues grouped in its development note.

| # | Documented entry | Where it occurred | What went wrong | How it was checked / discovered | What it affected | How it was corrected | Evidence |
|---|---|---|---|---|---|---|---|
| 1 | 2026-12-03 — check-table description said 20 distinct IDs; the file has 26 | the analysis draft (now `analysis.md`) §6; `handover/D_comparison_template.md` §6 and §8 | Described the fresh run as “26 rows / 20 distinct check IDs” and said `C05` repeated. `checks.csv` has 26 rows and 26 distinct IDs, because `C05` is split into seven sample-specific IDs. | A 2026-12-03 audit counted unique `check_id` values with `nunique()` | Metadata in the draft and D; the 26/26 pass result was unchanged | Both files now say 26 rows and 26 distinct IDs; `C05` is split seven ways; checked by re-reading `checks.csv`: 26 unique IDs. | `results/07_agent_led/checks.csv`; `mistakes.md` |
| 2 | 2026-12-03 — country-selection rule cited to the wrong plan section | the analysis draft (now `analysis.md`) §2 | Cited `plan.md` §Approved design; the rule is in §Agent choices made without asking | A 2026-12-03 audit searched `plan.md` for the rule | One cross-reference; no data affected | Citation corrected to §Agent choices made without asking; checked by opening §Agent choices and finding the rule there. | `plan.md` line 302; `mistakes.md` |
| 3 | 2026-12-03 — K explanation generalised “the profile's skills sit in the head” to all samples | the analysis draft (now `analysis.md`) §6 | The sentence was true for the Data Analyst and Business Analyst samples but false for the Data Engineer samples, where only `sql` and `python` are in the top 10 | A 2026-12-03 audit compared the profile with each group's top 10 | One explanatory sentence; no numbers affected | Qualified to the analyst/BA samples; Data Engineer case described as denominator growth with a flat or near-flat matched count; checked against both Data Engineer top-10 lists. | `results/08_skill_frequency/skill_frequency_top10.csv`; `results/06_sensitivity/top_k_results.csv`; `mistakes.md` |
| 4 | Date not documented — first-draft claim put Power BI in every analyst top five | First draft of `results/07_agent_led/interpretation.md` | Said `sql`, `excel`, `python`, `tableau` and `power bi` occupy the first five positions in every analyst sample. False for New York, where `r` is fifth (575) and `power bi` sixth (464). **Distinct from row 9.** | The fresh run's first draft was compared with the stored ranking; New York showed `r` fifth and `power bi` sixth | One false sentence; no score changed | Interpretation now lists, per sample, which stated skill enters at each K; checked against `example_ny` K=5: `r` 575, `power bi` 464. | `results/07_agent_led/interpretation.md`; `results/07_agent_led/top_k_results.csv`; `results/05_example/example_run.txt`; `handover/D_comparison_template.md` §9 |
| 5 | Date not documented — chart crash after the first agent-led run left three CSVs and no figure | First execution of `src/07_agent_led_topk.py` | Matplotlib rejected the `colour` keyword: `AttributeError: Line2D.set() got an unexpected keyword argument 'colour'`. The run exited non-zero after three CSVs and before the chart. | The script raised the traceback and exited non-zero | Three CSV files existed, the chart did not; no table value was wrong; the rerun overwrote the CSVs | Renamed the keyword and palette variable and reran from the start; checked by the successful rerun: chart written, 26/26 checks. | `logs/runs/2026-12-02_agent_led_topk.md` error 1; `mistakes.md` |
| 6 | Date not documented — load line printed “dropped -785,640” | Early console output in `src/07_agent_led_topk.py` | The load line printed `0 -> 785,640 (dropped -785,640)`, which reads as though rows were removed | Reviewing the run's own output showed the negative drop | Console output only; no data, table or score changed | Load line now prints the row count and reason without a negative “dropped” value; checked by the rerun's clean load line. | `logs/runs/2026-12-02_agent_led_topk.md` error 5; `mistakes.md` |
| 7 | Development note — overlapping chart labels | First successful chart in `src/07_agent_led_topk.py` | Every sample was labelled at every K; identical scores made labels overlap and one was clipped at the right edge | Inspecting the rendered chart showed the overlap and clipping | Chart readability only | One label per distinct score; band labels inside the axes; y range extended to 112; linestyles and markers varied; chart states that overlapping lines mean identical scores; checked by re-inspecting the rendered chart. | `logs/runs/2026-12-02_agent_led_topk.md` error 2; `results/07_agent_led/top_k_comparison.png`; `mistakes.md` |
| 8 | Development note — unused placeholder loop | Early draft of the remote-exclusion check in `src/07_agent_led_topk.py` | The check contained a placeholder loop that did nothing | Code review found the loop did not feed any assertion | Code clarity; no result changed | Replaced with a direct count of unspecified/remote rows inside each usable sample; checked by C17 passing after the change. | `logs/runs/2026-12-02_agent_led_topk.md` error 4; `results/07_agent_led/checks.csv` (C17); `mistakes.md` |
| 9 | 2026-12-02 — interpretation claimed two top-five sets were identical | `results/06_sensitivity/interpretation.md` and the analysis draft | Said the New York and US country-level Data Analyst top-five sets were “the same set in a different order”. They differ by one skill: New York has `r`, the US has `power bi`. **Distinct from row 4.** | A documentation re-audit compared `selected_skills` and found the sets different | One false sentence; both samples still score 5/5 | Both files state that the sets differ by one skill, with both sets named; checked against `selected_skills` for both samples. | `results/06_sensitivity/top_k_results.csv`; `results/05_example/example_run.txt`; `mistakes.md` |
| 10 | 2026-12-02 — chart panels included the New York example rows | `src/06_sensitivity.py` | Role–country panels filtered by role only, so the New York example (also `Data Analyst`) entered the Data Analyst panel and produced six rows for three x positions | The first execution raised `ValueError: shape mismatch` and exited non-zero | Top-K tables and checks were written; the directory briefly held tables without a chart; no table value was wrong | Panels select country-level rows only (`city == ""`) and assert one row per K; checked by the rerun: 9/9 checks and the chart written. | `logs/runs/2026-12-02_sensitivity_topk.md`; `src/06_sensitivity.py`; `mistakes.md` |
| 11 | Date not recorded precisely — location-consistency heuristic overmatched non-US suffixes | First version of `src/02_profile_raw.py` | Treated any `, XX` suffix as a US state code, so `UK` and Canadian province codes matched | The output showed United Kingdom at 76.04% “US state pattern”, which is implausible | First version of `results/01_profile/country_location_consistency.csv`; no documented number used it | Replaced with an explicit 50-state + DC allowlist; checked by the rerun: UK 0.0%, US 83.53%, Sudan 66.2%. | `results/01_profile/country_location_consistency.csv`; `logs/runs/2026-12-01_setup.md`; `mistakes.md` |
| 12 | Date unknown — files written to a duplicate project folder | First setup writes | Files were written to `career_agent` instead of `career_agent ` (trailing space) | A `uv run` path error and `ls` showed two near-identical folders | No project data affected | Files moved into the real folder; quoted paths; empty duplicate removed; checked by listing the tree after the move. | `mistakes.md` (the setup run log does not record this incident) |

## 2. Interpretation notes (not `mistakes.md` entries)

These were corrections to the proposed interpretation before implementation. They are
not logged as mistakes because they were design corrections, not code or data faults.
They are recorded in `plan.md` §Decisions log and
`logs/runs/2026-12-02_sensitivity_topk.md`.

| What was proposed | Why it was wrong | What was required |
|---|---|---|
| Treated “no ties at the K boundary” as a condition the script had to satisfy | A tie is an observed property of the data, not a software failure | Record the tie, apply the alphabetical tie-break, keep the row, continue |
| Described 2/10 = 20.0 and 3/15 = 20.0 as “non-monotonic coverage” | Equal percentages with different matched counts do not show non-monotonicity; they show the percentage is lossy | Describe only the increases, decreases or unchanged scores actually observed |
| Attributed the 8-posting boundary gap to the New York sample | The 8-posting gap is in the US country-level Data Analyst sample (52,611); the New York K=5 gap is 111 | Attribute each gap to the correct sample |
| Framed the analysis as if the results had not been seen before the design | Results had been previewed in a read-only inspection | Record the previews; do not call it preregistered or unseen |
| Described the automated checks as verification | Reusing `common.rate` checks the implementation against itself | Call them internal verification; keep independent verification separate |

## 3. Verification: what the checks establish

- `src/04_verify.py`: 55/55 internal checks. They cover alias behaviour, score
  invariance, distinct skills, empty profiles, exclusions, rating boundaries,
  unsupported inputs, exact city matching and the raw hash.
- `src/06_sensitivity.py`: 9/9 checks. They cover the example reproduction, the
  denominator rule, sample constancy, ratings, recommendation constancy, tie handling
  and the raw hash.
- `results/07_agent_led/checks.csv`: 26/26 checks, including posting-ID signatures and
  a direct count of remote rows inside each usable sample.
- The raw file hash is unchanged:
  `635241ed09ccee18bdae1f83b45f26d6759e0aa2513c529f6190e9054062436c`.

None of these establishes that the filters, the location rules or the parser are
correct. They establish that the published numbers follow from the stored counts and
that the two runs use the same rules on the same cleaned input.

One limitation is specific to interpreting the score. The checks confirm that the
calculation follows the equal-weight rule, where every skill in the top K contributes the
same amount. They cannot confirm that those equal weights reflect employer priorities.
The dataset does not say which skills are essential or how much weight employers give
each one. A profile that covers mostly lower-priority skills can therefore produce a
score that overstates the match, while one that covers the skills employers value most
can produce a score that understates it. This is a limitation of interpretation, not a
calculation error.

## 4. What remains

- The location labels are classifications, not verified ground truth. The `Sudan` label
  is the documented example: 66.2% of its 21,781 raw rows end in a US state code or DC.
- Potential duplicates are flagged, not removed: 4 to 38 per sample.
- Minimum-sample, uncertain-location, remote-pool and multi-profile sensitivity are
  outstanding.
- The dataset licence is unverified.
- The model-call record is incomplete; see
  `logs/model_calls/2026-12-01_opencode_development.md`.
