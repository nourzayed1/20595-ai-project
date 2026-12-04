"""08_skill_frequency.py - bounded descriptive analysis of listed technical skills.

Scope
-----
Six country-level samples only: Data Analyst, Data Engineer and Business Analyst,
each in the United States and India. The saved New York example is excluded.

What this script does
---------------------
1. Reuses ``data/derived/postings_clean.csv`` and the existing location/skill
   exclusion rules in ``common.filter_sample``. It does not re-clean the raw data.
2. Reuses the existing K=10 ratings, selected top-10 skills and top-five
   recommendations in ``results/06_sensitivity/top_k_results.csv``.
3. Counts each canonical skill once per posting by counting the per-posting
   skill sets from ``common.skill_lists_from_frame``.
4. Writes a top-10 frequency table, a US-minus-India difference table, a
   recommendations table, an identical-rating overlap table and one heatmap.
5. Checks that its usable counts and top-10 sets match the existing outputs.

Selection rules
---------------
- Frequency table: top 10 skills per group by unique-posting count; ties are
  broken alphabetically, matching ``common.build_top_skills``.
- Comparison table: union of the top-10 skills in the US and India for each role.
- Chart rows: union of each group's top-five skills, ordered by the maximum
  percentage across groups, then alphabetically.

What this script does not do
----------------------------
It does not change the CLI, scoring thresholds, rating bands, recommendation
algorithm, user profile, raw data or derived data. It makes no model calls. It
does not make causal claims: employer, industry and sampling composition may
explain differences between these samples.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from itertools import combinations
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import CLEAN_PATH, PROJECT_ROOT, RAW_PATH, filter_sample, rate, skill_lists_from_frame

OUT_DIR = PROJECT_ROOT / "results" / "08_skill_frequency"
SUPPORT_PATH = OUT_DIR / "sample_support.csv"
FREQ_PATH = OUT_DIR / "skill_frequency_top10.csv"
DIFF_PATH = OUT_DIR / "us_india_differences.csv"
RECS_PATH = OUT_DIR / "recommendations.csv"
OVERLAP_PATH = OUT_DIR / "rating_overlap.csv"
FIGURE_PATH = OUT_DIR / "skill_frequency_heatmap.png"

EXISTING_SUPPORT = PROJECT_ROOT / "results" / "06_sensitivity" / "support_counts.csv"
EXISTING_TOPK = PROJECT_ROOT / "results" / "06_sensitivity" / "top_k_results.csv"
MANIFEST_PATH = PROJECT_ROOT / "results" / "00_manifest.json"

STATED = ["sql", "python", "tableau", "power bi", "excel", "r"]
ROLES = ["Data Analyst", "Data Engineer", "Business Analyst"]
COUNTRIES = ["United States", "India"]
CODES = {
    "Data Analyst": "da",
    "Data Engineer": "de",
    "Business Analyst": "ba",
}
MIN_POSTINGS = 30
RATING_ORDER = ["Exceptional", "Good", "Moderate", "Low", "insufficient data"]


def sample_definitions() -> list[dict]:
    """The six country-level samples, in role-major order."""
    samples = []
    for role in ROLES:
        for country in COUNTRIES:
            code = "us" if country == "United States" else "in"
            samples.append(
                {
                    "group_id": f"{CODES[role]}_{code}",
                    "role": role,
                    "country": country,
                }
            )
    return samples


def pct(count: int, total: int) -> float:
    return round(100 * count / total, 2) if total else 0.0


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    frame = pd.read_csv(CLEAN_PATH, low_memory=False)
    print(f"derived rows loaded: {len(frame):,}")

    support_existing = pd.read_csv(EXISTING_SUPPORT)
    topk_existing = pd.read_csv(EXISTING_TOPK)
    support_lookup = support_existing.set_index(["role", "country"]).to_dict("index")
    topk_lookup = topk_existing[topk_existing["k"] == 10].set_index("sample_id").to_dict("index")

    support_rows: list[dict] = []
    frequency_rows: list[dict] = []
    recommendations_rows: list[dict] = []

    counts_by_group: dict[str, Counter] = {}
    top10_by_group: dict[str, list[str]] = {}
    recs_by_group: dict[str, list[str]] = {}
    rating_by_group: dict[str, str] = {}
    coverage_by_group: dict[str, float] = {}
    usable_by_group: dict[str, int] = {}
    order_by_group: list[str] = []

    print("\nSample construction (each filter prints the row count and reason)")
    for sample in sample_definitions():
        group_id = sample["group_id"]
        role = sample["role"]
        country = sample["country"]

        result = filter_sample(frame, role, country, None, include_remote=False)
        audit = result["audit"]
        sample_frame = result["sample"]

        role_postings = int(audit["role_postings"])
        country_label_postings = int(audit["country_label_postings"])
        excluded_location = int(audit.get("uncertain_contradictory", 0)) + int(
            audit.get("confirmed_conflict", 0)
        )
        location_included = int(audit["location_included"])
        skills_missing = int(audit["skills_missing"])
        skills_invalid = int(audit["skills_invalid"])
        skills_empty = int(audit["skills_empty"])
        skills_ok = int(audit["skills_ok"])
        usable = int(audit["usable"])

        print(f"\n{group_id}: {role} / {country} (country level)")
        print(f"  role postings: {role_postings:,}")
        print(f"  country-label postings: {country_label_postings:,}")
        print(
            f"  location exclusions: {excluded_location:,} "
            f"(uncertain-contradictory {int(audit.get('uncertain_contradictory', 0)):,}; "
            f"confirmed-conflict {int(audit.get('confirmed_conflict', 0)):,})"
        )
        print(f"  location-included rows: {location_included:,}")
        print(
            f"  skill-list exclusions: missing {skills_missing:,}; "
            f"invalid {skills_invalid:,}; empty {skills_empty:,}"
        )
        print(f"  usable postings: {usable:,}")

        if usable < MIN_POSTINGS:
            print("  below the 30-posting minimum: stopping rather than writing a score", flush=True)
            return 1
        if usable != skills_ok:
            print("  ERROR: usable count differs from skills_ok", flush=True)
            return 1
        if skills_ok + skills_missing + skills_invalid + skills_empty != location_included:
            print("  ERROR: skill-status counts do not sum to location-included rows", flush=True)
            return 1

        support_ref = support_lookup[(role, country)]
        topk_ref = topk_lookup[group_id]
        if usable != int(support_ref["usable"]) or usable != int(topk_ref["n_usable"]):
            print("  ERROR: usable count does not match the existing outputs", flush=True)
            return 1
        distinct_skills = len(set().union(*skill_lists_from_frame(sample_frame)))
        if distinct_skills != int(support_ref["distinct_skills"]):
            print("  ERROR: distinct-skill count does not match the existing support table", flush=True)
            return 1

        skill_lists = skill_lists_from_frame(sample_frame)
        counts: Counter[str] = Counter()
        for skills in skill_lists:
            counts.update(skills)
        ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
        top10 = [skill for skill, _ in ranked[:10]]

        selected = {
            part.strip()
            for part in str(topk_ref["selected_skills"]).split("|")
            if part.strip()
        }
        if set(top10) != selected:
            print("  ERROR: computed top-10 set does not match selected_skills at K=10", flush=True)
            return 1

        recommendations = [
            part.strip()
            for part in str(topk_ref["recommendations"]).split("|")
            if part.strip()
        ]
        if len(recommendations) != 5:
            print("  ERROR: existing recommendations do not contain five skills", flush=True)
            return 1
        if not bool(topk_ref["recs_same_across_k"]):
            print("  ERROR: existing recommendations are not constant across K", flush=True)
            return 1

        rating = str(topk_ref["rating"])
        coverage = float(topk_ref["coverage_pct"])
        if rating != rate(coverage):
            print("  ERROR: existing rating does not match the codebook bands", flush=True)
            return 1

        for rank, (skill, count) in enumerate(ranked[:10], start=1):
            frequency_rows.append(
                {
                    "group_id": group_id,
                    "role": role,
                    "country": country,
                    "rank": rank,
                    "skill": skill,
                    "postings": count,
                    "usable": usable,
                    "pct": pct(count, usable),
                    "top10": True,
                }
            )

        excluded_skill_lists = skills_missing + skills_invalid + skills_empty
        support_rows.append(
            {
                "group_id": group_id,
                "role": role,
                "country": country,
                "role_postings": role_postings,
                "country_label_postings": country_label_postings,
                "excluded_location": excluded_location,
                "location_included": location_included,
                "skills_missing": skills_missing,
                "skills_invalid": skills_invalid,
                "skills_empty": skills_empty,
                "excluded_skill_lists": excluded_skill_lists,
                "usable": usable,
                "distinct_skills": distinct_skills,
                "meets_minimum": usable >= MIN_POSTINGS,
                "existing_support_usable": int(support_ref["usable"]),
                "existing_topk_usable": int(topk_ref["n_usable"]),
                "matches_existing": True,
            }
        )

        recommendations_rows.append(
            {
                "group_id": group_id,
                "role": role,
                "country": country,
                "rating_k10": rating,
                "coverage_pct_k10": coverage,
                "recommendations": "|".join(recommendations),
                "n_recommendations": len(recommendations),
                "recs_same_across_k": bool(topk_ref["recs_same_across_k"]),
                "source": "results/06_sensitivity/top_k_results.csv (k=10)",
            }
        )

        counts_by_group[group_id] = counts
        top10_by_group[group_id] = top10
        recs_by_group[group_id] = recommendations
        rating_by_group[group_id] = rating
        coverage_by_group[group_id] = coverage
        usable_by_group[group_id] = usable
        order_by_group.append(group_id)

    support = pd.DataFrame(support_rows)
    support.to_csv(SUPPORT_PATH, index=False)
    print(f"\nwrote {SUPPORT_PATH.relative_to(PROJECT_ROOT)} ({len(support)} rows)")

    frequency = pd.DataFrame(frequency_rows)
    frequency.to_csv(FREQ_PATH, index=False)
    print(f"wrote {FREQ_PATH.relative_to(PROJECT_ROOT)} ({len(frequency)} rows)")

    # ------------------------------------------------------------ US vs India
    difference_rows: list[dict] = []
    for role in ROLES:
        code = CODES[role]
        us_id = f"{code}_us"
        in_id = f"{code}_in"
        comparison_skills = sorted(set(top10_by_group[us_id]) | set(top10_by_group[in_id]))
        for skill in comparison_skills:
            us_count = counts_by_group[us_id].get(skill, 0)
            in_count = counts_by_group[in_id].get(skill, 0)
            us_pct = pct(us_count, usable_by_group[us_id])
            in_pct = pct(in_count, usable_by_group[in_id])
            difference_rows.append(
                {
                    "role": role,
                    "skill": skill,
                    "us_postings": us_count,
                    "us_pct": us_pct,
                    "india_postings": in_count,
                    "india_pct": in_pct,
                    "difference_pp": round(us_pct - in_pct, 2),
                    "top10_us": skill in top10_by_group[us_id],
                    "top10_in": skill in top10_by_group[in_id],
                }
            )

    differences = pd.DataFrame(difference_rows)
    role_order = {role: index for index, role in enumerate(ROLES)}
    differences["_role_order"] = differences["role"].map(role_order)
    differences["_abs_difference"] = differences["difference_pp"].abs()
    differences = (
        differences.sort_values(
            ["_role_order", "_abs_difference", "skill"],
            ascending=[True, False, True],
        )
        .drop(columns=["_role_order", "_abs_difference"])
        .reset_index(drop=True)
    )
    differences.to_csv(DIFF_PATH, index=False)
    print(f"wrote {DIFF_PATH.relative_to(PROJECT_ROOT)} ({len(differences)} rows)")

    recommendations = pd.DataFrame(recommendations_rows)
    recommendations.to_csv(RECS_PATH, index=False)
    print(f"wrote {RECS_PATH.relative_to(PROJECT_ROOT)} ({len(recommendations)} rows)")

    # ------------------------------------------------------ identical ratings
    overlap_rows: list[dict] = []
    groups_by_rating: dict[str, list[str]] = {}
    for group_id in order_by_group:
        groups_by_rating.setdefault(rating_by_group[group_id], []).append(group_id)

    for rating in RATING_ORDER:
        groups = sorted(groups_by_rating.get(rating, []))
        for group_a, group_b in combinations(groups, 2):
            set_a = set(top10_by_group[group_a])
            set_b = set(top10_by_group[group_b])
            recs_a = set(recs_by_group[group_a])
            recs_b = set(recs_by_group[group_b])
            overlap_rows.append(
                {
                    "rating_k10": rating,
                    "group_a": group_a,
                    "group_b": group_b,
                    "shared_top10": len(set_a & set_b),
                    "top10_only_a": "|".join(sorted(set_a - set_b)),
                    "top10_only_b": "|".join(sorted(set_b - set_a)),
                    "shared_recommendations": len(recs_a & recs_b),
                    "recs_only_a": "|".join(sorted(recs_a - recs_b)),
                    "recs_only_b": "|".join(sorted(recs_b - recs_a)),
                }
            )

    overlap = pd.DataFrame(overlap_rows)
    overlap.to_csv(OVERLAP_PATH, index=False)
    print(f"wrote {OVERLAP_PATH.relative_to(PROJECT_ROOT)} ({len(overlap)} rows)")

    # ---------------------------------------------------------------- chart
    chart_skills: set[str] = set()
    for group_id in order_by_group:
        chart_skills.update(top10_by_group[group_id][:5])

    def max_pct(skill: str) -> float:
        return max(
            pct(counts_by_group[group_id].get(skill, 0), usable_by_group[group_id])
            for group_id in order_by_group
        )

    chart_skills_ordered = sorted(chart_skills, key=lambda skill: (-max_pct(skill), skill))
    matrix = np.array(
        [
            [
                pct(counts_by_group[group_id].get(skill, 0), usable_by_group[group_id])
                for group_id in order_by_group
            ]
            for skill in chart_skills_ordered
        ]
    )

    label_map = {
        "da_us": "Data Analyst\nUS",
        "da_in": "Data Analyst\nIndia",
        "de_us": "Data Engineer\nUS",
        "de_in": "Data Engineer\nIndia",
        "ba_us": "Business Analyst\nUS",
        "ba_in": "Business Analyst\nIndia",
    }

    figure_height = max(6.0, 0.42 * len(chart_skills_ordered) + 2.4)
    fig, ax = plt.subplots(figsize=(10.8, figure_height))
    image = ax.imshow(matrix, aspect="auto", cmap="Blues", vmin=0, vmax=100)
    ax.set_xticks(range(len(order_by_group)))
    ax.set_xticklabels([label_map[group_id] for group_id in order_by_group], fontsize=9)
    ax.set_yticks(range(len(chart_skills_ordered)))
    ax.set_yticklabels(chart_skills_ordered, fontsize=9)
    ax.set_xlabel("")
    ax.set_ylabel("Listed skill")

    for row_index in range(len(chart_skills_ordered)):
        for column_index in range(len(order_by_group)):
            value = matrix[row_index, column_index]
            text_colour = "white" if value >= 55 else "black"
            ax.text(
                column_index,
                row_index,
                f"{value:.1f}",
                ha="center",
                va="center",
                fontsize=8,
                color=text_colour,
            )

    colour_bar = fig.colorbar(image, ax=ax, fraction=0.025, pad=0.02)
    colour_bar.set_label("% of usable postings")
    ax.set_title("Listed technical skills by role and country", fontsize=13, pad=30)
    ax.text(
        0.0,
        1.012,
        "Rows: union of each group's top five listed skills (ties alphabetical). "
        "Values: % of usable postings.",
        transform=ax.transAxes,
        fontsize=8.5,
        ha="left",
        va="bottom",
    )
    fig.tight_layout()
    fig.savefig(FIGURE_PATH, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {FIGURE_PATH.relative_to(PROJECT_ROOT)}")

    # ------------------------------------------------------- final hash check
    manifest = json.loads(MANIFEST_PATH.read_text())
    raw_hash = sha256(RAW_PATH)
    if raw_hash != manifest["raw_sha256"]:
        print("ERROR: raw file hash changed", flush=True)
        return 1
    print(f"\nraw file hash unchanged: {raw_hash}")

    print("\nKey numbers")
    for group_id in order_by_group:
        print(
            f"  {group_id}: usable {usable_by_group[group_id]:,}; "
            f"rating {rating_by_group[group_id]} ({coverage_by_group[group_id]:.1f}%); "
            f"recommendations {', '.join(recs_by_group[group_id])}"
        )

    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
