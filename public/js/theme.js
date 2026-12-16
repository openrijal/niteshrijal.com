// @spec JRN-002. Apply the saved choice before the first paint and after Back.
(() => {
  const root = document.documentElement
  const system = window.matchMedia("(prefers-color-scheme: dark)")
  let choice

  function apply() {
    const dark = choice ? choice === "dark" : system.matches
    root.classList.toggle("dark", dark)
    document.getElementById("theme-switch")?.setAttribute("aria-pressed", String(dark))
  }

  function restore() {
    try {
      const value = localStorage.getItem("theme")
      choice = value === "light" || value === "dark" ? value : undefined
    } catch {
      // Storage can be denied. Keep the choice for this document.
    }
    apply()
  }

  restore()
  system.addEventListener("change", apply)
  window.addEventListener("pageshow", restore)
  window.addEventListener("storage", restore)
  document.addEventListener("DOMContentLoaded", () => {
    const toggle = document.getElementById("theme-switch")
    if (!toggle) return
    apply()
    toggle.hidden = false
    toggle.addEventListener("click", () => {
      choice = root.classList.contains("dark") ? "light" : "dark"
      apply()
      try {
        localStorage.setItem("theme", choice)
      } catch {
        // Persistence is optional.
      }
    })
  })
})()
