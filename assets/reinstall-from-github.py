#!/usr/bin/env python3
"""Reinstall a Hermes skill from a staged GitHub export via the quarantine APIs.

Run with the HERMES VENV PYTHON:
  /Users/kiren/.hermes/hermes-agent/venv/bin/python3 assets/reinstall-from-github.py

Required environment variables:
  INSTALL_STAGE  absolute path to a clean `git archive HEAD` export (NO .git)
  OWNER          GitHub owner/org
  NAME           repo name == skill frontmatter name
  HEAD_SHA       resolved HEAD commit sha of the staged export
Optional:
  VERSION        version string recorded in hub lock metadata (default "")
  CATEGORY       category subfolder to install under (default "" = skills root)

Behavior:
  scan_skill -> should_allow_install -> install_from_quarantine.
  Refuses to install unless should_allow_install(result) is True.
  Prints the verdict, any high/critical findings, and the install path.

This script intentionally has NO Hermes import at module top so it can be
imported for --self-test on a plain Python without Hermes present.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

HERMES = "/Users/kiren/.hermes/hermes-agent"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        print(json.dumps({"check": "reinstall-from-github", "self_test": "ok"}, sort_keys=True))
        return 0

    stage = os.getenv("INSTALL_STAGE", "").strip()
    owner = os.getenv("OWNER", "").strip()
    name = os.getenv("NAME", "").strip()
    head_sha = os.getenv("HEAD_SHA", "").strip()
    version = os.getenv("VERSION", "").strip()
    category = os.getenv("CATEGORY", "").strip()

    missing = [k for k, v in (("INSTALL_STAGE", stage), ("OWNER", owner), ("NAME", name), ("HEAD_SHA", head_sha)) if not v]
    if missing:
        print("INSUFFICIENT CONTEXT: " + ", ".join(missing), file=sys.stderr)
        return 2

    source_dir = Path(stage)
    if not source_dir.is_dir():
        print(f"stage dir missing: {source_dir}", file=sys.stderr)
        return 2

    sys.path.insert(0, HERMES)
    from tools.skills_guard import scan_skill, should_allow_install
    from tools.skills_hub import QUARANTINE_DIR, SkillBundle, install_from_quarantine

    repo_url = f"https://github.com/{owner}/{name}"
    q = QUARANTINE_DIR / f"manual-{name}-{int(time.time())}"
    q.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source_dir, q)

    result = scan_skill(q, source=repo_url)
    allowed, reason = should_allow_install(result, force=False)
    print(f"verdict: {result.verdict} | findings: {len(result.findings)} | allowed: {allowed} :: {reason}")
    for f in result.findings:
        if getattr(f, "severity", "?") in ("critical", "high"):
            print(f"  HIGH+: {getattr(f,'severity','?')} {getattr(f,'category','?')} {getattr(f,'file','?')}:{getattr(f,'line','?')}")
    if allowed is not True:
        print("BLOCKED — not installing. Sanitize false positives and retry.", file=sys.stderr)
        return 3

    files = [str(p.relative_to(q)) for p in q.rglob("*") if p.is_file()]
    bundle = SkillBundle(
        name=name,
        files={f: "" for f in files},
        source="github",
        identifier=f"{owner}/{name}/.",
        trust_level="community",
        metadata={"repo_url": repo_url, "commit": head_sha, "version": version},
    )
    install_dir = install_from_quarantine(q, name, category, bundle, result)
    print(f"INSTALLED: {install_dir} @ {head_sha}")

    try:
        from agent.prompt_builder import clear_skills_system_prompt_cache
        clear_skills_system_prompt_cache(clear_snapshot=True)
        print("prompt cache cleared")
    except Exception as exc:
        print(f"cache clear skipped: {exc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
