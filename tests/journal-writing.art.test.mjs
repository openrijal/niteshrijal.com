import assert from "node:assert/strict"
import { test } from "node:test"
import { postArt } from "../src/lib/journalPostArt.ts"

// @spec WRITING-006
test("a new cloud article gets its own art while keeping its topic and title", () => {
  const title = "Notes from the edge"
  for (const tag of ["workers", "Cloudflare"]) {
    const cloud = postArt("example", title, [tag, "AI"])
    assert.equal(cloud.group, "AI systems")
    assert.equal(cloud.cover, "worker", "cloud articles need their own illustration")
    assert.equal(cloud.headline, title)
    assert.equal(postArt("example", title, [tag]).group, "Engineering")
    assert.notEqual(cloud.cover, postArt("example", title, ["ai"]).cover)
  }
})

// @spec WRITING-001
test("the selected Balakatha art takes precedence over tag defaults", () => {
  const entry = postArt("cloudflare-adlc-balakatha-workflow-factory", "Original title", ["cloudflare", "ai"])
  assert.equal(entry.cover, "hanuman")
  assert.equal(entry.image, "/images/journal/hanuman-finds-sita.webp")
})
