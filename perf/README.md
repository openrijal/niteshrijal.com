# Performance measurement — niteshrijal.com

Evidence for the `perf/10x-load-speed` PR. Everything here is reproducible with
the scripts in this directory.

## What was measured

Pages (identical for every phase):

| label | URL |
| --- | --- |
| home | `/` |
| blog-index | `/blog` |
| long-post | `/blog/antigravity` |

The long post was chosen by **total page byte size**: 26 images, ~6.2 MB of
unoptimized PNG on the base commit, and the second-longest post by word count
(1350 words). The word-count leader (`pitfalls-deadline-resume-driven-development`,
1766 words) carries only 57 KB of images and would not exercise image delivery.

## Method

- Lighthouse **13.6.0** (pinned via `npx lighthouse@13.6.0`), CLI flags identical
  for every run:
  `--form-factor=mobile --output=json --chrome-flags="--headless=new --no-sandbox" --only-categories=performance --quiet`
  (default mobile emulation and simulated throttling).
- Local production builds: `pnpm install --frozen-lockfile && pnpm build`,
  served with `astro preview` (ports 4321 for the base commit, 4322 for the
  optimized commit).
- 3 runs per page per phase; the **median** of each metric is reported.
- Byte counts come from Lighthouse's `resource-summary` audit
  (network requests aggregated by resource type, transfer size column);
  `script`/`stylesheet`/`image` rows are reported as JS/CSS/image bytes.
- Screenshots: full-page, mobile 390px and desktop 1280px, via
  `perf/screenshot.mjs` (playwright-core driving system Chrome, networkidle +
  3s settle + scroll-through to force lazy images before capture).

### Paired, interleaved phases (the official BEFORE/AFTER numbers)

