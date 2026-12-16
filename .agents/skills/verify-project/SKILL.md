---
name: verify-project
description: Build and verify the PLANET-N Astro site, including real browser journeys, public routes, RSS, search and responsive evidence.
---

# Verify the Journal

## Launch

Use the Node version in `.node-version`, the pnpm version in `package.json` and Python with Playwright and Chromium installed. Set `WORKFLOW_BROWSER_PYTHON` to the Python executable if different from `python3`. The site needs no accounts or seed data.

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
curl -fsS "$JOURNAL_URL/search/" | grep -q 'id="site-query"'
```

## Drive

Use the [feature map](features/README.md) and run the checks for the affected features. The browser tests create isolated contexts. Omit the class name to run all journeys.

```sh
node --test tests/journal-search.test.mjs
python3 tests/journal-routes.py -v
"${WORKFLOW_BROWSER_PYTHON:-python3}" tests/journal-shell.py -v
```

## Evidence

Record the revision, commands and results. Inspect screenshots in `$JOURNAL_EVIDENCE` alongside the assertions for clicks, URL changes and restored state. Inspect both color schemes and a phone and desktop viewport. The browser suite delays one real response and simulates an HTTP failure to check recovery. Successful full-text results must use the built article index. Check the host redirect file separately because local preview serves the static fallback.

## Cleanup

Stop only the preview started here with `pnpm astro preview stop`. Check `pnpm astro preview status` and confirm that `$JOURNAL_EVIDENCE` still contains the captures. Keep evidence outside the checkout unless preparing selected images for the PR.
