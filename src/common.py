"""Shared rules for the career-agent CLI and verification scripts.

Implements the approved codebook: skill normalisation, location classification,
top-10 coverage scoring, rating bands and recommendations.
"""

from __future__ import annotations

import ast
import math
import re
from collections import Counter
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "data_jobs.csv"
CLEAN_PATH = PROJECT_ROOT / "data" / "derived" / "postings_clean.csv"
POSTING_SKILLS_PATH = PROJECT_ROOT / "data" / "derived" / "posting_skills.csv"
VOCAB_PATH = PROJECT_ROOT / "data" / "derived" / "skill_vocabulary.csv"
ALIAS_RESULTS_PATH = PROJECT_ROOT / "results" / "02_aliases" / "alias_unique_counts.csv"
CLEANING_RESULTS_PATH = PROJECT_ROOT / "results" / "02_cleaning" / "cleaning_counts.csv"

ROLES = [
    "Data Analyst",
    "Data Engineer",
    "Data Scientist",
    "Business Analyst",
    "Software Engineer",
    "Senior Data Engineer",
    "Senior Data Scientist",
    "Senior Data Analyst",
    "Machine Learning Engineer",
    "Cloud Engineer",
]

# Only clear spelling variants. Everything else stays separate.
ALIAS_MAP = {
    "powerbi": "power bi",
    "no-sql": "nosql",
    "sqlserver": "sql server",
    "msaccess": "ms access",
    "visualbasic": "visual basic",
    "huggingface": "hugging face",
    "rubyon rails": "ruby on rails",
    "asp.netcore": "asp.net core",
}

ALIAS_GROUPS = {
    "power bi": ["power bi", "powerbi"],
    "nosql": ["nosql", "no-sql"],
    "sql server": ["sql server", "sqlserver"],
    "ms access": ["ms access", "msaccess"],
    "visual basic": ["visual basic", "visualbasic"],
    "hugging face": ["hugging face", "huggingface"],
    "ruby on rails": ["ruby on rails", "rubyon rails"],
    "asp.net core": ["asp.net core", "asp.netcore"],
}

US_STATES = {
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA", "HI", "ID",
    "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD", "MA", "MI", "MN", "MS",
    "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK",
    "OR", "PA", "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV",
    "WI", "WY", "DC",
}

CA_PROVINCES = {
    "ON", "QC", "BC", "AB", "MB", "SK", "NS", "NB", "NL", "PE", "YT", "NT", "NU",
}

# Two-letter codes that can mean both a US state and another country.
# A code is only contradictory when the selected country is not plausible.
CODE_PLAUSIBLE_COUNTRIES = {
    "AL": {"United States", "Albania"},
    "AR": {"United States", "Argentina"},
    "CA": {"United States", "Canada"},
    "CO": {"United States", "Colombia"},
    "DE": {"United States", "Germany"},
    "GA": {"United States", "Gabon"},
    "ID": {"United States", "Indonesia"},
    "IN": {"United States", "India"},
    "LA": {"United States", "Laos"},
    "MD": {"United States", "Moldova"},
    "ME": {"United States", "Montenegro"},
    "MO": {"United States", "Macao"},
    "MS": {"United States", "Montserrat"},
    "MT": {"United States", "Malta"},
    "NC": {"United States", "New Caledonia"},
    "NE": {"United States", "Niger"},
    "PA": {"United States", "Panama"},
    "PR": {"United States", "Puerto Rico"},
    "SC": {"United States", "Seychelles"},
    "SD": {"United States", "Sudan"},
    "TN": {"United States", "Tunisia"},
    "VA": {"United States", "Vatican City"},
    "VI": {"United States", "U.S. Virgin Islands"},
    "GU": {"United States", "Guam"},
    "MP": {"United States", "Northern Mariana Islands"},
}

