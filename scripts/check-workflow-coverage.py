#!/usr/bin/env python3
"""Workflow-coverage check for publish-hermes-skill-repo.

Deterministically asserts that SKILL.md still documents every load-bearing step
of the publish/protect/version/reinstall workflow. Guards against a future edit
silently dropping a critical step. Pure stdlib; offline.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

# Each tuple: (human label, regex that must match somewhere in SKILL.md body).
REQUIRED = [
    ("name == repo name rule", r"repo name\s+(?:MUST|must)\s+equal|name\s*==\s*(?:directory|repo)"),
    ("protected config.yaml rule", r"NEVER hand-edit\s+`?~?/?\.?hermes/config\.yaml|protected file"),
    ("git archive staging", r"git archive"),
    ("quarantine install APIs", r"scan_skill"),
    ("should_allow_install gate", r"should_allow_install"),
    ("install_from_quarantine", r"install_from_quarantine"),
    ("hermes venv python", r"hermes-agent/venv/bin/python3"),
    ("wait for CI before release", r"CI .*green|green.*before|gh run watch"),
    ("branch protection", r"branch[- ]protection|branches/main/protection"),
    ("required status checks", r"required[_ ]status[_ ]checks|required checks"),
    ("tag and release", r"gh release create|release"),
    ("version frontmatter", r"version:\s*<version>|version: <VERSION>|version`"),
    ("caution sanitization", r"caution|sanitiz"),
    ("INSUFFICIENT CONTEXT hatch", r"INSUFFICIENT CONTEXT"),
    ("output template", r"## Output template"),
    ("book-end note", r"book-end"),
]


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def body_without_frontmatter(text: str) -> str:
    if not text.startswith("---"):
        return text
    closing = re.search(r"\n---\s*\n", text[3:])
    return text[closing.end() + 3 :] if closing else text


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        print(json.dumps({"check": "workflow-coverage", "required": len(REQUIRED), "self_test": "ok"}, sort_keys=True))
        return 0

    body = body_without_frontmatter((skill_root() / "SKILL.md").read_text())
    missing = [label for label, pat in REQUIRED if not re.search(pat, body, re.I)]
    assert not missing, "SKILL.md missing required workflow coverage: " + ", ".join(missing)

    # The reference with full command recipes must exist and be linked.
    ref = skill_root() / "references" / "publish-commands.md"
    assert ref.exists(), "references/publish-commands.md missing"
    assert "references/publish-commands.md" in body, "SKILL.md must link the command reference"

    # The two key assets must exist.
    for rel in ("assets/branch-protection.json", "assets/reinstall-from-github.py"):
        assert (skill_root() / rel).exists(), f"missing asset: {rel}"

    print(json.dumps({"PASS_WORKFLOWCOVERAGE": True, "checked": len(REQUIRED)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
