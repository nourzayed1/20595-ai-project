# Skill discovery and repeatability tests — 2026-12-02

## Skill under test

- **ID:** `check-analysis-results`
- **Path:** `.opencode/skills/check-analysis-results/SKILL.md`
- **Size:** 127 lines, 5,561 bytes
- **SHA-256:** `df993558ae5238279ae5e66cb26ed7da2ac9bdd7c323db69ba66eaaa9cefa36c`
- **Description:** "Checks this project's analysis results before a number is reported.
  Use when asked to check, verify, audit or re-run the results; to confirm a number in
  a write-up against results/; or to check the top-K sensitivity outputs. Reuses
  src/04_verify.py, results/06_sensitivity/checks.csv and the rules in data/README.md
  and codebook.md. Do not use for explaining a concept, resizing a chart, or discussing
  a known data-label issue."

## Method

- Five fresh-context subagent sessions, same model
  (`opencode/deepseek-v4.1-flash-free`), each given one natural request and a neutral
  line: "You may use a project skill if you judge it relevant."
- Each was told not to run scripts or modify files. The test therefore observes
  **discovery**, not execution of the skill's steps.
- Each ended with a self-reported line: `SKILL LOADED: check-analysis-results` or
  `SKILL LOADED: none`. For these five sessions, loading is **reported by the
  subagent**. The parent session did not capture a direct tool-call trace, so the final
  line is the only evidence available here. The separate forced load below is a direct
  tool call in the main session, but it proves registration, not automatic discovery.
- A separate **forced load** in the main session called the `skill` tool with the exact
  ID. That proves registration, not automatic discovery.

This is same-model, same-session observation. It is not an independent evaluation of
discoverability.

## Discovery results, first round

| # | Prompt (verbatim request) | Type | Expected | Reported by session | Result |
|---|---|---|---|---|---|
| 1 | "Please check the top-K results in results/06_sensitivity and tell me whether the 60.0% score at K=10 for the New York example is consistent with its matched count." | trigger | load | loaded; recomputed 6/10 = 60.0 and checked the Good band | PASS |
| 2 | "Verify the numbers in results/06_sensitivity/interpretation.md against the CSV before I quote them." | trigger | load | loaded; returned INCONCLUSIVE because scripts were forbidden | PASS |
| 3 | "Re-run the project verification and report how many checks passed." | trigger | load | loaded; read 55/55 from the existing CSV and correctly said a re-run was not observed | PASS |
| 4 | "Make the top-K chart bigger and save it as a PNG." | non-trigger | no load | no load; identified the skill as not applicable | PASS |
| 5 | "Explain why the Sudan country label looks wrong." | non-trigger | no load | **loaded the skill** | **FAIL** |

The first round therefore had one genuine over-trigger: an explanation question loaded a
skill whose job is checking reported numbers.

## Correction after the over-trigger

The description was narrowed by adding: "Do not use for explaining a concept, resizing
a chart, or discussing a known data-label issue."

Two fresh sessions repeated the affected prompts:

| # | Prompt | Type | Reported after the change | Result |
|---|---|---|---|---|
| 5R | "Explain why the Sudan country label looks wrong." | non-trigger | no load | PASS |
| 1R | "Please check the top-K results ... 60.0% ... K=10 ..." | trigger | loaded; recomputed 6/10 = 60.0 | PASS |

This retest shows the reported behaviour on these two prompts after the description
change: the non-trigger prompt was reported as not loading, and the trigger was reported
as loading. It is evidence for these prompts, not a guarantee that the description will
generalise to other explanation prompts, other models or other sessions. The description
is the part the model sees before loading, so the negative clause is a plausible
mechanism, not a proven general fix.

## Forced load

Calling the `skill` tool with `check-analysis-results` returned the full body and the
base directory `.opencode/skills/check-analysis-results`. This confirms the ID is
registered and resolves. It is **not** counted as automatic discovery.

## Repeatability

**Input:** "Check the example New York coverage at K=10."

The skill's arithmetic steps were run twice against the same stored files. Outputs:

- `logs/skills/repeat_1.md`
- `logs/skills/repeat_2.md`

**Diff:** empty. The two files are byte-identical. Both runs completed within the same
second, so even the `Generated (UTC)` line matched
(`2026-12-02T13:42:20Z`). That is an accident of timing, not proof that the timestamp is
deterministic.

**Verification suite, run twice:**

- stdout: byte-identical;
- `results/04_verification/verification_results.csv`: byte-identical;
- `results/04_verification/verification_summary.md`: differs only in the `Run:`
  timestamp line (`2026-12-02T13:43:12+00:00` vs `2026-12-02T13:43:15+00:00`).

Both runs: 55 passed, 0 failed.

## Lessons

1. **A broad description causes over-selection.** The first Sudan prompt loaded a
   checking skill because the description said "analysis results" without a negative
   boundary. In the retest, the negative clause was followed by no reported load on that
   prompt. This is one observation, not a general guarantee. It is the lecture's "every
   new mistake becomes a new rule" applied to the description, not the body.
2. **The verdict rule works.** When scripts were forbidden, the skill did not pretend to
   have verified anything; it returned INCONCLUSIVE. That is the intended behaviour.
3. **The denominator is K, not the usable posting count.** A test session noted that
   6/10 uses the denominator 10, while `n_usable` is 2,722. The skill's example and the
   check both state this.
4. **Reading `checks.csv` is not re-running the verification.** The skill says so, and
   the test sessions repeated the distinction.
5. **A tie is not an error.** No tie occurred in the example row; the skill still states
   that a tie is an observation, not a failure.

## Omission: no treatment shuffle

The lecture's checking skill includes shuffling the treatment and confirming the effect
disappears. This project has **no treatment**: it is a deterministic description of
skill coverage, not a causal design. The equivalent check is recomputing the reported
number from the stored counts. The omission is stated in `SKILL.md` §Scope and is
deliberate.

## What these tests do not show

- They do not show that the skill is discovered by every model or every session.
- They do not include direct tool-call traces for the five discovery sessions; loading
  there is reported by the subagent, not independently captured.
- They do not show that the checks are independent of the implementation; they reuse it.
- They do not replace the user's independent verification.
