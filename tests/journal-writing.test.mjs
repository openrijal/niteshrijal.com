import assert from "node:assert/strict"
import { existsSync, globSync, readFileSync } from "node:fs"
import { test } from "node:test"
import { parseFrontmatter } from "astro/markdown"

const read = (path) => readFileSync(path, "utf8")
const page = (slug) => read(`dist/blog/${slug}/index.html`)
const archive = read("dist/blog/index.html")
const entries = globSync("**/*.{md,mdx}", { cwd: "src/content/blog" }).map((filename) => {
  const { frontmatter, content } = parseFrontmatter(read(`src/content/blog/${filename}`))
  const id = filename.replace(/\.mdx?$/, "").replace(/\/index$/, "")
  return { ...frontmatter, content, id }
})
const posts = entries.filter((post) => !post.draft)
const index = () => {
  assert.ok(existsSync("dist/blog-index.json"), "Missing shared full-text index")
  return JSON.parse(read("dist/blog-index.json"))
}

// @spec WRITING-002
test("the static archive has one dated, illustrated link for every public post, newest first", () => {
  const links = [...archive.matchAll(/<a\b[^>]*href="\/blog\/([^"]+?)\/?"[^>]*>([\s\S]*?)<\/a>/g)]
  const ids = links.map(([, id]) => id)
  assert.deepEqual([...ids].sort(), posts.map((post) => post.id).sort())
  const dates = links.map(([, id, card]) => {
    assert.match(card, /<img\b/, `Missing cover for ${id}`)
    assert.match(card, /<time\b[^>]*datetime=/, `Missing date for ${id}`)
    return Date.parse(posts.find((post) => post.id === id).date)
  })
  assert.deepEqual(dates, dates.toSorted((a, b) => b - a))
  assert.doesNotMatch(archive, /Kojagrat Poornima|llmusage sync --provider/)
})

// @spec WRITING-003
test("the shared index exposes clean reader text, tags and intact code without authoring markup", () => {
  const rows = index()
  assert.deepEqual(rows.map((row) => row.id).sort(), posts.map((post) => post.id).sort())
  for (const { id, title, tags, summary } of posts) {
    const row = rows.find((item) => item.id === id)
    assert.deepEqual(row, { id, title, tags, summary, href: `/blog/${id}/`, body: row.body, group: row.group })
    assert.ok(["Engineering", "AI systems", "Tools", "Life & community"].includes(row.group))
    assert.equal(typeof row.body, "string")
  }
  const essay = rows.find((row) => row.id === "why-my-birthday-is-my-own-personal-floating-holiday")
  assert.match(essay.body, /Kojagrat Poornima/)
  assert.doesNotMatch(essay.body, /wikipedia\.org|\]\(|<\/p>|&amp;/)
  const guide = rows.find((row) => row.id === "antigravity")
  assert.match(guide.body, /Antigravity Keybindings, Plugins and CLI/)
  assert.match(guide.body, /Onboarding Step: Agent Assisted/)
  assert.doesNotMatch(guide.body, /__ASTRO_IMAGE_|\.png|\/_astro\//)
  const terminal = rows.find((row) => row.id === "introducing-llmusage")
  assert.match(terminal.body, /llmusage sync --provider claude_code/)
  assert.ok(terminal.body.includes("<config_dir>/Cursor/.../state.vscdb"))
  assert.doesNotMatch(terminal.body, /<span|__ASTRO_IMAGE_|\x60\x60\x60|\*\* show me/)
})

// @spec WRITING-004
test("each reader has a single article title and no malformed links or emphasis", () => {
  for (const { id } of posts) {
    const html = page(id)
    assert.equal(html.match(/<h1\b/g)?.length, 1, id)
    assert.ok(html.includes(`href="https://niteshrijal.com/blog/${id}/"`), `Canonical missing for ${id}`)
    assert.doesNotMatch(html, /hhttps:|\*\* show me/, id)
  }
  assert.ok(page("realistic-image-generation-with-lora").includes('href="https://huggingface.co/settings/tokens"'))
  assert.match(page("bye-idx-hello-firebase-studio"), /<h2\b[^>]*>What Does This Mean for Developers\?/)
})

// @spec WRITING-004
test("article images and fenced examples survive rendering without changes to the code", () => {
  for (const { id, content } of posts) {
    const html = page(id)
    const images = [...content.matchAll(/^!\[.*?\]\(([^\s)]+)/gm)]
    const renderedImages = [...html.matchAll(/<img\b[^>]*?\ssrc="([^"]+)"/g)].map(([, src]) => src)
    for (const [, src] of images) {
      const name = src.split("/").pop().replace(/\.\w+$/, "")
      const image = renderedImages.find((url) => url === src || url.startsWith(`/_astro/${name}.`))
      assert.ok(image, `Missing ${src} in ${id}`)
      if (image.startsWith("/")) assert.ok(existsSync(`dist${image}`), image)
    }
    const examples = [...content.matchAll(/^`{3}[^\n]*\n([\s\S]*?)\n`{3}/gm)]
    const rendered = [...html.matchAll(/<pre\b[^>]*>\s*<code\b[^>]*>([\s\S]*?)<\/code>/g)]
    const code = rendered.map(([, body]) => body.replace(/<[^>]+>/g, "")
      .replaceAll("&lt;", "<").replaceAll("&gt;", ">").replaceAll("&quot;", '"')
      .replaceAll("&#39;", "'").replaceAll("&amp;", "&"))
    assert.deepEqual(code, examples.map(([, body]) => body), id)
  }
})

// @spec WRITING-005
test("both Balakatha workflow posts include the four publishing stages and link the shelf", () => {
  for (const id of ["balakatha-multi-agent-workflows", "cloudflare-adlc-balakatha-workflow-factory"]) {
    const html = page(id)
    assert.ok(html.includes("Quota reached") && html.includes("Audio ready"), `Missing scenarios on ${id}`)
    assert.match(html, /Research[\s\S]*Generate[\s\S]*Narrate[\s\S]*Publish/)
    assert.ok(html.includes('href="/projects/parents-in-tech/#balakatha"'))
  }
})

// @spec WRITING-006
test("the only public blog routes and indexed IDs are the published collection entries", () => {
  const routes = globSync("**/index.html", { cwd: "dist/blog" }).filter((name) => name !== "index.html")
  assert.deepEqual(routes.sort(), posts.map((post) => `${post.id}/index.html`).sort())
  for (const { id } of entries.filter((entry) => entry.draft)) {
    assert.ok(!archive.includes(`/blog/${id}/`))
    assert.ok(!index().some((row) => row.id === id))
  }
})
