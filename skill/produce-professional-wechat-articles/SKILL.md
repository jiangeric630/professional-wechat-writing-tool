---
name: produce-professional-wechat-articles
description: Create, continue, inspect, or explain source-traceable Chinese professional WeChat articles with configurable audience, length, tone, source, risk, privacy, and review policies. Use when a user asks to write, research, revise, review, or resume a professional public-account article; build an article from a profile and source materials; or apply human specification, outline, and final-review gates before publication.
---

# Produce Professional WeChat Articles

Build professional Chinese public-account articles from a user-owned profile and evidence set. Keep article completion separate from publication authorization.

## Resolve inputs

1. Treat the directory containing this `SKILL.md` as `SKILL_ROOT`.
2. Locate the profile explicitly supplied by the user. Otherwise search upward from the current directory for `.professional-wechat/profile.json`.
3. Validate it with `python SKILL_ROOT/scripts/validate_profile.py <profile>` before production.
4. Resolve relative paths from the profile directory. Never assume a particular drive, vault, organization, industry, or source layout.
5. Read only user-designated sources and applicable workspace rules. Do not recursively inspect unrelated files.
6. Copy the templates under `SKILL_ROOT/assets/templates/` into the configured output root only when the corresponding artifact is needed.

If no valid profile exists, offer to derive one from `references/profile-schema.md`; do not invent organization facts, private paths, or approval decisions.

## Select the narrowest operation

- **Explain**: describe the workflow without creating artifacts.
- **Inspect**: read task state and artifacts; report inconsistencies without changing them.
- **Single stage**: perform only the requested research, outline, draft, revision, or review stage.
- **Short**: up to the configured short limit, using already-verified sources and no new high-risk claims.
- **Standard**: one core judgment, bounded sources, no high-risk trigger.
- **High risk**: conflicting sources, regulated professional conclusions, personal or confidential data, unpublished materials, organization capability claims, complex cases/data, or any trigger configured in `risk_policy.high_risk_triggers`.
- **Continue**: verify real artifacts and resume from the first incomplete node; never trust status labels alone.

Upgrade from standard to high risk when a trigger appears. Preserve accepted upstream work instead of restarting.

## Run the workflow

Read `references/workflow.md` for node contracts and routing.

1. Produce a specification card from the profile and user request.
2. Stop at **H0** for explicit specification approval.
3. Research and verify sources using the selected route.
4. Produce an evidence-linked outline and stop at **H1**.
5. Let one lead writer draft from verified inputs.
6. Review facts/sources, safety/boundaries, editorial value, and mobile readability independently from drafting. A separate human or Agent pass is sufficient; never review while composing the same passage.
7. Merge review issues, revise at most the configured number of rounds, and run `scripts/preflight.py`.
8. Produce the final review record. Stop at **H2** for explicit human acceptance.

H2 means `reviewed_unpublished`. Publishing, external sending, draft-box synchronization, or knowledge-base ingestion requires a separate explicit request.

## Enforce source and privacy boundaries

Read `references/safety-boundaries.md` whenever the article uses law, finance, medicine, institutional claims, cases, personal data, confidential data, or unpublished sources.

- Separate source fact, quoted rule, organization rule, industry view, analysis, and pending verification.
- Require a traceable source for each material factual claim when the profile enables it.
- Treat indexes, summaries, search snippets, and AI output as navigation, not primary authority.
- Do not invent sources, quotations, cases, figures, credentials, partnerships, outcomes, or capabilities.
- Mark unresolved claims and block them from the H2 candidate.
- Do not copy user sources into the Skill or publish them with the repository.
- Run the configured deny-term and path-pattern scan before H2.

## Keep outputs structured

Use these artifacts as needed:

- task card: `assets/templates/task-card.md`
- source brief: `assets/templates/source-brief.md`
- outline: `assets/templates/outline.md`
- final review: `assets/templates/review-record.md`

Maintain `status`, `current_gate`, `production_mode`, artifact links, review round, and `publication_status` consistently. Reject incomplete upstream data instead of filling gaps with plausible prose.

## Validate completion

Before claiming completion:

1. Revalidate the profile.
2. Run `python SKILL_ROOT/scripts/preflight.py --profile <profile> --target <H2-draft>`.
3. Confirm every material claim has source coverage or an explicit unresolved marker.
4. Confirm unresolved, private, confidential, or prohibited content is absent from the H2 candidate.
5. Confirm the outline and final human gates were not inferred.
6. Confirm `publication_status` is `unpublished` unless a separate publication action was explicitly completed.
7. Report failed checks honestly; successful command execution is not proof of editorial correctness.
