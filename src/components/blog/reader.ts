// @spec WRITING-004
const body = document.querySelector<HTMLElement>("[data-reader]")!
const dialog = document.querySelector<HTMLDialogElement>("#image-dialog")!

for (const link of document.querySelectorAll<HTMLAnchorElement>(".article-sections a")) {
  link.addEventListener("click", (event) => {
    if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return
    const section = document.getElementById(decodeURIComponent(link.hash.slice(1)))
    if (!section) return
    link.closest("details")!.open = false
    section.tabIndex = -1
    section.focus({ preventScroll: true })
  })
}

body.querySelectorAll("table").forEach((table, i) => {
  const scroll = document.createElement("div")
  scroll.className = "table-scroll"
  scroll.tabIndex = 0
  scroll.setAttribute("role", "region")
  scroll.setAttribute("aria-label", table.caption?.textContent || `Article table ${i + 1}`)
  table.replaceWith(scroll)
  scroll.append(table)
})

for (const pre of body.querySelectorAll("pre")) {
  const code = pre.querySelector("code")
  if (!code) continue
  const example = document.createElement("div")
  example.className = "example"
  const tools = document.createElement("div")
  tools.className = "code-tools"
  const language = document.createElement("span")
  language.textContent = pre.dataset.language || "Text"
  const copy = document.createElement("button")
  copy.type = "button"
  copy.textContent = "Copy code"
  copy.setAttribute("aria-live", "polite")
  let reset: number
  copy.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(code.textContent)
      copy.textContent = "Copied"
    } catch {
      window.getSelection()?.selectAllChildren(code)
      copy.textContent = "Selected · copy manually"
    }
    clearTimeout(reset)
    reset = window.setTimeout(() => copy.textContent = "Copy code", 2000)
  })
  tools.append(language, copy)
  pre.replaceWith(example)
  pre.tabIndex = 0
  example.append(tools, pre)
}

function addPlayback(image: HTMLImageElement, label: HTMLElement) {
  if (!image.src) return
  const source = new URL(image.src)
  if (source.origin !== location.origin || !/\.gif$/i.test(source.pathname)) return
  if (!image.complete) {
    image.addEventListener("load", () => addPlayback(image, label), { once: true })
    return
  }
  if (!image.naturalWidth) return
  const toggle = document.createElement("button")
  toggle.type = "button"
  const original = image.srcset
  const motion = matchMedia("(prefers-reduced-motion: reduce)")
  let paused = motion.matches
  function display() {
    if (paused) {
      const frame = document.createElement("canvas")
      frame.width = image.naturalWidth
      frame.height = image.naturalHeight
      const context = frame.getContext("2d")
      if (!context) return
      context.drawImage(image, 0, 0)
      image.srcset = frame.toDataURL()
    } else {
      image.srcset = original
    }
    toggle.textContent = paused ? "Play" : "Pause"
    toggle.setAttribute("aria-label", `${toggle.textContent} animation`)
  }
  toggle.addEventListener("click", () => {
    paused = !paused
    display()
  })
  motion.addEventListener("change", () => {
    paused = motion.matches
    display()
  })
  display()
  label.append(toggle)
}

body.querySelectorAll("p > img:only-child").forEach((image, index) => {
  if (!(image instanceof HTMLImageElement) || image.parentElement?.textContent.trim()) return
  const caption = image.title || image.alt || `Figure ${index + 1}`
  const figure = document.createElement("figure")
  figure.className = "photo"
  const label = document.createElement("figcaption")
  const text = document.createElement("span")
  text.textContent = caption
  label.append(text)
  image.parentElement!.replaceWith(figure)
  figure.append(image, label)
  addPlayback(image, label)
  if (!dialog.showModal) return
  const zoom = document.createElement("button")
  zoom.type = "button"
  zoom.className = "enlarge"
  zoom.setAttribute("aria-label", `Enlarge ${caption}`)
  zoom.setAttribute("aria-haspopup", "dialog")
  zoom.textContent = "Enlarge"
  zoom.addEventListener("click", () => {
    const enlarged = new Image()
    enlarged.alt = image.alt
    enlarged.sizes = "max(100vw, 920px)"
    enlarged.srcset = image.srcset
    enlarged.src = image.src
    const viewport = dialog.querySelector<HTMLElement>(".zoom")!
    viewport.replaceChildren(enlarged)
    dialog.querySelector(".caption")!.textContent = caption
    dialog.showModal()
    viewport.scrollTo(0, 0)
  })
  label.append(zoom)
})
