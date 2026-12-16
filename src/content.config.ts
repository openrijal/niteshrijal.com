import { defineCollection } from "astro:content"
import { glob } from "astro/loaders"
import { z } from "astro/zod"

function entryIdFromPath({ entry }: { entry: string }): string {
  return entry.replace(/\.(md|mdx)$/, "").replace(/\/index$/, "")
}

// @spec specs/journal-career.md#jc-2
const workYear = z.number().int().min(1000).max(9999)
const work = defineCollection({
  loader: glob({
    pattern: "**/*.{md,mdx}",
    base: "./src/content/work",
    generateId: entryIdFromPath,
  }),
  schema: z.object({
    company: z.string().optional(),
    role: z.string(),
    scope: z.string().optional(),
    dateStart: workYear,
    dateEnd: z.union([workYear, z.literal("Present")]),
    draft: z.boolean().optional(),
  }),
})

const blog = defineCollection({
  loader: glob({
    pattern: "**/*.{md,mdx}",
    base: "./src/content/blog",
    generateId: entryIdFromPath,
  }),
  schema: z.object({
    title: z.string(),
    summary: z.string(),
    date: z.coerce.date(),
    tags: z.array(z.string()),
    draft: z.boolean().optional(),
  }),
})

const projects = defineCollection({
  loader: glob({
    pattern: "**/*.{md,mdx}",
    base: "./src/content/projects",
    generateId: entryIdFromPath,
  }),
  schema: z.object({
    title: z.string(),
    summary: z.string(),
    date: z.coerce.date(),
    tags: z.array(z.string()),
    draft: z.boolean().optional(),
    demoUrl: z.string().optional(),
    repoUrl: z.string().optional(),
    aboutUrl: z.string().optional(),
  }),
})

const legal = defineCollection({
  loader: glob({
    pattern: "**/*.{md,mdx}",
    base: "./src/content/legal",
    generateId: entryIdFromPath,
  }),
  schema: z.object({
    title: z.string(),
    date: z.coerce.date(),
  }),
})

export const collections = { work, blog, projects, legal }
