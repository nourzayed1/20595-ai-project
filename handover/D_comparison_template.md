# D. Guided vs agent-led comparison

Completed 2026-12-03 from the saved outputs of both runs. Section 9 (your judgement)
and section 10 (sign-off) are left blank for you. This file does not decide which run
is better.

The point is not to declare a winner. The point is to explain **why** two runs of the
same question differ, and what that implies for relying on an agent.

**Shared code and input (read this before the tables).** The agent-led run imports
`src/common.py` for normalisation, alias mapping, location classification, filtering,
scoring, rating, display and recommendations, and it reads the same
`data/derived/postings_clean.csv`. Agreement between the runs is therefore an
independent **execution** of the same rules on the same cleaned input. It is **not**
independent validation of the shared scoring code, the alias map, the location rules or
the cleaning pipeline.

---

## 1. Run metadata

| Field | Guided workflow | Agent-led run |
|---|---|---|
| Date | 2026-12-02 | 2026-12-02 per the prescribed run-log name; output files timestamped 2026-12-03; the log records no date |
| Session | This project session | New session (stated in the agent-led run log) |
| Model identifier | `opencode/deepseek-v4.1-flash-free` | `opencode/deepseek-v4.1-flash-free` (self-reported in the run log) |
| Script | `src/06_sensitivity.py` | `src/07_agent_led_topk.py` |
| Output directory | `results/06_sensitivity/` | `results/07_agent_led/` |
| Run log | `logs/runs/2026-12-02_sensitivity_topk.md` | `logs/runs/2026-12-02_agent_led_topk.md` |
| Completed successfully? | yes (21 result rows, 9/9 checks) | yes (21 result rows, 26/26 checks) |

## 2. Inputs (should be identical)

| Input | Guided | Agent-led | Same? |
|---|---|---|---|
| Profile | sql, python, tableau, power bi, excel, r | sql, python, tableau, power bi, excel, r | yes |
| K values | 5, 10, 15 | 5, 10, 15 | yes |
| Primary K | 10 | 10 | yes |
| Minimum usable postings | 30 | 30 | yes |
| Remote included? | no | no | yes |
| Samples | 7 (New York example + 3 roles × US/India) | 7 (same names) | yes |
| Data table | `data/derived/postings_clean.csv` | `data/derived/postings_clean.csv` | yes |
| Raw hash | `635241ed...2436c` | `635241ed...2436c` | yes |

All inputs match. The only structural difference is how the support table was built
(section 3); the seven samples and every posting count are identical.

## 3. Implementation choices

| Choice | Guided | Agent-led | Same? |
|---|---|---|---|
| Role filter | exact `job_title_short` | exact `job_title_short` via shared `filter_sample` | yes |
| Country filter | exact `job_country` | exact `job_country` via shared `filter_sample` | yes |
| City filter | exact comma-separated component | exact comma-separated component | yes |
| Location classification | `common.filter_sample` rules | same shared rules | yes |
| Skill source | `skills_norm` in derived table | `skills_norm` in derived table | yes |
| Alias map | `codebook.md` 3.3 / `common.py` | same shared map | yes |
| Denominator | `min(K, distinct skills)` | `min(K, distinct skills)` | yes |
| Tie-break | alphabetical, recorded | frequency desc then name asc, verified | yes |
| Rating bands | 80/60/40 on unrounded score | 80/60/40 on unrounded score | yes |
| Recommendations | top 5 not-stated, `k=5` | top 5 not-stated, `k=5` | yes |
| Candidate countries | 8 largest country labels | none built; the six groups were fixed in advance | **no (approach)** |
| Group selection rule | two largest adequate, reliable labels | fixed in advance; support table is an adequacy check | **no (approach)** |

The last two rows are the only methodological difference. They do not change the six
groups compared: both runs score the same `da_us`, `da_in`, `de_us`, `de_in`, `ba_us`
and `ba_in` samples, plus `example_ny`.

## 4. Support counts

