const normalize = (value: string) => value.normalize("NFC").toLowerCase().replace(/[’‘]/g, "'")

function searchTerms(query: string) {
  return normalize(query).match(/[\p{L}\p{N}\p{M}]+/gu) ?? []
}

// @spec JRN-004 WRITING-002
// A reload can retain the selected result in history.state. Only restore it
// on traversal, whether the browser reused the page or rebuilt it.
export function isHistoryTraversal(event: PageTransitionEvent) {
  const [navigation] = performance.getEntriesByType("navigation") as PerformanceNavigationTiming[]
  return event.persisted || navigation?.type === "back_forward"
}

// @spec JRN-004 WRITING-002 WRITING-003
// Null means absent. A metadata-only match has no passage.
export function matchQuery(query: string) {
  const input = normalize(query.trim())
  const terms = searchTerms(input).sort((a, b) => b.length - a.length)
  const searchBody = terms.some(term => term.length > 1)

  return (metadata: string, body = ""): string | null => {
    if (!input) return ""
    if (!terms.length) return null

    const heading = normalize(metadata)
    const source = body.normalize("NFC")
    const text = searchBody ? normalize(source) : ""
    const matches = terms.every(term => heading.includes(term) || text.includes(term))
    if (!matches) return null

    const hit = text.includes(input) ? input : terms.find(term => term.length > 1 && text.includes(term))
    if (!hit) return ""
    const position = text.indexOf(hit)
    const left = Math.max(0, position - 48)
    const right = position + Math.min(140, Math.max(80, hit.length))
    const start = Math.max(left - 32, text.lastIndexOf(" ", left) + 1)
    const space = text.indexOf(" ", right)
    const end = space >= 0 && space <= right + 32 ? space : right
    return (start ? "…" : "") + source.slice(start, end).trim() + (end < source.length ? "…" : "")
  }
}

// Keep rendered article text as text, including examples of HTML and code.
export function highlightPassage(query: string) {
  const terms = searchTerms(query)
  return (excerpt: string) => excerpt.split(/([\p{L}\p{N}\p{M}]+)/gu).map((part, index) => {
    if (index % 2 === 0) return part
    const word = normalize(part)
    if (!terms.some(term => term === word || (term.length > 1 && word.includes(term)))) return part
    const mark = document.createElement("mark")
    mark.textContent = part
    return mark
  })
}

// @spec JRN-004 WRITING-003
// One request per document. A stale index must not silently hide body matches.
export function articleIndex(ids: string[], onChange: () => void) {
  let phase: "idle" | "pending" | "ready" | "failed" = "idle"
  let bodies = new Map<string, string>()

  async function load() {
    if (phase === "pending" || phase === "ready") return
    phase = "pending"
    try {
      const response = await fetch("/blog-index.json", { signal: AbortSignal.timeout(10000), cache: "no-cache" })
      if (!response.ok) throw new Error("Index unavailable")
      const rows: { id: string; body: string }[] = await response.json()
      const index = new Map(rows.map(({ id, body }) => [id, body]))
      if (ids.some(id => typeof index.get(id) !== "string")) throw new Error("Incomplete index")
      bodies = index
      phase = "ready"
    } catch {
      phase = "failed"
    }
    // The reader may have changed or cleared the query while loading.
    onChange()
  }

  return {
    get phase() { return phase },
    body: (id: string) => bodies.get(id),
    load,
  }
}
