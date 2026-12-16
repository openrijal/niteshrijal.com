// @spec WRITING-004
const body = document.querySelector<HTMLElement>("[data-reader]")!
const dialog = document.querySelector<HTMLDialogElement>("#image-dialog")!
const viewport = dialog.querySelector<HTMLElement>(".zoom")!
let zoomed: { source: HTMLImageElement, target: HTMLImageElement } | undefined

dialog.addEventListener("close", () => {
  if (dialog.open) return // A new zoom may already be showing.
  if (zoomed && !zoomed.target.isConnected && !zoomed.target.complete) {
    // Withdraw the request for detail while the preview is still showing.
    zoomed.target.removeAttribute("src")
    zoomed.target.removeAttribute("srcset")
  }
  zoomed = undefined
  viewport.replaceChildren()
})

function syncZoom(image: HTMLImageElement) {
  if (zoomed?.source !== image) return
  zoomed.target.srcset = image.srcset
  zoomed.target.classList.toggle("loading-animation", image.classList.contains("loading-animation"))
}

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
    image.classList.add("loading-animation")
    const finish = () => {
      image.classList.remove("loading-animation")
      if (image.naturalWidth) addPlayback(image, label)
      else syncZoom(image)
    }
    image.addEventListener("load", finish, { once: true })
    image.addEventListener("error", finish, { once: true })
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
    syncZoom(image)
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
  label.insertBefore(toggle, label.querySelector(".enlarge"))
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
    for (const dimension of ["width", "height"]) {
      const value = image.getAttribute(dimension)
      if (value) enlarged.setAttribute(dimension, value)
    }
    const preview = image.complete && image.naturalWidth && image.srcset && image.hasAttribute("data-astro-image")
      ? enlarged.cloneNode() as HTMLImageElement
      : null
    if (preview) {
      preview.src = image.currentSrc
      enlarged.onload = async () => {
        try {
          await enlarged.decode()
        } catch {
          return // A resize can interrupt decoding and start another load.
        }
        enlarged.onload = null
        // A late response can only replace its own preview.
        preview.replaceWith(enlarged)
      }
    }
    enlarged.sizes = "max(100vw, 920px)"
    zoomed = { source: image, target: enlarged }
    syncZoom(image)
    enlarged.src = image.src
    viewport.replaceChildren(preview ?? enlarged)
    dialog.querySelector(".caption")!.textContent = caption
    dialog.showModal()
    viewport.scrollTo(0, 0)
  })
  label.append(zoom)
})
