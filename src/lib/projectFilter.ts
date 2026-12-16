// @spec specs/journal-projects.md#discovery
export function projectFilter(query: string, group: string) {
  const normalize = (value: string) => value.normalize("NFKC").toLowerCase()
  const terms = normalize(query.trim()).match(/[\p{L}\p{N}\p{M}]+/gu) ?? []
  return (text: string, audience: string) => {
    if (group && audience !== group) return false
    if (!terms.length) return !query.trim()
    const content = normalize(text)
    return terms.every(term => content.includes(term))
  }
}
