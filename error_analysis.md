# Error analysis

This document explains the errors that actually occurred in this project: where each
one happened, how it was found, what it affected, and how it was corrected. The full
chronological log is in `mistakes.md`. This file is the readable account for the
submission; it does not add new errors.

The project separates three kinds of problem:

- **Implementation errors** — the code or the pipeline did the wrong thing.
- **Claim errors** — the prose asserted something the saved tables do not support.
- **Interpretation errors** — a proposed explanation was wrong before the analysis was
  finalised.

Two checks matter for reading the rest:

- **Your checks** were performed by you: the CLI reproduction, the Excel checks and the
  Calculator arithmetic. They are recorded in `handover/A_manual_checks.md`,
  `handover/B_independent_calculation.md` and
  `results/09_user_evidence/user_supplied_evidence.md`.
- **OpenCode's checks** were run by the analysis agent: 55 checks in
  `src/04_verify.py`, 9 in `src/06_sensitivity.py`, 26 in
  `results/07_agent_led/checks.csv`, and the table audits described below. These are
  internal checks unless stated otherwise.

## 1. The two errors that matter most

### 1.1 Alias frequencies double-counted postings

**Where it occurred.** In the first version of the alias summary produced by
`src/03_build_skills.py`. The code added up each spelling variant's posting count for
the eight approved alias groups. A posting that listed two variants of the same skill,
such as `power bi` and `powerbi`, was counted twice.

**How it was found.** By comparing two counts, not by a crash. The variant sum was
compared with the number of distinct postings containing any variant, and the difference
was positive in six of the eight groups. `results/02_aliases/alias_unique_counts.csv`
now reports both columns, and `src/04_verify.py` checks
`unique_postings + overcount == sum_variant_counts` and
`overcount == postings_with_both_variants`.

**What it affected.** The alias summary and the text derived from it. Combined
frequencies were too high by 34 (`power bi`), 312 (`nosql`), 10 (`sql server`), 1
(`ms access`), 3 (`hugging face`) and 1 (`asp.net core`). No score or rating changed,
because the CLI counts canonical skills from per-posting sets, where each skill is
already counted once.

**How it was corrected.** Count distinct postings containing any variant, keep the
variant sum and overcount visible beside the corrected count, and add the two verification
identities. The error is logged as “alias frequencies summed variant counts instead of
counting postings once” in `mistakes.md`.

### 1.2 The “most similar pair” claim was false as a unique claim

**Where it occurred.** `drafts/analysis_draft.md` §5 and
`results/08_skill_frequency/findings.md` finding 4. The text called `de_us` and `de_in`
“the most similar pair” among same-rating groups, and the draft said they differed
“only on `snowflake` vs `hadoop`”.

**How it was found.** You asked OpenCode to audit the analysis against the saved
outputs. OpenCode found the tied pair in the saved overlap table,
`results/08_skill_frequency/rating_overlap.csv`. The audit also found that the top-10
sets differ on `databricks` (India) vs `snowflake` (US), which the sentence omitted.
`ba_us` and `da_us` have the same overlap counts: 9 of 10 top-10 skills and 4 of 5
recommendations.

**What it affected.** One sentence in the analysis draft and the heading and first
paragraph of finding 4. No count, score, rating or recommendation changed.

**How it was corrected.** The text now describes the pair as tied with `ba_us` and
`da_us`, and separates the top-10 difference (`databricks` vs `snowflake`) from the
recommendation difference (`hadoop` vs `snowflake`). The correction is recorded in the
2026-12-03 `mistakes.md` entry.

## 2. Other implementation and claim errors

