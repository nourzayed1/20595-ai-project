"""04_verify.py - verification checks for the approved rules and CLI.

Writes results/04_verification/verification_results.csv and a summary.
Exits non-zero if any check fails.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from common import (
    CLEAN_PATH,
    PROJECT_ROOT,
    RAW_PATH,
    alias_unique_counts,
    city_component_match,
    classify_location,
    evaluate_sample,
    filter_sample,
    format_score,
    normalize_skill,
    parse_skill_list,
    rate,
    resolve_country,
    resolve_role,
)

OUT_DIR = PROJECT_ROOT / "results" / "04_verification"
RESULTS_PATH = OUT_DIR / "verification_results.csv"
SUMMARY_PATH = OUT_DIR / "verification_summary.md"

rows: list[dict] = []


def check(name: str, condition: bool, expected: str, actual: str, notes: str = "") -> None:
    rows.append(
        {
            "test": name,
            "passed": bool(condition),
            "expected": expected,
            "actual": actual,
            "notes": notes,
        }
    )
    print(f"{'PASS' if condition else 'FAIL'}  {name}")


def sample_lists(n: int, skills: set[str]) -> list[set[str]]:
    return [set(skills) for _ in range(n)]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Alias equivalence
    check(
        "alias_powerbi_normalises",
        normalize_skill("PowerBI") == normalize_skill("Power BI") == "power bi",
        "both -> power bi",
        f"{normalize_skill('PowerBI')} / {normalize_skill('Power BI')}",
    )
    lists = sample_lists(30, {"sql", "power bi", "python"})
    a = evaluate_sample(lists, ["powerbi"])
    b = evaluate_sample(lists, ["Power BI"])
    check(
        "alias_powerbi_same_score",
        a["score"] == b["score"],
        f"{a['score']}",
        f"{b['score']}",
    )
    check(
        "alias_nosql_normalises",
        normalize_skill("no-sql") == normalize_skill("NOSQL") == "nosql",
        "both -> nosql",
        f"{normalize_skill('no-sql')} / {normalize_skill('NOSQL')}",
    )

    # 2. Repeated / reordered skills
    lists = sample_lists(30, {"sql", "python", "tableau", "excel", "power bi"})
    s1 = evaluate_sample(lists, ["sql", "python", "tableau"])
    s2 = evaluate_sample(lists, ["tableau", "sql", "python", "sql", "SQL"])
    check(
        "repeat_reorder_same_score",
        s1["score"] == s2["score"],
        f"{s1['score']}",
        f"{s2['score']}",
    )

    # 3. Related but different skills
    check(
        "sql_vs_sql_server_distinct",
        normalize_skill("SQL") != normalize_skill("SQL Server"),
        "different",
        f"{normalize_skill('SQL')} != {normalize_skill('SQL Server')}",
    )
    lists = sample_lists(30, {"sql", "sql server"})
    result = evaluate_sample(lists, ["sql"])
    check(
        "sql_does_not_match_sql_server",
        result["score"] == 50.0 and [r["skill"] for r in result["matched"]] == ["sql"],
        "50.0 and matched=[sql]",
        f"{result['score']} and matched={[r['skill'] for r in result['matched']]}",
    )
    check(
        "java_vs_javascript_distinct",
        normalize_skill("Java") != normalize_skill("JavaScript"),
        "different",
        f"{normalize_skill('Java')} != {normalize_skill('JavaScript')}",
    )

    # 4. Empty user skills
    lists = sample_lists(30, {f"skill_{i}" for i in range(10)})
    empty_result = evaluate_sample(lists, [])
    check(
        "empty_skills_zero_coverage",
        empty_result["score"] == 0.0 and empty_result["rating"] == "Low",
        "0.0 / Low",
        f"{empty_result['score']} / {empty_result['rating']}",
    )

    # 5. Skill-list parsing
    check("parse_missing", parse_skill_list(np.nan)[0] == "missing", "missing", parse_skill_list(np.nan)[0])
    check("parse_invalid", parse_skill_list("not a list")[0] == "invalid", "invalid", parse_skill_list("not a list")[0])
    check("parse_empty", parse_skill_list("[]")[0] == "empty", "empty", parse_skill_list("[]")[0])
    check("parse_ok", parse_skill_list("['SQL']")[0] == "ok", "ok", parse_skill_list("['SQL']")[0])

    clean = pd.read_csv(CLEAN_PATH, low_memory=False)
    status_counts = clean["skills_status"].value_counts().to_dict()
    status_total = sum(status_counts.values())
    check(
        "derived_status_counts_add_up",
        status_total == len(clean),
        f"{len(clean)}",
        f"{status_total} ({status_counts})",
    )
    check(
        "derived_usable_count",
        int(status_counts.get("ok", 0)) == 668654,
        "668654",
        str(int(status_counts.get("ok", 0))),
    )
    check(
        "derived_rows_after_exact_dedupe",
        len(clean) == 785640,
        "785640",
        str(len(clean)),
    )

    # 6. Exclusions in filter_sample
    synthetic = pd.DataFrame(
        {
            "posting_id": [1, 2, 3, 4],
            "job_title_short": ["Data Analyst"] * 4,
            "job_country": ["United States"] * 4,
            "job_location": ["Austin, TX"] * 4,
            "search_location": ["Texas, United States"] * 4,
            "job_work_from_home": [False] * 4,
            "skills_status": ["ok", "missing", "invalid", "empty"],
            "skills_norm": ["sql|python", "", "", ""],
            "potential_duplicate": [False] * 4,
        }
    )
    filtered = filter_sample(synthetic, "Data Analyst", "United States")
    audit = filtered["audit"]
    check(
        "filter_excludes_bad_skill_lists",
        audit["usable"] == 1
        and audit["skills_missing"] == 1
        and audit["skills_invalid"] == 1
        and audit["skills_empty"] == 1,
        "usable=1, missing=1, invalid=1, empty=1",
        f"usable={audit['usable']}, missing={audit['skills_missing']}, "
        f"invalid={audit['skills_invalid']}, empty={audit['skills_empty']}",
    )

    # 7. Rating boundaries and display
    checks = [
        ("rating_80_exceptional", rate(80.0) == "Exceptional", "Exceptional", rate(80.0)),
        ("rating_79_999_good", rate(79.999) == "Good", "Good", rate(79.999)),
        ("rating_60_good", rate(60.0) == "Good", "Good", rate(60.0)),
        ("rating_59_999_moderate", rate(59.999) == "Moderate", "Moderate", rate(59.999)),
        ("rating_40_moderate", rate(40.0) == "Moderate", "Moderate", rate(40.0)),
        ("rating_39_999_low", rate(39.999) == "Low", "Low", rate(39.999)),
    ]
    for name, condition, expected, actual in checks:
        check(name, condition, expected, str(actual))
    check(
        "format_79_96_stays_good",
        format_score(79.96) == "79.96%" and rate(79.96) == "Good",
        "79.96% / Good",
        f"{format_score(79.96)} / {rate(79.96)}",
    )
    check(
        "format_59_999_not_60",
        not format_score(59.999).startswith("60."),
        "not 60.x",
        format_score(59.999),
    )

    # 8. Minimum sample
    lists29 = sample_lists(29, {f"skill_{i}" for i in range(10)})
    lists30 = sample_lists(30, {f"skill_{i}" for i in range(10)})
    r29 = evaluate_sample(lists29, ["skill_0"])
    r30 = evaluate_sample(lists30, ["skill_0"])
    check(
        "minimum_29_insufficient",
        r29["rating"] == "insufficient data" and not r29["meets_minimum"],
        "insufficient data",
        f"{r29['rating']} / meets={r29['meets_minimum']}",
    )
    check(
        "minimum_30_rated",
        r30["rating"] != "insufficient data" and r30["meets_minimum"],
        "rated",
        f"{r30['rating']} / meets={r30['meets_minimum']}",
    )

    # 9. Role and country resolution
    check(
        "unsupported_role_rejected",
        resolve_role("Management Consultant") is None,
        "None",
        str(resolve_role("Management Consultant")),
    )
    check(
        "supported_role_resolved",
        resolve_role("data analyst") == "Data Analyst",
        "Data Analyst",
        str(resolve_role("data analyst")),
    )
    countries = sorted(clean["job_country"].dropna().unique())
    check(
        "unsupported_country_rejected",
        resolve_country("Atlantis", countries) is None,
        "None",
        str(resolve_country("Atlantis", countries)),
    )
    check(
        "country_alias_resolved",
        resolve_country("USA", countries) == "United States",
        "United States",
        str(resolve_country("USA", countries)),
    )

    # 10. CLI messages for unsupported inputs
    env = None
    cli_role = subprocess.run(
        [sys.executable, "src/05_agent_cli.py"],
        cwd=PROJECT_ROOT,
        input="Management Consultant\n",
        capture_output=True,
        text=True,
        timeout=300,
        env=env,
    )
    check(
        "cli_unsupported_role_message",
        "Unsupported role" in cli_role.stdout
        and "management consulting" in cli_role.stdout,
        "clear unsupported-role message",
        "message present" if "Unsupported role" in cli_role.stdout else "missing",
    )
    cli_country = subprocess.run(
        [sys.executable, "src/05_agent_cli.py"],
        cwd=PROJECT_ROOT,
        input="Data Analyst\nAtlantis\n",
        capture_output=True,
        text=True,
        timeout=300,
        env=env,
    )
    check(
        "cli_unsupported_country_message",
        "Unsupported country" in cli_country.stdout,
        "clear unsupported-country message",
        "message present" if "Unsupported country" in cli_country.stdout else "missing",
    )

    # 11. Exact city matching
    city_checks = [
        ("city_new_york_matches", city_component_match("New York, NY", "New York"), True),
        ("city_york_rejects_new_york", city_component_match("New York, NY", "York"), False),
        ("city_london_rejects_greater_london", city_component_match("Greater London", "London"), False),
        ("city_london_matches_london_uk", city_component_match("London, UK", "London"), True),
        (
            "city_san_francisco_rejects_bay_area",
            city_component_match("San Francisco Bay Area", "San Francisco"),
            False,
        ),
        (
            "city_san_francisco_matches_ca",
            city_component_match("San Francisco, CA", "San Francisco"),
            True,
        ),
    ]
    for name, actual, expected in city_checks:
        check(name, actual == expected, str(expected), str(actual))

    # 12. Location classification
    location_checks = [
        ("loc_sudan_dc_uncertain", classify_location("Sudan", "Washington, DC", "Sudan"), "uncertain_contradictory"),
        ("loc_us_dc_code", classify_location("United States", "Washington, DC", "United States"), "code_consistent"),
        ("loc_canada_ca_ambiguous", classify_location("Canada", "Toronto, CA", "Canada"), "ambiguous_code"),
        ("loc_sudan_khartoum_label_only", classify_location("Sudan", "Khartoum", "Sudan"), "label_only"),
        ("loc_us_london_conflict", classify_location("United States", "London, UK", "United States"), "confirmed_conflict"),
        ("loc_uk_london_explicit", classify_location("United Kingdom", "London, UK", "United Kingdom"), "explicit_match"),
        ("loc_us_anywhere_remote", classify_location("United States", "Anywhere", "United States"), "unspecified_remote"),
        ("loc_missing_country", classify_location(np.nan, "Khartoum", "Sudan"), "missing_country"),
        ("loc_germany_de_ambiguous", classify_location("Germany", "Berlin, DE", "Germany"), "ambiguous_code"),
        ("loc_france_de_uncertain", classify_location("France", "Berlin, DE", "France"), "uncertain_contradictory"),
        ("loc_remote_usa_unspecified", classify_location("United States", "Remote, USA", "United States"), "unspecified_remote"),
    ]
    for name, actual, expected in location_checks:
        check(name, actual == expected, expected, actual)

    # 13. Alias frequency counting
    synthetic_alias = alias_unique_counts(
        [{"power bi"}, {"powerbi"}, {"power bi", "powerbi"}, {"sql"}]
    )
    power = next(row for row in synthetic_alias if row["canonical_skill"] == "power bi")
    check(
        "alias_unique_counts_once",
        power["unique_postings"] == 3
        and power["sum_variant_counts"] == 4
        and power["postings_with_both_variants"] == 1
        and power["overcount"] == 1,
        "unique=3, sum=4, both=1, overcount=1",
        f"unique={power['unique_postings']}, sum={power['sum_variant_counts']}, "
        f"both={power['postings_with_both_variants']}, overcount={power['overcount']}",
    )

    real_alias = pd.read_csv(PROJECT_ROOT / "results" / "02_aliases" / "alias_unique_counts.csv")
    check("real_alias_has_8_groups", len(real_alias) == 8, "8", str(len(real_alias)))
    consistent = bool(
        (
            (real_alias["unique_postings"] + real_alias["overcount"])
            == real_alias["sum_variant_counts"]
        ).all()
        and (
            real_alias["overcount"] == real_alias["postings_with_both_variants"]
        ).all()
    )
    check(
        "real_alias_unique_plus_overcount_equals_sum",
        consistent,
        "unique + overcount == sum; overcount == both",
        "consistent" if consistent else real_alias.to_string(),
    )
    power_real = real_alias[real_alias["canonical_skill"] == "power bi"].iloc[0]
    check(
        "real_powerbi_counts",
        int(power_real["unique_postings"]) == 98277
        and int(power_real["overcount"]) == 34,
        "unique=98277, overcount=34",
        f"unique={int(power_real['unique_postings'])}, overcount={int(power_real['overcount'])}",
    )

    # 14. Raw hash
    manifest = json.loads((PROJECT_ROOT / "results" / "00_manifest.json").read_text())
    digest = hashlib.sha256()
    with RAW_PATH.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    check(
        "raw_hash_unchanged",
        digest.hexdigest() == manifest["raw_sha256"],
        manifest["raw_sha256"],
        digest.hexdigest(),
    )

    # 15. Duplicate handling
    cleaning = pd.read_csv(PROJECT_ROOT / "results" / "02_cleaning" / "cleaning_counts.csv")
    flagged_row = cleaning.loc[cleaning["step"] == "potential duplicates flagged"].iloc[0]
    check(
        "potential_duplicates_flagged_not_deleted",
        int(flagged_row["flagged"]) == 1419 and len(clean) == 785640,
        "1419 flagged; 785640 retained",
        f"{int(flagged_row['flagged'])} flagged; {len(clean)} retained",
    )

    results = pd.DataFrame(rows)
    results.to_csv(RESULTS_PATH, index=False)

    passed = int(results["passed"].sum())
    failed = int((~results["passed"]).sum())
    summary = [
        "# Verification summary",
        "",
        f"Run: {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        f"Checks: {len(results)}",
        f"Passed: {passed}",
        f"Failed: {failed}",
        "",
        "| Test | Result | Expected | Actual |",
        "|---|---|---|---|",
    ]
    for row in rows:
        summary.append(
            f"| {row['test']} | {'PASS' if row['passed'] else 'FAIL'} | "
            f"{row['expected']} | {row['actual']} |"
        )
    SUMMARY_PATH.write_text("\n".join(summary) + "\n", encoding="utf-8")

    print(f"\n{passed} passed, {failed} failed")
    print(f"wrote {RESULTS_PATH.relative_to(PROJECT_ROOT)}")
    print(f"wrote {SUMMARY_PATH.relative_to(PROJECT_ROOT)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
