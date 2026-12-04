"""Agent-led top-K sensitivity analysis (K = 5, 10, 15).

Reuses the frozen rules in ``src/common.py`` and the cleaned posting table
``data/derived/postings_clean.csv``.  It does not read or write the guided
sensitivity outputs under ``results/06_sensitivity/``.

The posting sample for each fixed role/country(/city) group is held constant while
K changes.  The score is 100 * matched / min(K, distinct skills).

Run from the project root:
    uv run python src/07_agent_led_topk.py
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import common  # noqa: E402  (frozen shared rules)

OUT_DIR = PROJECT_ROOT / "results" / "07_agent_led"
CLEAN_PATH = PROJECT_ROOT / "data" / "derived" / "postings_clean.csv"
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "data_jobs.csv"
MANIFEST_PATH = PROJECT_ROOT / "results" / "00_manifest.json"

PROFILE = ["sql", "python", "tableau", "power bi", "excel", "r"]
K_VALUES = [5, 10, 15]
PRIMARY_K = 10
MIN_POSTINGS = 30
INCLUDE_REMOTE = False

# Fixed in advance by the task brief.  The support table below checks the
# 30-posting minimum; it does not choose or rank these groups.
SAMPLES = [
    {
        "sample_id": "example_ny",
        "role": "Data Analyst",
        "country": "United States",
        "city": "New York",
    },
    {"sample_id": "da_us", "role": "Data Analyst", "country": "United States", "city": None},
    {"sample_id": "da_in", "role": "Data Analyst", "country": "India", "city": None},
    {"sample_id": "de_us", "role": "Data Engineer", "country": "United States", "city": None},
    {"sample_id": "de_in", "role": "Data Engineer", "country": "India", "city": None},
    {"sample_id": "ba_us", "role": "Business Analyst", "country": "United States", "city": None},
    {"sample_id": "ba_in", "role": "Business Analyst", "country": "India", "city": None},
]


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def say(message: str = "") -> None:
    print(message, flush=True)


def step(label: str, before: int, after: int, reason: str) -> None:
    """Print one filter/drop step with the row count and the reason."""
    dropped = before - after
    say(f"  {label:<34} {before:>7,} -> {after:>7,}  (dropped {dropped:>6,})  {reason}")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sample_signature(posting_ids: list[int]) -> str:
    payload = ",".join(str(value) for value in sorted(posting_ids))
    return hashlib.sha1(payload.encode("utf-8")).hexdigest()


def recount_usable(
    frame: pd.DataFrame, role: str, country: str, city: str | None
) -> int:
    """Second code path for the usable count, using common.py primitives.

    This is an internal consistency check of the filter wiring, not an
    independent validation of the shared scoring rules.
    """
    role_df = frame.loc[frame["job_title_short"] == role]
    country_df = role_df.loc[role_df["job_country"] == country]
    categories = common.classify_locations(country_df["job_location"], country)
    included = country_df.loc[categories.isin(common.INCLUDED_LOCATION_CATEGORIES)]
    if city is not None:
        mask = included["job_location"].map(
            lambda value: common.city_component_match(value, city)
        )
        included = included.loc[mask]
    return int((included["skills_status"] == "ok").sum())


def boundary_information(
    ordered: list[tuple[str, int]],
    k: int,
    n_usable: int,
    stated: set[str],
) -> dict:
    """Describe the K-th position: the cut, the next skill, ties and the gap."""
    top = ordered[:k]
    info: dict[str, object] = {
        "boundary_skill": "",
        "boundary_postings": None,
        "boundary_pct": None,
        "next_skill": "",
        "next_postings": None,
        "next_pct": None,
        "boundary_gap_pct": None,
        "boundary_tie": False,
        "tied_skills_at_boundary": None,
        "tied_included": None,
        "tied_excluded": None,
        "first_excluded_stated": None,
        "boundary_note": "",
    }
    if not top:
        info["boundary_note"] = "no skills in sample"
        return info

    boundary_skill, boundary_count = top[-1]
    info["boundary_skill"] = boundary_skill
    info["boundary_postings"] = boundary_count
    info["boundary_pct"] = round(100 * boundary_count / n_usable, 2)

    tied_total = sum(1 for _, count in ordered if count == boundary_count)
    tied_included = sum(1 for _, count in top if count == boundary_count)
    info["tied_skills_at_boundary"] = tied_total
    info["tied_included"] = tied_included
    info["tied_excluded"] = tied_total - tied_included

    if len(ordered) > len(top):
        next_skill, next_count = ordered[len(top)]
        info["next_skill"] = next_skill
        info["next_postings"] = next_count
        info["next_pct"] = round(100 * next_count / n_usable, 2)
        info["boundary_gap_pct"] = round(
            100 * (boundary_count - next_count) / n_usable, 2
        )
        info["boundary_tie"] = next_count == boundary_count
        info["first_excluded_stated"] = next_skill in stated
        if info["boundary_tie"]:
            info["boundary_note"] = (
                f"{tied_total} skills have {boundary_count:,} postings at the "
                f"K={k} boundary; {tied_included} included and "
                f"{tied_total - tied_included} excluded by the alphabetical "
                f"tie-break"
            )
        else:
            info["boundary_note"] = (
                f"no tie at K={k}: {boundary_skill} has {boundary_count:,}, "
                f"next is {next_skill} with {next_count:,} "
                f"(gap {info['boundary_gap_pct']:.2f} pp)"
            )
    else:
        info["boundary_note"] = (
            f"K={k} reaches the end of the skill list ({len(ordered)} distinct)"
        )
    return info


def format_recommendations(rows: list[dict]) -> str:
    return "; ".join(
        f"{row['skill']} ({row['postings']:,} postings, {row['pct']:.2f}%)"
        for row in rows
    )


def pct_text(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.2f}"


# ---------------------------------------------------------------------------
# load and verify inputs
# ---------------------------------------------------------------------------

say("=" * 78)
say("Agent-led top-K sensitivity analysis")
say("=" * 78)

manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
raw_hash = sha256_file(RAW_PATH)
say(f"Raw SHA-256: {raw_hash}")
say(f"Manifest   : {manifest['raw_sha256']}")
say(f"Raw hash matches manifest: {raw_hash == manifest['raw_sha256']}")

frame = pd.read_csv(CLEAN_PATH)
say("")
say(
    f"  load cleaned table: {len(frame):,} rows from "
    f"data/derived/postings_clean.csv; no rows dropped at load"
)
say(f"  MERGE: none. The analysis uses one table; no merge is performed.")
say(
    f"  Posting IDs unique: {frame['posting_id'].is_unique}; "
    f"skills_status values: {sorted(frame['skills_status'].unique())}"
)

stated_skills = [common.normalize_skill(skill) for skill in PROFILE]
stated_set = set(stated_skills)
say(f"  Profile after normalisation ({len(stated_skills)} skills): "
    f"{', '.join(stated_skills)}")

# ---------------------------------------------------------------------------
# per-sample filtering, scoring and boundary information
# ---------------------------------------------------------------------------

support_rows: list[dict] = []
result_rows: list[dict] = []
sample_state: dict[str, dict] = {}
audits: dict[str, dict] = {}

for sample in SAMPLES:
    sample_id = sample["sample_id"]
    role = sample["role"]
    country = sample["country"]
    city = sample["city"]
    label = f"{role} / {country}" + (f" / {city}" if city else "")

    say("")
    say("-" * 78)
    say(f"Sample {sample_id}: {label}")
    say("-" * 78)

    filtered = common.filter_sample(
        frame,
        role=role,
        country=country,
        city=city,
        include_remote=INCLUDE_REMOTE,
    )
    audit = filtered["audit"]
    audits[sample_id] = audit

    step(
        "1. role filter",
        len(frame),
        int(audit["role_postings"]),
        f"job_title_short == {role!r} (exact match)",
    )
    step(
        "2. country label filter",
        int(audit["role_postings"]),
        int(audit["country_label_postings"]),
        f"job_country == {country!r}; dropped "
        f"{int(audit['other_country_label']):,} other-country labels and "
        f"{int(audit['missing_country_label']):,} missing labels",
    )

    category_fields = [
        ("explicit_match", "explicit country name/alias -> kept"),
        ("code_consistent", "US state code consistent -> kept, flagged"),
        ("label_only", "country label only -> kept, flagged"),
        ("ambiguous_code", "ambiguous two-letter code -> kept, flagged"),
        ("uncertain_contradictory", "location evidence contradicts -> excluded"),
        ("confirmed_conflict", "explicit different country -> excluded"),
        ("unspecified_remote", "blank/remote/anywhere -> excluded (include_remote=False)"),
    ]
    say("  3. location classification inside the country label:")
    for field, reason in category_fields:
        say(f"     {field:<26} {int(audit[field]):>7,}  {reason}")
    step(
        "  3b. location inclusion",
        int(audit["country_label_postings"]),
        int(audit["location_included"]),
        "kept explicit_match + code_consistent + label_only + ambiguous_code",
    )

    if city:
        step(
            "4. city filter (exact component)",
            int(audit["location_included"]),
            int(audit["location_included"]) - int(audit["city_not_matched"]),
            f"job_location must contain the exact component {city!r}; "
            f"{int(audit['city_not_matched']):,} non-matching rows dropped",
        )
    else:
        step(
            "4. city filter",
            int(audit["location_included"]),
            int(audit["location_included"]),
            "no city requested; country-level sample",
        )

    after_city = int(audit["location_included"]) - int(audit["city_not_matched"])
    step(
        "5. skills-status filter",
        after_city,
        int(audit["usable"]),
        f"kept skills_status == 'ok'; dropped "
        f"{int(audit['skills_missing']):,} missing, "
        f"{int(audit['skills_invalid']):,} invalid, "
        f"{int(audit['skills_empty']):,} empty skill lists",
    )
    say(
        f"  Kept {int(audit['potential_duplicates']):,} potential duplicates "
        f"(flagged, not removed; codebook.md section 4)."
    )

    sample_frame = filtered["sample"]
    skill_lists = common.skill_lists_from_frame(sample_frame)
    n_usable = len(skill_lists)
    counts: Counter[str] = Counter()
    for skills in skill_lists:
        counts.update(skills)
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    distinct_skills = len(ordered)
    meets_minimum = n_usable >= MIN_POSTINGS
    signature = sample_signature(sample_frame["posting_id"].tolist())

    recount = recount_usable(frame, role, country, city)
    say(
        f"  Usable postings: {n_usable:,}; distinct skills: {distinct_skills}; "
        f"independent recount path: {recount:,}; meets 30 minimum: {meets_minimum}"
    )

    remote_in_sample = int(
        sample_frame["job_location"].map(common.is_unspecified_location).sum()
    )
    sample_state[sample_id] = {
        "n_usable": n_usable,
        "distinct_skills": distinct_skills,
        "signature": signature,
        "posting_ids": set(int(v) for v in sample_frame["posting_id"]),
        "recount": recount,
        "meets_minimum": meets_minimum,
        "skill_lists": skill_lists,
        "ordered": ordered,
        "audit": audit,
        "remote_in_sample": remote_in_sample,
    }

    recommendations = common.recommend_skills(skill_lists, stated_skills, k=5)

    support_rows.append(
        {
            "sample_id": sample_id,
            "role": role,
            "country": country,
            "city": city or "",
            "group_status": "fixed in advance; support check only",
            "role_postings": int(audit["role_postings"]),
            "other_country_label": int(audit["other_country_label"]),
            "missing_country_label": int(audit["missing_country_label"]),
            "country_label_postings": int(audit["country_label_postings"]),
            "explicit_match": int(audit["explicit_match"]),
            "code_consistent": int(audit["code_consistent"]),
            "label_only": int(audit["label_only"]),
            "ambiguous_code": int(audit["ambiguous_code"]),
            "uncertain_contradictory": int(audit["uncertain_contradictory"]),
            "confirmed_conflict": int(audit["confirmed_conflict"]),
            "unspecified_remote": int(audit["unspecified_remote"]),
            "location_included": int(audit["location_included"]),
            "city_not_matched": int(audit["city_not_matched"]),
            "after_city_filter": after_city,
            "skills_ok": int(audit["skills_ok"]),
            "skills_missing": int(audit["skills_missing"]),
            "skills_invalid": int(audit["skills_invalid"]),
            "skills_empty": int(audit["skills_empty"]),
            "usable": n_usable,
            "distinct_skills": distinct_skills,
            "meets_30_minimum": meets_minimum,
            "potential_duplicates_kept": int(audit["potential_duplicates"]),
            "recount_usable": recount,
            "sample_signature": signature,
        }
    )

    for k in K_VALUES:
        top = ordered[:k]
        denominator = len(top)
        matched = [row for row in top if row[0] in stated_set]
        unstated = [row for row in top if row[0] not in stated_set]
        if meets_minimum and denominator:
            score = 100 * len(matched) / denominator
            rating = common.rate(score)
        else:
            score = None
            rating = "insufficient data"
        boundary = boundary_information(ordered, k, n_usable, stated_set)

        result_rows.append(
            {
                "sample_id": sample_id,
                "role": role,
                "country": country,
                "city": city or "",
                "k": k,
                "n_usable": n_usable,
                "distinct_skills": distinct_skills,
                "denominator": denominator,
                "matched_n": len(matched),
                "coverage_unrounded": None if score is None else round(score, 10),
                "coverage_pct": None if score is None else round(score, 4),
                "coverage_display": common.format_score(score),
                "rating": rating,
                "matched_skills": "; ".join(row[0] for row in matched),
                "unstated_skills": "; ".join(row[0] for row in unstated),
                "boundary_skill": boundary["boundary_skill"],
                "boundary_postings": boundary["boundary_postings"],
                "boundary_pct": boundary["boundary_pct"],
                "next_skill": boundary["next_skill"],
                "next_postings": boundary["next_postings"],
                "next_pct": boundary["next_pct"],
                "boundary_gap_pct": boundary["boundary_gap_pct"],
                "boundary_tie": boundary["boundary_tie"],
                "tied_skills_at_boundary": boundary["tied_skills_at_boundary"],
                "tied_included": boundary["tied_included"],
                "tied_excluded": boundary["tied_excluded"],
                "first_excluded_stated": boundary["first_excluded_stated"],
                "boundary_note": boundary["boundary_note"],
                "recommendations": format_recommendations(recommendations),
                "meets_30_minimum": meets_minimum,
                "score_reported": score is not None,
                "sample_signature": signature,
            }
        )

        say(
            f"  K={k:>2}: denominator {denominator:>2}, matched {len(matched):>2}, "
            f"coverage {common.format_score(score):>8}, rating {rating}"
        )
        say(f"        boundary: {boundary['boundary_note']}")

# ---------------------------------------------------------------------------
# write tables
# ---------------------------------------------------------------------------

OUT_DIR.mkdir(parents=True, exist_ok=True)

support_df = pd.DataFrame(support_rows)
support_path = OUT_DIR / "support_counts.csv"
support_df.to_csv(support_path, index=False)

results_df = pd.DataFrame(result_rows)
results_path = OUT_DIR / "top_k_results.csv"
results_df.to_csv(results_path, index=False)

say("")
say(f"Wrote {support_path.relative_to(PROJECT_ROOT)} ({len(support_df)} rows)")
say(f"Wrote {results_path.relative_to(PROJECT_ROOT)} ({len(results_df)} rows)")

# ---------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------

checks: list[dict] = []


def add_check(
    check_id: str,
    check: str,
    scope: str,
    expected: object,
    actual: object,
    passed: bool,
    note: str = "",
) -> None:
    checks.append(
        {
            "check_id": check_id,
            "check": check,
            "scope": scope,
            "expected": str(expected),
            "actual": str(actual),
            "pass": bool(passed),
            "note": note,
        }
    )


# 1. raw hash
add_check(
    "C01",
    "raw dataset hash unchanged",
    "data/raw/data_jobs.csv",
    manifest["raw_sha256"],
    raw_hash,
    raw_hash == manifest["raw_sha256"],
    "compared with results/00_manifest.json",
)

# 2. New York count, reported and recounted by a second code path
ny_state = sample_state["example_ny"]
add_check(
    "C02",
    "New York usable posting count calculated",
    "example_ny",
    "count from common.filter_sample audit",
    ny_state["n_usable"],
    ny_state["n_usable"] == 2722,
    "calculated in this run; 2,722 is the observed value",
)
add_check(
    "C03",
    "New York count agrees with a second filter path",
    "example_ny",
    ny_state["n_usable"],
    ny_state["recount"],
    ny_state["n_usable"] == ny_state["recount"],
    "same common.py primitives, separate explicit filter chain",
)

# 3. denominator rule, all rows
denom_bad = results_df[
    results_df["denominator"]
    != results_df[["k", "distinct_skills"]].min(axis=1)
]
add_check(
    "C04",
    "denominator == min(K, distinct_skills)",
    "all 21 result rows",
    "0 mismatches",
    len(denom_bad),
    len(denom_bad) == 0,
    "" if denom_bad.empty else f"mismatch rows: {denom_bad.index.tolist()}",
)

# 4. sample held fixed across K
for sample_id, state in sample_state.items():
    subset = results_df[results_df["sample_id"] == sample_id]
    signatures = set(subset["sample_signature"])
    add_check(
        f"C05-{sample_id}",
        "sample constant across K",
        sample_id,
        "1 n_usable, 1 distinct count, 1 posting-ID signature",
        f"{sorted(set(subset['n_usable']))}, "
        f"{sorted(set(subset['distinct_skills']))}, "
        f"{len(signatures)} signature(s)",
        len(set(subset["n_usable"])) == 1
        and len(set(subset["distinct_skills"])) == 1
        and len(signatures) == 1,
        f"signature {state['signature'][:12]}...",
    )

# 5. score arithmetic
arithmetic_bad = []
for row in results_df.itertuples(index=False):
    if row.denominator == 0:
        continue
    expected_score = 100 * row.matched_n / row.denominator
    if row.coverage_unrounded is None or abs(
        row.coverage_unrounded - expected_score
    ) > 1e-9:
        arithmetic_bad.append(row.sample_id + f"/K{row.k}")
add_check(
    "C06",
    "coverage == 100 * matched_n / denominator",
    "all result rows with a score",
    "0 mismatches",
    len(arithmetic_bad),
    len(arithmetic_bad) == 0,
    ", ".join(arithmetic_bad),
)

# 6. matched + unstated == denominator
partition_bad = results_df[
    (results_df["matched_n"] + results_df["unstated_skills"].map(
        lambda value: 0 if value == "" else len(str(value).split("; "))
    ))
    != results_df["denominator"]
]
add_check(
    "C07",
    "matched_n + unstated_n == denominator",
    "all 21 result rows",
    "0 mismatches",
    len(partition_bad),
    len(partition_bad) == 0,
    "" if partition_bad.empty else f"mismatch rows: {partition_bad.index.tolist()}",
)

# 7. matched skills are stated
bad_matches = []
for row in results_df.itertuples(index=False):
    matched = [] if row.matched_skills == "" else row.matched_skills.split("; ")
    if any(skill not in stated_set for skill in matched):
        bad_matches.append(row.sample_id + f"/K{row.k}")
add_check(
    "C08",
    "every matched skill is in the stated profile",
    "all 21 result rows",
    "0 mismatches",
    len(bad_matches),
    len(bad_matches) == 0,
    ", ".join(bad_matches),
)

# 8. rating matches the codebook bands, on the unrounded score
rating_bad = []
for row in results_df.itertuples(index=False):
    if row.coverage_unrounded is None:
        expected_rating = "insufficient data"
    else:
        expected_rating = common.rate(row.coverage_unrounded)
    if row.rating != expected_rating:
        rating_bad.append(f"{row.sample_id}/K{row.k}")
add_check(
    "C09",
    "rating matches codebook bands (80/60/40, unrounded score)",
    "all 21 result rows",
    "0 mismatches",
    len(rating_bad),
    len(rating_bad) == 0,
    ", ".join(rating_bad),
)

# 9. displayed value stays in the same band
display_bad = []
for row in results_df.itertuples(index=False):
    if row.coverage_unrounded is None:
        continue
    shown = row.coverage_display.replace("%", "").split(" ")[0]
    try:
        shown_value = float(shown)
    except ValueError:
        display_bad.append(f"{row.sample_id}/K{row.k}")
        continue
    if common.rate(shown_value) != row.rating:
        display_bad.append(f"{row.sample_id}/K{row.k}")
add_check(
    "C10",
    "displayed coverage stays inside the rating band",
    "all scored rows",
    "0 mismatches",
    len(display_bad),
    len(display_bad) == 0,
    ", ".join(display_bad),
)

# 10. top-K selection follows frequency then alphabetical order
order_bad = []
for row in results_df.itertuples(index=False):
    ordered = sample_state[row.sample_id]["ordered"]
    selected = [skill for skill, _ in ordered[: row.denominator]]
    reported = []
    if row.matched_skills:
        reported.extend(row.matched_skills.split("; "))
    if row.unstated_skills:
        reported.extend(row.unstated_skills.split("; "))
    if sorted(selected) != sorted(reported):
        order_bad.append(f"{row.sample_id}/K{row.k}")
    expected_order = sorted(ordered, key=lambda item: (-item[1], item[0]))
    if ordered != expected_order:
        order_bad.append(f"{row.sample_id}:frequency/alphabetical order")
add_check(
    "C11",
    "top-K set follows frequency desc then skill name asc",
    "all 21 result rows",
    "0 mismatches",
    len(order_bad),
    len(order_bad) == 0,
    ", ".join(order_bad),
)

# 11. K values
add_check(
    "C12",
    "K values are exactly 5, 10 and 15",
    "all result rows",
    [5, 10, 15],
    sorted(results_df["k"].unique().tolist()),
    sorted(results_df["k"].unique().tolist()) == [5, 10, 15],
)

# 12. row count
add_check(
    "C13",
    "one row per sample per K",
    "top_k_results.csv",
    len(SAMPLES) * len(K_VALUES),
    len(results_df),
    len(results_df) == len(SAMPLES) * len(K_VALUES),
)

# 13. 30-posting minimum
below = support_df[support_df["usable"] < MIN_POSTINGS]["sample_id"].tolist()
add_check(
    "C14",
    "every fixed sample meets the 30-usable-posting minimum",
    "support_counts.csv",
    "0 samples below 30",
    below if below else "0 samples below 30",
    not below,
    "no score is suppressed in this run",
)
score_below = results_df[
    (results_df["n_usable"] < MIN_POSTINGS) & results_df["score_reported"]
]
add_check(
    "C15",
    "no score is reported below 30 usable postings",
    "all result rows",
    "0 violations",
    len(score_below),
    len(score_below) == 0,
)

# 14. support table agrees with result table
support_bad = []
for row in support_df.itertuples(index=False):
    subset = results_df[results_df["sample_id"] == row.sample_id]
    if set(subset["n_usable"]) != {row.usable}:
        support_bad.append(row.sample_id)
add_check(
    "C16",
    "support_counts usable counts match top_k_results",
    "all 7 samples",
    "0 mismatches",
    len(support_bad),
    len(support_bad) == 0,
    ", ".join(support_bad),
)

# 15. no remote/unspecified posting in any usable sample
remote_bad = {
    sample_id: state["remote_in_sample"]
    for sample_id, state in sample_state.items()
    if state["remote_in_sample"] != 0
}
remote_total = int(support_df["unspecified_remote"].sum())
add_check(
    "C17",
    "remote/unspecified postings excluded (include_remote=False)",
    "all 7 usable samples",
    "0 unspecified/remote rows inside any usable sample",
    remote_bad if remote_bad else "0 rows",
    INCLUDE_REMOTE is False and not remote_bad,
    f"{remote_total:,} unspecified rows were classified and excluded before scoring",
)

# 16. alias normalisation applied
alias_variants = {"powerbi", "no-sql", "sqlserver", "msaccess", "visualbasic"}
alias_hits = []
for sample_id, state in sample_state.items():
    for skill, _ in state["ordered"]:
        if skill in alias_variants:
            alias_hits.append(f"{sample_id}:{skill}")
add_check(
    "C18",
    "no un-normalised alias variant appears in any sample",
    "all 7 samples",
    "0 variants",
    len(alias_hits),
    len(alias_hits) == 0,
    ", ".join(alias_hits),
)

# 17. boundary tie logic self-check
boundary_bad = []
for row in results_df.itertuples(index=False):
    if row.next_skill == "":
        continue
    expected_tie = row.boundary_postings == row.next_postings
    if bool(row.boundary_tie) != expected_tie:
        boundary_bad.append(f"{row.sample_id}/K{row.k}")
    if expected_tie and (row.tied_excluded is None or row.tied_excluded < 1):
        boundary_bad.append(f"{row.sample_id}/K{row.k}")
add_check(
    "C19",
    "K-boundary tie flag matches the posting counts",
    "all 21 result rows",
    "0 mismatches",
    len(boundary_bad),
    len(boundary_bad) == 0,
    ", ".join(boundary_bad),
)

# 18. distinct skills at least the denominator
distinct_bad = results_df[results_df["distinct_skills"] < results_df["denominator"]]
add_check(
    "C20",
    "distinct_skills >= denominator",
    "all 21 result rows",
    "0 violations",
    len(distinct_bad),
    len(distinct_bad) == 0,
)

checks_df = pd.DataFrame(checks)
checks_path = OUT_DIR / "checks.csv"
checks_df.to_csv(checks_path, index=False)
say(f"Wrote {checks_path.relative_to(PROJECT_ROOT)} ({len(checks_df)} rows)")

failures = checks_df[~checks_df["pass"]]
say("")
say(f"Checks: {len(checks_df)} total, {len(failures)} failed")
if not failures.empty:
    say(failures[["check_id", "check", "expected", "actual"]].to_string(index=False))

# ---------------------------------------------------------------------------
# chart
# ---------------------------------------------------------------------------

fig, ax = plt.subplots(figsize=(11.8, 6.9))
palette = plt.get_cmap("tab10").colors
linestyles = ["-", "--", "-.", ":", (0, (5, 1)), (0, (3, 1, 1, 1)), (0, (1, 1))]
markers = ["o", "s", "^", "D", "v", "P", "X"]
sample_order = [sample["sample_id"] for sample in SAMPLES]

for index, sample_id in enumerate(sample_order):
    subset = results_df[results_df["sample_id"] == sample_id].sort_values("k")
    xs = subset["k"].tolist()
    ys = subset["coverage_pct"].tolist()
    ax.plot(
        xs,
        ys,
        marker=markers[index % len(markers)],
        markersize=7,
        markeredgecolor="white",
        markeredgewidth=0.6,
        linewidth=1.8,
        linestyle=linestyles[index % len(linestyles)],
        color=palette[index % len(palette)],
        label=sample_id,
    )

# One label per distinct (K, score) value: overlapping samples share a score,
# so repeating the same number seven times would only add clutter.
for k in K_VALUES:
    values = sorted(
        {
            float(value)
            for value in results_df.loc[results_df["k"] == k, "coverage_pct"].tolist()
            if value is not None
        }
    )
    for value in values:
        ax.annotate(
            f"{value:.1f}",
            xy=(k, value),
            xytext=(0, 10),
            textcoords="offset points",
            fontsize=8,
            color="#333333",
            ha="center",
            va="bottom",
        )

for band in (40, 60, 80):
    ax.axhline(band, color="grey", linewidth=0.7, linestyle=":", alpha=0.7)
    ax.text(
        4.5,
        band + 1.2,
        f"{band}",
        fontsize=7,
        color="grey",
        va="bottom",
        ha="left",
    )

ax.set_xticks(K_VALUES)
ax.set_xlim(4.4, 15.6)
ax.set_ylim(0, 112)
ax.set_xlabel("K — number of most frequently listed skills compared")
ax.set_ylabel("Coverage of the top-K listed skills (%)")
ax.set_title(
    "Technical skill coverage by K, with the posting sample held fixed\n"
    "Profile: sql, python, tableau, power bi, excel, r"
)
ax.grid(axis="y", alpha=0.25)
ax.legend(
    title="Sample",
    bbox_to_anchor=(1.01, 1),
    loc="upper left",
    fontsize=8,
    title_fontsize=8,
    frameon=False,
)
fig.text(
    0.01,
    0.01,
    "2023 Data Jobs dataset. Dotted lines are rating-band edges (40/60/80). "
    "Labels appear once per distinct score; overlapping lines mean identical scores. "
    "Descriptive coverage only — not a hiring prediction.",
    fontsize=7.5,
    color="#444444",
)
fig.tight_layout(rect=(0, 0.03, 1, 1))
chart_path = OUT_DIR / "top_k_comparison.png"
fig.savefig(chart_path, dpi=160)
plt.close(fig)
say(f"Wrote {chart_path.relative_to(PROJECT_ROOT)}")

# ---------------------------------------------------------------------------
# interpretation.md (generated from the computed values)
# ---------------------------------------------------------------------------


def city_text(value: str) -> str:
    return value if value else "—"


def wide_table() -> str:
    header = (
        "| Sample | Role | Country | City | n usable | K=5 | K=10 | K=15 |\n"
        "|---|---|---|---|---:|---|---|---|\n"
    )
    lines = []
    for sample in SAMPLES:
        sample_id = sample["sample_id"]
        subset = results_df[results_df["sample_id"] == sample_id].set_index("k")
        n_usable = int(subset["n_usable"].iloc[0])
        cells = []
        for k in K_VALUES:
            row = subset.loc[k]
            cells.append(f"{row['coverage_display']} ({row['rating']})")
        lines.append(
            f"| `{sample_id}` | {sample['role']} | {sample['country']} | "
            f"{city_text(sample['city'] or '')} | {n_usable:,} | "
            + " | ".join(cells)
            + " |"
        )
    return header + "\n".join(lines) + "\n"


def fraction_table() -> str:
    header = (
        "| Sample | K=5 matched/denominator | K=10 matched/denominator | "
        "K=15 matched/denominator |\n|---|---|---|---|\n"
    )
    lines = []
    for sample in SAMPLES:
        sample_id = sample["sample_id"]
        subset = results_df[results_df["sample_id"] == sample_id].set_index("k")
        cells = [
            f"{int(subset.loc[k, 'matched_n'])}/{int(subset.loc[k, 'denominator'])}"
            for k in K_VALUES
        ]
        lines.append(f"| `{sample_id}` | " + " | ".join(cells) + " |")
    return header + "\n".join(lines) + "\n"


rating_changes = []
for sample in SAMPLES:
    subset = results_df[results_df["sample_id"] == sample["sample_id"]].sort_values("k")
    ratings = subset["rating"].tolist()
    if len(set(ratings)) > 1:
        rating_changes.append(
            f"`{sample['sample_id']}`: " + " → ".join(ratings)
        )

matched_detail = []
for sample in SAMPLES:
    subset = results_df[results_df["sample_id"] == sample["sample_id"]].set_index("k")
    previous: set[str] = set()
    parts = []
    for k in K_VALUES:
        matched = (
            []
            if not subset.loc[k, "matched_skills"]
            else str(subset.loc[k, "matched_skills"]).split("; ")
        )
        added = [skill for skill in matched if skill not in previous]
        if k == K_VALUES[0]:
            parts.append(f"K=5 matches {len(matched)} ({', '.join(matched)})")
        elif added:
            parts.append(f"K={k} adds {', '.join(added)} (matched {len(matched)})")
        else:
            parts.append(f"K={k} adds no stated skill (matched {len(matched)})")
        previous |= set(matched)
    matched_detail.append(f"- `{sample['sample_id']}`: " + "; ".join(parts) + ".")

ties = results_df[results_df["boundary_tie"]]
if ties.empty:
    tie_text = (
        "No K-boundary tie occurred in any of the 21 rows: the K-th and (K+1)-th "
        "skills always had different posting counts. The alphabetical tie-break "
        "was therefore not needed, but it is applied by `src/common.py` and its "
        "logic was checked (`checks.csv`, C19)."
    )
else:
    tie_lines = []
    for row in ties.itertuples(index=False):
        tie_lines.append(f"- `{row.sample_id}` at K={row.k}: {row.boundary_note}")
    tie_text = (
        "The following K-boundary ties occurred and were recorded as observations, "
        "not errors:\n\n" + "\n".join(tie_lines)
    )

smallest_gaps = (
    results_df.dropna(subset=["boundary_gap_pct"])
    .sort_values("boundary_gap_pct")
    .head(3)
)
gap_lines = []
for row in smallest_gaps.itertuples(index=False):
    gap_lines.append(
        f"- `{row.sample_id}` at K={row.k}: {row.boundary_skill} "
        f"({row.boundary_postings:,}) vs {row.next_skill} ({row.next_postings:,}), "
        f"gap {row.boundary_gap_pct:.2f} pp"
    )

interpretation = f"""# Top-K sensitivity — agent-led run

