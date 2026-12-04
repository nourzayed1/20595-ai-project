# mistakes.md — Error log

Record only errors that actually happened and were observed. Do not add hypothetical
or illustrative entries. An empty log is a valid state.

**Source-data problems are not agent mistakes.** They are documented in
`data/README.md`: the Sudan country-label mismatch, missing skill lists, salary
missingness, duplicate postings, spelling variants and ambiguous tokens.

## Entry template

### YYYY-MM-DD — short title

- **What happened:**
- **How it was detected:**
- **Consequence:**
- **Correction:**
- **Prevention:**

## Log

### 2026-12-03 — same-score comparison called the Data Engineer pair uniquely closest

- **What happened:** `drafts/analysis_draft.md` §5 and
  `results/08_skill_frequency/findings.md` finding 4 called `de_us` and `de_in` “the
  most similar pair” among groups with the same rating. They are not unique:
  `rating_overlap.csv` shows `ba_us` and `da_us` tied at 9 of 10 shared top-10 skills and
  4 of 5 shared recommendations. The draft sentence also said the Data Engineer pair
  differed “only on `snowflake` (US) vs `hadoop` (India)”. That is true of the
  recommendations, but their top-10 sets differ on `databricks` (India) vs `snowflake`
  (US).
- **How it was detected:** the 2026-12-03 audit compared all seven rows of
  `rating_overlap.csv` instead of checking only the Low pair.
- **Evidence:** `results/08_skill_frequency/rating_overlap.csv` — row (`ba_us`, `da_us`):
  shared top-10 9, shared recommendations 4; row (`de_in`, `de_us`): shared top-10 9,
  shared recommendations 4, `top10_only_a=databricks`, `top10_only_b=snowflake`,
  `recs_only_a=hadoop`, `recs_only_b=snowflake`.
- **Consequence:** one misleading sentence in the analysis draft and the same claim in
  `findings.md`. No count, score, rating or recommendation changed. “Most similar” is
  false as a unique claim; “tied with `ba_us`/`da_us`” is correct.
- **Correction:** applied on 2026-12-03 in `drafts/analysis_draft.md` §5 and
  `results/08_skill_frequency/findings.md` finding 4. The pair is now described as tied
  with `ba_us`/`da_us`; the top-10 difference (`databricks` India vs `snowflake` US) is
  stated separately from the recommendation difference (`hadoop` India vs `snowflake`
  US).
- **Prevention / practical check:** before calling a pair “most similar”, rank every
  same-rating pair and check for ties. Report top-10 differences and recommendation
  differences separately.
- **Detected by:** OpenCode, 2026-12-03 audit.
- **Related entry:** “interpretation claimed two top-five sets were identical” — same
  lesson that a shared score does not imply shared composition.
- **Corrected:** yes (2026-12-03).

### 2026-12-03 — check-table description said 20 distinct IDs; the file has 26

- **What happened:** `drafts/analysis_draft.md` §6 and
  `handover/D_comparison_template.md` §6 and §8 said the fresh run had “26 rows / 20
  distinct check IDs” and that `C05` appears seven times. `results/07_agent_led/checks.csv`
  has **26 distinct** `check_id` values: `C01`–`C04`, seven sample-specific `C05` IDs
  (`C05-example_ny` through `C05-ba_in`) and `C06`–`C20`.
- **How it was detected:** the 2026-12-03 audit counted unique `check_id` values with
  `nunique()` rather than inferring the ID count from the row count.
- **Evidence:** `results/07_agent_led/checks.csv` — 26 rows and 26 unique `check_id`
  values.
- **Consequence:** wrong metadata in the draft and in Handover D. The 26/26 pass result
  is unchanged, and no score, denominator or sample count is affected.
- **Correction:** applied on 2026-12-03 in `drafts/analysis_draft.md` §6 and
  `handover/D_comparison_template.md` §6 and §8: both now say 26 rows and 26 distinct
  IDs, with `C05` split into seven sample-specific checks.
- **Prevention / practical check:** count identifiers with `nunique()`. Never infer the
  number of distinct checks from the number of rows, or the reverse.
