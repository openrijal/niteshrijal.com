const normalize = (text: string) => text.normalize("NFC").toLowerCase().replace(/[’‘]/g, "'")

export function searchWords(query: string) {
  return normalize(query).match(/[\p{L}\p{N}\p{M}]+/gu) ?? []
}

// @spec WRITING-002
// A metadata-only match has no excerpt. A non-match returns null.
export function matchPost(query: string, metadata: string, body: string) {
  const words = searchWords(query)
  if (!words.length) return query.trim() ? null : ""

  const info = normalize(metadata)
  const text = normalize(body)
  if (!words.every((word) => info.includes(word) || text.includes(word))) return null

  const phrase = normalize(query.trim())
  const match = text.includes(phrase) ? phrase
    : words.sort((a, b) => b.length - a.length).find((word) => text.includes(word))
  if (!match) return ""

  const position = text.indexOf(match)
  const left = Math.max(0, position - 48)
  const right = position + Math.max(match.length, 80)
  const start = Math.max(left - 32, text.lastIndexOf(" ", left) + 1)
  const space = text.indexOf(" ", right)
  const end = space >= 0 && space <= right + 32 ? space : right
  return (start ? "…" : "") + body.slice(start, end).trim() + (end < body.length ? "…" : "")
}
