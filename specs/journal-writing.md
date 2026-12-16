# Journal writing

Readers can find an article by topic or by a line of code, then read the original post at its existing address. This is the Writing part of [issue #53](https://github.com/openrijal/niteshrijal.com/issues/53).

## Requirements

- **WRITING-001** Home links to the illustrated birthday essay and the newest three other published posts. The essay stays out of the latest cards even when its date changes. If it becomes a draft, omit the pin.
- **WRITING-002** The Blog serves newest-first illustrated links in a grid. Readers can switch to a compact dated list, choose a topic, search text and code, see matching passages, clear an empty result and return from a post without losing the view. All controls work with a keyboard.
- **WRITING-003** The Blog and site search share one public `/blog-index.json` array. Each row has `id`, `title`, `summary`, `tags`, `href`, `group` and plain `body` text. Only `tags` is an array. The archive loads bodies on demand. If loading fails, readers can still filter metadata, retry and open the static links.
- **WRITING-004** Each published Markdown or MDX entry has a canonical reader with one title, the original date, readable headings, working section links for longer posts and relevant destinations. Preserve code, media, stable fragments and source attribution. Support keyboard scrolling of wide content, code copying with a selection fallback and captioned image enlargement with Escape to close. Readers can pause the animated example. Start it paused when they prefer reduced motion.
- **WRITING-005** Both Balakatha engineering posts show the four publishing stages. Changing the narration scenario changes what gets saved and what families can access after human review.
- **WRITING-006** Exclude drafts from every Writing page, link and search result. A normal new post needs only the existing frontmatter and content. Pick its topic and art automatically if no editorial treatment exists.

## Publish a post

Create `src/content/blog/my-first-post/index.md`. Use `index.mdx` when you need components. The folder name gives the post its permanent address at `/blog/my-first-post/`.

```markdown
---
title: "Notes from my first release"
summary: "How I packaged a small command-line tool."
date: "2026-12-16"
tags: ["cli", "open-source"]
draft: true
---

## The first release

Here is what I learned.
```

Leave `draft: true` in place while writing. Remove it or set it to `false` to include the post in the next build. A future date alone does not hide a post. The title becomes the page heading and the default card headline. Start sections with `##`.

Put local images beside the post and give each one its own paragraph. In `![Terminal output](./output.png "The first successful run")`, the description is the alt text and the optional title supplies the caption. Without a title the reader uses the alt text. Wrap examples in triple backticks with a language such as `bash` or `ts` after the opening fence. The reader adds the copy button.

Tags choose the default topic and cover. For example, `community` uses Life & community, `cli` uses Tools, and `ai` uses AI systems. Other posts default to Engineering. Posts tagged `workers` or `cloudflare` get a cloud illustration and keep the AI systems topic when tagged `ai`. Optional custom covers and short headlines live in `src/lib/journalPostArt.ts`.

## Boundaries and verification

Astro supplies public entries, native content rendering, responsive media and heading IDs. The Writing components own card art and short headlines. The site shell owns the theme, metadata, navigation and enhanced Back link. Projects supplies local product art and the Parents in Tech updates.

Check information scent by following each card to its full title. Check progressive disclosure with the section list and image dialog. Check graceful degradation with scripts disabled and a failed index request. Check perceived latency by verifying that ordinary browsing does not request article bodies. Inspect narrow and wide layouts in both themes, including reduced motion.

Run `pnpm build` and `node --test tests/journal-writing*.test.mjs`. Use Python with Playwright and Chromium to run `python tests/journal-writing.browser.py http://127.0.0.1:4370` against the built site. The integrated review also checks shared Home, Back, Projects destinations, mixed search, feeds and the final screenshots.
