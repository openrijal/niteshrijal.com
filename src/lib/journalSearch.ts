const normalize = (value: string) => value.normalize("NFC").toLowerCase()

export function searchTerms(query: string) {
  return normalize(query).match(/[\p{L}\p{N}\p{M}]+/gu) ?? []
}

// @spec JRN-004. Null means absent. A metadata-only match has no passage.
export function matchQuery(query: string) {
  const input = normalize(query.trim())
  const terms = searchTerms(input).sort((a, b) => b.length - a.length)

  return (metadata: string, body = ""): string | null => {
    if (!input) return ""
    if (!terms.length) return null

    const heading = normalize(metadata)
    const source = body.normalize("NFC")
    const text = source.toLowerCase()
    const matches = terms.every(term => heading.includes(term) || (term.length > 1 && text.includes(term)))
    if (!matches) return null

    const hit = text.includes(input) ? input : terms.find(term => term.length > 1 && text.includes(term))
    if (!hit) return ""
    const position = text.indexOf(hit)
    const start = Math.max(0, position - 48)
    const end = Math.min(source.length, position + Math.min(140, Math.max(78, hit.length)))
    return (start ? "…" : "") + source.slice(start, end).trim() + (end < source.length ? "…" : "")
  }
}
