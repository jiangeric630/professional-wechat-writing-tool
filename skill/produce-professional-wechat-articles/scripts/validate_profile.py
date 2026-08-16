#!/usr/bin/env python3
"""Validate a professional WeChat writing profile using only the standard library."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


REQUIRED_TOP_LEVEL = {
    "schema_version",
    "profile_id",
    "language",
    "target_audience",
    "purpose",
    "article_types",
    "length",
    "source_policy",
    "risk_policy",
    "review_policy",
    "style",
    "privacy",
    "output",
}


def _non_empty_string(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _string_list(value: object) -> bool:
    return isinstance(value, list) and all(_non_empty_string(item) for item in value)


def validate_profile(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["profile root must be an object"]

    errors: list[str] = []
    missing = sorted(REQUIRED_TOP_LEVEL - data.keys())
    if missing:
        errors.append("missing required fields: " + ", ".join(missing))
        return errors

    if data["schema_version"] != 1:
        errors.append("schema_version must be 1")
    if not _non_empty_string(data["profile_id"]) or not re.fullmatch(
        r"[a-z0-9][a-z0-9-]{1,62}", str(data["profile_id"])
    ):
        errors.append("profile_id must be 2-63 lowercase letters, digits, or hyphens")

    for key in ("language", "target_audience", "purpose"):
        if not _non_empty_string(data[key]):
            errors.append(f"{key} must be a non-empty string")
    if not _string_list(data["article_types"]) or not data["article_types"]:
        errors.append("article_types must be a non-empty string array")

    length = data["length"]
    if not isinstance(length, dict):
        errors.append("length must be an object")
    else:
        values = [length.get(key) for key in ("short_max", "standard_min", "standard_max")]
        if not all(isinstance(value, int) and value > 0 for value in values):
            errors.append("length values must be positive integers")
        elif not values[0] <= values[1] <= values[2]:
            errors.append("length must satisfy short_max <= standard_min <= standard_max")

    source = data["source_policy"]
    if not isinstance(source, dict):
        errors.append("source_policy must be an object")
    else:
        if source.get("require_traceable_sources") is not True:
            errors.append("source_policy.require_traceable_sources must be true")
        if source.get("allow_unpublished_materials") is not False:
            errors.append("source_policy.allow_unpublished_materials must be false")
        for key in ("allowed_roots", "preferred_source_types"):
            if not _string_list(source.get(key)):
                errors.append(f"source_policy.{key} must be a string array")

    risk = data["risk_policy"]
    if not isinstance(risk, dict):
        errors.append("risk_policy must be an object")
    else:
        for key in ("high_risk_triggers", "forbidden_content"):
            if not _string_list(risk.get(key)):
                errors.append(f"risk_policy.{key} must be a string array")
        if risk.get("require_safety_review") is not True:
            errors.append("risk_policy.require_safety_review must be true")

    review = data["review_policy"]
    if not isinstance(review, dict):
        errors.append("review_policy must be an object")
    else:
        required_true = (
            "human_spec_approval",
            "human_outline_approval",
            "human_final_approval",
            "independent_fact_review",
            "publication_requires_separate_confirmation",
        )
        for key in required_true:
            if review.get(key) is not True:
                errors.append(f"review_policy.{key} must be true")
        rounds = review.get("max_revision_rounds")
        if not isinstance(rounds, int) or not 1 <= rounds <= 3:
            errors.append("review_policy.max_revision_rounds must be between 1 and 3")

    style = data["style"]
    if not isinstance(style, dict):
        errors.append("style must be an object")
    else:
        if not _non_empty_string(style.get("tone")):
            errors.append("style.tone must be a non-empty string")
        for key in ("opening_max_chars", "paragraph_review_chars", "sentence_review_chars"):
            if not isinstance(style.get(key), int) or style[key] <= 0:
                errors.append(f"style.{key} must be a positive integer")
        sections = style.get("standard_sections")
        if (
            not isinstance(sections, list)
            or len(sections) != 2
            or not all(isinstance(item, int) and item > 0 for item in sections)
            or sections[0] > sections[1]
        ):
            errors.append("style.standard_sections must be [minimum, maximum]")

    privacy = data["privacy"]
    if not isinstance(privacy, dict):
        errors.append("privacy must be an object")
    else:
        for key in ("deny_terms", "deny_path_patterns"):
            if not _string_list(privacy.get(key)):
                errors.append(f"privacy.{key} must be a string array")
        if privacy.get("block_common_pii") is not True:
            errors.append("privacy.block_common_pii must be true")

    output = data["output"]
    if not isinstance(output, dict):
        errors.append("output must be an object")
    else:
        if not _non_empty_string(output.get("root")):
            errors.append("output.root must be a non-empty string")
        if output.get("h2_status") != "reviewed_unpublished":
            errors.append("output.h2_status must be reviewed_unpublished")

    return errors


def load_profile(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    args = parser.parse_args()
    try:
        data = load_profile(args.profile)
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"valid": False, "errors": [str(exc)]}, ensure_ascii=False))
        return 1
    errors = validate_profile(data)
    print(json.dumps({"valid": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
