# PLANET-N Journal

[Issue #53](https://github.com/openrijal/niteshrijal.com/issues/53) covers the second Journal design approved on December 16, 2026.

## Problem and outcome

The portfolio hides the work behind the writing. A visitor should meet Nitesh as a Staff Engineer, open-source contributor and parent, find a working product immediately and follow its engineering story. The journal should still feel personal to someone who came for a story about Nepal or family.

## Readers and requirements

| ID | What a visitor can do | Acceptance evidence |
| --- | --- | --- |
| JRN-001 | Recognize PLANET-N, follow the Nepal to US journey to My story, open the birthday essay from the moon, and follow the club and family links in the introduction. | Check the illustrated skyline in both themes, link destinations and readable static Home. |
| JRN-002 | Reach Home, Projects, Blog, Career, Search, RSS, the existing résumé and theme switch on a phone or desktop. Skip to content by keyboard. Reach contact links, legal pages and the top from the footer. | Check active sections, focus, saved theme and unavailable storage. Search shortcuts must leave active edits and Control/Command+Shift+K alone. |
| JRN-003 | Explore five featured projects manually. Continue to the pinned essay, the three newest other articles and Community. | Check section order, article identities, direct controls, keys, swipe, stable height and reduced motion. |
| JRN-004 | Find projects and articles from one query, including article prose and code. Follow a result and return to the query. Clear a search or recover from an unavailable index. | Check Unicode, multiple terms, empty and delayed responses, failed loading and no scripts. Check focus and scroll position after Back, Forward and Back again. |
| JRN-005 | Browse selected work or the searchable catalogue, follow verified demos and source, and connect community posts, teaching and family projects to the writing. | Projects scope covers the initial 25 entries, five original permalinks, SpecPasa and the illustrated shelf. |
| JRN-006 | Browse Blog by grid or list, find words inside articles and read Markdown and MDX comfortably. | Writing scope covers topics, dates, sections, copy, image captions and zoom, tables, the publishing illustration, related links and return context. |
| JRN-007 | Follow SWE5 and SWE4 responsibilities, earlier work and leadership on Career. Read how students could build on the club's work. | Career scope covers the timeline, teaching links and story. Both old Work URLs lead to Career. |
| JRN-008 | Keep bookmarks and subscriptions. Share accurate titles, images, descriptions and canonical URLs. | Compare published routes, feeds, sitemap, robots and legal documents. Exclude drafts from pages, links, previews, feeds and indexes. Preserve the security headers. |

## Architecture and scope

Astro builds real documents from the existing collections. Collection IDs determine permalinks. The shared layout accepts a title, description and optional image and article flag. The header uses one set of navigation links across breakpoints. Theme selection belongs to the document root. The system preference supplies the initial choice until the reader chooses one. Motion is optional. The skyline is original vector artwork, with fixed space, real links and a stationary flight when motion is reduced.

Home composes FeaturedProjects, HomeWriting and Community once, in that order. The shell provides spacing and separators. Feature components own their markup, controls and styles. ParentUpdates also appears on the three relevant articles. Existing project records and typed external links supply the catalogue without inventing dates. RSS continues to use dated, published entries. The sitemap lists canonical internal pages, including legal, Career and My story, and omits the old redirect.

The `projectIndex` and `postIndex` functions expose public rows with an id, title, summary, tags, href and group. Posts add body text. The reader resolves related projects through the same published catalogue. Search renders project links and article metadata at build time. Blog and Search request the same public `/blog-index.json` only when a reader searches. Both use one matcher for titles, topics, tags, prose and code.

The URL retains the query and filters. A single outstanding index request reruns matching against the current input on completion. A failed or incomplete response leaves metadata and links usable with a Retry action. Each directory records the selected result in its own history field until the reader selects another result or changes the search or view. Only history navigation restores the selection. A delayed response respects any new focus choice.

**Information scent** comes from explicit destination labels and article context. **Progressive disclosure** keeps curated work on Home and full collections one link away. **Graceful degradation** keeps documents, links and search directories usable without scripts. **Perceived latency** depends on stable image dimensions, immediate metadata results and deferring article text.

Product names and links stand on their own. Employment details stay on Career and the existing résumé. This change excludes unpublished writing, new claims, tracking, live social embeds, deployment and merging.

## Execution and traceability

Use the IDs above in `@spec` comments on behavior and checks. The [project](journal-projects.md), [writing](journal-writing.md) and [career](journal-career.md) requirements refine the journeys below.

| Requirements | Implementation | Regression coverage |
| --- | --- | --- |
| JRN-001, JRN-002 | Introduction, Skyline, Header, Footer and PageLayout | `journal-shell.py Shell` plus the scriptless paths in `Integration` |
| JRN-003, JRN-005 | Home, FeaturedProjects, Community, HomeWriting, the project catalogue and details | `journal-projects*.test.mjs`, `journal-projects.browser.py` and `journal-shell.py Integration` |
| JRN-004, JRN-006 | Search, the shared article index, Blog, the archive filters and the reader | `journal-search.test.mjs`, `journal-writing*.test.mjs`, `journal-shell.py Search` and `journal-writing.browser.py` |
| JRN-007, JRN-008 | Career, Story, Work redirect, published links, BaseHead, RSS and sitemap | `journal-career.test.mjs`, `journal-shell.py Integration`, `journal-routes.py` and `journal-drafts.py` |

1. **Blocking steps.** Link #53, inspect the approved reference, record the base route inventory and demonstrate failing behavior on the base build.
2. **Independent work.** The integration owner implements the shell, illustration, Search, shared metadata and verification. Projects, Writing and Career each own their corresponding collections, pages, components, tests and scope notes.
3. **Shared state.** Only the integration owner composes Home, connects the indexes and article updates, owns the host redirects and publishes the PR. Incorporate each handoff by commit with provenance. Use ordinary navigation and browser history.
4. **Smallest useful checks.** Test matching independently. Exercise the production build in a browser and compare it with the reference. Check scripts disabled, both themes, touch, keyboard, reduced motion, links, draft isolation, feeds and routes. Test logic with a deliberate mutation.
5. **Delivery.** Self-review the complete diff. Collect local evidence from the clean commit, inspect captures, resolve findings and preflight before pushing. Open one PR closing #53 with inspected screenshots, local results, separate CI results, an author confidence score and remaining risk. Require a different model family to post its own risk, confidence and verdict on the latest head. Fix material findings and retest within the review policy.

## Evidence and next action

The original revision `b0514694fba0cc2b331ea08668c4fe49b93b5f2d` built 31 HTML documents with Node 24.16.0 and pnpm 10.15.1. The private evidence record holds the route list and build log. Before implementation, the browser suite found the old Work link, missing keyboard skip, an exception with denied storage, absent search directory and no full-text input. The route suite found the old sitemap, omitted legal URLs and missing article index. Old internal links resolved.

For current evidence, run [the Journal checks](../.agents/skills/verify-project/SKILL.md#reproduce-the-journal-checks). The [model and fixture map](models/journal.md) ties each invariant to its implementation and explains the bounded assumptions and publication exceptions.

The original search model assumes one shared request and two distinct queries. TLC reached the case where the input changes while loading. A control that reapplied the initial query failed after typing A, typing B and receiving the response. Matching the current input passed all 19 reachable states with no deadlocks. Browser checks cover the actual network, text and focus behavior.

The integrated build combines all three feature handoffs. The disposable fixture caught links to withheld project details, and slow responses exposed focus loss on Back. The corrected paths have regression tests. Follow the [verification guide](../.agents/skills/verify-project/SKILL.md) to reproduce the public checks. The remaining delivery steps are clean-commit evidence review, preflight, CI and independent review on the exact PR head. Keep revision-specific results with the private run and the PR.
