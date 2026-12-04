# Verification summary

Run: 2026-12-02T16:36:21+00:00
Checks: 55
Passed: 55
Failed: 0

| Test | Result | Expected | Actual |
|---|---|---|---|
| alias_powerbi_normalises | PASS | both -> power bi | power bi / power bi |
| alias_powerbi_same_score | PASS | 33.333333333333336 | 33.333333333333336 |
| alias_nosql_normalises | PASS | both -> nosql | nosql / nosql |
| repeat_reorder_same_score | PASS | 60.0 | 60.0 |
| sql_vs_sql_server_distinct | PASS | different | sql != sql server |
| sql_does_not_match_sql_server | PASS | 50.0 and matched=[sql] | 50.0 and matched=['sql'] |
| java_vs_javascript_distinct | PASS | different | java != javascript |
| empty_skills_zero_coverage | PASS | 0.0 / Low | 0.0 / Low |
| parse_missing | PASS | missing | missing |
| parse_invalid | PASS | invalid | invalid |
| parse_empty | PASS | empty | empty |
| parse_ok | PASS | ok | ok |
| derived_status_counts_add_up | PASS | 785640 | 785640 ({'ok': 668654, 'missing': 116986}) |
| derived_usable_count | PASS | 668654 | 668654 |
| derived_rows_after_exact_dedupe | PASS | 785640 | 785640 |
| filter_excludes_bad_skill_lists | PASS | usable=1, missing=1, invalid=1, empty=1 | usable=1, missing=1, invalid=1, empty=1 |
| rating_80_exceptional | PASS | Exceptional | Exceptional |
| rating_79_999_good | PASS | Good | Good |
| rating_60_good | PASS | Good | Good |
| rating_59_999_moderate | PASS | Moderate | Moderate |
| rating_40_moderate | PASS | Moderate | Moderate |
| rating_39_999_low | PASS | Low | Low |
| format_79_96_stays_good | PASS | 79.96% / Good | 79.96% / Good |
| format_59_999_not_60 | PASS | not 60.x | 59.999% |
| minimum_29_insufficient | PASS | insufficient data | insufficient data / meets=False |
| minimum_30_rated | PASS | rated | Low / meets=True |
| unsupported_role_rejected | PASS | None | None |
| supported_role_resolved | PASS | Data Analyst | Data Analyst |
| unsupported_country_rejected | PASS | None | None |
| country_alias_resolved | PASS | United States | United States |
| cli_unsupported_role_message | PASS | clear unsupported-role message | message present |
| cli_unsupported_country_message | PASS | clear unsupported-country message | message present |
| city_new_york_matches | PASS | True | True |
| city_york_rejects_new_york | PASS | False | False |
| city_london_rejects_greater_london | PASS | False | False |
| city_london_matches_london_uk | PASS | True | True |
| city_san_francisco_rejects_bay_area | PASS | False | False |
| city_san_francisco_matches_ca | PASS | True | True |
| loc_sudan_dc_uncertain | PASS | uncertain_contradictory | uncertain_contradictory |
| loc_us_dc_code | PASS | code_consistent | code_consistent |
| loc_canada_ca_ambiguous | PASS | ambiguous_code | ambiguous_code |
| loc_sudan_khartoum_label_only | PASS | label_only | label_only |
| loc_us_london_conflict | PASS | confirmed_conflict | confirmed_conflict |
| loc_uk_london_explicit | PASS | explicit_match | explicit_match |
| loc_us_anywhere_remote | PASS | unspecified_remote | unspecified_remote |
| loc_missing_country | PASS | missing_country | missing_country |
| loc_germany_de_ambiguous | PASS | ambiguous_code | ambiguous_code |
| loc_france_de_uncertain | PASS | uncertain_contradictory | uncertain_contradictory |
| loc_remote_usa_unspecified | PASS | unspecified_remote | unspecified_remote |
| alias_unique_counts_once | PASS | unique=3, sum=4, both=1, overcount=1 | unique=3, sum=4, both=1, overcount=1 |
| real_alias_has_8_groups | PASS | 8 | 8 |
| real_alias_unique_plus_overcount_equals_sum | PASS | unique + overcount == sum; overcount == both | consistent |
| real_powerbi_counts | PASS | unique=98277, overcount=34 | unique=98277, overcount=34 |
| raw_hash_unchanged | PASS | 635241ed09ccee18bdae1f83b45f26d6759e0aa2513c529f6190e9054062436c | 635241ed09ccee18bdae1f83b45f26d6759e0aa2513c529f6190e9054062436c |
| potential_duplicates_flagged_not_deleted | PASS | 1419 flagged; 785640 retained | 1419 flagged; 785640 retained |
