import { getEntry } from "astro:content"
import { entrySlug } from "@lib/collections"

export const NOSK_URL = "https://nosk.org.np/"
export const NCIT_COURSE_URL = "https://github.com/openrijal/ncit-c-programming"
export const PARENTS_PROJECTS_URL = "https://parentsintech.org/projects"

// @spec specs/journal-career.md#jc-4 JRN-001 JRN-008
export async function publishedEntry(collection: "blog" | "projects", id: string) {
  const entry = await getEntry(collection, id)
  if (!entry || entry.data.draft) return

  return {
    href: `/${collection}/${entrySlug(entry)}/`,
    title: entry.data.title,
    date: entry.data.date,
  }
}
