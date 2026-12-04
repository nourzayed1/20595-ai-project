# C. Prompt for a new session: agent-led top-K analysis

**How to use this file**

1. Open a **new** OpenCode session. Do not continue the session that produced the
   guided run.
2. Set the working folder to `/Users/nourzayed/Downloads/career_agent ` (note the
   trailing space).
3. Paste everything between the two markers below as your first message.
4. Do not paste the guided results, and do not tell the new session what the guided
   scores were. The permitted methodology files do contain some example values; the
   prompt asks the new session to record them rather than claim complete blinding.

The new session is allowed to read the frozen methodology. It is **not** allowed to
read the guided run's results or its analysis script. The prompt says so explicitly.

---

**BEGIN PROMPT**

You are working in the project folder `/Users/nourzayed/Downloads/career_agent `
(note the trailing space in the folder name). This is a deterministic, rule-based
analysis of technical skill coverage in the 2023 Data Jobs dataset. It is not an AI
model and it does not predict hiring.

## Your task

Perform a **top-K sensitivity analysis** on your own, from start to finish. Run the
same question, data, profile and comparison groups described below. Write your own
analysis script and your own outputs. Do not read or overwrite the guided run's results.

## What you may read

Frozen methodology and inputs:

- `plan.md` (research question, theory, approved design, decisions)
- `codebook.md` (skill normalisation, aliases, exclusions, location rules, score,
  rating bands, recommendations)
- `data/README.md` (columns, units, missingness, known data problems)
- `results/README.md` (which script produced which results file)
- `results/00_manifest.json` (raw file hash and shape)
- `data/derived/postings_clean.csv` (the cleaned posting table)
- `src/common.py` (the frozen CLI rules: normalisation, alias map, location
  classification, scoring, rating, recommendations, filtering)

## What you must not read or touch

- `src/06_sensitivity.py` — the guided analysis script. Do not read, import or copy it.
- `results/06_sensitivity/` — the guided outputs. Do not read, list, copy or overwrite
  them.
- `logs/runs/2026-12-02_sensitivity_topk.md` — the guided run log.
- `results/05_example/` — saved example outputs, including `example_run.txt` and
  `example_run.md`. Do not read them.
- `handover/` and `drafts/` — not needed for this task.

Do not overwrite anything outside the output paths listed below. Do not modify
`data/raw/`, `data/derived/`, `src/common.py`, `plan.md`, `codebook.md`,
`data/README.md`, `AGENTS.md` or `mistakes.md`.

If you cannot complete the task without reading a forbidden file, stop and say so.

## Reused helpers and cleaned inputs

This run is not a from-raw reimplementation. It reuses:

- `src/common.py` for normalisation, alias groups, location classification, scoring,
  rating, recommendations and filtering. The scoring logic is therefore shared with the
  guided run, not independently reimplemented.
- `data/derived/postings_clean.csv`, produced by `src/03_build_skills.py`, as the
  cleaned posting table.

Disclose both reuses in `results/07_agent_led/choices.md` and in your run log. Do not
describe agreement with the guided run as independent validation of the shared code. It
is an independent execution of the same rules on the same cleaned input.

## The question

For a fixed profile, how do the coverage score and rating change when the number of
compared skills (K) is 5, 10 and 15, with the posting sample held fixed?

## Fixed inputs

- **Profile (stated skills):** `sql`, `python`, `tableau`, `power bi`, `excel`, `r`.
- **Primary K:** 10. **Sensitivity K values:** 5, 10, 15.
- **Minimum usable postings:** 30. Below 30, write no score for that sample.
- **Remote/unspecified postings:** excluded (`include_remote=False`).
- **Samples** (country-level unless a city is given):
  1. `example_ny` — Data Analyst / United States / New York
  2. `da_us` — Data Analyst / United States
  3. `da_in` — Data Analyst / India
  4. `de_us` — Data Engineer / United States
  5. `de_in` — Data Engineer / India
  6. `ba_us` — Business Analyst / United States
  7. `ba_in` — Business Analyst / India

Use the exact role names above and the exact country labels `United States` and
`India`.

**New York sample count:** calculate the usable posting count for Data Analyst /
United States / New York yourself. Do not use a precomputed target. Report the count
and the filter counts that produce it.

