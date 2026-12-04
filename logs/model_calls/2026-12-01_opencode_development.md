# Model calls during OpenCode development

Status: **partial record.** This file documents what is known and marks what is not.
It does not reconstruct prompts or outputs that were never stored.

## What the brief requires

The brief's fifth standing rule says: "Fix random seeds, and log the prompt, output and
model name of every model call." The privacy section adds: "Record the model and its
version for every output."

The brief does not prescribe a file format. JSONL is this project's chosen convention.

## What is known

| Session / date | Purpose | Model identifier | Prompt stored? | Output stored? |
|---|---|---|---|---|
| 2026-11-25 to 2026-12-01 | Setup, raw copy, profiling, implementation | **not recorded** | no | no |
| 2026-12-02 | Guided top-K sensitivity design and implementation | `opencode/deepseek-v4.1-flash-free` (same session as this record) | no stored prompt/output record in the project's JSONL format; the session transcript is the only record | no stored prompt/output record in the project's JSONL format; the generated files are the artifacts |
| 2026-12-02 | Documentation fixes, skill, handover, drafts | `opencode/deepseek-v4.1-flash-free` | no stored prompt/output record in the project's JSONL format; the session transcript is the only record | no stored prompt/output record in the project's JSONL format; the generated files are the artifacts |

The identifier `opencode/deepseek-v4.1-flash-free` is the model reported for the
current session. The brief permits **DeepSeek V4.1 Flash Free** and
**GLM-5.3-Flash Free** (plus GPT-OSS locally, Google AI Studio, and GitHub Copilot
after opting out of training). The current model is on that list.

Earlier sessions did not record an identifier. I will not guess one. The file
modification times and run logs establish the dates, not the model.

## What is not known

- **Prompts:** not stored in the project's JSONL format. The user messages exist in the
  OpenCode session transcript, which is not in this repository. They are not reproduced
  here because a partial reconstruction would look like a complete record when it is
  not.
- **Model outputs:** the assistant's text replies were not stored separately. The
  surviving outputs are the files it wrote: `src/`, `results/`, `data/derived/`, and
  the markdown documents.
- **Parameters:** temperature and other settings were not recorded.
- **Earlier model versions:** unknown. Free models can be re-routed, so the current
  identifier cannot be projected backwards.

## What this means for the checklist

The model-call requirement is **partial**, not complete. The gap is documented rather
than backfilled. A reconstructed prompt would be invented evidence, which the brief
forbids.

## What did not call a model

Every analysis script is deterministic Python:

- `src/00_env.py`, `01_ingest.py`, `02_profile_raw.py`, `03_build_skills.py`,
  `04_verify.py`, `05_agent_cli.py`, `06_sensitivity.py`;
- `src/common.py`.

None imports a model client, makes a network request, or reads an API key. The CLI is
a rule-based matcher, not an AI model. OpenCode was the development agent only.

## Privacy

- The dataset contains job postings and company names, not names, emails, phone
  numbers or IDs of individuals.
- The example profile in `results/05_example/` is fictional.
- No API key is stored in the repository.
- OpenCode was opened in the project folder, not the home folder.

## Template for future calls (project convention)

Append one JSON object per call to `logs/model_calls/YYYY-MM-DD.jsonl`:

```json
{
  "timestamp_utc": "ISO-8601",
  "model_id": "provider/model-version",
  "purpose": "short description",
  "prompt": "exact prompt text",
  "output": "exact model output",
  "parameters": {"temperature": 0},
  "script": "src/NN_script.py"
}
```

Do not summarise or edit prompts or outputs. Record failures too.