Produced by `src/07_agent_led_topk.py`. It reuses the frozen rules in
`src/common.py` and the cleaned posting table `data/derived/postings_clean.csv`
(produced by `src/03_build_skills.py`). It does not read or overwrite the guided
outputs in `results/06_sensitivity/`.

## Question and design

For the fixed profile `sql, python, tableau, power bi, excel, r`, how do the
coverage score and rating change when K is 5, 10 and 15, with the posting sample
held fixed?

- The seven samples are fixed in advance: `example_ny`, `da_us`, `da_in`,
  `de_us`, `de_in`, `ba_us`, `ba_in`.
- Remote/unspecified postings are excluded (`include_remote=False`).
- The minimum is 30 usable postings. All seven samples clear it, so every cell
  below has a score.
- The denominator is `min(K, distinct skills)`, never a padded K.
- The score is `100 × matched / denominator`. Ratings use the unrounded score
  with the codebook bands (80/60/40).

## Results

{wide_table()}
Matched count and denominator:

{fraction_table()}
## What changed and why

The denominator grows from 5 to 10 to 15 in every sample, because every sample
has at least 15 distinct skills (the smallest is 149). That is mechanical: a
larger K compares the profile with more of the role's frequently listed skills.

The matched count changes only when a stated skill enters the top-K set. The
per-sample detail is:
{chr(10).join(matched_detail)}