| Sample | Guided `n_usable` | Agent-led `n_usable` | Difference | Explanation |
|---|---:|---:|---:|---|
| `example_ny` | 2,722 | 2,722 | 0 | same filter rules and cleaned input |
| `da_us` | 52,611 | 52,611 | 0 | same filter rules and cleaned input |
| `da_in` | 4,064 | 4,064 | 0 | same filter rules and cleaned input |
| `de_us` | 26,871 | 26,871 | 0 | same filter rules and cleaned input |
| `de_in` | 16,152 | 16,152 | 0 | same filter rules and cleaned input |
| `ba_us` | 5,628 | 5,628 | 0 | same filter rules and cleaned input |
| `ba_in` | 1,187 | 1,187 | 0 | same filter rules and cleaned input |

The guided `support_counts.csv` has 24 rows (3 roles × 8 candidate countries, written
before group selection). The agent-led `support_counts.csv` has 7 rows (the fixed
samples only). Both report the same usable counts and distinct-skill counts for the
seven samples, and both report 0 samples below 30.

The agent-led run also verified that the support table's usable counts match its results
table (C16) and that no remote/unspecified row is inside any usable sample (C17;
21,325 such rows excluded across the seven samples).

## 5. Results

### Guided

Source: `results/06_sensitivity/top_k_results.csv` (`src/06_sensitivity.py`).

| Sample | K=5 score / rating | K=10 score / rating | K=15 score / rating |
|---|---|---|---|
| `example_ny` | 100.0 Exceptional | 60.0 Good | 40.0 Moderate |
| `da_us` | 100.0 Exceptional | 60.0 Good | 40.0 Moderate |
| `da_in` | 100.0 Exceptional | 60.0 Good | 40.0 Moderate |
| `de_us` | 40.0 Moderate | 20.0 Low | 20.0 Low |
| `de_in` | 40.0 Moderate | 20.0 Low | 13.3 Low |
| `ba_us` | 100.0 Exceptional | 60.0 Good | 40.0 Moderate |
| `ba_in` | 100.0 Exceptional | 60.0 Good | 40.0 Moderate |

### Agent-led

Source: `results/07_agent_led/top_k_results.csv` (`src/07_agent_led_topk.py`).

| Sample | K=5 score / rating | K=10 score / rating | K=15 score / rating |
|---|---|---|---|
| `example_ny` | 100.0 Exceptional | 60.0 Good | 40.0 Moderate |
| `da_us` | 100.0 Exceptional | 60.0 Good | 40.0 Moderate |
| `da_in` | 100.0 Exceptional | 60.0 Good | 40.0 Moderate |
| `de_us` | 40.0 Moderate | 20.0 Low | 20.0 Low |
| `de_in` | 40.0 Moderate | 20.0 Low | 13.3 Low |
| `ba_us` | 100.0 Exceptional | 60.0 Good | 40.0 Moderate |
| `ba_in` | 100.0 Exceptional | 60.0 Good | 40.0 Moderate |

All 21 sample–K cells match on score and rating. The maximum difference in
`coverage_pct` is 0.0.

### 5.1 Matched skills, unstated skills and recommendations (K=10)

After normalising both files' delimiters (`|` versus `;`), every one of the 21
sample–K rows has an identical matched set, an identical unstated set, and the same five
recommendations in the same order.

| Sample | Matched (of 10) | Recommendations (identical in both runs) |
|---|---:|---|
| `example_ny` | 6 | powerpoint, word, sas, oracle, go |
| `da_us` | 6 | word, powerpoint, sas, oracle, sql server |
| `da_in` | 6 | azure, aws, sas, powerpoint, spark |
| `de_us` | 2 | aws, spark, azure, java, snowflake |
| `de_in` | 2 | spark, aws, azure, java, hadoop |
| `ba_us` | 6 | powerpoint, word, sas, sap, oracle |
| `ba_in` | 6 | powerpoint, azure, oracle, flow, alteryx |

The matched counts change across K in the same places in both runs: `power bi` enters at
K=10 for `example_ny`, `r` enters at K=10 for the other analyst and business-analyst
samples, and `tableau` enters at K=15 for `de_us`. `de_us` therefore reads 2/5, 2/10,
3/15 in both runs.

### 5.2 K-boundary details

Both runs record the K-th skill, the first excluded skill, the percentage gap and the
tie flag. After comparing every row:

