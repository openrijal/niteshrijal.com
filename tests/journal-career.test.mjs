import assert from "node:assert/strict"
import { existsSync, readFileSync } from "node:fs"
import test from "node:test"

function page(path) {
  const file = new URL(`../dist${path}index.html`, import.meta.url)
  assert.ok(existsSync(file), `Missing built page at ${path}`)
  return readFileSync(file, "utf8")
}

function main(path) {
  const html = page(path)
  expectCanonical(html, path)
  const content = html.match(/<main\b[^>]*>([\s\S]*?)<\/main>/)?.[1]
  assert.ok(content, `Missing server-rendered content on ${path}`)
  return content
}

function expectCanonical(html, path) {
  const link = html.match(/<link\b[^>]*\brel="canonical"[^>]*>/i)?.[0]
  assert.ok(link?.includes(`href="https://niteshrijal.com${path}"`), `Canonical URL for ${path}`)
}

function expectLinks(html, destinations) {
  const links = [...html.matchAll(/<a\b[^>]*\bhref="([^"]+)"/g)].map((match) => match[1])
  for (const href of destinations) {
    assert.ok(links.includes(href), `Missing link to ${href}`)
    if (href.startsWith("/")) page(href)
  }
}

function text(html) {
  return html.replace(/<[^>]+>/g, " ").replaceAll("&amp;", "&").replace(/\s+/g, " ").trim()
}

// @spec specs/journal-career.md#jc-1
test("the static Work page redirects immediately and offers a Career link", () => {
  const html = page("/work/")
  const refresh = html.match(/<meta\b[^>]*http-equiv="refresh"[^>]*>/i)?.[0] ?? ""
  assert.match(refresh, /content="0;\s*url=\/career\/"/i, "Work must redirect immediately to Career")
  expectCanonical(html, "/career/")
  expectLinks(html, ["/career/"])
})

// @spec specs/journal-career.md#jc-2
test("Career shows newest roles first with the right dates, scope and results", () => {
  const career = text(main("/career/"))
  assert.match(career, /Capital One 2018 – Present/)
  assert.match(
    career,
    /2022 – Present SWE5 Card growth & onboarding .*30%.*2019 – 2022 SWE4 Android rewards/,
    "Show SWE5 before SWE4 with the correct dates and scope",
  )
  assert.match(career, /2018 – 2019 Senior Software Engineer .*fraud.*Earlier work 2015 – 2017 Python engineering/i)
})

// @spec specs/journal-career.md#jc-3
test("Career connects the résumé and story to public community work", () => {
  expectLinks(main("/career/"), [
    "https://drive.google.com/file/d/1-mjqEv-7mQEDvgD5j631XiAfAmseUL8c/view?usp=sharing",
    "/story/",
    "https://nosk.org.np/",
    "/projects/parents-in-tech/",
    "https://parentsintech.org/projects",
    "https://github.com/openrijal/ncit-c-programming",
    "https://github.com/openrijal/ncit-web-technology",
    "https://github.com/CodeforNepal/nepalmap_federal",
  ])
})

// @spec specs/journal-career.md#jc-4
test("Story connects Nepal and Texas to the Git workshop, teaching and published writing", () => {
  const story = main("/story/")
  assert.match(text(story), /Nepal.*Texas.*Nepal Open Source Klub.*December 2014/)
  assert.doesNotMatch(text(story), /Capital One/i)
  expectLinks(story, [
    "/",
    "https://github.com/openrijal/noskgitlab",
    "https://nosk.org.np/",
    "https://github.com/openrijal/ncit-c-programming",
    "/blog/opensource-and-innersource/",
    "/projects/parents-in-tech/",
    "/blog/balakatha-multi-agent-workflows/",
    "/blog/why-spec-generation-must-be-collaborative/",
    "/blog/why-my-birthday-is-my-own-personal-floating-holiday/",
  ])
})