- **Detected by:** OpenCode, 2026-12-03 audit.
- **Corrected:** yes (2026-12-03).

### 2026-12-03 — country-selection rule cited to the wrong plan section

- **What happened:** `drafts/analysis_draft.md` §2 said the two countries were selected
  by the rule stated in `plan.md` §Approved design. The rule is in `plan.md` §Agent
  choices made without asking, in the row beginning “Selected comparison countries by
  ‘two largest labels where all three roles clear 30 and the label is not flagged’”.
- **How it was detected:** the 2026-12-03 audit searched `plan.md` for the selection rule.
  §Approved design covers roles, location, user input, cleaning, score, rating,
  recommendations and interpretation; it does not contain the country-selection rule.
- **Evidence:** `plan.md` line 302 (the agent-choices table); the §Approved design
  headings.
- **Consequence:** one wrong cross-reference in the draft. No count, score or conclusion
  is affected.
- **Correction:** applied on 2026-12-03 in `drafts/analysis_draft.md` §2: the rule is now
  cited to `plan.md` §Agent choices made without asking.
- **Prevention / practical check:** open the cited section and confirm the rule is there
  before citing it.
- **Detected by:** OpenCode, 2026-12-03 audit.
- **Corrected:** yes (2026-12-03).

### 2026-12-03 — K explanation generalised “the profile's skills sit in the head” to all samples

- **What happened:** `drafts/analysis_draft.md` §6 said “The profile's skills sit in the
  head of the distribution, so adding tail skills dilutes coverage.” That is true for the
  Data Analyst and Business Analyst samples, where all six stated skills are in the top
  10. It is not true for the Data Engineer samples: only `sql` and `python` are in their
  top 10, `tableau` enters at K=15 for `de_us`, and `r`, `excel` and `power bi` are
  outside. The dilution there comes from the denominator growing while the matched count
  stays at 2, or rises to 3 once for `de_us`.
- **How it was detected:** the 2026-12-03 audit compared the six profile skills with each
  group's top-10 list at K=10.
- **Evidence:** `results/08_skill_frequency/skill_frequency_top10.csv` (`de_us` and
  `de_in` contain `sql` and `python` only; `tableau`, `r`, `excel` and `power bi` are
  absent); `results/06_sensitivity/top_k_results.csv` (matched counts and K rows).
- **Consequence:** one explanatory sentence overgeneralises the mechanism. No count,
  score or rating is affected.
- **Correction:** applied on 2026-12-03 in `drafts/analysis_draft.md` §6. The sentence now
  restricts the head-of-distribution explanation to the Data Analyst and Business Analyst
  samples and describes the Data Engineer case as denominator growth with a flat or
  near-flat matched count.
- **Prevention / practical check:** when explaining a mechanism, test it against every
  group, not only the groups where it is most visible.
- **Detected by:** OpenCode, 2026-12-03 audit.
- **Corrected:** yes (2026-12-03).

### Date not documented — first-draft claim put Power BI in every analyst top five

- **What happened:** the first draft of `results/07_agent_led/interpretation.md` said the
  five skills `sql`, `excel`, `python`, `tableau` and `power bi` occupy the first five
  positions in every analyst sample. That is false for the New York example. At K=5 the
  saved ranking is `sql`, `excel`, `python`, `tableau`, `r`; `power bi` is sixth. The
  claim was true for the US country-level Data Analyst sample (`sql`, `excel`, `tableau`,
  `python`, `power bi`) and false for New York, so it was an over-generalisation from one
  sample to all analyst samples.
- **How it was detected:** the fresh-session run log records it as an inaccurate
  first-draft sentence caught and corrected before the final run. The author's answer in
  `handover/D_comparison_template.md` §9 states that OpenCode caught and corrected it.
  The run log does not name a separate reviewer. The saved ranking confirms the error:
  `results/07_agent_led/top_k_results.csv` (`example_ny`, K=5, `selected_skills`) matches
  `results/05_example/example_run.txt`, where `r` is fifth (575 postings) and `power bi`
  sixth (464).
- **Consequence:** one false sentence in the agent-led draft interpretation. No count,
  score, rating or denominator changed. New York still scores 5/5 = 100.0% at K=5,
  because both `r` and `power bi` are stated; the error was in the description of which
  skills occupy the cut, not in the arithmetic.
