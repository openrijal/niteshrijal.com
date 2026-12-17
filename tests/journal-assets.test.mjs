import assert from "node:assert/strict"
import { readFileSync, readdirSync } from "node:fs"
import test from "node:test"
import sharp from "sharp"

const read = path => readFileSync(`dist/${path}`, "utf8")
const home = read("index.html")

// @spec JRN-002
test("the theme runs synchronously in the head without a separate request", () => {
  const head = home.split("</head>")[0]
  const script = head.match(/<script([^>]*)>([^]*?)<\/script>/)
  assert.ok(script)
  assert.doesNotMatch(script[1], /src=|\basync\b|\bdefer\b|module/)
  assert.equal(script[2].trim(), read("js/theme.js").trim())
  assert.ok(head.indexOf(script[0]) < head.indexOf('rel="stylesheet"'))
})

// @spec JRN-002
test("preloads match both preferred Atkinson faces with WOFF fallback", () => {
  const css = [...home.matchAll(/href="\/(_astro\/[^"]+\.css)"/g)].map(m => read(m[1])).join("")
  for (const weight of ["regular", "bold"]) {
    const base = `/fonts/atkinson-${weight}.woff`
    const preload = home.match(/<link [^>]*rel="preload"[^>]*>/g).filter(tag => tag.includes(base))
    assert.equal(preload.length, 1)
    assert.ok(preload[0].includes(`href="${base}2"`) && preload[0].includes('type="font/woff2"') && preload[0].includes("crossorigin"))
    const face = css.split("@font-face").find(block => block.includes(base)).split("}")[0]
    assert.ok(face.indexOf(base + "2") >= 0 && face.lastIndexOf(base) > face.indexOf(base + "2"))
    assert.ok(readFileSync("dist" + base + "2").length < readFileSync("dist" + base).length)
  }
})

// @spec JRN-002 JRN-006 JRN-008
test("footer and byline reuse small uncropped portraits and keep the public social image", async () => {
  const footer = home.match(/<footer[^]*?<img [^>]+>/)[0]
  const candidates = footer.match(/srcset="([^"]+)"/)?.[1]
  assert.ok(candidates, "missing responsive portrait")
  assert.match(footer, /loading="lazy"/)
  assert.match(footer, /\salt(?:="")?(?=\s|>)/)
  const variants = candidates.split(",").map(entry => entry.trim().split(" "))
  assert.ok(variants.length >= 3)
  assert.ok(variants.some(([, w]) => parseFloat(w) >= 114))
  assert.ok(variants.some(([, w]) => parseFloat(w) <= 42))
  for (const [url, descriptor] of variants) {
    assert.match(url, /^\/_astro\/brand\..+\.webp$/)
    const { width, height, size } = await sharp(readFileSync("dist" + url)).metadata()
    assert.ok(descriptor === `${width}w` && width <= 160)
    assert.ok(Math.abs(height - width * 404 / 316) <= 1)
    assert.ok(size < 20000)
  }
  const articles = readdirSync("dist/blog", { withFileTypes: true }).filter(entry => entry.isDirectory())
  assert.ok(articles.length)
  for (const { name } of articles) {
    const byline = read(`blog/${name}/index.html`).match(/class="author"[^]*?<img [^>]+>/)[0]
    assert.ok(byline.includes(`srcset="${candidates}"`))
    assert.match(byline, /\salt(?:="")?(?=\s|>)/)
    assert.doesNotMatch(byline, /loading="lazy"/)
  }
  const story = read("story/index.html")
  assert.equal(story.match(/<img src="\/brand\.png"/g)?.length, 2, "Story reuses its existing portrait")
  assert.match(home, /property="og:image" content="https:\/\/niteshrijal\.com\/brand\.png"/)
  assert.deepEqual(readFileSync("dist/brand.png"), readFileSync("public/brand.png"))
})
