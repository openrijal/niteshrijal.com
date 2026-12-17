# Journal verification

[Issue #61](https://github.com/openrijal/niteshrijal.com/issues/61) covers the existing [Journal requirements](../journal.md#readers-and-requirements). Run `pnpm verify:journal` from a clean commit after [setup](../../.agents/skills/verify-project/SKILL.md#reproduce-the-journal-checks). The three finite models check safety and deadlock freedom. They make no liveness claim about the network or user.

## Reading the evidence

[The runner](../../tests/formal/verify.py) pins the TLC jar by SHA-256, uses one worker and fingerprint polynomial 0, and checks the exact configs. Deadlock detection stays on. Only the terminal actions named below stutter.

1. Each invariant has a fault named after it. In isolation TLC must reject that property on the expected action sequence. Examples include filtering by the request's starting query, consuming saved history on the first return, leaking drafts on one surface, assigning two pages one canonical, and redirecting Career back to Work.
2. A separate non-vacuity run checks each `Not<Property>` with the baseline constants, initial states and transitions. It must fail on a reachable example of the guarded case. Additional traces cover both Work spellings and terminal states. These early exits must report TLC status 12, exactly the expected violation and a numbered trace with state values.
3. Each unmodified config then runs all its real invariants together. A successful baseline needs exit zero, the completion message, the reviewed generated and distinct counts, and an empty queue. Investigate changes to reachability before updating the counts or paths. The report retains the effective config, hashes, state counts and checker output for each run, including counterexamples.
4. The command builds the site and runs Node, route, disposable draft and Chromium tests against the same checkout. These checks connect the abstractions to implementation behavior. TLC does not execute Astro or JavaScript.

## Search and history

[JournalSearch](JournalSearch.tla) models two distinct nonempty inputs, an empty directory query and one shared request at a time. A failure includes invalid or incomplete data. Readers may edit, clear and retry repeatedly. Closing the document ends the model. [JournalHistory](JournalHistory.tla) follows one still-visible link through two returns to the same entry. A pending response and the restoration frame allow intervening user actions. Reload and leaving after the second return end this scenario. Browser tests cover the actual text, link identity, scroll offsets and keyboard focus.

| Invariant | Implementation | Evidence in [Search](../../tests/journal-shell.py) and [Writing](../../tests/journal-writing.browser.py) |
| --- | --- | --- |
| CurrentQuery | `Search.astro` render and `journalSearch.ts` articleIndex callback | Change A to B before receiving the index and check the B passage. |
| Cleared | Search reset and render | Clear during loading and check the unfiltered directory after the response. |
| MetadataFallback | articleIndex failure, Search error and Blog archive notice | Change the query before failure. Check graceful degradation to metadata with Retry, including incomplete indexes. |
| RetryResult | Search retry handler and articleIndex load | Edit again during retry and check the URL and full-text match. |
| RestoreResult | Search pageshow, restoreResult and `blog/archive.ts` update | Back, Forward, Back restores the selected link twice. Separate links can share a URL. |
| RespectFocus | restoreResult and archive active element checks | Move focus while loading and release the delayed response. |
| CancelEdit | Search update and archive save | Edit while loading, then traverse again. The old target must stay cleared. |
| FreshReload | `journalSearch.ts` isHistoryTraversal and Search pageshow | Reload with retained history state after two returns and check field focus. |

## Publication and routing

[JournalPublication](JournalPublication.tla) enumerates all 16 sets of withdrawn entries across the birthday and Parents in Tech origin articles and the Parents in Tech and llmusage projects. IDs and paths are abbreviated. Both Work spellings are checked in every snapshot. Resolution ends after following the redirect graph to a destination or detecting a repeat. A repeated route violates WorkToCareer.

The mixed witness withdraws the origin article and llmusage. [Draft builds](../../tests/journal-drafts.py) exercise this case, the opposite direction of the family link, entirely withdrawn story groups, new MDX and never-published drafts. [Route checks](../../tests/journal-routes.py) cover the full site and exact memberships. A collection entry and an external catalogue action have different publication rules.

| Invariant | Implementation and built output |
| --- | --- |
| PublicPages | Blog and project getStaticPaths use publishedPosts and projectIndex. Only published entries and internal curated pages such as SpecPasa have details. |
| SearchDirectory | `pages/search/index.astro` renders published articles and the catalogue, including external Crafty Hands. Check actual result rows. |
| ArticleBodies | `journalPosts.ts` postIndex feeds `blog-index.json` with published articles only. |
| PublishedFeed | `rss.xml.ts` lists dated blog and project collection entries. Curated actions and SpecPasa have no feed entry. |
| SiteMap | `sitemap.xml.ts` includes internal pages, including SpecPasa, navigation, Story, Search and legal pages. Exclude Work aliases and external links. |
| RelatedLinks | `journalLinks.ts`, projectCatalogue, FamilyLinks and article links filter unavailable targets. Check links in both directions and the shelf fallback. |
| UniqueCanonicals | BaseHead emits one self-canonical per page. Check sitemap uniqueness and canonical URLs against generated paths. The Work fallback points to Career. |
| WorkToCareer | `public/_redirects` sends both aliases directly to Career. Check the built rules, `pages/work/index.astro` fallback and final browser URL. Local tests do not contact the deployed host. |
