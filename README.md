# publish-hermes-skill-repo

A deterministic [Agent Skill](https://agentskills.io) that publishes a local
**Hermes** skill as a public, contribution-ready GitHub repo — Apache-2.0
license, CI that runs the skill's own validators, branch protection requiring
CI, a versioned release — then reinstalls it natively with hub provenance so
the installed copy is commit-pinned and tracked.

It encodes the exact, source-verified workflow: stage a clean `git archive`
export, scaffold OSS files + CI, push, protect `main`, tag a release, and
reinstall through Hermes' quarantine APIs (`scan_skill` →
`should_allow_install` → `install_from_quarantine`).

## Why

Shipping a skill repo by hand is easy to get subtly wrong: a repo name that
doesn't match the skill's frontmatter `name` (install fails), committing
`.git`/caches, hand-editing the protected `config.yaml`, force-installing past a
security verdict, or tagging a release before CI is green. This skill turns the
workflow into numbered, copy-paste steps with validators.

## What's in the box

| Path | Purpose |
|------|---------|
| `SKILL.md` | The workflow: critical rules, gotchas, an ordered 18-step procedure, validation pipeline, output template, and verification checklist. |
| `references/publish-commands.md` | Full copy-paste recipes (staging, scaffolding, CI YAML, branch protection, release, quarantine reinstall, caution-verdict sanitization). |
| `assets/branch-protection.json` | The exact branch-protection payload (4 required checks, strict, PR review, linear history). |
| `assets/reinstall-from-github.py` | Parameterized quarantine reinstall script (scan → allow-gate → install), `--self-test` aware. |
| `scripts/` | Deterministic validators (frontmatter, readability, dead links, determinism, workflow coverage). Each supports `--self-test`. |
| `evals/evals.json` | Trigger, anti-trigger, and functional eval cases. |

## Install (Hermes)

```bash
hermes skills install srinitude/publish-hermes-skill-repo/. --yes
```

Verify:

```bash
hermes skills list --source hub
```

## Validate locally

The validators are pure Python (stdlib only) and run on any Python 3.9+:

```bash
python3 scripts/check-skill-frontmatter.py
python3 scripts/check-dumb-model-readability.py SKILL.md
python3 scripts/check-no-dead-links.py
python3 scripts/check-determinism.py
python3 scripts/check-workflow-coverage.py
```

`check-skill-frontmatter.py` prefers the live Hermes validators when Hermes is
installed and falls back to an equivalent standalone check in clean CI.

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and the
[Code of Conduct](CODE_OF_CONDUCT.md). All checks in
[`.github/workflows/ci.yml`](.github/workflows/ci.yml) must pass.

## License

[Apache License 2.0](LICENSE). See [NOTICE](NOTICE).