- **Correction:** the interpretation now lists, per sample, which stated skill enters at
  each K, generated from the results table. For `example_ny` it records `power bi`
  entering at K=10, not appearing in the top five.
- **Prevention / practical check:** never write a membership claim about the top five
  from memory or from a shared score. Pull the stored `selected_skills` for each sample
  and K, assert the sets, and generate the sentence from that comparison.
- **Evidence:** `logs/runs/2026-12-02_agent_led_topk.md` (error 3);
  `results/07_agent_led/interpretation.md`; `results/07_agent_led/top_k_results.csv`;
  `results/05_example/example_run.txt`; `handover/D_comparison_template.md` §9.
- **Detected by:** OpenCode in the fresh session, per the author's Handover D answer; the
  run log records the correction but not a separate detector.
- **Relationship to the existing entry:** this is **separate** from the guided-run error
  “interpretation claimed two top-five sets were identical”. That entry was a false
  comparison between New York and the US country-level sample. This one was a false
  generalisation to every analyst sample in a different run and document. Both were
  wrong for the same reason — New York's fifth skill is `r`, not `power bi` — but they
  are different claims detected at different times. The entries are linked.
- **Date and evidence provenance:** the run log records no execution date. Its file name
  says 2026-12-02, while the output files are timestamped 2026-12-03
  (`handover/D_comparison_template.md` §1). The date is therefore **not documented** and
  is not asserted here.

### Date not documented — chart crash after the first agent-led run left three CSVs and no figure

- **What happened:** the first execution of `src/07_agent_led_topk.py` wrote the three CSV
  outputs and then failed at the chart with
  `AttributeError: Line2D.set() got an unexpected keyword argument 'colour'`. The cause
  was the British spelling of the Matplotlib `color` keyword. The run ended without the
  comparison figure.
- **How it was detected:** the script raised the error and exited non-zero; the session
  read the traceback and identified the keyword.
- **Consequence:** the run was incomplete: three CSV files existed but the chart did not,
  and the analysis could not be called finished. No value in the written tables was
  wrong. The partial CSVs were overwritten by the next run, so no stale output remains.
- **Correction:** renamed the keyword and the local palette variable, then reran the
  script from the start rather than only regenerating the chart.
- **Successful rerun established:** every required output exists, including
  `top_k_comparison.png`; 21 result rows and 26/26 checks; the raw hash is unchanged. The
  run log records exit 0 with no warnings or tracebacks. No score, rating, denominator or
  sample count changed.
- **Prevention / practical check:** treat a non-zero exit code, or a missing declared
  output, as failure even when earlier files exist. Check the exit code and the full
  output list after every run, and do not report a run as complete until the figure is
  written.
- **Evidence:** `logs/runs/2026-12-02_agent_led_topk.md` (error 1);
  `handover/D_comparison_template.md` §8 divergence 5.
- **Detected by:** the executing session, from the script's own traceback.
- **Date and evidence provenance:** not documented in the run log, for the reason given
  in the entry above.

### Date not documented — load line printed “dropped -785,640”

- **What happened:** an early print for the load step showed
  `0 -> 785,640 (dropped -785,640)`. The negative “dropped” value reads as though rows
  were removed, when the table had simply been loaded.
- **How it was detected:** during review of the run's own console output. The run log
  does not say who or what caught it.
- **Consequence:** the message was misleading about the first step of the pipeline. It
  affected console output only; no data, table or score was changed. The misleading line
  appears in the run log as a description of the old output, not in the final run.
- **Correction:** the load line now prints the row count and the reason without a negative
  “dropped” value.
- **Successful rerun established:** a clean load line and the same 785,640 rows; no
  filtering behaviour changed.
- **Prevention / practical check:** print “loaded N rows; no rows dropped” for a load
  step, or compute drops only after a filter that actually drops rows. Read the first few
  lines of every run log and check that every count has the right sign.
- **Evidence:** `logs/runs/2026-12-02_agent_led_topk.md` (error 5).
- **Detected by:** the session, reviewing its own output; the log does not name a
  separate detector.
