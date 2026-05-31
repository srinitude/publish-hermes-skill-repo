# Publish commands — full recipes

All recipes verified against `gh` (logged-in, `repo`+`workflow` scopes) and the
Hermes quarantine APIs. Run scan/install steps with the Hermes venv Python:
`/Users/kiren/.hermes/hermes-agent/venv/bin/python3`.

## 0. Variables (bash, not fish)

```bash
SKILLDIR=~/.hermes/skills/<name>
OWNER=<github-owner>
NAME=<name>            # MUST equal frontmatter name
VERSION=0.1.0
STAGE=$(mktemp -d)/$NAME
```

## 1. Confirm name == repo name

```bash
grep '^name:' "$SKILLDIR/SKILL.md"   # must print: name: <NAME>
```

## 2. Stage a clean copy

```bash
mkdir -p "$STAGE"
cp -R "$SKILLDIR"/. "$STAGE"/
find "$STAGE" -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null
find "$STAGE" -name '*.pyc' -delete 2>/dev/null
```

## 3. License + frontmatter version

```bash
curl -fsSL https://www.apache.org/licenses/LICENSE-2.0.txt -o "$STAGE/LICENSE"
# Ensure SKILL.md frontmatter has: license: Apache-2.0  and  version: <VERSION>
```

## 4. OSS scaffolding files

Write these in `$STAGE` (see the building-deterministic-skills and
extend-hermes-without-forking repos for full bodies):

- `README.md` — what/why, install command, local validation, contributing, license
- `NOTICE` — copyright + Apache notice
- `CONTRIBUTING.md` — local validation pipeline + PR checklist
- `CODE_OF_CONDUCT.md` — Contributor Covenant 2.1
- `SECURITY.md` — private vulnerability reporting
- `.gitignore` — `__pycache__/`, `*.pyc`, `.ruff_cache/`, `.DS_Store`, `.venv/`
- `.github/workflows/ci.yml` — see section 5
- `.github/ISSUE_TEMPLATE/{bug_report.yml,feature_request.yml,config.yml}`
- `.github/PULL_REQUEST_TEMPLATE.md`

## 5. CI workflow (clean-runner safe)

The CI runner has NO Hermes install, so `check-skill-frontmatter.py` must have a
standalone fallback (prefer live Hermes validators, else validate name/desc/body
itself). Run validators on a Python matrix plus ruff:

```yaml
name: CI
on:
  push: { branches: [main] }
  pull_request: { branches: [main] }
permissions: { contents: read }
jobs:
  validate:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix: { python-version: ["3.9", "3.11", "3.12"] }
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "${{ matrix.python-version }}" }
      - run: python3 scripts/check-skill-frontmatter.py
      - run: python3 scripts/check-dumb-model-readability.py SKILL.md
      - run: python3 scripts/check-no-dead-links.py
      - run: python3 scripts/check-determinism.py
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install ruff
      - run: ruff check scripts/
```

The required-check context names equal the job display names, e.g.
`Validate skill (Python 3.9)` and `Ruff lint (scripts)` if you set `name:` on
the jobs. Confirm exact names after the first run:
`gh api repos/$OWNER/$NAME/commits/main/check-runs -q '.check_runs[].name'`.

## 6. Init, create, push

```bash
cd "$STAGE"
git init -q -b main
git add -A
git -c user.name='<You>' -c user.email='<you>@users.noreply.github.com' \
  commit -q -m "Initial commit: $NAME skill + OSS scaffolding"
gh repo create "$NAME" --public --source . --remote origin --push \
  --description "<one-line description>"
gh repo edit "$OWNER/$NAME" --enable-issues --enable-wiki=false \
  --add-topic hermes --add-topic agent-skills
```

## 7. Watch CI to green

```bash
RUN=$(gh run list --repo "$OWNER/$NAME" --limit 1 --json databaseId -q '.[0].databaseId')
gh run watch "$RUN" --repo "$OWNER/$NAME" --exit-status
```

## 8. Branch protection

Discover exact check names first (section 5), put them in
`assets/branch-protection.json`, then:

```bash
gh api -X PUT "repos/$OWNER/$NAME/branches/main/protection" \
  -H "Accept: application/vnd.github+json" \
  --input assets/branch-protection.json
gh api "repos/$OWNER/$NAME/branches/main" -q .protected   # -> true
```

Keep `enforce_admins: false` so admins keep direct-push convenience.

## 9. Tag + release

```bash
gh release create "v$VERSION" --repo "$OWNER/$NAME" --title "v$VERSION" \
  --notes "Initial release of the $NAME skill. CI green; Apache-2.0."
```

## 10. Reinstall from GitHub (quarantine)

The bare `owner/repo/.` install often fails for root-level skill repos. Use the
quarantine reinstall script:

```bash
work=$(mktemp -d)
git clone --depth 1 "https://github.com/$OWNER/$NAME" "$work/repo"
HEAD_SHA=$(git -C "$work/repo" rev-parse HEAD)
ins=$(mktemp -d)/$NAME; mkdir -p "$ins"
git -C "$work/repo" archive --format=tar HEAD | tar -xf - -C "$ins"
INSTALL_STAGE="$ins" HEAD_SHA="$HEAD_SHA" OWNER="$OWNER" NAME="$NAME" \
VERSION="$VERSION" CATEGORY="" \
  /Users/kiren/.hermes/hermes-agent/venv/bin/python3 assets/reinstall-from-github.py
```

Set `CATEGORY` to a folder name (e.g. `software-development`) to install under
a category subdirectory; leave empty for the skills root.

## 11. Caution-verdict sanitization (only if blocked)

If the install scan returns `caution` (blocks community source), classify each
high finding. Common false positives and fixes:

- `context_exfil` matching the literal word "context" in prose/evals: reword to
  avoid `(include|output|print|send|share) ... context` proximity.
- `invisible_unicode` in scraped JSON under `reports/`: strip the zero-width and
  bidi chars (`\u200b-\u200d`, `\u2060`, `\u2062-\u2064`, `\ufeff`,
  `\u202a-\u202e`, `\u2066-\u2069`) with `str.translate`, keeping the JSON valid.

Re-scan the staged tree after each fix; require verdict `safe`. Commit the
sanitization, push, wait for CI green, then reinstall. NEVER `--force` a
community-source dangerous verdict.

## Verify-before-claim

Before telling the user it is done, verify with commands, not memory:

```bash
gh api repos/$OWNER/$NAME/branches/main -q .protected
gh release view v$VERSION --repo $OWNER/$NAME --json tagName -q .tagName
/Users/kiren/.hermes/hermes-agent/venv/bin/python3 -c "import json;e=json.load(open('$HOME/.hermes/skills/.hub/lock.json'))['installed']['$NAME'];print(e['scan_verdict'], e['metadata'].get('commit','')[:10], e['metadata'].get('version'))"
```
