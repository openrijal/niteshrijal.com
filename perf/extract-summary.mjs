// Extract a compact summary from raw Lighthouse JSON runs produced by measure.sh.
// Usage: node perf/extract-summary.mjs <runs-dir>
// Writes <runs-dir>/summary.json and prints a small table.
import { readdirSync, readFileSync, writeFileSync } from "node:fs"
import { join } from "node:path"

const dir = process.argv[2]
if (!dir) {
  console.error("usage: node perf/extract-summary.mjs <runs-dir>")
  process.exit(1)
}

const metricKeys = {
  "largest-contentful-paint": "LCP_ms",
  "first-contentful-paint": "FCP_ms",
  "cumulative-layout-shift": "CLS",
  "total-blocking-time": "TBT_ms",
  "speed-index": "SI_ms",
}

function median(values) {
  const s = [...values].sort((a, b) => a - b)
  return s[Math.floor(s.length / 2)]
}

const runs = []
for (const file of readdirSync(dir).filter((f) => f.endsWith(".json") && f !== "summary.json").sort()) {
  const report = JSON.parse(readFileSync(join(dir, file), "utf8"))
  const page = file.replace(/-\d+\.json$/, "")
  const a = report.audits
  const run = {
    page,
    run: Number((file.match(/-(\d+)\.json$/) || [])[1]),
    performanceScore: Math.round((report.categories.performance.score ?? 0) * 100),
    lighthouseVersion: report.lighthouseVersion,
  }
  for (const [audit, key] of Object.entries(metricKeys)) {
    run[key] = a[audit].numericValue
  }
  // Byte counts from the resource-summary audit's transferSize column
  // (network requests aggregated by resource type, as transferred).
  for (const item of a["resource-summary"].details.items) {
    if (item.resourceType === "script") run.JS_bytes = item.transferSize
    if (item.resourceType === "stylesheet") run.CSS_bytes = item.transferSize
    if (item.resourceType === "image") run.IMG_bytes = item.transferSize
    if (item.resourceType === "total") run.TOTAL_bytes = item.transferSize
  }
  runs.push(run)
}

const pages = [...new Set(runs.map((r) => r.page))]
const summary = { runs, medians: {} }
for (const page of pages) {
  const pageRuns = runs.filter((r) => r.page === page)
  summary.medians[page] = { runCount: pageRuns.length }
  for (const key of [...Object.values(metricKeys), "JS_bytes", "CSS_bytes", "IMG_bytes", "TOTAL_bytes"]) {
    summary.medians[page][key] = median(pageRuns.map((r) => r[key]))
  }
  summary.medians[page].performanceScore = median(pageRuns.map((r) => r.performanceScore))
}

writeFileSync(join(dir, "summary.json"), JSON.stringify(summary, null, 2))

for (const page of pages) {
  const m = summary.medians[page]
  console.log(
    `${page}: score=${m.performanceScore} LCP=${(m.LCP_ms / 1000).toFixed(2)}s FCP=${(m.FCP_ms / 1000).toFixed(2)}s SI=${(m.SI_ms / 1000).toFixed(2)}s CLS=${m.CLS} TBT=${m.TBT_ms.toFixed(0)}ms JS=${(m.JS_bytes / 1024).toFixed(0)}KB CSS=${(m.CSS_bytes / 1024).toFixed(0)}KB IMG=${(m.IMG_bytes / 1048576).toFixed(2)}MB (${m.runCount} runs)`,
  )
}
