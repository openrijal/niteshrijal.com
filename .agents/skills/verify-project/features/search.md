# Search and reading

## Sub-features

Search across published projects, article metadata and full article text.

## How to get to it (user POV)

Use the magnifying glass, slash or Control/Command K. Enter `LLMUSAGE_INSTALL_DIR`, open the article, then go back.

## Driving it with Playwright

Run `"${WORKFLOW_BROWSER_PYTHON:-python3}" tests/journal-shell.py Search -v`. The passage should quote the identifier. Back restores the query. Clear restores the directory.

On both Blog and Search, enter `the` and open a result far down the page. Use Back, Forward and Back again. Both returns should focus the result at its original screen position. Reload or edit the query and confirm the old result no longer takes focus.

## Gotchas

An unavailable or incomplete article index keeps title and tag search available. Check Retry on Blog and Search. A slow response must respect edits, Clear and a new focus choice. Use the same query on both pages, scroll to a result and check that the labelled Back link restores the chosen result, even if a project action points to the same article.
