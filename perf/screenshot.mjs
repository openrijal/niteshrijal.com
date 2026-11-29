// Full-page BEFORE/AFTER screenshots at mobile (~390px) and desktop (~1280px).
// Usage: node perf/screenshot.mjs <phase> <baseUrl>
//   phase: before|after  -> writes perf/screenshots/<phase>/*.png
// Uses playwright-core with the system Chrome binary (no bundled browser).
// Waits for network idle plus a settle delay so fonts, images, and the
// entrance animations (.animate -> .show) have completed before capture.
import { chromium } from "playwright-core"

const phase = process.argv[2] ?? "before"
const baseUrl = process.argv[3] ?? "http://localhost:4321"
const outDir = new URL(`../screenshots/${phase}/`, import.meta.url).pathname

const pages = {
  home: "/",
  "blog-index": "/blog",
  "long-post": "/blog/antigravity",
}
const widths = { mobile: 390, desktop: 1280 }

const browser = await chromium.launch({
  executablePath: "/usr/bin/google-chrome",
  args: ["--no-sandbox", "--disable-dev-shm-usage", "--force-color-profile=srgb"],
})

try {
  for (const [name, path] of Object.entries(pages)) {
    for (const [label, width] of Object.entries(widths)) {
      const context = await browser.newContext({
        viewport: { width, height: width === 390 ? 844 : 800 },
        deviceScaleFactor: 1,
        colorScheme: "light",
      })
      const page = await context.newPage()
      await page.goto(baseUrl + path, { waitUntil: "networkidle", timeout: 120000 })
      // Scroll through the page so lazy-loaded images below the fold all load
      // before the full-page capture, then return to the top.
      await page.evaluate(async () => {
        await new Promise((resolve) => {
          let y = 0
          const step = () => {
            y += 600
            window.scrollTo(0, y)
            if (y < document.body.scrollHeight) {
              setTimeout(step, 100)
            } else {
              window.scrollTo(0, 0)
              setTimeout(resolve, 400)
            }
          }
          step()
        })
      })
      await page.waitForLoadState("networkidle", { timeout: 120000 }).catch(() => {})
      // Let entrance animations (staggered 150ms steps) finish.
      await page.waitForTimeout(3000)
      await page.screenshot({
        path: `${outDir}/${name}-${label}.png`,
        fullPage: true,
        animations: "disabled",
      })
      await context.close()
      console.log(`saved ${outDir}${name}-${label}.png`)
    }
  }
} finally {
  await browser.close()
}
