// @spec JRN-008
import rss from "@astrojs/rss"
import { getCollection } from "astro:content"
import { SITE } from "@consts"
import { entrySlug } from "@lib/collections"

type Context = {
  site: string
}

export async function GET(context: Context) {
  const posts = await getCollection("blog", ({ data }) => !data.draft)
  const projects = await getCollection("projects", ({ data }) => !data.draft)

  const items = [...posts, ...projects]

  items.sort((a, b) => new Date(b.data.date).getTime() - new Date(a.data.date).getTime())

  return rss({
    title: SITE.TITLE,
    description: SITE.DESCRIPTION,
    site: context.site,
    items: items.map((item) => {
      const slug = entrySlug(item)
      return {
        title: item.data.title,
        description: item.data.summary,
        pubDate: item.data.date,
        link: `/${item.collection}/${slug}/`,
      }
    }),
  })
}