- the boundary skill and next skill are identical in all 21 rows;
- the gap is identical once the guided 4-decimal and agent-led 2-decimal values are
  compared (largest rounding difference is below 0.005 pp);
- the boundary-gap posting count equals `boundary_postings - next_postings` in both;
- both runs record **no tie** in any of the 21 rows.

The smallest boundary gaps are the same in both runs: `de_us` K=15 (3,580 vs 3,577,
0.01 pp), `da_us` K=5 (10,669 vs 10,661, 0.02 pp) and `da_in` K=15 (219 vs 217, 0.05 pp).
These are observations about the K cut, not errors.

## 6. Verification

| Check | Guided | Agent-led |
|---|---|---|
| New York sample count computed and compared | yes (2,722) | yes (2,722, computed in-run and cross-checked by a second filter path) |
| Denominator == min(K, distinct) | yes | yes (C04, 0 mismatches) |
| Sample constant across K | yes | yes (C05, same `n_usable`, distinct count and posting-ID signature) |
| Rating matches codebook bands | yes | yes (C09, 0 mismatches) |
| Raw hash unchanged | yes | yes (C01) |
| Recommendations constant across K | yes (by construction) | yes (identical in all 21 rows; not a separate check) |
| Number of checks | 9 | 26 |
| Checks passed | 9/9 | 26/26 |

The agent-led `checks.csv` has 26 rows and 26 distinct check IDs: `C05` is split into
seven sample-specific IDs, one per sample. The guided run has 9 checks and no per-sample
expansion.

Both runs verify internal consistency. Neither independently verifies the shared code.
The agent-led New York count and its second filter path both use `common.py` primitives,
so that cross-check catches wiring mistakes, not errors in the shared rules.

## 7. Choices not recorded in `plan.md`

Guided choices are in `plan.md` §Agent choices; agent-led choices are in
`results/07_agent_led/choices.md`.

| Guided choice | Agent-led choice | Same? |
|---|---|---|
| Limited the support table to the 8 largest country labels | Used the seven fixed samples only; no candidate-country list | no |
| Selected comparison countries by a stated adequacy rule | Treated the six groups as fixed and used the table as an adequacy check | no |
| Kept `Sudan` in the support table as a visible exclusion | Did not build a candidate list, so `Sudan` does not appear | no |
| Chose the chart layout, band colours and panel order | One line per sample, one label per distinct score, dotted bands at 40/60/80, y range 0–112 | no (visual only) |
| Added a row-count guard in the plotting loop after a crash | Added a posting-ID signature check for sample constancy | no (different safeguard) |
| Reported recommendations at `k=5` | Same rule; also printed counts and percentages in the recommendation text | rule same, format differs |

The two support-table rows are the same underlying difference: the guided design
selected groups from candidates, while the fresh-session prompt fixed the groups in
advance. Neither changes a score.

## 8. Divergences

| # | What differs | Guided | Agent-led | Type | Explanation |
|---|---|---|---|---|---|
| 1 | Support-table scope | 24 rows: 3 roles × 8 candidate countries, written before selection | 7 rows: fixed samples only, described as an adequacy check | methodological choice | The prompt fixed the six groups, so no selection step was needed. All seven usable counts and distinct-skill counts agree. |
| 2 | Output schema and formatting | Pipe-delimited skill fields; recommendation names only; gap at 4 dp | Semicolon-delimited fields; recommendation text includes counts and percentages; gap at 2 dp; extra tie fields | implementation artefact | Values are identical after normalising delimiters and rounding. No score, set or recommendation changes. |
| 3 | Check coverage | 9 checks | 26 rows / 26 distinct IDs, including posting-ID signatures, remote-row counts and an alias-variant scan | implementation artefact | Both pass every check. The extra checks make sample constancy and remote exclusion more directly auditable. |
| 4 | Run date provenance | Log dated 2026-12-02 | Prescribed log name says 2026-12-02; files timestamped 2026-12-03; log states no date | documentation artefact | The exact run date is not recorded in the agent-led log. It does not affect any value. |
| 5 | Development errors before the final run | One chart crash, fixed with a row-count guard | Five recorded: Matplotlib `colour` keyword crash, overlapping chart labels, a false first-draft sentence about the analyst top five, dead code in a check, and a misleading load line | process observation | All were fixed before the final run. The agent-led log states none changed a score, rating, denominator or sample count. |

