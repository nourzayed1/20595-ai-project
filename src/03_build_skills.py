"""03_build_skills.py - build cleaned derived data and alias/vocabulary tables.

Reads data/raw/data_jobs.csv (read-only), removes exact duplicates in the derived
copy, parses and normalises skills, and writes:

  data/derived/postings_clean.csv
  data/derived/posting_skills.csv
  data/derived/skill_vocabulary.csv
  results/02_cleaning/cleaning_counts.csv
  results/02_cleaning/skill_status_by_role.csv
  results/02_aliases/alias_unique_counts.csv

Every drop prints the row count and reason.
"""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

import pandas as pd

from common import (
    ALIAS_RESULTS_PATH,
    CLEANING_RESULTS_PATH,
    CLEAN_PATH,
    POSTING_SKILLS_PATH,
    RAW_PATH,
    VOCAB_PATH,
    alias_unique_counts,
    normalize_skill_list,
    parse_skill_list,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEANING_DIR = PROJECT_ROOT / "results" / "02_cleaning"
ALIAS_DIR = PROJECT_ROOT / "results" / "02_aliases"
DERIVED_DIR = PROJECT_ROOT / "data" / "derived"


def main() -> None:
    CLEANING_DIR.mkdir(parents=True, exist_ok=True)
    ALIAS_DIR.mkdir(parents=True, exist_ok=True)
    DERIVED_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(RAW_PATH, low_memory=False)
    raw_rows = len(df)
    print(f"raw rows: {raw_rows:,}")

    exact_duplicates = int(df.duplicated().sum())
    deduped = df.drop_duplicates(keep="first").reset_index(drop=True)
    print(
        f"removed {exact_duplicates:,} exact duplicate rows "
        f"({100 * exact_duplicates / raw_rows:.2f}%): all 17 columns identical; kept first"
    )

    key_columns = ["job_title", "company_name", "job_location", "job_posted_date"]
    deduped["potential_duplicate"] = deduped.duplicated(subset=key_columns, keep=False)
    potential_duplicates = int(deduped["potential_duplicate"].sum())
    print(
        f"flagged {potential_duplicates:,} potential duplicate rows "
        "(same title+company+location+posted date); kept for inspection, not deleted"
    )

    statuses: list[str] = []
    normalized: list[str] = []
    raw_sets: list[set[str] | None] = []

    for value in deduped["job_skills"]:
        status, parsed = parse_skill_list(value)
        if status == "ok" and parsed is not None:
            cleaned = normalize_skill_list(parsed)
            raw_sets.append(set(parsed))
            if cleaned:
                statuses.append("ok")
                normalized.append("|".join(cleaned))
            else:
                statuses.append("empty")
                normalized.append("")
        else:
            raw_sets.append(None)
            statuses.append(status)
            normalized.append("")

    deduped["skills_status"] = statuses
    deduped["skills_norm"] = normalized
    deduped["posting_id"] = range(len(deduped))

    missing = statuses.count("missing")
    invalid = statuses.count("invalid")
    empty = statuses.count("empty")
    usable = statuses.count("ok")

    for label, count in [("missing", missing), ("invalid", invalid), ("empty", empty)]:
        print(
            f"excluded {count:,} rows from scoring: job_skills is {label} "
            f"({100 * count / len(deduped):.2f}% of de-duplicated rows)"
        )
    print(f"usable rows with at least one normalised skill: {usable:,}")

    output_columns = [
        "posting_id",
        "job_title_short",
        "job_country",
        "job_location",
        "search_location",
        "job_work_from_home",
        "skills_status",
        "skills_norm",
        "potential_duplicate",
    ]
    deduped[output_columns].to_csv(CLEAN_PATH, index=False)
    print(f"wrote {CLEAN_PATH.relative_to(PROJECT_ROOT)} ({len(deduped):,} rows)")

    skill_counts: Counter[str] = Counter()
    posting_skill_rows = 0
    with POSTING_SKILLS_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["posting_id", "skill"])
        for posting_id, skills in zip(deduped["posting_id"], normalized):
            if not skills:
                continue
            for skill in skills.split("|"):
                writer.writerow([posting_id, skill])
                skill_counts[skill] += 1
                posting_skill_rows += 1
    print(
        f"wrote {POSTING_SKILLS_PATH.relative_to(PROJECT_ROOT)} "
        f"({posting_skill_rows:,} posting-skill rows)"
    )

    vocabulary = pd.DataFrame(
        [
            {
                "skill": skill,
                "postings": count,
                "pct_of_usable_postings": round(100 * count / usable, 2) if usable else 0.0,
            }
            for skill, count in sorted(skill_counts.items(), key=lambda item: (-item[1], item[0]))
        ]
    )
    vocabulary.to_csv(VOCAB_PATH, index=False)
    print(f"wrote {VOCAB_PATH.relative_to(PROJECT_ROOT)} ({len(vocabulary):,} skills)")

    cleaning_rows = [
        {"step": "raw rows loaded", "rows_before": raw_rows, "rows_after": raw_rows,
         "removed": 0, "flagged": 0, "reason": "source file"},
        {"step": "exact duplicates removed", "rows_before": raw_rows,
         "rows_after": len(deduped), "removed": exact_duplicates, "flagged": 0,
         "reason": "all 17 columns identical; kept first"},
        {"step": "potential duplicates flagged", "rows_before": len(deduped),
         "rows_after": len(deduped), "removed": 0, "flagged": potential_duplicates,
         "reason": "same title+company+location+posted date; kept"},
    ]
    running = len(deduped)
    for label, count, reason in [
        ("missing skill list", missing, "job_skills is null"),
        ("invalid skill list", invalid, "not a Python list or unparseable"),
        ("empty skill list", empty, "no non-empty skill after normalisation"),
    ]:
        cleaning_rows.append(
            {
                "step": label,
                "rows_before": running,
                "rows_after": running - count,
                "removed": count,
                "flagged": 0,
                "reason": reason,
            }
        )
        running -= count
    cleaning_rows.append(
        {
            "step": "usable rows",
            "rows_before": running,
            "rows_after": usable,
            "removed": 0,
            "flagged": 0,
            "reason": "at least one normalised skill",
        }
    )
    cleaning = pd.DataFrame(cleaning_rows)
    cleaning.to_csv(CLEANING_RESULTS_PATH, index=False)
    print(f"wrote {CLEANING_RESULTS_PATH.relative_to(PROJECT_ROOT)}")

    status_by_role = (
        deduped.groupby(["job_title_short", "skills_status"])
        .size()
        .unstack(fill_value=0)
        .reset_index()
    )
    status_by_role.to_csv(CLEANING_DIR / "skill_status_by_role.csv", index=False)
    print(f"wrote results/02_cleaning/skill_status_by_role.csv")

    alias_rows = alias_unique_counts(raw_sets)
    alias_frame = pd.DataFrame(alias_rows)
    alias_frame.to_csv(ALIAS_RESULTS_PATH, index=False)
    print(f"wrote {ALIAS_RESULTS_PATH.relative_to(PROJECT_ROOT)}")
    for row in alias_rows:
        print(
            f"  {row['canonical_skill']}: {row['unique_postings']:,} unique postings; "
            f"sum of variants {row['sum_variant_counts']:,}; "
            f"overcount {row['overcount']:,}"
        )

    print("build complete")


if __name__ == "__main__":
    main()
