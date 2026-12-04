"""05_agent_cli.py - interactive rule-based skill coverage tool.

Asks for a role, country, optional city, background and skills, confirms the
interpreted profile, filters the 2023 postings, and reports top-10 skill coverage.

No API connection, web interface or CV processing.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from common import (
    CLEAN_PATH,
    ROLES,
    VOCAB_PATH,
    city_component_match,
    evaluate_sample,
    filter_sample,
    format_score,
    is_remote_request,
    parse_proficiency,
    parse_user_skills,
    recommend_skills,
    resolve_country,
    resolve_role,
    skill_lists_from_frame,
)


def ask(prompt: str) -> str:
    try:
        return input(prompt)
    except EOFError:
        print("\nInput closed; exiting.")
        raise SystemExit(2)


def ask_yes_no(prompt: str, default: bool = False) -> bool:
    while True:
        raw = ask(prompt).strip().lower()
        if raw == "":
            return default
        if raw in {"y", "yes"}:
            return True
        if raw in {"n", "no"}:
            return False
        print("Please answer y or n.")


def print_roles(role_counts: pd.Series) -> None:
    print("\nSupported roles (postings in this dataset):")
    for role in ROLES:
        count = int(role_counts.get(role, 0))
        print(f"  {role:<28} {count:>8,}")


def ask_role(role_counts: pd.Series) -> str:
    print_roles(role_counts)
    while True:
        raw = ask("\nDesired role (exact name): ")
        role = resolve_role(raw)
        if role:
            return role
        print(
            "Unsupported role. Choose one of the categories above. "
            "General management consulting may not be represented in this dataset, "
            "and it is not mapped to Business Analyst."
        )


def ask_country(country_counts: pd.Series) -> tuple[str | None, bool]:
    print("\nCountries with the most postings:")
    for country, count in country_counts.head(15).items():
        print(f"  {country:<28} {int(count):>8,}")
    print(f"  ... {len(country_counts):,} country labels in total.")
    print("Type a country name or a documented alias (US, USA, UK, UAE), or 'remote'.")
    while True:
        raw = ask("\nDesired country: ")
        if is_remote_request(raw):
            print("Remote/unspecified mode selected. This is not a worldwide search.")
            return None, True
        country = resolve_country(raw, country_counts.index)
        if country:
            return country, False
        print(
            "Unsupported country. Use an exact country label from the dataset or a "
            "documented alias. No automatic substitution is made."
        )


def ask_city() -> str | None:
    raw = ask("City (optional; exact city name, Enter for country-level): ").strip()
    return raw or None


def ask_skills(vocabulary: set[str]) -> tuple[list[str], dict[str, str], list[str], list[str]]:
    raw = ask(
        "\nTechnical skills, comma-separated (e.g. SQL, Python, Tableau): "
    )
    skills = parse_user_skills(raw)
    recognised = [skill for skill in skills if skill in vocabulary]
    unrecognised = [skill for skill in skills if skill not in vocabulary]

    print(f"  Recognised: {', '.join(recognised) if recognised else '(none)'}")
    print(
        f"  Unrecognised (kept in profile, not matched): "
        f"{', '.join(unrecognised) if unrecognised else '(none)'}"
    )
    if not skills:
        print("  No skills entered; coverage will be 0% if the sample is sufficient.")

    proficiency_raw = ask(
        "Proficiency (optional, skill=level; Enter to skip): "
    )
    proficiency, warnings = parse_proficiency(proficiency_raw, skills)
    for warning in warnings:
        print(f"  Warning: {warning}")
    return skills, proficiency, recognised, unrecognised


def print_profile(
    role: str,
    country: str | None,
    city: str | None,
    background: str,
    skills: list[str],
    proficiency: dict[str, str],
    recognised: list[str],
    unrecognised: list[str],
    include_remote: bool,
    remote_mode: bool,
) -> None:
    print("\nInterpreted profile")
    print(f"  Role: {role}")
    if remote_mode:
        print("  Location: Remote/unspecified only (not worldwide)")
    else:
        location = country or ""
        if city:
            location = f"{location} / {city}"
        print(f"  Location: {location}")
    print(f"  Background: {background.strip() or '(not provided)'}")
    print(f"  Skills: {', '.join(skills) if skills else '(none)'}")
    print(f"  Recognised: {', '.join(recognised) if recognised else '(none)'}")
    print(f"  Unrecognised: {', '.join(unrecognised) if unrecognised else '(none)'}")
    if proficiency:
        parts = [f"{skill}={level}" for skill, level in proficiency.items()]
        print(f"  Proficiency: {', '.join(parts)}")
    else:
        print("  Proficiency: (not provided; never weighted)")
    print(f"  Separate remote/unspecified result: {'yes' if include_remote else 'no'}")


def print_audit(audit: dict, remote_mode: bool = False) -> None:
    print("\nPosting audit")
    print(f"  Role postings: {audit.get('role_postings', 0):,}")
    if remote_mode:
        print(f"  Remote/unspecified postings: {audit.get('remote_postings', 0):,}")
    else:
        print(f"  Other country labels (not selected): {audit.get('other_country_label', 0):,}")
        print(f"  Missing country label: {audit.get('missing_country_label', 0):,}")
        print(f"  Selected country label: {audit.get('country_label_postings', 0):,}")
        print("  Location classification:")
        print(f"    explicit match: {audit.get('explicit_match', 0):,}")
        print(f"    code-consistent: {audit.get('code_consistent', 0):,}")
        print(f"    label-only: {audit.get('label_only', 0):,}")
        print(f"    ambiguous code: {audit.get('ambiguous_code', 0):,}")
        print(f"    uncertain-contradictory (excluded): {audit.get('uncertain_contradictory', 0):,}")
        print(f"    confirmed conflicts (excluded): {audit.get('confirmed_conflict', 0):,}")
        print(f"    unspecified/remote (separate): {audit.get('unspecified_remote', 0):,}")
        print(f"  Location-included postings: {audit.get('location_included', 0):,}")
        if audit.get("city"):
            print(f"  City: {audit['city']}")
            print(f"  City non-matches (excluded): {audit.get('city_not_matched', 0):,}")
    print("  Skill lists in the location sample:")
    print(f"    usable: {audit.get('skills_ok', 0):,}")
    print(f"    missing: {audit.get('skills_missing', 0):,}")
    print(f"    invalid: {audit.get('skills_invalid', 0):,}")
    print(f"    empty: {audit.get('skills_empty', 0):,}")
    print(f"  Usable postings: {audit.get('usable', 0):,}")
    print(f"  Minimum 30 met: {'yes' if audit.get('meets_minimum') else 'no'}")
    print(f"  Potential duplicates in usable sample: {audit.get('potential_duplicates', 0):,}")


def print_scoring(eval_result: dict, stated: list[str], title: str) -> None:
    print(f"\n{title} — {eval_result['n_usable']:,} usable postings")
    if not eval_result["top"]:
        print("No skills available to score.")
        return
    print(f"  {'Skill':<22} {'Postings':>9} {'%':>7}  Status")
    stated_set = set(stated)
    for row in eval_result["top"]:
        status = "matched" if row["skill"] in stated_set else "not stated"
        print(
            f"  {row['skill']:<22} {row['postings']:>9,} {row['pct']:>6.2f}%  {status}"
        )
    print(f"\nCoverage score: {format_score(eval_result['score'])}")
    print(f"Rating: {eval_result['rating']}")
    print(
        "This is the share of the ten most frequently listed skills that you stated. "
        "It describes technical skill coverage in this dataset's 2023 postings, "
        "not hiring chances or proof of qualification."
    )


def handle_recommendations(
    skill_lists: list[set[str]],
    stated: list[str],
) -> list[str]:
    recommendations = recommend_skills(skill_lists, stated, k=5)
    if not recommendations:
        print("\nNo not-stated skills are available to recommend.")
        return stated

    print("\nFrequently listed skills you did not state")
    print(f"  {'Skill':<22} {'Postings':>9} {'%':>7}")
    for row in recommendations:
        print(f"  {row['skill']:<22} {row['postings']:>9,} {row['pct']:>6.2f}%")

    confirmed: list[str] = []
    gaps: list[str] = []
    for row in recommendations:
        if ask_yes_no(f"Do you already have {row['skill']}? [y/N]: "):
            if row["skill"] not in stated:
                stated.append(row["skill"])
            confirmed.append(row["skill"])
        else:
            gaps.append(row["skill"])

    if confirmed:
        print(f"\nConfirmed as already held: {', '.join(confirmed)}")
        print("These were added to your profile and are not counted as gaps.")
        updated = evaluate_sample(skill_lists, stated)
        print(
            f"Updated coverage score: {format_score(updated['score'])} "
            f"(Rating: {updated['rating']})"
        )
    if gaps:
        print(f"Potential learning gaps (you confirmed you do not have them): {', '.join(gaps)}")
    if not gaps:
        print("No potential learning gaps among the recommended skills.")
    return stated


def main() -> int:
    if not CLEAN_PATH.exists() or not VOCAB_PATH.exists():
        print(
            "Cleaned data not found. Run: uv run python src/03_build_skills.py",
            file=sys.stderr,
        )
        return 1

    frame = pd.read_csv(CLEAN_PATH, low_memory=False)
    vocabulary = set(pd.read_csv(VOCAB_PATH)["skill"].astype(str))
    role_counts = frame["job_title_short"].value_counts()
    country_counts = frame["job_country"].value_counts()

    print("=" * 78)
    print("Career Agent — rule-based technical skill coverage")
    print("=" * 78)
    print(
        "This tool compares your stated technical skills with skills listed in this "
        "dataset's 2023 postings. It is not a hiring prediction."
    )

    while True:
        role = ask_role(role_counts)
        country, remote_mode = ask_country(country_counts)
        city = None if remote_mode else ask_city()
        background = ask("Background and experience (optional, free text): ")
        skills, proficiency, recognised, unrecognised = ask_skills(vocabulary)
        include_remote = False
        if not remote_mode:
            include_remote = ask_yes_no(
                "Include remote/unspecified postings as a separate result? [y/N]: "
            )

        restart = False
        while True:
            print_profile(
                role, country, city, background, skills, proficiency,
                recognised, unrecognised, include_remote, remote_mode,
            )
            action = ask(
                "Confirm? [Y]es / [e]dit skills / [r]estart / [q]uit: "
            ).strip().lower()
            if action in {"", "y", "yes"}:
                break
            if action in {"e", "edit"}:
                skills, proficiency, recognised, unrecognised = ask_skills(vocabulary)
                continue
            if action in {"r", "restart"}:
                restart = True
                break
            if action in {"q", "quit"}:
                return 0
            print("Please choose y, e, r or q.")
        if restart:
            continue
        break

    result = filter_sample(frame, role, country, city, include_remote)
    print_audit(result["audit"], remote_mode=(country is None))

    if city and result["audit"]["usable"] < 30:
        country_result = filter_sample(frame, role, country, None, include_remote=False)
        if country_result["audit"]["usable"] >= 30:
            if ask_yes_no(
                f"\nCity sample has {result['audit']['usable']:,} usable postings "
                f"(<30). Try country-level instead "
                f"({country_result['audit']['usable']:,} usable)? [y/N]: "
            ):
                print("Country-level sample selected explicitly.")
                city = None
                result = country_result
                print_audit(result["audit"], remote_mode=False)
            else:
                print("No broadening performed. Insufficient data for a rating.")
                return 2
        else:
            print(
                "Insufficient data: the city and country samples both have fewer than "
                "30 usable postings. No rating is produced."
            )
            return 2

    if result["audit"]["usable"] < 30:
        print(
            f"\nInsufficient data: {result['audit']['usable']:,} usable postings; "
            "the chosen minimum is 30. No rating is produced."
        )
        return 2

    skill_lists = skill_lists_from_frame(result["sample"])
    evaluation = evaluate_sample(skill_lists, skills)
    print_scoring(evaluation, skills, "Location coverage result")
    skills = handle_recommendations(skill_lists, skills)

    if include_remote and result["remote_sample"] is not None:
        remote_audit = result["remote_audit"] or {}
        print("\nSeparate remote/unspecified result (not merged with the location result)")
        print(f"  Remote/unspecified postings: {remote_audit.get('remote_postings', 0):,}")
        print(f"  Usable postings: {remote_audit.get('usable', 0):,}")
        print(f"  Missing skill lists: {remote_audit.get('skills_missing', 0):,}")
        print(f"  Invalid skill lists: {remote_audit.get('skills_invalid', 0):,}")
        print(f"  Empty skill lists: {remote_audit.get('skills_empty', 0):,}")
        if remote_audit.get("usable", 0) >= 30:
            remote_eval = evaluate_sample(
                skill_lists_from_frame(result["remote_sample"]), skills
            )
            print_scoring(remote_eval, skills, "Remote/unspecified coverage")
        else:
            print("  Fewer than 30 usable remote postings; no separate rating.")

    print("\nNotes")
    print("  Location checks are rule-based classifications, not verification.")
    print("  30 usable postings is a chosen minimum, not a guarantee of representativeness.")
    print("  Results describe technical skill coverage in this dataset's 2023 postings.")
    print("  They are not hiring probabilities or proof of qualification.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
