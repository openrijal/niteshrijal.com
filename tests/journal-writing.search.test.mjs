import assert from "node:assert/strict"
import { test } from "node:test"
import { matchQuery } from "../src/lib/journalSearch.ts"

// @spec WRITING-002
test("every word must match, even when the terms span a topic, title and code", () => {
  const metadata = "Tools Introducing llmusage"
  const code = "Check usage with llmusage sync --provider claude_code"
  assert.equal(matchQuery("tools --provider missing")(metadata, code), null, "a missing search term must exclude the post")
  assert.match(matchQuery("Tools CLAUDE_code")(metadata, code), /--provider claude_code/)
  assert.equal(matchQuery("tools")(metadata, code), "")
  assert.equal(matchQuery("   ")(metadata, code), "")
  assert.equal(matchQuery("!!!")(metadata, code), null)
})

// @spec WRITING-003
test("a result shows a short passage around a Unicode match, preserving the original text", () => {
  const body = "Some other words. ".repeat(50) + "Nitesh’s नेपाली story. " + "More words. ".repeat(50)
  const result = matchQuery("Nitesh's नेपाली")("Life & community", body)
  assert.match(result, /Nitesh’s नेपाली story/)
  assert.ok(result.length < 220)
})

// @spec WRITING-003
test("an exact code phrase wins over an earlier mention of one word", () => {
  const body = "llmusage is a CLI. " + "Read the walkthrough first. ".repeat(10) +
    "Try llmusage sync --provider claude_code to import this source. " +
    "Read the walkthrough afterward. ".repeat(10)
  const result = matchQuery("LLMusage sync --provider")("Tools llmusage", body)
  assert.match(result, /llmusage sync --provider claude_code/)
  assert.match(result, /^…(?:Read|the|walkthrough|first\.) /)
  assert.match(result, /(?:Read|the|walkthrough|afterward\.)…$/)
})
