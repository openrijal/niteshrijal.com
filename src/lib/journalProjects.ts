import { getCollection } from "astro:content"
import { catalogue } from "@lib/projectCatalogue"

// @spec specs/journal-projects.md#public-index
export async function publishedArticleLinks() {
  const posts = await getCollection("blog", ({ data }) => !data.draft)
  return new Set(posts.map(({ id }) => `/blog/${id}/`))
}

export async function projectIndex() {
  const [entries, posts] = await Promise.all([getCollection("projects"), publishedArticleLinks()])
  return catalogue(entries, posts)
}
