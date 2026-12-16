import assert from "node:assert/strict"
import test from "node:test"

// @spec specs/journal-projects.md#public-index
test("new published entries appear automatically, without exposing draft rows or Markdown bodies", async () => {
  const { catalogue } = await import("../src/lib/projectCatalogue.ts")
  const example = {
    id: "demo/example",
    data: { title: "Public example", summary: "Short summary", tags: ["sample"] },
    body: "Private notes in a long-form body",
  }
  const draft = { id: "llmusage", data: { ...example.data, title: "Unpublished CLI", draft: true } }
  const rows = catalogue([example, draft], new Set())
  const added = rows.find(({ id }) => id === example.id)
  assert.ok(added, "missing public example")
  assert.equal(added.href, "/projects/demo/example/")
  assert.equal(added.title, example.data.title)
  assert.deepEqual(added.tags, example.data.tags)
  assert.ok(!rows.some(({ id }) => id === draft.id), "draft project reached search")
  assert.ok(!JSON.stringify(rows).includes(example.body), "project bodies reached search")
  assert.ok(!JSON.stringify(rows).includes("/blog/"), "unpublished article reached the index")
  assert.ok(!JSON.stringify(rows).includes("/projects/parents-in-tech/"), "missing detail reached the index")
})

// @spec specs/journal-projects.md#discovery
test("project search combines all terms, scripts, tags and one audience", async () => {
  const { projectFilter } = await import("../src/lib/projectFilter.ts")
  const family = "Parents in Tech"
  const balakatha = "Balakatha नेपाली తెలుగు Hindu mythology"
  assert.ok(projectFilter("  telUGu  ", "")("Telugu stories", family))
  assert.ok(projectFilter("नेपाली తెలుగు", family)(balakatha, family))
  assert.ok(projectFilter("hindu, MYTHOLOGY", "")(balakatha, family))
  assert.ok(!projectFilter("hindu, rust", "")(balakatha, family), "partial matches must not pass")
  assert.ok(!projectFilter("नेपाली", "Community")(balakatha, family), "group must constrain matches")
  assert.ok(!projectFilter("???", "")(balakatha, family))
  assert.ok(projectFilter(" ", "")(balakatha, family))
})