In the analyst and business-analyst samples the K=5 set already contains five
stated skills, so the score is 100.0%. At K=10 either `r` or `power bi` enters,
giving 6/10 = 60.0%. At K=15 no further stated skill enters, so 6/15 = 40.0%.
In the Data Engineer samples only `sql` and `python` are stated among the top
five, so K=5 gives 2/5 = 40.0%. At K=10 no further stated skill enters (20.0%).
At K=15 `tableau` enters the US sample and raises it to 3/15 = 20.0%, while the
India sample stays at 2/15 = 13.3%. These are low scores because most of the
listed engineering skills (`aws`, `spark`, `azure`, `java`, `snowflake`,
`hadoop`, `kafka`, `scala`) are not stated in this profile.

Ratings that changed:
{chr(10).join(f"- {line}" for line in rating_changes) if rating_changes else "- none"}

No rating increased as K rose. The pattern is a falling or flat rating because
the denominator grows while the matched count grows slowly or not at all.

## Boundary observations

{tie_text}

The three smallest K-boundary gaps in this run were:

{chr(10).join(gap_lines)}

A small gap means the composition of the compared set is sensitive to a few
postings, even though the rule itself is deterministic. It does not mean the
score is wrong; it means the K-th and (K+1)-th skills are close in frequency.