- **Date and evidence provenance:** not documented in the run log, for the reason given
  in the first entry above.

### Development note — overlapping chart labels and an unused placeholder loop

Two smaller development issues are grouped here because neither changed a result and the
run log records them briefly.

- **Overlapping chart labels.** The first successful chart annotated every sample at every
  K. Several samples have identical scores, so labels overlapped and one was clipped at
  the right edge. Fixed by using one label per distinct score, moving band labels inside
  the axes, extending the y range to 112 and varying linestyles and markers. The chart
  now states that overlapping lines mean identical scores. It affected readability only.
- **Unused placeholder loop.** An early draft of the remote-exclusion check contained a
  placeholder loop that did nothing. It was replaced with a direct count of
  unspecified/remote rows inside each usable sample. The check still passes (C17). It
  affected code clarity, not results.

**Evidence:** `logs/runs/2026-12-02_agent_led_topk.md` (errors 2 and 4);
`results/07_agent_led/checks.csv` (C17);
`handover/D_comparison_template.md` §8 divergence 5. **Practical check:** assert one
label per distinct plotted value, and require every loop to contribute to an assertion or
be deleted. **Detected by:** the session, on inspecting the chart and during code review;
the log does not name a separate detector. **Date:** not documented, as above.

### 2026-12-02 — interpretation claimed two top-five sets were identical

- **What happened:** in `results/06_sensitivity/interpretation.md` I wrote that the New
  York and US country-level Data Analyst samples had "the top five ... the same set in
  a different order". They do not. At K=5 the New York sample selects
  `sql|excel|python|tableau|r`; the US country-level sample selects
  `sql|excel|tableau|python|power bi`. The sets differ by one skill: `r` versus
  `power bi`.
- **How it was detected:** during the documentation re-audit I compared the
  `selected_skills` values for the two rows in
  `results/06_sensitivity/top_k_results.csv` instead of relying on the shared 100.0
  score. The comparison failed.
- **Consequence:** one false sentence in `results/06_sensitivity/interpretation.md`
  and in `drafts/analysis_draft.md`. No count, score or rating was affected: both
  skills are stated, so both samples still score 5/5. The error was in the explanation
  of composition, not in the arithmetic.
- **Correction:** both files now state that the top five differ by one skill, with the
  two selected sets named.
- **Prevention:** when claiming two sets are the same, compare the stored sets, not the
  scores. A shared score does not imply a shared composition.
- **Related entry:** the same New York ranking fact was separately misstated in the
  fresh-session draft (see “first-draft claim put Power BI in every analyst top five”
  above). That was a different run, document and sentence, not a recurrence of this one.

### 2026-12-02 — chart panels included the New York example rows

- **What happened:** in `src/06_sensitivity.py`, the role–country panels of the
  comparison chart filtered the results table by role only. The New York example also
  has role `Data Analyst`, so the Data Analyst panel received six rows (three example,
  three country-level) against three x positions.
- **How it was detected:** the first execution raised
  `ValueError: shape mismatch: objects cannot be broadcast to a single shape` and the
  script exited non-zero. The traceback pointed at `ax.bar` in `make_chart`.
- **Consequence:** `top_k_results.csv` and `checks.csv` had already been written before
  the crash, so `results/06_sensitivity/` briefly contained tables without the chart.
  No value in those tables was wrong and the CSV was regenerated on the rerun. The
  analysis was not marked complete until the successful rerun.
- **Correction:** panels B–D now select country-level rows only
  (`city == ""`), and the plotting loop raises a clear error if a series does not have
  exactly one row per K. Rerun completed with 9/9 checks and the figure written.
- **Prevention:** assert the expected number of rows per plotted series before calling
  `bar`, and keep figure generation after the data and check outputs so a plotting fault
  cannot leave silently truncated results.

### 2026-12-01 — alias frequencies summed variant counts instead of counting postings once

- **What happened:** the first way I combined spelling variants for the eight approved
  alias groups added up each variant's posting count. A posting that listed both
  variants of the same skill (for example `power bi` and `powerbi`) was therefore
  counted twice in the combined frequency.