COUNTRY_ALIASES = {
    "United States": [
        "United States", "United States of America", "USA", "U.S.A.",
        "US", "U.S.", "America",
    ],
    "United Kingdom": [
        "United Kingdom", "UK", "U.K.", "Great Britain", "Britain",
    ],
    "United Arab Emirates": ["United Arab Emirates", "UAE", "U.A.E."],
    "South Korea": ["South Korea", "Korea"],
    "Czechia": ["Czechia", "Czech Republic"],
    "Russia": ["Russia", "Russian Federation"],
    "Vietnam": ["Vietnam", "Viet Nam"],
    "Côte d'Ivoire": ["Côte d'Ivoire", "Cote d'Ivoire", "Ivory Coast"],
    "Macedonia (FYROM)": ["Macedonia (FYROM)", "Macedonia", "FYROM"],
    "Myanmar": ["Myanmar", "Burma"],
    "Turkey": ["Turkey", "Türkiye", "Turkiye"],
    "U.S. Virgin Islands": [
        "U.S. Virgin Islands", "US Virgin Islands", "Virgin Islands",
    ],
}

# High-confidence names used only to detect explicit contradictions.
CONFLICT_COUNTRIES = [
    "United States", "United Kingdom", "Canada", "Germany", "France", "India",
    "Australia", "Singapore", "Netherlands", "Spain", "Italy", "Ireland",
    "Poland", "Portugal", "Brazil", "China", "Japan", "Mexico", "South Africa",
    "United Arab Emirates", "Saudi Arabia", "Switzerland", "Sweden", "Norway",
    "Denmark", "Finland", "Belgium", "Austria", "Israel", "Turkey",
    "New Zealand", "South Korea",
]

INCLUDED_LOCATION_CATEGORIES = {
    "explicit_match", "code_consistent", "label_only", "ambiguous_code",
}
EXCLUDED_LOCATION_CATEGORIES = {"uncertain_contradictory", "confirmed_conflict"}
SEPARATE_LOCATION_CATEGORIES = {"unspecified_remote"}
MISSING_LOCATION_CATEGORIES = {"missing_country", "other_country"}

PROFICIENCY_LEVELS = {"beginner", "intermediate", "advanced", "unknown", ""}

_PATTERN_CACHE: dict[str, str] = {}


def normalize_text(value: object) -> str:
    return re.sub(r"\s+", " ", str(value).strip().lower())


def normalize_skill(value: object) -> str:
    text = normalize_text(value)
    return ALIAS_MAP.get(text, text)


def normalize_skill_list(values: Iterable[object]) -> list[str]:
    cleaned = {normalize_skill(v) for v in values}
    return sorted(s for s in cleaned if s)


