"""02_profile_raw.py - profile the raw dataset without changing it.

Reads data/raw/data_jobs.csv and writes descriptive tables to
results/01_profile/. No rows are written back to data/raw/.

Every drop used for a statistic prints the row count and the reason.

Usage:
    uv run python src/02_profile_raw.py
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "data_jobs.csv"
OUT_DIR = PROJECT_ROOT / "results" / "01_profile"

# Skills are stored as Python-literal lists, e.g. "['python', 'sql']".
def parse_skill_list(value: object) -> list[str] | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return None
    if isinstance(parsed, list):
        return [str(item) for item in parsed]
    return None


def alias_key(skill: str) -> str:
    """Conservative key for spotting spelling variants (spaces/dots/hyphens)."""
    return re.sub(r"[\s._-]+", "", skill.strip().lower())


def pct(numerator: float, denominator: float) -> float:
    return round(100.0 * numerator / denominator, 2) if denominator else float("nan")


def write(df: pd.DataFrame, name: str) -> None:
    path = OUT_DIR / name
    df.to_csv(path, index=False)
    print(f"wrote {path.relative_to(PROJECT_ROOT)} ({len(df):,} rows)")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(RAW_PATH, low_memory=False)
    total_rows = len(df)
    print(f"loaded rows: {total_rows:,}  columns: {df.shape[1]}")

    # ---- column dictionary -------------------------------------------------
    examples = []
    for column in df.columns:
        non_null = df[column].dropna()
        examples.append(
            {
                "column": column,
                "dtype": str(df[column].dtype),
                "non_null": int(non_null.shape[0]),
                "missing": int(df[column].isna().sum()),
                "missing_pct": pct(df[column].isna().sum(), total_rows),
                "n_unique": int(df[column].nunique(dropna=True)),
                "example_values": " | ".join(
                    str(v)[:60] for v in non_null.head(3).tolist()
                ),
            }
        )
    write(pd.DataFrame(examples), "columns.csv")

    missing = (
        df.isna()
        .sum()
        .rename("missing")
        .to_frame()
        .assign(missing_pct=lambda d: (100 * d["missing"] / total_rows).round(2))
        .reset_index(names="column")
        .sort_values("missing", ascending=False)
    )
    write(missing, "missingness.csv")

    # ---- role and country coverage ----------------------------------------
    roles = (
        df["job_title_short"]
        .value_counts(dropna=False)
        .rename_axis("job_title_short")
        .reset_index(name="postings")
    )
    roles["pct_of_all_postings"] = (100 * roles["postings"] / total_rows).round(2)
    write(roles, "role_counts.csv")

    countries = (
        df["job_country"]
        .value_counts(dropna=False)
        .rename_axis("job_country")
        .reset_index(name="postings")
    )
    countries["pct_of_all_postings"] = (
        100 * countries["postings"] / total_rows
    ).round(2)
    write(countries, "country_counts.csv")

    role_country = (
        df.groupby(["job_title_short", "job_country"], dropna=False)
        .size()
        .reset_index(name="postings")
        .sort_values("postings", ascending=False)
    )
    write(role_country, "role_country_counts.csv")

    # ---- dates and salaries ------------------------------------------------
    dates = pd.to_datetime(df["job_posted_date"], errors="coerce")
    date_summary = pd.DataFrame(
        [
            {
                "first_posted": dates.min(),
                "last_posted": dates.max(),
                "n_days_covered": dates.dt.date.nunique(),
                "n_unparseable_dates": int(dates.isna().sum()),
            }
        ]
    )
    write(date_summary, "date_range.csv")

    monthly = (
        dates.dt.to_period("M").astype(str).value_counts().sort_index()
        .rename_axis("month")
        .reset_index(name="postings")
    )
    write(monthly, "monthly_counts.csv")

    salary = pd.DataFrame(
        [
            {
                "column": column,
                "non_null": int(df[column].notna().sum()),
                "missing": int(df[column].isna().sum()),
                "missing_pct": pct(df[column].isna().sum(), total_rows),
                "median": df[column].median(),
                "mean": round(df[column].mean(), 2) if df[column].notna().any() else None,
                "min": df[column].min(),
                "max": df[column].max(),
            }
            for column in ["salary_year_avg", "salary_hour_avg"]
        ]
    )
    write(salary, "salary_summary.csv")

    # ---- duplicates --------------------------------------------------------
    exact_dups = int(df.duplicated().sum())
    key_dups = int(
        df.duplicated(
            subset=["job_title", "company_name", "job_location", "job_posted_date"]
        ).sum()
    )
    duplicates = pd.DataFrame(
        [
            {"check": "exact duplicate rows (all 17 columns)", "n_rows": exact_dups,
             "pct_of_all": pct(exact_dups, total_rows)},
            {"check": "duplicate title+company+location+posted_date", "n_rows": key_dups,
             "pct_of_all": pct(key_dups, total_rows)},
        ]
    )
    write(duplicates, "duplicates.csv")

    # ---- skill lists -------------------------------------------------------
    parsed = df["job_skills"].map(parse_skill_list)
    has_skills = parsed.map(lambda value: value is not None)
    skill_lengths = parsed[has_skills].map(len)

    print(
        f"dropped {int((~has_skills).sum()):,} rows "
        f"({pct((~has_skills).sum(), total_rows)}%) for skill statistics: "
        "job_skills is missing or unparseable"
    )
    print(
        f"kept {int(has_skills.sum()):,} rows with a usable skill list "
        f"(median {skill_lengths.median():.0f} skills)"
    )

    skill_summary = pd.DataFrame(
        [
            {"metric": "total rows", "value": total_rows},
            {"metric": "rows with missing job_skills", "value": int(df["job_skills"].isna().sum())},
            {"metric": "rows with unparseable job_skills", "value": int((~has_skills & df["job_skills"].notna()).sum())},
            {"metric": "rows with usable skill list", "value": int(has_skills.sum())},
            {"metric": "distinct raw skill strings", "value": int(len({s for lst in parsed[has_skills] for s in lst}))},
            {"metric": "median skills per posting", "value": float(skill_lengths.median())},
            {"metric": "mean skills per posting", "value": round(float(skill_lengths.mean()), 2)},
            {"metric": "max skills per posting", "value": int(skill_lengths.max())},
        ]
    )
    write(skill_summary, "skill_parse_summary.csv")

    skill_rows = [
        {"job_title_short": role, "skill": skill}
        for role, skill_list in zip(df.loc[has_skills, "job_title_short"], parsed[has_skills])
        for skill in skill_list
    ]
    skills_long = pd.DataFrame(skill_rows)
    n_with_skills = int(has_skills.sum())

    skill_counts = (
        skills_long["skill"].value_counts()
        .rename_axis("skill")
        .reset_index(name="postings")
        .assign(pct_of_postings_with_skills=lambda d: (100 * d["postings"] / n_with_skills).round(2))
    )
    write(skill_counts, "skill_counts.csv")

    by_role = (
        skills_long.groupby(["job_title_short", "skill"]).size().reset_index(name="postings")
    )
    role_totals = (
        df.loc[has_skills].groupby("job_title_short").size().rename("role_postings_with_skills")
    )
    by_role = by_role.merge(role_totals, on="job_title_short")
    by_role["pct_of_role_postings"] = (
        100 * by_role["postings"] / by_role["role_postings_with_skills"]
    ).round(2)
    by_role = by_role.sort_values(["job_title_short", "postings"], ascending=[True, False])
    by_role["rank_in_role"] = by_role.groupby("job_title_short")["postings"].rank(
        method="first", ascending=False
    ).astype(int)
    write(by_role, "top_skills_by_role.csv")

    missing_by_role = (
        df.assign(has_skills=has_skills)
        .groupby("job_title_short")
        .agg(postings=("has_skills", "size"), with_skills=("has_skills", "sum"))
        .reset_index()
    )
    missing_by_role["missing_skill_list"] = (
        missing_by_role["postings"] - missing_by_role["with_skills"]
    )
    missing_by_role["missing_pct"] = (
        100 * missing_by_role["missing_skill_list"] / missing_by_role["postings"]
    ).round(2)
    write(missing_by_role, "skill_missing_by_role.csv")

    # Spelling variants that collapse under a conservative key.
    variant_rows = []
    for key, group in skill_counts.assign(key=skill_counts["skill"].map(alias_key)).groupby("key"):
        if len(group) > 1:
            variant_rows.append(
                {
                    "alias_key": key,
                    "raw_variants": " | ".join(sorted(group["skill"])),
                    "total_postings": int(group["postings"].sum()),
                }
            )
    write(pd.DataFrame(variant_rows).sort_values("total_postings", ascending=False),
          "skill_alias_candidates.csv")

    # ---- location consistency check ---------------------------------------
    # Heuristics only: they flag suspicious country labels, they do not prove one.
    us_states = {
        "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA", "HI", "ID",
        "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD", "MA", "MI", "MN", "MS",
        "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK",
        "OR", "PA", "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV",
        "WI", "WY", "DC",
    }
    location_text = df["job_location"].fillna("").str.lower()
    country_text = df["job_country"].fillna("").str.lower()
    mentions_country = [
        bool(country) and country in location
        for country, location in zip(country_text, location_text)
    ]
    trailing_code = df["job_location"].fillna("").str.extract(
        r",\s*([A-Z]{2})$", expand=False
    )
    us_state_pattern = trailing_code.isin(us_states)
    consistency = (
        df.assign(
            mentions_country=mentions_country,
            us_state_pattern=us_state_pattern,
        )
        .groupby("job_country", dropna=False)
        .agg(
            postings=("job_location", "size"),
            pct_location_mentions_country=("mentions_country", lambda s: round(100 * s.mean(), 2)),
            pct_us_state_pattern=("us_state_pattern", lambda s: round(100 * s.mean(), 2)),
            sample_locations=("job_location", lambda s: " | ".join(s.dropna().astype(str).head(3))),
        )
        .reset_index()
        .sort_values("postings", ascending=False)
    )
    write(consistency, "country_location_consistency.csv")

    print(f"\nprofiling complete: {total_rows:,} rows read, none modified")
    print(f"outputs in {OUT_DIR.relative_to(PROJECT_ROOT)}/")


if __name__ == "__main__":
    main()
