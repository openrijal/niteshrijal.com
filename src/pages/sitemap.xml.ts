import type { APIContext } from "astro"
import { getCollection } from "astro:content"
import { entrySlug } from "@lib/collections"
import { projectIndex } from "@lib/journalProjects"
import { hasProjectPage } from "@lib/projectCatalogue"
import { LINKS } from "@consts"

// @spec JRN-007 JRN-008
export async function GET({ site }: APIContext) {
  const [posts, projects, legal] = await Promise.all([
    getCollection("blog", ({ data }) => !data.draft),
    projectIndex(),
    getCollection("legal"),
  ])
  const routes = [
    ...LINKS.map(link => link.HREF),
    "/story/",
    "/search/",
    ...projects.filter(hasProjectPage).map(project => project.href),
    ...[...posts, ...legal].map(entry => `/${entry.collection}/${entrySlug(entry)}/`),
  ]
  const urls = routes.map(path => {
    const url = new URL(path, site).href.replaceAll("&", "&amp;")
    return `  <url><loc>${url}</loc></url>`
  })
  return new Response(`<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls.join("\n")}
</urlset>`, { headers: { "Content-Type": "application/xml; charset=utf-8" } })
}
