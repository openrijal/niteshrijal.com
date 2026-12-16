import { matchPost, searchWords } from "@lib/journalPostSearch"

// @spec WRITING-002
const archive = document.querySelector<HTMLElement>(".archive")!
const search = archive.querySelector("search")!
const input = search.querySelector("input")!
const clear = search.querySelector<HTMLButtonElement>("[data-clear]")!
const notice = search.querySelector<HTMLElement>(".unavailable")!
const topics = [...search.querySelectorAll<HTMLButtonElement>("[data-filter]")]
const layouts = archive.querySelector<HTMLElement>(".layouts")!
const views = [...layouts.querySelectorAll<HTMLButtonElement>("[data-view]")]
const count = archive.querySelector<HTMLElement>(".count")!
const empty = archive.querySelector<HTMLElement>(".empty")!
const posts = archive.querySelector<HTMLElement>("[data-posts]")!
const cards = [...posts.querySelectorAll<HTMLAnchorElement>("a[data-id]")]
const initialCount = count.textContent
let topic = ""
let view = "grid"
let bodies: "idle" | "loading" | "failed" | Map<string, string> = "idle"
let returning: { id: string; y: number } | undefined

// @spec WRITING-003
async function loadBodies() {
  bodies = "loading"
  try {
    const response = await fetch("/blog-index.json")
    if (!response.ok) throw new Error("Index unavailable")
    const rows: { id: string; body: string }[] = await response.json()
    const index = new Map(rows.map(({ id, body }) => [id, body]))
    if (cards.some((card) => typeof index.get(card.dataset.id!) !== "string")) throw new Error("Incomplete index")
    bodies = index
  } catch {
    bodies = "failed"
  }
  update()
}

function update() {
  const query = input.value.trim()
  const filtered = !!(query || topic)
  if (query && bodies === "idle") void loadBodies()

  const loading = query && bodies === "loading"
  const words = searchWords(query)
  const highlight = words.length ? new RegExp(`(${words.join("|")})`, "giu") : null
  let visible = 0
  for (const card of cards) {
    const body = bodies instanceof Map ? bodies.get(card.dataset.id!) ?? "" : ""
    const excerpt = topic && topic !== card.dataset.topic ? null : matchPost(query, card.dataset.search!, body)
    card.hidden = excerpt === null
    if (card.hidden) continue
    visible++
    const hint = card.querySelector("small")!
    hint.hidden = !excerpt
    if (excerpt && highlight) {
      hint.replaceChildren(...excerpt.split(highlight).map((part, index) => {
        if (index % 2 === 0) return part
        const mark = document.createElement("mark")
        mark.textContent = part
        return mark
      }))
    }
  }

  posts.dataset.posts = view
  posts.toggleAttribute("data-query", !!query)
  posts.toggleAttribute("data-filtered", filtered)
  for (const button of views) button.setAttribute("aria-pressed", String(button.dataset.view === view))
  for (const button of topics) button.setAttribute("aria-pressed", String(button.dataset.filter === topic))
  clear.hidden = !filtered
  notice.hidden = !query || bodies !== "failed"
  empty.hidden = !filtered || !!visible || !!loading
  count.textContent = loading ? "Searching posts…" : filtered
    ? `${visible} ${visible === 1 ? "article" : "articles"}` : initialCount

  // A new document can be shorter until body matches and their excerpts arrive.
  if (returning && !loading) {
    const { id, y } = returning
    returning = undefined
    const result = cards.find((card) => !card.hidden && card.dataset.id === id)
    if (!result || (document.activeElement !== document.body && document.activeElement !== result)) return
    result.focus({ preventScroll: true })
    requestAnimationFrame(() => {
      if (document.activeElement === result) window.scrollTo({ top: y, behavior: "instant" })
    })
  }
}

function save() {
  returning = undefined
  const url = new URL(location.href)
  const params = { q: input.value.trim(), topic, view: view === "list" ? view : "" }
  for (const [key, value] of Object.entries(params)) {
    if (value) url.searchParams.set(key, value)
    else url.searchParams.delete(key)
  }
  history.replaceState(history.state, "", url)
  update()
}

function restore() {
  const params = new URLSearchParams(location.search)
  input.value = params.get("q") ?? ""
  topic = topics.find((button) => button.dataset.filter === params.get("topic"))?.dataset.filter ?? ""
  view = params.get("view") === "list" ? "list" : "grid"
  update()
}

input.addEventListener("input", save)
for (const button of topics) {
  button.addEventListener("click", () => {
    topic = button.dataset.filter!
    save()
  })
}
for (const button of views) {
  button.addEventListener("click", () => {
    view = button.dataset.view!
    save()
  })
}
for (const button of archive.querySelectorAll("[data-clear]")) {
  button.addEventListener("click", () => {
    topic = ""
    input.value = ""
    save()
    input.focus()
  })
}
notice.querySelector("button")!.addEventListener("click", () => {
  input.focus()
  bodies = "idle"
  update()
})
window.addEventListener("popstate", restore)
posts.addEventListener("click", (event) => {
  if (event.defaultPrevented || event.button || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return
  const card = event.target instanceof Element && event.target.closest<HTMLAnchorElement>("a[data-id]")
  if (!card) return
  const journalPost = { id: card.dataset.id, y: window.scrollY }
  history.replaceState({ ...history.state, journalPost }, "")
})
window.addEventListener("pageshow", (event) => {
  returning = history.state?.journalPost
  if (returning) history.replaceState({ ...history.state, journalPost: undefined }, "")
  if (returning || event.persisted) restore()
})
restore()
if (cards.length) search.hidden = layouts.hidden = false
