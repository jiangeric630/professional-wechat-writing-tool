# Workflow contract

## Route selection

| Route | Use when | Research | Review |
|---|---|---|---|
| short | Within `length.short_max`, verified sources only, no risk trigger | source check | fact + editorial |
| standard | One core judgment, bounded reliable sources | TR → RV | QF + QE + QR |
| high-risk | Any configured or observed risk trigger | R1–R4 → R5 → G1 | QF + QS + QE + QR |

`QF` checks facts and source coverage. `QS` checks regulated, confidentiality, privacy, and institutional boundaries. `QE` checks reader value and structure. `QR` checks mobile reading effort.

## Node graph

```text
S0 → H0 → P0 → research → verification → O1 → H1 → W1
   → independent reviews → E1 → W2 → preflight → G2 → H2
```

- `S0`: collect audience, purpose, length, core judgment, acceptance criteria, tone, source scope, risk signals, and publication scope.
- `H0`: user approves the specification. Stop before production if not approved.
- `P0`: position the topic and distinguish it from nearby content.
- `TR/R1–R4`: collect bounded findings. Each finding needs `finding_id`, `claim`, `source`, `source_type`, `source_date`, `usable_level`, and `verification_status`.
- `RV/R5/G1`: deduplicate and verify. Do not merge conflicting sources into false certainty.
- `O1`: produce reader path, section purpose, supporting findings, opening sample, and exclusions.
- `H1`: user approves the angle, structure, and boundaries before long-form drafting.
- `W1`: one lead writer drafts from the approved outline and verified source package.
- `QF/QS/QE/QR`: reviewers report issues without editing the draft.
- `E1`: merge duplicate issues by location, evidence, severity, and requested change.
- `W2`: lead writer revises. Do not introduce unsupported claims while fixing style.
- `G2`: decide source safety and publication-account quality separately. Both must pass.
- `H2`: human accepts the reviewed copy. The copy remains unpublished.

## Edge requirements

Reject a downstream node when required fields are missing:

- `S0 → P0`: audience, purpose, target length, acceptance criteria, and core judgment.
- `research → verification`: complete finding fields and reachable source location.
- `verification → O1`: non-empty core judgments and quotable or paraphrasable materials.
- `W1 → review`: claim-to-source map for material claims.
- `review → E1`: location, evidence, severity, and requested change for each issue.
- `G2 → H2`: passed fact/source, boundary/privacy, and editorial/readability decisions plus a successful deterministic preflight.

## State and failure handling

Use `pending`, `running`, `passed`, `failed`, `skipped`, or `waiting_human`. Record why a node is skipped. Retry a failed revision no more than `review_policy.max_revision_rounds`; then stop and show unresolved issues.

When continuing, compare the card with files on disk. If they conflict, repair only the state that can be proven by artifacts and stop before moving forward.
