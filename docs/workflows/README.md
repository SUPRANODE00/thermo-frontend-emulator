# GitHub Actions workflow pack (prepared, not yet installed)

These YAML files are ready to install but live in `docs/workflows/`
because the Muse GitHub App cannot push `.github/workflows/*`
(no Workflows permission). Nothing here runs until installed.

## Install (Erik, signed-in browser, ~1 minute each)
For each file: repo -> **Add file -> Create new file** -> name it
`.github/workflows/ci.yml` (etc.) -> paste the matching file's contents
from this folder -> Commit. Or in Termux/a clone: `mkdir -p .github/workflows
&& cp docs/workflows/*.yml .github/workflows/ && git add .github && git commit
&& git push` with your own credentials.

## The four workflows
- `ci.yml` — self-test + unit tests (Python 3.11/3.12) + auto-tailor
  `--check` gate on every push/PR.
- `pages.yml` — Actions-based Pages deploy. **Pick one Pages source:**
  current branch deploy (Settings > Pages > Deploy from branch) OR this
  workflow (Settings > Pages > Source: GitHub Actions). Installing this
  file alone does not switch the source.
- `release.yml` — on `v*` tag: verify, zip, publish GitHub Release.
- `codeql.yml` — CodeQL scan (Python + JS/TS), push/PR/weekly.

All workflows: least-privilege `permissions:`, no secrets required,
`external_actions_enabled=false` boundaries unchanged — CI only tests
the SIMULATED substitute; nothing transmits or touches hardware.