The measurement host is a shared dev box with intermittent background CPU load
(other sessions' Android emulators and build daemons) that inflates observed
timings by up to ~0.2 s for minutes at a time. Sequential phase runs can
therefore compare a lucky phase against an unlucky one. The official numbers
were therefore produced by `perf/measure-paired.sh`: both builds served side by
side (base on :4321, optimized on :4322), and for every page each BEFORE run is
immediately followed by the AFTER run, so both phases sample the same ambient
load. Result file: `perf/results-paired.json` (includes every raw run and the
medians).

### Known measurement-stack artifact ("phantom LCP")

Some runs report `LCP = FCP + >= 3 s` with no corresponding paint in the
trace. Evidence gathered while investigating: in a flaky run the only
`largestContentfulPaint::Candidate` trace event fires 47 ms after navigation
(the 179x24 header logo text), all network requests complete within 5 ms, the
trace ends at 2.36 s — yet Lighthouse reports observed LCP 3.90 s. Removing the
emoji from the header did not change the flake, so it is not a font/emoji swap
effect. The flake rate is ~1/6–1/3 per run on this host, hits the base build
more often than the optimized build (heavier pages keep the trace window open
longer), and is present in production runs too. Policy: runs where
`LCP - FCP >= 3 s` are marked `phantom: true` in `results-paired.json`;
if a page's median would have rested on 2+ phantom runs in either phase, the
page's 3-run pair was re-run in full and the re-run disclosed. In the final
paired measurement every page was accepted on the first attempt with at most
one phantom run (visible in the committed run lists).

## Results (medians of 3 runs, local production builds)

| page | phase | Perf score | LCP | FCP | SI | CLS | TBT | JS | CSS | Image bytes | Total transfer |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| home | BEFORE | 100 | 0.90 s | 0.90 s | 0.90 s | 0 | 0 ms | 3 KB | 10 KB | 0.24 MB | 0.55 MB |
| home | AFTER | 100 | 0.92 s | 0.92 s | 0.92 s | 0 | 0 ms | 3 KB | 10 KB | 0.06 MB | 0.13 MB |
| blog-index | BEFORE | 100 | 1.38 s | 1.38 s | 1.38 s | 0 | 0 ms | 21 KB | 10 KB | 0.24 MB | 0.63 MB |
| blog-index | AFTER | 100 | 0.94 s | 0.93 s | 0.93 s | 0 | 0 ms | 2 KB | 10 KB | 0.06 MB | 0.13 MB |
| long-post | BEFORE | 100 | 0.92 s | 0.92 s | 0.92 s | 0 | 0 ms | 2 KB | 10 KB | 6.20 MB | 6.51 MB |
| long-post | AFTER | 100 | 0.93 s | 0.93 s | 0.93 s | 0 | 0 ms | 2 KB | 10 KB | 0.93 MB | 1.00 MB |

LCP on home and the long post is pinned to the measurement floor: the LCP
element on every page is the tiny header logo text (~179x24 px), which paints
at first contentful paint, so LCP ~= FCP ~= 0.9 s is dominated by simulated
RTT/TTFB, not by page weight. The honest LCP win is on the blog index
(1.38 s -> 0.94 s). The honest byte wins are large everywhere.

## PRODUCTION baseline (live https://niteshrijal.com, extra context only)

Same protocol against the live (unoptimized) site, same evening — read-only,
not part of the before/after pair. Committed as `perf/runs/production/summary.json`.

| page | Perf score | LCP | FCP | SI | CLS | TBT | JS | CSS | Image bytes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| home | 100 | 0.99 s | 0.99 s | 2.43 s | 0 | 24 ms | 48 KB | 11 KB | 0.24 MB |
| blog-index | 99 | 1.54 s | 1.43 s | 2.87 s | 0 | 24 ms | 69 KB | 11 KB | 0.24 MB |
| long-post | 90 | 1.22 s | 1.22 s | 12.41 s | 0 | 17 ms | 64 KB | 11 KB | 6.23 MB |

Production carries Cloudflare-injected scripts (Web Analytics / Rocket Loader /
bot challenge) plus the same Solid island; its JS totals are therefore higher
than the local build. Production network variance is significant: three
recorded 3-run batches the same evening put the long post at LCP 1.04–4.11 s
and SI 10.9–12.4 s — when the 6.2 MB of images congest the real connection,
even the tiny text LCP is delayed, and Speed Index (full-page visual
completion) consistently sits above 10 s. The AFTER build's ~6.7x image-byte
reduction targets exactly that.

## Screenshot / pixel-diff evidence

- `screenshots/before/*`, `screenshots/after/*` — full-page captures
  (home and blog-index as WebP; the long-post shots exceed WebP's 16383 px
  height cap, so they stay PNG).
- pixelmatch (threshold 0.1), full-page:
  - `blog-index` (mobile + desktop): **0 differing pixels** — the de-islanded
    blog index is pixel-identical to the Solid-island version.
  - `home`: 48 (mobile) / 201 (desktop) differing pixels = 0.005–0.007 %.
    All are in the header logo band (brand.png was palette-compressed,
    mean channel delta 1.9/255) and the hero star field, which is randomly
    regenerated per load. Control experiment: two loads of the UNMODIFIED
    base build differ by **244 pixels** (`screenshots/diff/home-before-vs-before-desktop.png`) —
    more than the before/after diff — so the star field is inherent page
    randomness, not a regression.
  - `long-post`: page height differs by 1 px (18696 -> 18697 mobile). Cause:
    explicit `width`/`height` attributes (added to kill layout shift and enable
    lazy loading) round sub-pixel intrinsic heights, e.g. the first image
    renders at 245.0314 px tall before and 245 px after; each subsequent image
    shifts by 1–2 px. A DOM-level comparison of all 26 images is in the PR
    body; rendered heights match within 0.28 px and image content is unchanged
    (PNG originals -> visually-lossless WebP). Side-by-side crop of the first
    image: `screenshots/diff/long-post-first-image-before-after.png`.
  - `screenshots/diff/*.png` — pixelmatch visualizations (black = identical).

## Files

| file | purpose |
| --- | --- |
| `measure.sh` | single-phase harness (used for the production baseline) |
| `measure-paired.sh` | interleaved before/after harness (official numbers) |
| `extract-summary.mjs` / `extract-paired.mjs` | median + byte extraction |
| `screenshot.mjs` | full-page captures (needs `playwright-core`, not a repo dep) |
| `results-paired.json` | official before/after runs + medians + phantom flags |
| `runs/production/summary.json` | live-site baseline summary |