- **How it was detected:** comparing the variant sum with the number of distinct
  postings containing any variant showed a positive difference for six of the eight
  groups. `results/02_aliases/alias_unique_counts.csv` now reports both columns side
  by side, and `src/04_verify.py` checks that
  `unique_postings + overcount == sum_variant_counts` and that
  `overcount == postings_with_both_variants`.
- **Consequence:** combined alias frequencies were too high by the overcount:

  | Canonical | Original (variant sum) | Corrected (unique postings) | Overcount |
  |---|---|---|---|
  | `power bi` | 98,311 | 98,277 | 34 |
  | `nosql` | 47,909 | 47,597 | 312 |
  | `sql server` | 40,222 | 40,212 | 10 |
  | `ms access` | 2,879 | 2,878 | 1 |
  | `visual basic` | 2,216 | 2,216 | 0 |
  | `hugging face` | 987 | 984 | 3 |
  | `ruby on rails` | 617 | 617 | 0 |
  | `asp.net core` | 187 | 186 | 1 |

  No score or rating was affected: the CLI builds its frequencies from the normalised
  per-posting skill sets, where each canonical skill is already counted once per
  posting. The error was confined to the alias summary table and the text derived from
  it. The corrected counts are the ones in `codebook.md` section 3.3.
- **Correction:** count distinct postings containing any variant, and report the
  variant sum and overcount next to it instead of replacing it. `src/03_build_skills.py`
  now writes `unique_postings`, `sum_variant_counts`, `postings_with_both_variants` and
  `overcount`.
- **Prevention:** for any "how many postings have X" figure, count postings, not
  occurrences. Keep the discarded number visible so the size of the error stays
  auditable, and add a verification check for the identity above.
- **Evidence provenance:** detected and corrected on 2026-12-01 in this session. The
  "original" values are the variant sums in
  `results/02_aliases/alias_unique_counts.csv`; no separate earlier table was published,
  so the sums in that file are the only surviving record of the wrong arithmetic.

### Date not recorded precisely — location-consistency heuristic overmatched non-US suffixes

- **What happened:** the first version of the country/location consistency check used a
  generic `, XX` suffix and treated any two-letter match as a US state suffix.
- **How it was detected:** the output showed United Kingdom at 76.04% "US state
  pattern", which is implausible. Inspection showed `UK` and Canadian province codes
  were being matched.
- **Consequence:** the first version of
  `results/01_profile/country_location_consistency.csv` misclassified UK and Canadian
  suffixes. No other output used that column, and no documented number was based on the
  first version.
- **Correction:** replaced the generic pattern with an explicit 50-state + DC list and
  re-ran `src/02_profile_raw.py`. Current values: United Kingdom 0.0%, United States
  83.53%, Sudan 66.2%.
- **Prevention:** use explicit allowlists for codes, test against known cases, and log
  revisions.
- **Date and evidence provenance:** the existing setup log
  (`logs/runs/2026-12-01_setup.md`) covers the setup window 2026-11-25 to 2026-12-01 and
  records that the check was revised and re-run, but it does not record the exact date
  of the revision. The script modification time (2026-11-25 15:58) is consistent with
  that window but is not proof of the exact date. The explanation of why the regex was
  wrong is a later explanation, not a log entry.

### Date unknown — files written to a duplicate project folder

- **What happened:** the editor wrote `.gitignore` and the first two scripts to
  `/Users/nourzayed/Downloads/career_agent` instead of the actual project folder
  `/Users/nourzayed/Downloads/career_agent ` (trailing space).
- **How it was detected:** `uv run` failed with a path error, and `ls` showed two
  near-identical folders.
- **Consequence:** none to project data. The files were moved into the real project
  folder and the empty duplicate was removed. No raw data was touched.
- **Correction:** moved the files with quoted paths, verified the tree, and continued
  from the correct folder.
- **Prevention:** quote paths, check `pwd` before writing, and consider renaming the
  folder to remove the trailing space.
- **Date and evidence provenance:** the date is unknown. This incident is **not**
  recorded in the setup run log; the evidence is the setup session record. It is
  included here with that limitation rather than assigning an invented date.
