# Contributing to publish-hermes-skill-repo

Thanks for helping improve this skill. It encodes a source-verified workflow,
so changes must keep the procedure executable by weak models and must pass the
validators.

## Ground rules

1. **Keep it source-grounded.** Claims about Hermes APIs (`scan_skill`,
   `should_allow_install`, `install_from_quarantine`) and `gh`/`git` commands
   must match the live tools. Do not invent flags or API shapes.
2. **Keep critical rules front-loaded and book-ended.** `## CRITICAL RULES` and
   `## Gotchas` stay near the top of `SKILL.md`; the final self-check repeats
   the load-bearing ones.
3. **Defaults, not menus.** The workflow has one default path. Exceptions go in
   `## Gotchas`.
4. **Offload exact checks to scripts.** Counting, frontmatter, and workflow
   coverage live in `scripts/`, each with a `--self-test` flag.
5. **No secrets, no network calls in scripts.** Validators are stdlib-only and
   offline so they run in clean CI and pass the Hermes security scan.

## Local validation

Run the full pipeline before opening a PR:

```bash
python3 scripts/check-skill-frontmatter.py
python3 scripts/check-dumb-model-readability.py SKILL.md
python3 scripts/check-no-dead-links.py
python3 scripts/check-determinism.py
python3 scripts/check-workflow-coverage.py
python3 assets/reinstall-from-github.py --self-test
```

## Pull request checklist

- [ ] CI (`.github/workflows/ci.yml`) is green.
- [ ] `SKILL.md` body stays at or below 500 lines and 100000 chars.
- [ ] New referenced files live under `references/`, `scripts/`, `assets/`, or
      `evals/` and are linked with an explicit load condition.
- [ ] New scripts support `--self-test` and are deterministic.
- [ ] `check-workflow-coverage.py` still passes (no workflow step silently dropped).

## Reporting issues

Use the issue templates. For security-sensitive issues, see
[SECURITY.md](SECURITY.md) instead of filing a public issue.

## License of contributions

By contributing, you agree that your contributions are licensed under the
[Apache License 2.0](LICENSE).
