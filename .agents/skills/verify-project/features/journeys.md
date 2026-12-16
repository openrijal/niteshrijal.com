# Projects, writing and career

## Sub-features

Home leads to featured work, Blog, My story and Career. Existing links and subscriptions still work.

## How to get to it (user POV)

Follow the moon to the birthday essay. Return to Home, open the club story, then visit Parents in Tech. Open an old Work link.

## Driving it with Playwright

Run `"${WORKFLOW_BROWSER_PYTHON:-python3}" tests/journal-shell.py Integration -v` and `python3 tests/journal-routes.py -v`. Check the article heading, project shelf and Career destination. Run the Projects and Writing suites in [Drive](../SKILL.md#drive) to exercise the named carousel controls, Selected and All, the Blog grid and list, code copying, the publishing diagram and image zoom.

## Gotchas

Verify `/work` and `/work/` separately. Test the Story Back link and Career résumé with scripts disabled. RSS lists dated entries. The sitemap also includes internal pages with no publication date.