| Error | Where it occurred | How it was found | What it affected | How it was corrected |
|---|---|---|---|---|
| Location-consistency heuristic treated any `, XX` suffix as a US state | First version of `src/02_profile_raw.py` | Output showed United Kingdom at 76.04% “US state pattern”, which is implausible | First version of `results/01_profile/country_location_consistency.csv`; no documented number used it | Explicit 50-state + DC allowlist; rerun. UK now 0.0%, US 83.53%, Sudan 66.2% |
| Chart panels filtered by role only, so the New York example entered the Data Analyst panel | `src/06_sensitivity.py` | First execution raised `ValueError: shape mismatch` and exited non-zero | Top-K tables and checks were written; the directory briefly held tables without a chart; no table value was wrong | Country-level rows only (`city == ""`); assert one row per K; rerun with 9/9 checks |
| Files written to `career_agent` instead of `career_agent ` (trailing space) | First setup writes | `uv run` path error; `ls` showed two near-identical folders | No project data affected | Files moved; quoted paths; empty duplicate removed |
| Claimed the New York and US country-level top-five sets were identical | `results/06_sensitivity/interpretation.md` and the analysis draft | Compared `selected_skills` during the documentation re-audit; the sets differ by `r` vs `power bi` | One false sentence; both samples still score 5/5 | State that the sets differ by one skill; compare sets, not scores |
| Claimed Power BI was in the top five for every analyst sample | First draft of `results/07_agent_led/interpretation.md` | Fresh-run draft; OpenCode caught it; New York has `r` fifth (575) and `power bi` sixth (464) | One false sentence; no score changed | Interpretation now lists, per sample, which stated skill enters at each K |
| Matplotlib rejected the `colour` keyword | First run of `src/07_agent_led_topk.py` | `AttributeError: Line2D.set() got an unexpected keyword argument 'colour'`; non-zero exit | Three CSV files written, no chart; rerun overwrote them | Renamed the keyword and palette variable; reran from the start; 26/26 checks |
| Load line printed `dropped -785,640` | Early console output in `src/07_agent_led_topk.py` | Review of the run's own output | Console only; no data or table changed | Load line prints the row count and reason without a negative “dropped” value |
| Check table described as 20 distinct IDs; the file has 26 | Analysis draft §6 and `handover/D_comparison_template.md` §6/§8 | 2026-12-03 audit counted unique `check_id` values with `nunique()` | Metadata only; 26/26 pass result unchanged | Both files now say 26 rows and 26 distinct IDs; `C05` is split into seven sample-specific checks |
| Country-selection rule cited to `plan.md` §Approved design | Analysis draft §2 | 2026-12-03 audit searched `plan.md`; the rule is in §Agent choices made without asking | One cross-reference; no data affected | Citation corrected |
| Said “the profile's skills sit in the head of the distribution” for all samples | Analysis draft §6 | 2026-12-03 audit compared the profile with each group's top 10 | One explanatory sentence; true for the analyst groups, false for the Data Engineer groups | Qualified to the analyst/BA samples; Data Engineer case described as denominator growth |
| Overlapping chart labels and an unused placeholder loop | `src/07_agent_led_topk.py` | Chart inspection and code review | Chart readability and code clarity; no result changed | One label per distinct score; placeholder loop replaced with a direct count |

## 3. Interpretation errors caught in review

These were corrected before the analysis was finalised. They are recorded in
`plan.md` §Decisions log and `logs/runs/2026-12-02_sensitivity_topk.md`.

| What was proposed | Why it was wrong | What you required |
|---|---|---|
| Treated “no ties at the K boundary” as a condition the script had to satisfy | A tie is an observed property of the data, not a software failure | Record the tie, apply the alphabetical tie-break, keep the row, continue |
| Described 2/10 = 20.0 and 3/15 = 20.0 as “non-monotonic coverage” | Equal percentages with different matched counts do not show non-monotonicity; they show the percentage is lossy | Describe only the increases, decreases or unchanged scores actually observed |
| Attributed the 8-posting boundary gap to the New York sample | The 8-posting gap is in the US country-level Data Analyst sample (52,611); the New York K=5 gap is 111 | Attribute each gap to the correct sample |
| Framed the analysis as if the results had not been seen before the design | Results had been previewed in a read-only inspection | Record the previews; do not call it preregistered or unseen |
| Described the automated checks as verification | Reusing `common.rate` checks the implementation against itself | Call them internal verification; keep independent verification separate |

## 4. Who found what

**You found:**

- The interpretation errors in section 3, through your review of the plan and the
  proposed interpretation.
- The CLI reproduction result, the Excel boundary and count checks, and the Calculator
  arithmetic. These are reproducibility and arithmetic checks, not independent
  validation of the filters or parsing.

**OpenCode found:**

- The alias double-count, by comparing two counts.
- The location-consistency overmatch, the chart-panel crash, the path error and the
  top-five composition error.
- The tied-pair claim, the 20-vs-26 ID error, the wrong plan citation and the
  head-of-distribution overgeneralisation, in the 2026-12-03 audit.
- The Power BI top-five error, in the fresh run.
- The colour crash and the load-line message, during development.

**Neither side found independently:**

- A full verification of the location labels, the cleaning pipeline or the skill
  parser. Those remain rule-based classifications and internal checks, not independent
  validation.

## 5. What the checks do and do not establish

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

## 6. What remains

- The location labels are classifications, not verified ground truth. The `Sudan` label
  is the documented example: 66.2% of its 21,781 raw rows end in a US state code or DC.
- Potential duplicates are flagged, not removed: 4 to 38 per sample.
- Minimum-sample, uncertain-location, remote-pool and multi-profile sensitivity are
  outstanding.
- The dataset licence is unverified.
- The model-call record is incomplete; see
  `logs/model_calls/2026-12-01_opencode_development.md`.