## What to produce

Write your own script at `src/07_agent_led_topk.py`. It must:

1. Print the row count and the reason after every filter, merge or drop.
2. Write `results/07_agent_led/support_counts.csv` with usable postings per role and
   the fixed comparison countries. Because the comparison groups are fixed in advance,
   this table checks that each group meets the 30-posting minimum; it is not a new
   group-selection step.
3. Write `results/07_agent_led/top_k_results.csv` with one row per sample per K. Include
   at least: `sample_id`, `role`, `country`, `city`, `k`, `n_usable`,
   `distinct_skills`, `denominator`, `matched_n`, `coverage_pct`, `rating`,
   `matched_skills`, `unstated_skills`, boundary information, and recommendations.
4. Write `results/07_agent_led/checks.csv` with your own verification checks. Include
   at least: the New York sample count you calculated; `denominator == min(K,
   distinct_skills)`; the sample is constant across K; `rating` matches the codebook
   bands; the raw hash is unchanged.
5. Write `results/07_agent_led/top_k_comparison.png` — a labelled chart of score by K
   for the samples.
6. Write `results/07_agent_led/interpretation.md` — what changed, why, and the
   limitations. Use descriptive language only.
7. Write `results/07_agent_led/choices.md` — **every analytical choice you made that
   is not already in `plan.md`**, with the reason. This is required, not optional.
8. Write `logs/runs/2026-12-02_agent_led_topk.md` — commands, output, row counts,
   model identifier, and anything unexpected.

## Rules

- Follow `AGENTS.md` and the six standing rules.
- Call them **listed skills**, never "required skills".
- Use "not stated", never "lacks".
- No causal or predictive claims. Say "I am not sure" when you are not.
- A tie at the K boundary is an **observation**, not an error. Use the alphabetical
  tie-break in `codebook.md` section 6, record it, and continue.
- Do not add a new sensitivity analysis beyond top-K.
- Do not change the score, the rating bands or the 30-posting minimum.
- Do not edit `mistakes.md`. Record any error in your own run log so the comparison
  stays clean.
- Report agreement or disagreement with the guided run as an observation. Agreement is
  a valid result; differences are not required and are not evidence of a mistake by
  themselves.
- Do not call shared-code calculations independent validation. State that
  `src/common.py` and the cleaned table are reused.
- Do not claim the analysis is complete until the script has run successfully and the
  outputs exist.

## When you finish, report

1. The model identifier you used.
2. The exact command you ran.
3. The seven samples' usable counts.
4. The score and rating for each sample at K = 5, 10 and 15.
5. Which ratings changed, and why the denominator changed.
6. Every choice in `choices.md` that a reader should know about.
7. Any error you hit and how you fixed it.
8. The files you wrote.
9. Any prior result values you encountered in the permitted methodology files, and
   where you saw them.
10. That the run reused `src/common.py` and `data/derived/postings_clean.csv`, so
    agreement is not independent validation of the shared scoring code.

## Prior result information in the permitted files

Some permitted files already contain example values:

- `codebook.md` §6 states that the same profile scores 100.0 / 60.0 / 40.0 at
  K = 5 / 10 / 15 in the analyst samples.
- `codebook.md` §11 shows a symbolic 6/10 = 60.0% worked example.
- `plan.md` §Agent choices mentions a 2,722-posting example run.

Record any of these you encounter in `logs/runs/2026-12-02_agent_led_topk.md`. Do not
claim the run was fully blinded to prior results. The task is to compute the values
yourself, not to pretend you have never seen an example.

**END PROMPT**

---

## What this prompt deliberately does not do

- It does not hand over the guided output files or the guided script. Some example
  values remain visible in the frozen methodology; the new session must record them
  rather than claim complete blinding.
- It does not let the new session read `results/06_sensitivity/` or
  `src/06_sensitivity.py`.
- It does not ask for a new research question or new data. It is the same analysis,
  run independently.
- It does not ask the new session to edit the guided files, `mistakes.md` or the
  documentation.

## After the new session finishes

Fill `handover/D_comparison_template.md` with both runs. Differences are expected:
they are the evidence for the reflection. Do not treat a difference as an error until
you have checked whether it comes from a different implementation choice or from a
mistake.
