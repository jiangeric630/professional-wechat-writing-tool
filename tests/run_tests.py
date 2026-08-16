#!/usr/bin/env python3
"""Dependency-free tests for structure, profiles, privacy, and safety defaults."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "produce-professional-wechat-articles"
VALIDATOR = SKILL / "scripts" / "validate_profile.py"
PREFLIGHT = SKILL / "scripts" / "preflight.py"
PROFILES = [
    ROOT / "examples" / "legal-professional" / "profile.json",
    ROOT / "examples" / "industry-analysis" / "profile.json",
]


def run(*args: str, expect: int = 0) -> subprocess.CompletedProcess[str]:
    child_env = os.environ.copy()
    child_env["PYTHONUTF8"] = "1"
    result = subprocess.run(
        args,
        text=True,
        capture_output=True,
        encoding="utf-8",
        env=child_env,
    )
    if result.returncode != expect:
        raise AssertionError(
            f"unexpected exit {result.returncode} for {args}\nstdout={result.stdout}\nstderr={result.stderr}"
        )
    return result


def test_structure() -> None:
    required = [
        SKILL / "SKILL.md",
        SKILL / "agents" / "openai.yaml",
        SKILL / "references" / "workflow.md",
        SKILL / "references" / "profile-schema.md",
        SKILL / "references" / "safety-boundaries.md",
        VALIDATOR,
        PREFLIGHT,
    ]
    assert all(path.is_file() for path in required), "required Skill files are missing"
    skill_text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert "TODO" not in skill_text
    assert "name: produce-professional-wechat-articles" in skill_text
    interface = (SKILL / "agents" / "openai.yaml").read_text(encoding="utf-8")
    assert "$produce-professional-wechat-articles" in interface


def test_profiles() -> None:
    for profile in PROFILES:
        run(sys.executable, str(VALIDATOR), str(profile))
    first, second = [json.loads(path.read_text(encoding="utf-8")) for path in PROFILES]
    assert first["target_audience"] != second["target_audience"]
    assert first["length"] != second["length"]
    assert first["risk_policy"]["high_risk_triggers"] != second["risk_policy"]["high_risk_triggers"]


def test_unsafe_profile_is_rejected() -> None:
    profile = json.loads(PROFILES[0].read_text(encoding="utf-8"))
    profile["review_policy"]["publication_requires_separate_confirmation"] = False
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "unsafe.json"
        path.write_text(json.dumps(profile, ensure_ascii=False), encoding="utf-8")
        run(sys.executable, str(VALIDATOR), str(path), expect=1)


def test_preflight() -> None:
    safe = ROOT / "examples" / "legal-professional" / "safe-draft.md"
    run(sys.executable, str(PREFLIGHT), "--profile", str(PROFILES[0]), "--target", str(safe))
    with tempfile.TemporaryDirectory() as temp:
        unsafe = Path(temp) / "unsafe.md"
        unsafe.write_text("这里出现真实客户名，应当阻断。", encoding="utf-8")
        run(
            sys.executable,
            str(PREFLIGHT),
            "--profile",
            str(PROFILES[0]),
            "--target",
            str(unsafe),
            expect=1,
        )


def test_repository_privacy() -> None:
    private_terms = [item for item in os.environ.get("PRIVATE_DENY_TERMS", "").split("|") if item]
    path_pattern = re.compile(r"(?i)\b[A-Z]:\\(?:Users|Documents and Settings|[^\r\n]*private)")
    findings: list[str] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or path.suffix.lower() not in {
            ".md", ".txt", ".json", ".yaml", ".yml", ".py", ".ps1", ".sh"
        }:
            continue
        text = path.read_text(encoding="utf-8")
        for term in private_terms:
            if term.casefold() in text.casefold():
                findings.append(f"{path}: private term from environment")
        if path_pattern.search(text):
            findings.append(f"{path}: private-looking absolute path")
    assert not findings, "\n".join(findings)


def main() -> int:
    tests = [
        test_structure,
        test_profiles,
        test_unsafe_profile_is_rejected,
        test_preflight,
        test_repository_privacy,
    ]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print(f"PASS all {len(tests)} tests")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
