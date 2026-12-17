---
name: verify-project
description: Build and verify the PLANET-N Astro site, including real browser journeys, public routes, RSS, search and responsive evidence.
---

# Verify the Journal

## Reproduce the Journal checks

Use a clean Git checkout with Node from `.node-version`, pnpm from `package.json`, Java 17+, curl and Python 3.10+ with venv. Install once from the root on Linux (omit `--with-deps` if the browser libraries are installed).

```sh
pnpm install --frozen-lockfile
python3 -m venv node_modules/.journal-browser
node_modules/.journal-browser/bin/python -m pip install playwright==1.61.0
node_modules/.journal-browser/bin/python -m playwright install --with-deps chromium
export WORKFLOW_BROWSER_PYTHON="$PWD/node_modules/.journal-browser/bin/python"
```

Run **`pnpm verify:journal`**. It downloads the pinned TLA+ tools 1.7.4 release, checks the jar digest, runs the [models and controls](../../../specs/models/journal.md), builds the site, exercises disposable content fixtures and serves the built files on a temporary loopback port for Chromium. No manual preview is needed. An existing `TLA2TOOLS` jar receives the same integrity check. If Python already has Playwright and Chromium, the virtual environment is optional.

Read `journal-evidence/local-<commit>.json`. The Journal verification workflow runs the same command on PR heads and main pushes and uploads `ci-<commit>.json` in the `journal-<commit>` artifact. Compare `tested_sha` with the intended commit. On pull requests `event_sha` can be a synthetic merge commit. Only a passed report with all three completed baselines and passing runtime checks is successful.

## Launch

Use the Node version in `.node-version`, the pnpm version in `package.json` and Python with Playwright and Chromium installed. Set `WORKFLOW_BROWSER_PYTHON` to the Python executable if different from `python3`. Firefox and WebKit support additional project journeys. The site needs no accounts or seed data.

Run from the checkout root. Reserve an unused loopback port per checkout. Stop if the port belongs to another process. If using another port, change both the preview argument and `JOURNAL_URL`.

```sh
export JOURNAL_URL=http://127.0.0.1:4351
export JOURNAL_EVIDENCE="$(mktemp -d)"
pnpm install --frozen-lockfile
pnpm build
pnpm preview --host 127.0.0.1 --port 4351
```

## Doctor

Run `pnpm astro preview status` and check the reported port. Confirm that the running page matches the local build.

```sh
curl -fsS "$JOURNAL_URL/" | cmp - dist/index.html
curl -fsS "$JOURNAL_URL/blog-index.json" | cmp - dist/blog-index.json
curl -fsS "$JOURNAL_URL/search/" | grep -q 'id="site-query"'
```

## Drive

Use the [feature map](features/README.md) to select checks or run the full suite below. The draft test rebuilds a temporary copy with withdrawn entries and a new MDX post. Browser tests create isolated contexts.

```sh
node --test tests/journal-*.test.mjs
python3 tests/journal-routes.py -v
python3 tests/journal-drafts.py -v
"${WORKFLOW_BROWSER_PYTHON:-python3}" tests/journal-shell.py -v
JOURNAL_BASE_URL="$JOURNAL_URL" "${WORKFLOW_BROWSER_PYTHON:-python3}" tests/journal-projects.browser.py -v
"${WORKFLOW_BROWSER_PYTHON:-python3}" tests/journal-writing.browser.py "$JOURNAL_URL" -v
```

Repeat the Projects command with `JOURNAL_BROWSER=firefox` and `JOURNAL_BROWSER=webkit` when available. The swipe test uses the Chromium touch protocol and skips on the other two engines.

## Evidence

Record the revision, commands and results. Inspect screenshots in `$JOURNAL_EVIDENCE` alongside the assertions for clicks, URL changes and restored state. Inspect both color schemes and a phone and desktop viewport. The browser suite delays one real response and simulates an HTTP failure to check recovery. Successful full-text results must use the built article index. Check the host redirect file separately because local preview serves the static fallback.

## Cleanup

Stop only the preview started here with `pnpm astro preview stop`. Check `pnpm astro preview status` and confirm that `$JOURNAL_EVIDENCE` still contains the captures. Keep evidence outside the checkout unless preparing selected images for the PR.