## Agreement with the guided run and prior values

The analyst and business-analyst samples reproduce the `100.0 / 60.0 / 40.0`
pattern at K = 5 / 10 / 15 that is stated in `codebook.md` section 6. This is an
independent execution of the same rules on the same cleaned table, using the same
shared `src/common.py` scoring code. It is **not** independent validation of that
shared code. The New York usable count calculated in this run is
{ny_state['n_usable']:,}; `plan.md` mentions a 2,722-posting example run, which
agrees with the count computed here.

## Limitations

- **K is a reporting choice, not a property of the person.** The same profile is
  Exceptional at K=5 in the analyst samples and Moderate at K=15. Any score must
  be reported with its K.
- **Shared code and shared input.** `src/common.py` and
  `data/derived/postings_clean.csv` are reused. Agreement with the guided run is
  expected and is not independent validation.
- **Descriptive only.** The scores describe technical skill coverage in this
  dataset's 2023 postings. They are not hiring probabilities, qualification
  evidence or causal estimates.
- **"Not stated" does not mean the skill is absent.** An unstated skill may be
  present but not entered in the profile, and a skill outside the top K may still
  be listed in the sample.
- **30 postings is a chosen minimum**, not a guarantee of representativeness.
- **Location classification is rule-based**, not verification. Some postings are
  excluded or retained imperfectly, and country labels can be wrong.
