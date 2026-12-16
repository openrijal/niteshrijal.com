# Projects, writing and career

## Sub-features

Home leads to featured work, Blog, My story and Career. Existing links and subscriptions still work.

## How to get to it (user POV)

Follow the moon to the birthday essay. Return to Home, open the club story, then visit Parents in Tech. Open an old Work link.

## Driving it with Playwright

Run `"${WORKFLOW_BROWSER_PYTHON:-python3}" tests/journal-shell.py Integration -v` and `python3 tests/journal-routes.py -v`. Check the article heading, project shelf and Career destination. Also use the named project controls, switch Blog between grid and list, and check code copying and image zoom in a long post.

## Gotchas

Verify `/work` and `/work/` separately. RSS lists dated entries. The sitemap also includes internal pages with no publication date.
