# Career and the story behind PLANET-N

[Issue #53](https://github.com/openrijal/niteshrijal.com/issues/53) brings the Journal design to the existing Astro site. This part covers the work collection and three routes. The site shell owns navigation, the résumé URL, themes, sitemap and host redirects.

## JC-1

Visitors to either `/work` or `/work/` reach `/career/` permanently. The static build must also provide an immediate refresh, a canonical URL and a clickable destination when automatic navigation is disabled.

## JC-2

Career groups published roles by employer, most recent first. Show SWE5 for 2022 to present and SWE4 for 2019 to 2022. Separate each level from its functional scope. Include the test orchestration result, rewards work, the 2018 to 2019 role and earlier Python engineering. Use the years and work supported by the public résumé and the existing site where earlier employment details differ.

Use one Markdown file per role in `src/content/work/`. Set `dateStart` and `dateEnd` to four-digit numbers, or use `Present` for an ongoing role's end. Put the role or level in `role`, the area of responsibility in `scope` and the evidence in the body. Entries without a `company` appear under Earlier work. Set `draft: true` to omit an entry.

## JC-3

Career links to the résumé, My story and public evidence of community work. Cover Nepal Open Source Klub, Parents in Tech, NCIT teaching and Code for Nepal. Keep employer names on Career.

## JC-4

My story at `/story/` connects Nepal and Texas. Explain why students should be able to build on earlier classes' code. Link to the December 2014 Git workshop, NOSK, teaching materials, Parents in Tech and the published writing on open source, Balakatha, SpecPasa and the birthday full moon. Omit a club founding date. Do not link to drafts.

## Verification

Run `pnpm build` then `node --test tests/journal-career.test.mjs`. Exercise both Work URLs, follow the links from Career through Story and return with Back. Check these properties on a phone and desktop with both themes and reduced motion.

- Information scent comes from distinct role labels, scopes and named destinations.
- Progressive disclosure keeps the timeline short and puts course material, source code and longer articles one link away.
- Graceful degradation keeps the story, career details and links usable without scripts.
- Perceived latency depends on server-rendered text and a reserved space for the local portrait.
