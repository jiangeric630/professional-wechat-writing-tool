#!/usr/bin/env python3
"""Scan candidate article files for configured privacy and publication blockers."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from validate_profile import load_profile, validate_profile


TEXT_SUFFIXES = {".md", ".txt", ".html", ".json", ".yaml", ".yml"}
BUILTIN_PATTERNS = {
    "private-key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "credential-assignment": re.compile(
        r"(?i)(?:api[_-]?key|secret|access[_-]?token|password)\s*[:=]\s*['\"]?[^\s'\"]{8,}"
    ),
    "windows-absolute-path": re.compile(r"(?i)\b[A-Z]:\\(?:Users|Documents and Settings)\\[^\s]+"),
    "unix-home-path": re.compile(r"/(?:Users|home)/[^/\s]+/"),
    "email-address": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I),
    "mainland-mobile": re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"),
    "cn-id-number": re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)"),
}
UNRESOLVED_MARKERS = ("待核实", "TODO_SOURCE", "[source needed]", "UNVERIFIED_CLAIM")


def iter_text_files(targets: list[Path]):
    for target in targets:
        if target.is_file():
            yield target
        elif target.is_dir():
            for path in sorted(target.rglob("*")):
                if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
                    yield path


def scan(profile: dict, targets: list[Path]) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    deny_terms = profile["privacy"]["deny_terms"] + profile["risk_policy"]["forbidden_content"]
    deny_paths = profile["privacy"]["deny_path_patterns"]

    for path in iter_text_files(targets):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            findings.append({"file": str(path), "kind": "unreadable", "match": str(exc)})
            continue
        folded = text.casefold()
        for term in deny_terms:
            if term.casefold() in folded:
                findings.append({"file": str(path), "kind": "deny-term", "match": term})
        for fragment in deny_paths:
            if fragment.casefold() in folded:
                findings.append({"file": str(path), "kind": "deny-path", "match": fragment})
        for marker in UNRESOLVED_MARKERS:
            if marker.casefold() in folded:
                findings.append({"file": str(path), "kind": "unresolved", "match": marker})
        if profile["privacy"]["block_common_pii"]:
            for label, pattern in BUILTIN_PATTERNS.items():
                match = pattern.search(text)
                if match:
                    findings.append({"file": str(path), "kind": label, "match": match.group(0)[:80]})
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, type=Path)
    parser.add_argument("--target", required=True, action="append", type=Path)
    args = parser.parse_args()

    try:
        profile = load_profile(args.profile)
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"passed": False, "errors": [str(exc)]}, ensure_ascii=False))
        return 1
    profile_errors = validate_profile(profile)
    if profile_errors:
        print(json.dumps({"passed": False, "errors": profile_errors}, ensure_ascii=False, indent=2))
        return 1

    missing = [str(path) for path in args.target if not path.exists()]
    findings = scan(profile, args.target)
    result = {"passed": not missing and not findings, "missing": missing, "findings": findings}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
