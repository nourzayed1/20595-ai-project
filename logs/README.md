# logs/ — Prompts, outputs and execution records

## Purpose

Keep an auditable record of how results were produced.

## Layout

| Path | Contents | Git |
|---|---|---|
| `logs/runs/` | One markdown file per execution session: commands, outputs, row counts | tracked |
| `logs/model_calls/` | Model-call records; this project's chosen format is one JSON object per line (JSONL) | tracked |
| `logs/user_inputs/` | Personal profiles typed into the CLI | **ignored** (private) |

## Model calls

The analysis scripts and the CLI make **no model calls**. They are deterministic
Python, and the CLI is a rule-based matching tool.

OpenCode, the development agent, did make model calls. Those calls were **not** stored
in the project's JSONL format at the time. The gap, and the one model identifier that is
known, are recorded in `logs/model_calls/2026-12-01_opencode_development.md`. This is a
documentation gap, not evidence that no model was used.

The brief requires the prompt, output and model name for every model call. It does not
prescribe JSONL; JSONL is this project's local record format.

For any new model call, this project's convention is to append one JSON object per call
to `logs/model_calls/YYYY-MM-DD.jsonl` with:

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

## Execution records

Each run file should contain:

- date and time;
- exact commands;
- script versions (git commit if available);
- row counts printed by the script;
- output file paths;
- anything unexpected.

## Personal data

User profiles are personal data. They go in `logs/user_inputs/`, which is gitignored.
Do not commit them or paste them into shared documents.