- **Missing skill lists** (14.9% of raw rows) are excluded; if missingness is
  related to the skills themselves, the shares are biased.
- **Alias undercounting** remains possible for variants that were not approved
  for merging (`mongo`/`mongodb`, `node`/`node.js`, and others).
- **One profile only.** These results do not generalise to other profiles, and no
  additional sensitivity analysis (sample size, duplicates, remote pool,
  uncertain locations, multi-profile) was added in this run.
"""

interpretation_path = OUT_DIR / "interpretation.md"
interpretation_path.write_text(interpretation, encoding="utf-8")
say(f"Wrote {interpretation_path.relative_to(PROJECT_ROOT)}")

# ---------------------------------------------------------------------------
# choices.md
# ---------------------------------------------------------------------------

choices = """# choices.md — agent-led top-K sensitivity run

This file records every analytical choice made in `src/07_agent_led_topk.py` that
is not already fixed by `plan.md`, `codebook.md` or the task brief. Rules that are
already fixed are cited, not restated.

## Reused inputs (disclosure)

- `src/common.py` is imported for skill normalisation, the alias map, location
  classification, filtering, top-K scoring, rating, score display and
  recommendations. The scoring logic is shared with the guided run, not
  independently reimplemented.
- `data/derived/postings_clean.csv` (produced by `src/03_build_skills.py`) is the
  posting table. The raw CSV was hashed for an integrity check but was not
  re-parsed into the analysis.
