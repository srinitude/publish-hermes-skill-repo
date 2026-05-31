# Security Policy

## Reporting a vulnerability

If you discover a security issue in this skill — for example a workflow step
that could leak credentials, a reinstall script that bypasses the security
scan, or instructions that could lead an agent to force-install dangerous code
or edit a deployed agent package — please **do not open a public issue**.

Instead, use GitHub's private vulnerability reporting:
**Security → Report a vulnerability** on this repository, or open a
[private security advisory](https://github.com/srinitude/publish-hermes-skill-repo/security/advisories/new).

Please include a description, steps to reproduce, and any suggested
remediation. We aim to acknowledge reports within 7 days.

## Scope

This is a documentation-and-validators skill. The highest-impact concerns:

1. A reinstall path that bypasses `should_allow_install` or `--force`s a
   dangerous verdict.
2. Instructions that would cause an agent to hand-edit the protected
   `config.yaml` or commit secrets.
3. A validator that passes a skill the Hermes security scanner would reject.

The shipped `assets/reinstall-from-github.py` refuses to install unless
`should_allow_install(result)` returns `True`, and all scripts are stdlib-only
and perform no network access or writes outside the skill directory.
