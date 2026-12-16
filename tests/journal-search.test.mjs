import assert from "node:assert/strict"
import test from "node:test"
import { matchQuery } from "../src/lib/journalSearch.ts"

// @spec JRN-004
test("all search terms must occur, even across title, tags and code", () => {
  const match = matchQuery("CLI  archived_sessions")
  assert.equal(match("Rust CLI", "An unrelated command."), null, "one out of two terms is not a match")
  assert.equal(match("Storage", "archived_sessions"), null)
  assert.match(match("Rust CLI", "Read the archived_sessions folder."), /archived_sessions/)
})

test("case and canonical Unicode variants agree, including Nepali", () => {
  assert.equal(matchQuery("nÉpal नेपाल")("Ne\u0301pal नेपाली"), "")
  assert.equal(matchQuery("Open Source")("OPEN-SOURCE"), "")
  assert.equal(matchQuery("doesn't")("doesn’t"), "")
})

test("an empty search restores the directory and punctuation is not a wildcard", () => {
  assert.equal(matchQuery("  ")("The project"), "")
  assert.equal(matchQuery("<>*")("The project"), null)
  assert.equal(matchQuery("x")("Examples"), "")
  assert.equal(matchQuery("z")("Example", "zoo"), null)
})

test("matched passages stay short and contain the body hit", () => {
  const excerpt = matchQuery("Kojagrat")("Personal essay", "Start ".repeat(90) + "Kojagrat Poornima" + " more".repeat(90))
  assert.match(excerpt, /^….*Kojagrat.*…$/)
  assert.ok(excerpt.length < 200)
})

test("a code query quotes the identifier rather than the first mention of a tool", () => {
  const body = "llmusage quick start. " + "Documentation ".repeat(18) + "Set LLMUSAGE_INSTALL_DIR."
  assert.match(matchQuery("llmusage_install_dir")("llmusage", body), /LLMUSAGE_INSTALL_DIR/)
})