No divergence in a score, rating, denominator, matched set, unstated set,
recommendation or sample size was found.

### 8.1 Limits of this comparison

- **Shared scoring code and cleaned input.** `src/common.py` and
  `data/derived/postings_clean.csv` are common to both runs. Agreement is expected when
  the same functions run on the same table. It does not validate the scoring rule, the
  alias map, the location rules or the cleaning step, and any cleaning error would be
  shared by both runs.
- **Same model, self-reported session.** Both runs report
  `opencode/deepseek-v4.1-flash-free`. This is not a comparison across models, and the
  "new session" status is stated in the agent-led log rather than independently
  observed here.
- **Partial blinding.** The agent-led log lists prior values it saw in permitted files:
  `codebook.md` §6 (100.0 / 60.0 / 40.0), `codebook.md` §11 (6/10 = 60.0%),
  `plan.md` (the 2,722 example and the statement that coverage falls as K rises), and
  `results/README.md` (guided file names, no scores). The run was not fully blinded, so
  agreement is not evidence that the result was unpredictable.
- **The support-table difference cannot be scored.** Because the groups were fixed in
  advance, the agent-led run cannot test whether its own selection rule would have
  chosen the same countries. Only the guided run exercised that rule.
- **Scope.** Seven fixed samples, one profile, K = 5/10/15, 2023 data. The comparison
  says nothing about other profiles, other countries, other K values or current
  postings.
- **Not covered.** Minimum-sample, duplicate, remote-pool, uncertain-location and
  multi-profile sensitivity remain outstanding for both runs. The agent-led run did not
  attempt them.
- **Date.** The agent-led run date is not firmly recorded (section 1).

## 9. Your judgement (write this yourself)

1. Which differences are implementation artefacts, and which are real methodological
   choices?
2. Did either run make a mistake? What evidence shows it?
3. Which run would you trust more for this question, and why?
4. What does the comparison imply about relying on an agent for an analysis you cannot
   fully re-derive?
5. What would you change about the prompt in `handover/C` if you ran it again?

Write your answers here:

**YOUR SECTION — the author's answers, transcribed without changes.**

1. I see things like the CSV separators, rounding, and extra columns as differences in
   how the results were recorded. The main methodological difference was how the groups
   were handled. In the guided run, we looked at candidate groups before choosing the
   final ones. In the fresh run, the seven groups were already in the prompt, so the
   agent just checked that each group had enough postings. Both runs ended up analysing
   the same seven groups.

2. The fresh run made a mistake in its first write-up. It said Power BI was in the top
   five for every analyst sample, but the New York ranking had R fifth and Power BI
   sixth. OpenCode caught and corrected the sentence. The score was correct throughout,
   so checking the score alone would have missed the error.

3. For the specific question of what happens when K changes, I would lean toward the
   fresh run because it left more detail I could use to check the calculation, such as
   which skill was just outside the cutoff. I would use the guided run to explain how we
   chose the groups in the first place.

4. Seeing the same result twice makes me more confident that I can reproduce it. I’m
   still cautious because both runs used the same cleaned data and scoring code, so a
   mistake there could show up in both. If I can’t redo the whole analysis, I can still
   check individual claims, like recalculating the New York percentage or checking a
   statement about a skill against the ranked table.

5. Next time, I would ask the agent to check each sentence about which skills entered or
   left the top K against the saved results table before finishing the write-up. That
   would have caught the Power BI sentence even though the score itself was right.

## 10. Sign-off

| Field | Your answer |
|---|---|
| Date completed | 03/12/2026 |
| Did you run the agent-led session yourself? (yes / no) | yes — I started the fresh openCode session and sent it Prompt |
| Did you inspect both output directories? (yes / no) | Yes |
| Is the comparison complete enough to cite in the reflection? (yes / no / not sure) | Yes |
| Remaining gaps | both runs used the same model, cleaned data and scoring code. the fresh session also saw some example values in the project documents. the comparison shows that the results reproduced under those conditions |