def parse_skill_list(value: object) -> tuple[str, list[str] | None]:
    """Return (status, list). status is ok/missing/invalid/empty."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "missing", None
    if not isinstance(value, str):
        return "invalid", None
    try:
        parsed = ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return "invalid", None
    if not isinstance(parsed, list):
        return "invalid", None
    if len(parsed) == 0:
        return "empty", []
    return "ok", [str(item) for item in parsed]


def parse_user_skills(text: str) -> list[str]:
    if not text or not text.strip():
        return []
    parts = [part.strip() for part in text.split(",")]
    skills = []
    seen = set()
    for part in parts:
        if not part:
            continue
        skill = normalize_skill(part)
        if skill and skill not in seen:
            seen.add(skill)
            skills.append(skill)
    return skills


def parse_proficiency(text: str, skills: list[str]) -> tuple[dict[str, str], list[str]]:
    """Parse optional 'skill=level' pairs. Returns (mapping, warnings)."""
    mapping: dict[str, str] = {}
    warnings: list[str] = []
    if not text or not text.strip():
        return mapping, warnings
    for part in text.split(","):
        if not part.strip():
            continue
        if "=" not in part:
            warnings.append(f"Ignored '{part.strip()}': expected skill=level")
            continue
        raw_skill, raw_level = part.split("=", 1)
        skill = normalize_skill(raw_skill)
        level = raw_level.strip().lower()
        if skill not in skills:
            warnings.append(f"Ignored '{raw_skill.strip()}': skill not in your list")
        elif level not in PROFICIENCY_LEVELS:
            warnings.append(
                f"Ignored '{part.strip()}': level must be beginner, intermediate or advanced"
            )
        else:
            mapping[skill] = level or "unknown"
    return mapping, warnings


def resolve_role(text: str, roles: Iterable[str] = ROLES) -> str | None:
    target = normalize_text(text)
    for role in roles:
        if normalize_text(role) == target:
            return role
    return None


def resolve_country(text: str, countries: Iterable[str]) -> str | None:
    target = normalize_text(text)
    if not target:
        return None
    lookup = {normalize_text(c): c for c in countries}
    if target in lookup:
        return lookup[target]
    for canonical, aliases in COUNTRY_ALIASES.items():
        if target == normalize_text(canonical) or any(
            target == normalize_text(alias) for alias in aliases
        ):
            return canonical if canonical in lookup.values() else None
    return None


def is_remote_request(text: str) -> bool:
    return normalize_text(text) in {"remote", "anywhere", "worldwide", "remote only"}


def is_unspecified_location(location: object) -> bool:
    if location is None or (isinstance(location, float) and math.isnan(location)):
        return True
    text = normalize_text(location)
    if text == "":
        return True
    return bool(re.search(r"\b(anywhere|remote|worldwide)\b", text))


def city_component_match(location: object, city: str) -> bool:
    if location is None or (isinstance(location, float) and math.isnan(location)):
        return False
    target = normalize_text(city)
    if not target:
        return False
    components = [normalize_text(part) for part in str(location).split(",")]
    return target in components


def extract_trailing_code(location: object) -> str | None:
    if location is None or (isinstance(location, float) and math.isnan(location)):
        return None
    match = re.search(r"(?:,\s*|\s+)([A-Za-z]{2})\s*$", str(location))
    return match.group(1).upper() if match else None


def _alias_pattern(alias: str) -> str:
    cached = _PATTERN_CACHE.get(alias)
    if cached:
        return cached
    words = [re.escape(part) for part in alias.split()]
    pattern = r"(?<![A-Za-z])" + r"\s+".join(words) + r"(?![A-Za-z])"
    _PATTERN_CACHE[alias] = pattern
    return pattern


def _aliases_for(country: str) -> list[str]:
    return COUNTRY_ALIASES.get(country, [country])


def _combined_pattern(aliases: Iterable[str]) -> str:
    return "|".join(f"(?:{_alias_pattern(alias)})" for alias in aliases)


def classify_locations(locations: pd.Series, selected_country: str) -> pd.Series:
    """Vectorised location classification for one selected country."""
    text = locations.fillna("").astype(str)
    lower = text.str.lower()
    # "New Mexico" is a US state, not a reference to the country Mexico.
    lower = lower.str.replace("new mexico", "", regex=False)

    self_pattern = _combined_pattern(_aliases_for(selected_country))
    conflict_aliases = []
    for country in CONFLICT_COUNTRIES:
        if country == selected_country:
            continue
        conflict_aliases.extend(_aliases_for(country))
    conflict_pattern = _combined_pattern(conflict_aliases)

    explicit_self = text.str.contains(self_pattern, case=False, regex=True, na=False)
    explicit_other = lower.str.contains(conflict_pattern, case=False, regex=True, na=False)
    unspecified = lower.str.strip().isin({"", "anywhere", "remote", "worldwide"}) | lower.str.contains(
        r"\b(?:anywhere|remote|worldwide)\b", regex=True, na=False
    )

    code = text.str.extract(r"(?:,\s*|\s+)([A-Za-z]{2})\s*$", expand=False).str.upper()
    is_us_code = code.isin(US_STATES)
    plausible = code.map(
        lambda c: CODE_PLAUSIBLE_COUNTRIES.get(c, {"United States"})
        if isinstance(c, str) and c in US_STATES
        else None
    )
    plausible_flag = plausible.map(
        lambda value: selected_country in value if isinstance(value, set) else False
    )
    multi_meaning = plausible.map(
        lambda value: len(value) > 1 if isinstance(value, set) else False
    )
    is_ca_province = code.isin(CA_PROVINCES) & (selected_country == "Canada")

    conditions = [
        unspecified,
        explicit_self,
        explicit_other,
        is_us_code & plausible_flag & multi_meaning,
        is_us_code & plausible_flag,
        is_us_code & ~plausible_flag,
        is_ca_province,
        code.notna(),
    ]
    choices = [
        "unspecified_remote",
        "explicit_match",
        "confirmed_conflict",
        "ambiguous_code",
        "code_consistent",
        "uncertain_contradictory",
        "code_consistent",
        "ambiguous_code",
    ]
    # np.select keeps the first matching condition, so "unspecified" wins over
    # a country name that happens to appear in the same location string.
    result = np.select(conditions, choices, default="label_only")
    return pd.Series(result, index=text.index, dtype="object")


def classify_location(
    job_country: object,
    job_location: object,
    selected_country: str,
) -> str:
    if job_country is None or (isinstance(job_country, float) and math.isnan(job_country)):
        return "missing_country"
    if str(job_country) != selected_country:
        return "other_country"
    series = pd.Series([job_location])
    return str(classify_locations(series, selected_country).iloc[0])


def round_half_up(value: float, decimals: int) -> float:
    factor = 10 ** decimals
    return math.floor(value * factor + 0.5) / factor


def rate(score: float | None) -> str:
    if score is None:
        return "insufficient data"
    if score >= 80:
        return "Exceptional"
    if score >= 60:
        return "Good"
    if score >= 40:
        return "Moderate"
    return "Low"


def format_score(score: float | None) -> str:
    """Display with enough precision that the label and number agree."""
    if score is None:
        return "n/a"
    target_band = rate(score)
    for decimals in range(1, 5):
        candidate = round_half_up(score, decimals)
        if rate(candidate) == target_band:
            return f"{candidate:.{decimals}f}%"
    return f"{score:.6f}% (exact)"


def build_top_skills(skill_lists: list[set[str]], k: int = 10) -> list[dict]:
    if not skill_lists:
        return []
    counts = Counter()
    for skills in skill_lists:
        counts.update(skills)
    total = len(skill_lists)
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [
        {
            "skill": skill,
            "postings": count,
            "pct": round(100 * count / total, 2),
        }
        for skill, count in ordered[:k]
    ]


def evaluate_sample(
    skill_lists: list[set[str]],
    stated_skills: Iterable[str],
    k: int = 10,
    min_postings: int = 30,
) -> dict:
    stated = {normalize_skill(s) for s in stated_skills if normalize_skill(s)}
    top = build_top_skills(skill_lists, k=k)
    matched = [row for row in top if row["skill"] in stated]
    unstated = [row for row in top if row["skill"] not in stated]
    score = 100 * len(matched) / len(top) if top else None
    rating = rate(score) if len(skill_lists) >= min_postings and top else "insufficient data"
    return {
        "n_usable": len(skill_lists),
        "top": top,
        "matched": matched,
        "unstated": unstated,
        "score": score,
        "rating": rating,
        "meets_minimum": len(skill_lists) >= min_postings,
    }


def recommend_skills(
    skill_lists: list[set[str]],
    stated_skills: Iterable[str],
    k: int = 5,
) -> list[dict]:
    stated = {normalize_skill(s) for s in stated_skills if normalize_skill(s)}
    counts = Counter()
    for skills in skill_lists:
        counts.update(skills)
    total = len(skill_lists)
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    recommendations = []
    for skill, count in ordered:
        if skill in stated:
            continue
        recommendations.append(
            {
                "skill": skill,
                "postings": count,
                "pct": round(100 * count / total, 2) if total else 0.0,
            }
        )
        if len(recommendations) == k:
            break
    return recommendations


def alias_unique_counts(parsed_lists: Iterable[set[str] | None]) -> list[dict]:
    """Count unique postings containing any variant of each approved alias group."""
    rows = []
    lists = list(parsed_lists)
    for canonical, variants in ALIAS_GROUPS.items():
        unique = 0
        both = 0
        variant_counts = Counter()
        for skills in lists:
            if not skills:
                continue
            present = [v for v in variants if v in skills]
            for variant in present:
                variant_counts[variant] += 1
            if present:
                unique += 1
                if len(present) > 1:
                    both += 1
        variant_sum = sum(variant_counts.values())
        rows.append(
            {
                "canonical_skill": canonical,
                "variants": " | ".join(variants),
                "unique_postings": unique,
                "sum_variant_counts": variant_sum,
                "postings_with_both_variants": both,
                "overcount": variant_sum - unique,
            }
        )
    return rows


def skill_lists_from_frame(frame: pd.DataFrame) -> list[set[str]]:
    lists = []
    for value in frame["skills_norm"].fillna(""):
        lists.append({part for part in str(value).split("|") if part})
    return lists


def filter_sample(
    frame: pd.DataFrame,
    role: str,
    country: str | None,
    city: str | None = None,
    include_remote: bool = False,
) -> dict:
    """Filter postings and return the usable sample plus an audit of exclusions."""
    audit: dict[str, object] = {}
    role_df = frame[frame["job_title_short"] == role].copy()
    audit["role_postings"] = len(role_df)

    if country is None:
        remote_df = role_df[role_df["job_location"].map(is_unspecified_location)]
        status = remote_df["skills_status"].value_counts().to_dict()
        usable = remote_df[remote_df["skills_status"] == "ok"]
        audit.update(
            {
                "mode": "remote",
                "remote_postings": len(remote_df),
                "skills_ok": int(status.get("ok", 0)),
                "skills_missing": int(status.get("missing", 0)),
                "skills_invalid": int(status.get("invalid", 0)),
                "skills_empty": int(status.get("empty", 0)),
                "usable": len(usable),
                "meets_minimum": len(usable) >= 30,
                "potential_duplicates": int(usable["potential_duplicate"].sum()),
            }
        )
        return {
            "sample": usable,
            "remote_sample": None,
            "audit": audit,
            "remote_audit": None,
        }

    other_country = role_df[role_df["job_country"].notna() & (role_df["job_country"] != country)]
    missing_country = role_df[role_df["job_country"].isna()]
    country_df = role_df[role_df["job_country"] == country].copy()
    audit["other_country_label"] = len(other_country)
    audit["missing_country_label"] = len(missing_country)
    audit["country_label_postings"] = len(country_df)

    categories = classify_locations(country_df["job_location"], country)
    country_df["loc_category"] = categories.values
    category_counts = categories.value_counts().to_dict()
    for category in [
        "explicit_match", "code_consistent", "label_only", "ambiguous_code",
        "uncertain_contradictory", "confirmed_conflict", "unspecified_remote",
    ]:
        audit[category] = int(category_counts.get(category, 0))

    included = country_df[country_df["loc_category"].isin(INCLUDED_LOCATION_CATEGORIES)]
    audit["location_included"] = len(included)

    city_not_matched = 0
    if city:
        city_mask = included["job_location"].map(lambda value: city_component_match(value, city))
        city_not_matched = int((~city_mask).sum())
        included = included[city_mask]
        audit["city"] = city
        audit["city_not_matched"] = city_not_matched
    else:
        audit["city"] = None
        audit["city_not_matched"] = 0

    status = included["skills_status"].value_counts().to_dict()
    usable = included[included["skills_status"] == "ok"]
    audit.update(
        {
            "mode": "country",
            "skills_ok": int(status.get("ok", 0)),
            "skills_missing": int(status.get("missing", 0)),
            "skills_invalid": int(status.get("invalid", 0)),
            "skills_empty": int(status.get("empty", 0)),
            "usable": len(usable),
            "meets_minimum": len(usable) >= 30,
            "potential_duplicates": int(usable["potential_duplicate"].sum()),
        }
    )

    remote_sample = None
    remote_audit = None
    if include_remote:
        remote_df = role_df[role_df["job_location"].map(is_unspecified_location)].copy()
        remote_status = remote_df["skills_status"].value_counts().to_dict()
        remote_usable = remote_df[remote_df["skills_status"] == "ok"]
        remote_audit = {
            "remote_postings": len(remote_df),
            "skills_ok": int(remote_status.get("ok", 0)),
            "skills_missing": int(remote_status.get("missing", 0)),
            "skills_invalid": int(remote_status.get("invalid", 0)),
            "skills_empty": int(remote_status.get("empty", 0)),
            "usable": len(remote_usable),
            "meets_minimum": len(remote_usable) >= 30,
        }
        remote_sample = remote_usable

    return {
        "sample": usable,
        "remote_sample": remote_sample,
        "audit": audit,
        "remote_audit": remote_audit,
    }
