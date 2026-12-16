# Navigation and themes

## Sub-features

The shared header, the illustrated introduction, the keyboard skip link and the footer work across the site.

## How to get to it (user POV)

Open Home. Tab into the skip link, follow it, then switch themes in the header and open Blog.

## Driving it with Playwright

Run `"${WORKFLOW_BROWSER_PYTHON:-python3}" tests/journal-shell.py Shell -v`. Expect the chosen theme on Blog. Press slash to focus Search and Escape twice after typing to clear and return. Review the phone captures for reachable utilities and a legible hero.

Edit a query on Blog or in the full project catalogue. Control+K and Command+K should leave the active edit to the browser. Tab out of the field and repeat either shortcut to open site Search.

## Gotchas

Storage denial limits persistence to the current page. Reduced motion keeps the plane still. Without scripts the primary links remain visible.
