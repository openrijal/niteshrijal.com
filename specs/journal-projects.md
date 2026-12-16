# Journal projects

[Issue #53](https://github.com/openrijal/niteshrijal.com/issues/53) connects the work on the home page with useful demos, source code, and Nitesh’s writing.

## Public index

`projectIndex()` supplies the public project ID, title, summary, tags, href, and group for site search. The five existing Markdown pages keep their IDs. New published entries appear automatically. Draft project and article links stay out of the catalogue. Curated links have no publication date. SpecPasa has a detail page with the editor, source, and essay. The llmusage page offers a full-size sync screenshot and separate, copyable command blocks. If clipboard access fails, the page selects only that block. CraveCheck and 33Koti link directly to their respective product domains.

On the project pages, opening a screenshot loads the full image in a dialog. Escape and Close return focus to the original link. Modified clicks still open the image directly.

## Discovery

Progressive disclosure starts with selected projects for families and builders, independent products, and community work. The full catalogue includes all 25 approved examples. Visitors can combine a group with multiple search terms, clear an empty search, and return via Back. For graceful degradation, project names, story links, and the catalogue stay usable without JavaScript.

## Featured projects

The manual carousel has titled controls, previous and next buttons, arrow keys, Home, End, and horizontal swipe. Only the selected project is interactive after enhancement. Back restores the project the visitor opened. Reserve space for the largest slide to protect perceived latency. Respect reduced motion and leave vertical scrolling and pinch zoom available.

Home gives the Chandra cover eager, high priority only when Balakatha leads the published slides. Use responsive covers and lazy secondary art. Only hide inactive artwork while waiting for enhancement and after successful selection. At DOMContentLoaded, release the native strip if the module did not run. It retains every project and its artwork when scripts are disabled or blocked.

## Family and community

The illustrated shelf connects each cover to a real Balakatha story with an age range. The community section connects NOSK to the Git workshop and Parents in Tech to the story factory, the narration workflow, and the founding essay. For information scent, separate actions identify the product, source, and story. The two attributed updates link to dated public posts without embedding third-party scripts.

## Verification

Run `bash tests/check-home-art.sh` with Java and curl for the HomeArt model (or set `TLA2TOOLS` to a local 1.7.4 jar). TLC checks each witness separately before checking all invariants. The model assumes synchronous selection, one representative product, an optional first project and either theme. Browser journeys check actual requests and decoding.

Run `pnpm build` and `node --test tests/journal-projects*.test.mjs`. Check the home carousel, selected work, filtered and empty catalogue, all detail pages, and the shelf at phone and desktop sizes in both themes. Repeat navigation with scripts disabled and test reduced motion, keyboard focus, swipe, and Back.

For the browser journeys, serve the integrated site with `pnpm preview`. Use the workflow’s Playwright Python to run `JOURNAL_BASE_URL=http://127.0.0.1:4321 python tests/journal-projects.browser.py`, adjusting the port for the running preview. Chromium runs all journeys. Set `JOURNAL_BROWSER=firefox` or `JOURNAL_BROWSER=webkit` to repeat the journeys that don’t require Chromium touch input.
