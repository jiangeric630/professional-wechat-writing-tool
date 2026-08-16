# Profile schema

Store the profile at `.professional-wechat/profile.json` or pass its path explicitly.

## Required fields

| Field | Type | Purpose |
|---|---|---|
| `schema_version` | integer, currently `1` | configuration compatibility |
| `profile_id` | lowercase identifier | stable profile name |
| `language` | string | output language, normally `zh-CN` |
| `target_audience` | string | intended readers |
| `purpose` | string | intended reader outcome |
| `article_types` | non-empty string array | supported content routes |
| `length` | object | `short_max`, `standard_min`, `standard_max` |
| `source_policy` | object | traceability and source permissions |
| `risk_policy` | object | high-risk triggers and forbidden content |
| `review_policy` | object | human gates and revision limit |
| `style` | object | tone and mobile-readability thresholds |
| `privacy` | object | deny terms and path patterns |
| `output` | object | output root and final status |

## Safety defaults

- `source_policy.require_traceable_sources`: `true`
- `source_policy.allow_unpublished_materials`: `false`
- `review_policy.human_spec_approval`: `true`
- `review_policy.human_outline_approval`: `true`
- `review_policy.human_final_approval`: `true`
- `review_policy.publication_requires_separate_confirmation`: `true`
- `output.h2_status`: `reviewed_unpublished`

The validator rejects profiles that weaken these defaults. Create a different tool, with an explicit risk review, if automated publishing is required.

## Optional fields

- `publisher_label`: public-facing publisher name. Omit for personal or private use.
- `source_policy.allowed_roots`: relative source directories. Empty means the user must supply files explicitly.
- `source_policy.preferred_source_types`: ordered labels such as official, primary, professional, interview.
- `risk_policy.high_risk_triggers`: domain-specific triggers.
- `privacy.deny_terms`: private names, projects, clients, or internal codes that must not appear.
- `privacy.deny_path_patterns`: path fragments that must not appear in output.

Keep private profiles outside public repositories. Commit only fictional examples.
