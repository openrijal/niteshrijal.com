import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import test from "node:test"

const html = (slug = "") => readFileSync(`dist/projects/${slug}index.html`, "utf8")
const main = (page) => page.match(/<main\b[^>]*>([\s\S]*?)<\/main>/)?.[1] ?? ""
const links = (page) => [...page.matchAll(/<a\b[^>]*\bhref="([^"]+)"/g)].map(match => match[1])
const projects = main(html())

// @spec specs/journal-projects.md#discovery
test("the static catalogue exposes every curated project, calculator and teaching link", () => {
  const text = projects.replace(/<script\b[^>]*>[\s\S]*?<\/script>|<[^>]*>/g, " ").replaceAll("&amp;", "&")
  for (const title of [
    "Balakatha", "Crafty Hands", "HelloGuru", "Parents in Tech", "llmusage",
    "Google Subscriptions, Untangled", "Agent skills", "SpecPasa", "PrintPasa",
    "TraderPasa", "CraveCheck", "33Koti", "Deal Check", "Balance Pal", "TracktDB",
    "deckdeck", "Astro starter", "Nepal Open Source Klub", "NCIT teaching materials",
    "Nepal Map", "Edusanjal", "Entreprenaari", "Insurance Agent AI", "CouchWatch",
    "Showtime Bot Nepal",
  ]) assert.ok(text.includes(title), `missing project in server HTML: ${title}`)

  for (const href of [
    "https://openrijal.github.io/google-subs-untangled/",
    "https://github.com/openrijal/google-subs-untangled",
    "https://github.com/openrijal/ncit-c-programming",
    "https://github.com/openrijal/ncit-web-technology",
    "https://github.com/CodeforNepal/nepalmap_federal",
  ]) assert.ok(links(projects).includes(href), `missing action: ${href}`)
  assert.match(projects, /<input\b[^>]*type="search"/)
})

// @spec specs/journal-projects.md#public-index
test("published project permalinks and SpecPasa have linked, canonical detail pages", () => {
  for (const slug of ["parents-in-tech", "llmusage", "edusanjal", "entreprenaari", "nepalmap", "specpasa"]) {
    const href = `/projects/${slug}/`
    assert.ok(links(projects).includes(href), `missing detail link: ${href}`)
    const page = html(`${slug}/`)
    assert.ok(page.includes(`rel="canonical" href="https://niteshrijal.com${href}"`), href)
    assert.ok(links(main(page)).includes("/projects/"), `missing return link: ${href}`)
  }
  const spec = main(html("specpasa/"))
  assert.ok(links(spec).includes("https://github.com/worldofpasa/specpasa"))
  assert.ok(links(spec).includes("/blog/why-spec-generation-must-be-collaborative/"))
  assert.match(spec, /<img\b[^>]*src="\/images\/journal\/specpasa-light.webp"/)
  assert.ok(links(main(html("llmusage/"))).includes("/blog/introducing-llmusage/"))
})

test("named product links go directly to the product sites", () => {
  for (const product of ["CraveCheck", "33Koti"]) {
    const destinations = [...projects.matchAll(/<a\b[^>]*href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/g)]
      .filter(([, , content]) => content.includes(product)).map(([, href]) => href)
    assert.ok(destinations.length, `missing direct product action: ${product}`)
    assert.deepEqual([...new Set(destinations)], [`https://${product.toLowerCase()}.app/`])
  }
})

// @spec specs/journal-projects.md#family-and-community
test("the illustrated shelf has real, age-labelled story links without JavaScript", () => {
  const page = main(html("parents-in-tech/"))
  for (const [slug, age] of [
    ["garuda-and-the-long-flight", "8–10"],
    ["hanuman-and-the-sun", "5–7"],
    ["chandra-and-the-night-lotus", "3–4"],
  ]) {
    assert.ok(links(page).includes(`https://balakatha.app/stories/${slug}`), `missing story: ${slug}`)
    assert.ok(page.includes(`/images/journal/${slug}.webp`), `missing local cover: ${slug}`)
    assert.ok(page.includes(`Ages ${age}`), `missing age range: ${age}`)
  }
})

test("community links lead to the workshop, engineering articles and dated original updates", () => {
  assert.ok(links(projects).includes("https://github.com/openrijal/noskgitlab"))
  assert.ok(links(projects).includes("/story/"))
  for (const page of [projects, main(html("parents-in-tech/"))]) {
    for (const href of [
      "/blog/cloudflare-adlc-balakatha-workflow-factory/",
      "/blog/balakatha-multi-agent-workflows/",
      "/blog/introducing-parents-in-tech/",
      "https://www.linkedin.com/posts/openrijal_nitesh-rijal-opynrijal-on-x-activity-7350197987383394306-H3E2",
      "https://x.com/openrijal/status/2132974102176584092",
    ]) assert.ok(links(page).includes(href), `missing community link: ${href}`)
    assert.match(page, /<time\b[^>]*datetime="2025-07/)
    assert.match(page, /<time\b[^>]*datetime="2026-12/)
    assert.doesNotMatch(page, /<(?:img|script|iframe)\b[^>]*src="https?:/)
  }
})

// @spec specs/journal-projects.md#featured-projects
test("Home prioritizes the LCP cover and reserves responsive artwork", () => {
  const home = readFileSync("dist/index.html", "utf8")
  const images = home.match(/<img\b[^>]+>/g)
  const covers = images.filter(tag => /hanuman-finds|chandra-and|garuda-and/.test(tag))
  const priority = images.filter(tag => tag.includes('fetchpriority="high"'))
  assert.equal(priority.length, 1, "expected one high-priority Home image")
  assert.match(priority[0], /chandra-and-the-night-lotus/)
  assert.match(priority[0], /loading="eager"/)
  assert.ok(covers.length >= 3)
  for (const tag of covers) {
    assert.match(tag, /srcset="[^"]+\d+w,\s*[^"]+\d+w/)
    assert.match(tag, /sizes="/)
    assert.match(tag, /width="\d+"/)
    assert.match(tag, /height="\d+"/)
  }
  for (const tag of images.filter(tag => !priority.includes(tag))) assert.match(tag, /loading="lazy"/)
})
