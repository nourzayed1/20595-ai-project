"""06_sensitivity.py - top-K sensitivity analysis for the skill coverage tool.

Guided workflow analysis. The user reviewed the design and specified corrections
before implementation. Values from an earlier read-only inspection were already
known to the author when this script was written, so this is **not** a
preregistered analysis and the results were not unseen before the design was
approved. Those previews are recorded in
``logs/runs/2026-12-02_sensitivity_topk.md``.

What this script does:

1. Writes a support table (sample sizes per role and candidate country) *before*
   the comparison groups are selected.
2. Re-scores fixed posting samples at K = 5, 10 and 15 with one fixed profile.
3. Records the exact denominator, so a sample with fewer than K distinct skills
   is visible rather than assumed away.
4. Records ties at the K boundary as an observation. The approved alphabetical
   tie-break still decides membership; a tie is not treated as an error.
5. Checks that recommendations are unchanged across K. That is expected by
   construction because the recommendation function does not take K.

It does not modify the CLI, the scoring rule, the rating thresholds, the
recommendation algorithm, ``common.py`` or the derived data.
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import (
    CLEAN_PATH,
    PROJECT_ROOT,
    RAW_PATH,
    evaluate_sample,
    filter_sample,
    format_score,
    rate,
    recommend_skills,
    skill_lists_from_frame,
)

OUT_DIR = PROJECT_ROOT / "results" / "06_sensitivity"
SUPPORT_PATH = OUT_DIR / "support_counts.csv"
RESULTS_PATH = OUT_DIR / "top_k_results.csv"
CHECKS_PATH = OUT_DIR / "checks.csv"
FIGURE_PATH = OUT_DIR / "top_k_comparison.png"

# The saved example profile, from results/05_example/example_run.md.
STATED = ["sql", "python", "tableau", "power bi", "excel", "r"]
EXAMPLE_ROLE = "Data Analyst"
EXAMPLE_COUNTRY = "United States"
EXAMPLE_CITY = "New York"
EXAMPLE_EXPECTED_USABLE = 2722

K_VALUES = (5, 10, 15)
PRIMARY_K = 10
MIN_POSTINGS = 30

SELECTED_ROLES = ["Data Analyst", "Data Engineer", "Business Analyst"]

# Candidate countries: the largest country labels, so the support table shows
# sample sizes before any group is chosen. Sudan is included so its exclusion
# counts are visible; it is not selected because the label contains US
# city/state locations (data/README.md, "Known location-label problem").
N_CANDIDATE_COUNTRIES = 8
UNRELIABLE_LABELS = {"Sudan"}

# Visual design only; the rating values themselves come from common.rate.
BAND_COLORS = {
    "Low": "#f4f4f4",
    "Moderate": "#fdeada",
    "Good": "#e4f0dd",
    "Exceptional": "#dce9f6",
}
SERIES_COLORS = {"United States": "#1f4e79", "India": "#c55a11"}


def ranked_counts(skill_lists: list[set[str]]) -> list[tuple[str, int]]:
    counts: Counter[str] = Counter()
    for skills in skill_lists:
        counts.update(skills)
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))


def boundary_info(ranked: list[tuple[str, int]], k: int, n_usable: int) -> dict:
    """Describe the K-th cut. A tie is recorded, never treated as a failure."""
    denominator = min(k, len(ranked))
    if denominator == 0:
        return {
            "denominator": 0,
            "boundary_skill": None,
            "boundary_count": None,
            "next_skill": None,
            "next_count": None,
            "boundary_gap_postings": None,
            "boundary_gap_pct_points": None,
            "boundary_tie": False,
        }
    cut_skill, cut_count = ranked[denominator - 1]
    if len(ranked) > denominator:
        next_skill, next_count = ranked[denominator]
        gap = cut_count - next_count
        gap_pp = round(100 * gap / n_usable, 4) if n_usable else None
    else:
        next_skill, next_count, gap, gap_pp = None, None, None, None
    return {
        "denominator": denominator,
        "boundary_skill": cut_skill,
        "boundary_count": cut_count,
        "next_skill": next_skill,
        "next_count": next_count,
        "boundary_gap_postings": gap,
        "boundary_gap_pct_points": gap_pp,
        "boundary_tie": bool(next_count is not None and next_count == cut_count),
    }


def sample_definitions() -> list[dict]:
    samples = [
        {
            "sample_id": "example_ny",
            "sample_label": "Saved example: Data Analyst / United States / New York",
            "role": EXAMPLE_ROLE,
            "country": EXAMPLE_COUNTRY,
            "city": EXAMPLE_CITY,
        }
    ]
    codes = {
        "Data Analyst": "da",
        "Data Engineer": "de",
        "Business Analyst": "ba",
    }
    for role in SELECTED_ROLES:
        for country in ("United States", "India"):
            code = "us" if country == "United States" else "in"
            samples.append(
                {
                    "sample_id": f"{codes[role]}_{code}",
                    "sample_label": f"{role} / {country} (country level)",
                    "role": role,
                    "country": country,
                    "city": None,
                }
            )
    return samples


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    frame = pd.read_csv(CLEAN_PATH, low_memory=False)
    print(f"derived rows loaded: {len(frame):,}")

    country_counts = frame["job_country"].value_counts()
    candidate_countries = country_counts.head(N_CANDIDATE_COUNTRIES).index.tolist()

    cache: dict[tuple[str, str, str | None], dict] = {}

    def get_sample(role: str, country: str, city: str | None) -> dict:
        key = (role, country, city)
        if key not in cache:
            cache[key] = filter_sample(frame, role, country, city, include_remote=False)
        return cache[key]

    # ---------------------------------------------------------------- Part A
    support_rows: list[dict] = []
    support_usable: dict[tuple[str, str], int] = {}
    print("\nSupport table (usable postings, remote/unspecified excluded)")
    for role in SELECTED_ROLES:
        for country in candidate_countries:
            result = get_sample(role, country, None)
            audit = result["audit"]
            usable = int(audit["usable"])
            support_usable[(role, country)] = usable
            distinct = (
                len(set().union(*skill_lists_from_frame(result["sample"])))
                if usable
                else 0
            )
            excluded = int(audit["uncertain_contradictory"]) + int(
                audit["confirmed_conflict"]
            )
            note = ""
            if country in UNRELIABLE_LABELS:
                note = (
                    "label unreliable: US city/state locations appear under this "
                    "label (data/README.md); not selected"
                )
            support_rows.append(
                {
                    "role": role,
                    "country": country,
                    "role_postings": int(audit["role_postings"]),
                    "country_label_postings": int(audit["country_label_postings"]),
                    "excluded_location": excluded,
                    "usable": usable,
                    "distinct_skills": distinct,
                    "meets_minimum": usable >= MIN_POSTINGS,
                    "selected": False,
                    "note": note,
                }
            )
            print(
                f"  {role:<18}{country:<18} usable {usable:>7,} "
                f"(location exclusions {excluded:,})"
            )

    # ---------------------------------------------------------------- selection
    def adequate(country: str) -> bool:
        return all(
            support_usable[(role, country)] >= MIN_POSTINGS for role in SELECTED_ROLES
        )

    selected_countries = [
        country
        for country in candidate_countries
        if country not in UNRELIABLE_LABELS and adequate(country)
    ][:2]

    print(
        "\nSelection rule: two largest country labels where all three roles clear "
        f"{MIN_POSTINGS} usable postings and the label is not flagged unreliable."
    )
    print(f"Selected countries: {', '.join(selected_countries)}")
    if selected_countries != ["United States", "India"]:
        print(
            "However, the saved example profile assumes United States and India. "
            "Stopping rather than silently analysing a different comparison.",
            file=sys.stderr,
        )
        return 1

    for row in support_rows:
        row["selected"] = row["country"] in selected_countries

    support = pd.DataFrame(support_rows)
    support.to_csv(SUPPORT_PATH, index=False)
    print(f"wrote {SUPPORT_PATH.relative_to(PROJECT_ROOT)} ({len(support)} rows)")

    # ---------------------------------------------------------------- Part B
    result_rows: list[dict] = []
    recs_by_sample: dict[str, list[str]] = {}
    tie_observations: list[str] = []

    for sample in sample_definitions():
        role = sample["role"]
        country = sample["country"]
        city = sample["city"]
        result = get_sample(role, country, city)
        audit = result["audit"]
        n_usable = int(audit["usable"])
        sample_frame = result["sample"]

        print(
            f"\n{sample['sample_id']}: {role} / {country}"
            f"{' / ' + city if city else ''}"
        )
        print(
            f"  usable {n_usable:,}; missing skill lists {audit['skills_missing']:,}; "
            f"invalid {audit['skills_invalid']:,}; empty {audit['skills_empty']:,}"
        )
        if n_usable < MIN_POSTINGS:
            print("  below the 30-posting minimum: no scoring rows written")
            continue

        if sample["sample_id"] == "example_ny" and n_usable != EXAMPLE_EXPECTED_USABLE:
            print(
                f"  ERROR: saved run had {EXAMPLE_EXPECTED_USABLE:,} usable postings, "
                f"this run has {n_usable:,}. Stopping.",
                file=sys.stderr,
            )
            return 1

        skill_lists = skill_lists_from_frame(sample_frame)
        distinct = len(set().union(*skill_lists))
        ranked = ranked_counts(skill_lists)
        recommendations = [
            row["skill"] for row in recommend_skills(skill_lists, STATED, k=5)
        ]
        recs_by_sample[sample["sample_id"]] = recommendations
        duplicates = int(sample_frame["potential_duplicate"].sum())

        for k in K_VALUES:
            evaluation = evaluate_sample(skill_lists, STATED, k=k, min_postings=MIN_POSTINGS)
            info = boundary_info(ranked, k, n_usable)
            matched = [row["skill"] for row in evaluation["matched"]]
            unstated = [row["skill"] for row in evaluation["unstated"]]
            denominator = info["denominator"]

            if info["boundary_tie"]:
                message = (
                    f"{sample['sample_id']} K={k}: tie at the cut between "
                    f"'{info['boundary_skill']}' and '{info['next_skill']}' "
                    f"(both {info['boundary_count']:,} postings); resolved "
                    "alphabetically per codebook section 6 and kept."
                )
                tie_observations.append(message)
                print(f"  NOTE: {message}")

            result_rows.append(
                {
                    "sample_id": sample["sample_id"],
                    "sample_label": sample["sample_label"],
                    "role": role,
                    "country": country,
                    "city": city or "",
                    "k": k,
                    "primary_rule": k == PRIMARY_K,
                    "n_usable": n_usable,
                    "distinct_skills": distinct,
                    "denominator": denominator,
                    "matched_n": len(matched),
                    "coverage_pct": round(evaluation["score"], 4),
                    "coverage_display": format_score(evaluation["score"]),
                    "rating": evaluation["rating"],
                    "selected_skills": "|".join(row["skill"] for row in evaluation["top"]),
                    "matched_skills": "|".join(matched),
                    "unstated_skills": "|".join(unstated),
                    "boundary_gap_detail": (
                        f"{info['boundary_gap_postings']} postings vs "
                        f"'{info['next_skill']}'"
                        if info["boundary_gap_postings"] is not None
                        else "end of vocabulary"
                    ),
                    "boundary_gap_postings": info["boundary_gap_postings"],
                    "boundary_gap_pct_points": info["boundary_gap_pct_points"],
                    "boundary_skill": info["boundary_skill"],
                    "next_skill": info["next_skill"],
                    "boundary_tie": info["boundary_tie"],
                    "recommendations": "|".join(recommendations),
                    "potential_duplicates": duplicates,
                }
            )
            print(
                f"  K={k:<2} denominator {denominator:<2} matched {len(matched)} "
                f"coverage {format_score(evaluation['score']):>8} "
                f"{evaluation['rating']}"
                + (
                    f" (tie at cut resolved alphabetically)"
                    if info["boundary_tie"]
                    else ""
                )
            )

    results = pd.DataFrame(result_rows)

    # Recommendation stability: identical by construction, checked explicitly.
    for sample_id in recs_by_sample:
        rows = results[results["sample_id"] == sample_id]
        same = rows["recommendations"].nunique() == 1
        results.loc[results["sample_id"] == sample_id, "recs_same_across_k"] = same
    results["recs_same_across_k"] = results["recs_same_across_k"].astype(bool)

    results.to_csv(RESULTS_PATH, index=False)
    print(f"\nwrote {RESULTS_PATH.relative_to(PROJECT_ROOT)} ({len(results)} rows)")

    # ---------------------------------------------------------------- checks
    checks: list[dict] = []

    def add_check(name: str, passed: bool, expected: str, actual: str, note: str = ""):
        checks.append(
            {
                "check": name,
                "passed": bool(passed),
                "expected": expected,
                "actual": actual,
                "note": note,
            }
        )
        print(f"{'PASS' if passed else 'FAIL'}  {name}")

    example = results[results["sample_id"] == "example_ny"]
    example_k5 = example[example["k"] == 5].iloc[0]
    add_check(
        "example_reproduces_saved_run",
        int(example["n_usable"].iloc[0]) == EXAMPLE_EXPECTED_USABLE,
        str(EXAMPLE_EXPECTED_USABLE),
        str(int(example["n_usable"].iloc[0])),
        "results/05_example/example_run.md",
    )
    add_check(
        "example_top5_is_100_percent",
        int(example_k5["denominator"]) == 5
        and int(example_k5["matched_n"]) == 5
        and abs(float(example_k5["coverage_pct"]) - 100.0) < 1e-9
        and example_k5["rating"] == "Exceptional",
        "5/5 = 100.0, Exceptional",
        f"{int(example_k5['matched_n'])}/{int(example_k5['denominator'])} = "
        f"{example_k5['coverage_pct']}, {example_k5['rating']}",
        "measured from the derived data",
    )
    denominator_ok = bool(
        (results["denominator"] == results[["k", "distinct_skills"]].min(axis=1)).all()
    )
    add_check(
        "denominator_equals_min_k_distinct",
        denominator_ok,
        "denominator == min(K, distinct skills) in every row",
        "true" if denominator_ok else results.loc[
            results["denominator"] != results[["k", "distinct_skills"]].min(axis=1),
            ["sample_id", "k", "denominator", "distinct_skills"],
        ].to_string(),
        "the safeguard was not triggered unless a row has distinct_skills < K",
    )
    constant_ok = bool(
        results.groupby("sample_id")["n_usable"].nunique().eq(1).all()
    )
    add_check(
        "sample_constant_across_k",
        constant_ok,
        "one n_usable per sample",
        "true" if constant_ok else results.groupby("sample_id")["n_usable"].nunique().to_string(),
        "posting sample held constant",
    )
    rating_ok = bool(
        (results["rating"] == results["coverage_pct"].map(rate)).all()
    )
    add_check(
        "rating_consistent_with_common_rate",
        rating_ok,
        "rating == common.rate(coverage) in every row",
        "true" if rating_ok else results.loc[
            results["rating"] != results["coverage_pct"].map(rate), ["sample_id", "k"]
        ].to_string(),
        "internal consistency with the existing implementation, not independent correctness",
    )
    bands = [
        (rate(80.0) == "Exceptional"),
        (rate(79.999) == "Good"),
        (rate(60.0) == "Good"),
        (rate(59.999) == "Moderate"),
        (rate(40.0) == "Moderate"),
        (rate(39.999) == "Low"),
    ]
    add_check(
        "rating_bands_unchanged",
        all(bands),
        "80/60/40 boundaries as documented",
        "all six boundary probes match" if all(bands) else f"probes: {bands}",
        "reuses common.rate, so this confirms the thresholds were not altered",
    )
    add_check(
        "recommendations_identical_across_k",
        bool(results["recs_same_across_k"].all()),
        "one recommendation list per sample",
        "true" if results["recs_same_across_k"].all() else "false",
        "expected by construction: recommend_skills does not take K; "
        "not evidence about the market",
    )
    tied = results[results["boundary_tie"]]
    tie_order_ok = bool(
        (tied["boundary_skill"] < tied["next_skill"]).all() if len(tied) else True
    )
    add_check(
        "boundary_tie_alphabetical_where_present",
        tie_order_ok,
        "where a tie exists, the alphabetically first skill is included",
        f"{len(tied)} tie(s) observed"
        + ("; check is vacuous in this run" if len(tied) == 0 else ""),
        "ties are an observed finding, not a pass/fail condition; "
        "codebook section 6 tie-break",
    )

    manifest = json.loads((PROJECT_ROOT / "results" / "00_manifest.json").read_text())
    digest = hashlib.sha256()
    with RAW_PATH.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    add_check(
        "raw_hash_unchanged",
        digest.hexdigest() == manifest["raw_sha256"],
        manifest["raw_sha256"],
        digest.hexdigest(),
        "data/raw/data_jobs.csv untouched",
    )

    checks_frame = pd.DataFrame(checks)
    checks_frame.to_csv(CHECKS_PATH, index=False)
    print(f"wrote {CHECKS_PATH.relative_to(PROJECT_ROOT)} ({len(checks_frame)} checks)")

    # ---------------------------------------------------------------- chart
    make_chart(results, FIGURE_PATH)
    print(f"wrote {FIGURE_PATH.relative_to(PROJECT_ROOT)}")

    print(f"\nrows: {len(results)}; ties observed: {int(results['boundary_tie'].sum())}")
    print(f"checks passed: {int(checks_frame['passed'].sum())}/{len(checks_frame)}")
    if tie_observations:
        print("tie observations:")
        for line in tie_observations:
            print(f"  {line}")

    failed = int((~checks_frame["passed"]).sum())
    return 1 if failed else 0


def _band_shading(ax, top: float = 105.0) -> None:
    edges = [(0, 40, "Low"), (40, 60, "Moderate"), (60, 80, "Good"), (80, top, "Exceptional")]
    for low, high, name in edges:
        ax.axhspan(low, high, color=BAND_COLORS[name], zorder=0)
    for boundary in (40, 60, 80):
        ax.axhline(boundary, color="#9a9a9a", linewidth=0.8, linestyle=(0, (4, 3)), zorder=1)
    ax.set_ylim(0, top)
    ax.set_xlim(-0.6, 2.6)


def _annotate_bars(ax, x_positions, values, fontsize=7.5) -> None:
    for x, value in zip(x_positions, values):
        ax.text(
            x, value + 2.0, f"{value:.1f}",
            ha="center", va="bottom", fontsize=fontsize, color="#1a1a1a", zorder=4,
        )


def make_chart(results: pd.DataFrame, path: Path) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(11.0, 8.6), sharey=True)
    axes = axes.ravel()

    x = np.arange(len(K_VALUES))
    tick_labels = [f"K={k}" + ("\n(primary)" if k == PRIMARY_K else "") for k in K_VALUES]

    # Panel A: the saved example.
    ax = axes[0]
    example = results[results["sample_id"] == "example_ny"].sort_values("k")
    values = example["coverage_pct"].tolist()
    bars = ax.bar(x, values, width=0.55, color="#4c7a9b", edgecolor="#1a1a1a", linewidth=0.6, zorder=3)
    _annotate_bars(ax, x, values, fontsize=8.5)
    for bar, row in zip(bars, example.itertuples()):
        ax.text(
            bar.get_x() + bar.get_width() / 2, 3.0,
            f"{row.matched_n}/{row.denominator}",
            ha="center", va="bottom", fontsize=8, color="white", zorder=5,
        )
    ax.set_title(
        "A. Saved example: Data Analyst, New York\n"
        f"n = {int(example['n_usable'].iloc[0]):,} usable postings",
        fontsize=10, loc="left",
    )
    ax.set_xticks(x)
    ax.set_xticklabels(tick_labels, fontsize=9)
    ax.set_ylabel("Coverage score (%)", fontsize=9)
    _band_shading(ax)

    # Panels B-D: three roles, two countries.
    role_panels = [
        ("B", "Data Analyst"),
        ("C", "Data Engineer"),
        ("D", "Business Analyst"),
    ]
    width = 0.36
    for ax, (letter, role) in zip(axes[1:], role_panels):
        # Country-level cells only; the New York example is panel A.
        subset = results[(results["role"] == role) & (results["city"] == "")]
        for offset, country in ((-width / 2, "United States"), (width / 2, "India")):
            series = (
                subset[subset["country"] == country].sort_values("k")
            )
            if series.empty:
                continue
            if len(series) != len(K_VALUES):
                raise ValueError(
                    f"panel {letter} ({role}, {country}) has {len(series)} rows, "
                    f"expected {len(K_VALUES)}: one per K"
                )
            positions = x + offset
            ax.bar(
                positions,
                series["coverage_pct"].tolist(),
                width=width,
                label=country,
                color=SERIES_COLORS[country],
                edgecolor="#1a1a1a",
                linewidth=0.5,
                zorder=3,
            )
            _annotate_bars(ax, positions, series["coverage_pct"].tolist())
        sizes = {
            country: int(
                subset.loc[subset["country"] == country, "n_usable"].iloc[0]
            )
            for country in ("United States", "India")
            if not subset[subset["country"] == country].empty
        }
        size_text = " / ".join(f"{c} {n:,}" for c, n in sizes.items())
        ax.set_title(
            f"{letter}. {role}\nn = {size_text} usable postings",
            fontsize=10, loc="left",
        )
        ax.set_xticks(x)
        ax.set_xticklabels(tick_labels, fontsize=9)
        ax.set_ylabel("Coverage score (%)", fontsize=9)
        ax.legend(title="Country", fontsize=8, title_fontsize=8, loc="upper right", framealpha=0.95)
        _band_shading(ax)

    for ax in axes:
        ax.grid(axis="y", color="#d9d9d9", linewidth=0.6, zorder=1)
        ax.set_axisbelow(True)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)

    fig.suptitle(
        "Skill coverage by number of compared skills (K)",
        fontsize=13, x=0.012, ha="left", y=0.985,
    )
    fig.text(
        0.012, 0.945,
        "Fixed profile: SQL, Python, Tableau, Power BI, Excel, R. "
        "The posting sample is held constant within each panel.",
        fontsize=9, color="#333333",
    )
    fig.text(
        0.5, 0.028,
        "Shading: Low < 40 · Moderate 40 to < 60 · Good 60 to < 80 · Exceptional 80+ "
        "(project-defined bands).",
        ha="center", fontsize=8, color="#444444",
    )
    fig.text(
        0.5, 0.008,
        "A higher K adds lower-frequency skills to the denominator, so a lower score "
        "reflects the metric, not a change in the person's skills.",
        ha="center", fontsize=8, color="#444444",
    )
    fig.tight_layout(rect=(0, 0.055, 1, 0.93))
    fig.savefig(path, dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    raise SystemExit(main())