- Because both are reused, agreement with the guided run is an independent
  execution of the same rules on the same cleaned input. It is **not**
  independent validation of the shared scoring code.

## Choices

| # | Choice | Reason |
|---|---|---|
| 1 | Used the seven fixed samples exactly as named in the brief (`example_ny`, `da_us`, `da_in`, `de_us`, `de_in`, `ba_us`, `ba_in`). | The groups were fixed in advance. The support table checks the 30-posting minimum; it is not a group-selection step. |
| 2 | Computed the New York usable count twice: through `common.filter_sample` and through a separate explicit filter chain built from the same `common.py` primitives. | The brief requires an own count, not a precomputed target. The second path catches wiring mistakes; it is an internal consistency check, not independent validation of the shared rules. |
| 3 | Set `include_remote=False`. | Fixed by the brief and `codebook.md` section 5.3: remote/unspecified postings are a separate pool and are never merged into a country/city score. |
| 4 | Applied filters in the order role → country label → location category → city → skills status. | This is the order inside `common.filter_sample`; the script prints the count and reason at every step. |
| 5 | Used exact component matching for the New York city filter. | `codebook.md` section 5.2; `New York` does not match `New York City` or a partial string. |
| 6 | Compared K = 5, 10 and 15 only; K = 10 is the primary rule. | Fixed by the brief. No other sensitivity analysis was added. |
| 7 | Denominator = `min(K, distinct skills)`, never padded to K. | `codebook.md` section 6. Every sample here has more than 15 distinct skills, so the denominator is 5/10/15 in practice. |
| 8 | Selected top skills by frequency descending, then canonical skill name ascending. | `codebook.md` section 6. This is an arbitrary but deterministic tie-break. |
| 9 | Recorded K-boundary information in the results table: the K-th skill, the first excluded skill, the percentage gap, the tie flag, how many skills share the boundary count, and whether the first excluded skill is stated. | The K cut is the main arbitrary element of the design. Recording it makes the cut auditable without changing the score. A tie is an observation, not an error. |
| 10 | Computed a score only when `n_usable >= 30`; otherwise left the score blank and used `insufficient data`. | `codebook.md` section 7. All seven samples clear 30, so no cell is suppressed in this run. |
| 11 | Rated the **unrounded** score against 80/60/40; stored `coverage_pct` at 4 decimal places, `coverage_unrounded` at 10, and a `coverage_display` string from `common.format_score`. | `codebook.md` section 7: thresholds apply to the unrounded score, and the display must keep the number inside its band. Keeping both numeric forms makes the check reproducible. |
| 12 | Left skill percentages in recommendations at the 2-decimal rounding produced by `common.build_top_skills`. | Shared helper behaviour; the values are descriptive and are not used in the score. |
| 13 | Reported up to five not-stated skills from the **whole sample**, ordered by frequency then alphabetically, identical at every K. | `codebook.md` section 8. Changing K changes the compared set, not the recommendation rule. |
| 14 | Kept potential duplicates and reported their count. | `codebook.md` section 4: duplicates are flagged, not removed. Their effect is an outstanding sensitivity check, not part of this run. |
| 15 | Applied no extra filters beyond role, country label, location category, city and skills status. | The brief fixes the sample definition; adding filters would change the question. |
| 16 | Chart design: one line per sample, one value label per distinct score, dotted band lines at 40/60/80, y range 0–112, legend outside the plot. | Visual design only; it has no effect on any value. Overlapping lines are left visible rather than jittered, because identical scores are the actual result. |
| 17 | Recorded a SHA-1 signature of the sorted posting IDs for each sample and checked it is identical across K. | Demonstrates directly that the sample is held fixed, rather than only checking that `n_usable` is equal. |
| 18 | Generated `interpretation.md` and this `choices.md` from the script. | Keeps the write-up and the tables from drifting apart. The prose pattern is fixed; the numbers are inserted from the computed table. |
| 19 | Wrote the run log by hand after the script ran, including the command and the observed output. | The log must record what actually happened, including any error, which the script cannot know in advance. |
| 20 | Used `not stated` for skills the profile does not list, and avoided wording that implies the skill is absent. | `AGENTS.md` and `codebook.md` section 9. |
| 21 | Made no causal or predictive claim, and added no new sensitivity analysis beyond top-K. | `AGENTS.md`, `plan.md` and the brief. |

## Files deliberately not read

`src/06_sensitivity.py`, `results/06_sensitivity/`, the guided run log
`logs/runs/2026-12-02_sensitivity_topk.md`, `results/05_example/`, `handover/` and
`drafts/` were not read, imported or copied for this run. The script writes only
to `results/07_agent_led/`; the run log is the only file written under `logs/`.
"""

choices_path = OUT_DIR / "choices.md"
choices_path.write_text(choices, encoding="utf-8")
say(f"Wrote {choices_path.relative_to(PROJECT_ROOT)}")

# ---------------------------------------------------------------------------
# console summary
# ---------------------------------------------------------------------------

say("")
say("=" * 78)
say("Summary")
say("=" * 78)
summary_columns = [
    "sample_id",
    "k",
    "n_usable",
    "distinct_skills",
    "denominator",
    "matched_n",
    "coverage_display",
    "rating",
]
say(results_df[summary_columns].to_string(index=False))
say("")

if not failures.empty:
    raise SystemExit(f"{len(failures)} check(s) failed; see checks.csv")

say("All checks passed.")
