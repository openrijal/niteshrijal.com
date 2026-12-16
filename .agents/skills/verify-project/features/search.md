# Search and reading

## Sub-features

Search across published projects, article metadata and full article text.

## How to get to it (user POV)

Use the magnifying glass, slash or Control/Command K. Enter `LLMUSAGE_INSTALL_DIR`, open the article, then go back.

## Driving it with Playwright

Run `"${WORKFLOW_BROWSER_PYTHON:-python3}" tests/journal-shell.py Search -v`. The passage should quote the identifier. Back restores the query. Clear restores the directory.

## Gotchas

An unavailable article index keeps title and tag search available. Retry must restore text results. A slow response must respect edits and Clear.
