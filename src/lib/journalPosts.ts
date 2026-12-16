import { getCollection, render } from "astro:content"
import { entrySlug } from "@lib/collections"
import { postArt } from "@lib/journalPostArt"

export { birthday, topics } from "@lib/journalPostArt"

// @spec WRITING-006
export async function publishedPosts() {
  const entries = await getCollection("blog", ({ data }) => !data.draft)
  return entries
    .sort((a, b) => b.data.date.getTime() - a.data.date.getTime() || entrySlug(a).localeCompare(entrySlug(b)))
    .map((entry) => {
      const id = entrySlug(entry)
      const { title, tags, summary, date } = entry.data
      return { id, href: `/blog/${id}/`, title, summary, date, tags, ...postArt(id, title, tags), entry }
    })
}

export type Post = Awaited<ReturnType<typeof publishedPosts>>[number]

async function createRenderer() {
  const { experimental_AstroContainer } = await import("astro/container")
  const { loadRenderers } = await import("astro:container")
  const mdx = await import("@astrojs/mdx/container-renderer")
  const solid = await import("@astrojs/solid-js/container-renderer")
  const renderers = await loadRenderers([mdx.getContainerRenderer(), solid.getContainerRenderer()])
  return experimental_AstroContainer.create({ renderers })
}

function plainText(html: string) {
  return html
    .replace(/<!--[^]*?-->|<(script|style|template)\b[^>]*>[^]*?<\/\1>/gi, "")
    .replace(/<img\b[^>]*>/gi, (tag) => tag.match(/\stitle="([^"]*)"/i)?.[1] || tag.match(/\salt="([^"]*)"/i)?.[1] || "")
    .replace(/<\/?(?:span|code|a|strong|em|b|i|s|mark)\b[^>]*>/gi, "")
    .replace(/<[^>]*>/g, " ")
    .replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"')
    .replace(/&#(?:39|x27);/gi, "'").replace(/&nbsp;/g, " ").replace(/&amp;/g, "&")
    .replace(/\s+/g, " ").trim()
}

// @spec WRITING-003
export async function postIndex() {
  const posts = await publishedPosts()
  // Render before extracting text so Markdown image captions and MDX component output are searchable.
  const container = await createRenderer()
  return Promise.all(posts.map(async (post) => {
    const { id, title, summary, tags, href, group, entry } = post
    const { Content } = await render(entry)
    const body = plainText(await container.renderToString(Content))
    return { id, title, summary, tags, href, group, body }
  }))
}
