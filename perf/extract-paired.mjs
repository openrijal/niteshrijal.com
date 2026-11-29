// Summarize paired interleaved runs from measure-paired.sh.
// For each page, the LAST attempt directory is the accepted one
// (attempts are only repeated when a page median was phantom-contaminated).
// Writes perf/results-paired.json with all runs, medians, and byte counts.
import { readdirSync, readFileSync, writeFileSync } from "node:fs"
import { join } from "node:path"

const root = "perf/runs-paired"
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

function summarize(file) {
  const report = JSON.parse(readFileSync(file, "utf8"))
  const a = report.audits
  const run = { performanceScore: Math.round((report.categories.performance.score ?? 0) * 100) }
  for (const [audit, key] of Object.entries(metricKeys)) run[key] = a[audit].numericValue
  run.phantom = run.LCP_ms - run.FCP_ms >= 3000
  for (const item of a["resource-summary"].details.items) {
    if (item.resourceType === "script") run.JS_bytes = item.transferSize
    if (item.resourceType === "stylesheet") run.CSS_bytes = item.transferSize
    if (item.resourceType === "image") run.IMG_bytes = item.transferSize
    if (item.resourceType === "total") run.TOTAL_bytes = item.transferSize
  }
  return run
}

const result = { generatedAt: new Date().toISOString(), lighthouse: "13.6.0", pages: {} }
for (const phase of ["before", "after"]) {
  const dir = join(root, phase)
  for (const page of ["home", "blog-index", "long-post"]) {
    // attempt dirs are named <page>-<attemptNumber>
    const attempts = readdirSync(dir)
      .filter((d) => d.startsWith(page + "-"))
      .map((d) => ({ d, n: Number(d.slice(page.length + 1)) }))
      .sort((a, b) => b.n - a.n)
    // accepted attempt = highest attempt number present
    const accepted = attempts[0]
    const runFiles = readdirSync(join(dir, accepted.d)).filter((f) => f.endsWith(".json")).sort()
    const runs = runFiles.map((f) => summarize(join(dir, accepted.d, f)))
    result.pages[page] ??= {}
    result.pages[page][phase] = {
      acceptedAttempt: accepted.n,
      attempts: attempts.length,
      runs,
      median: {},
    }
    const m = result.pages[page][phase].median
    for (const key of [...Object.values(metricKeys), "JS_bytes", "CSS_bytes", "IMG_bytes", "TOTAL_bytes"]) {
      m[key] = median(runs.map((r) => r[key]))
    }
    m.performanceScore = median(runs.map((r) => r.performanceScore))
  }
}

writeFileSync("perf/results-paired.json", JSON.stringify(result, null, 2))

for (const [page, phases] of Object.entries(result.pages)) {
  for (const phase of ["before", "after"]) {
    const m = phases[phase].median
    console.log(
      `${page} ${phase.padEnd(6)}: score=${m.performanceScore} LCP=${(m.LCP_ms / 1000).toFixed(2)}s FCP=${(m.FCP_ms / 1000).toFixed(2)}s SI=${(m.SI_ms / 1000).toFixed(2)}s CLS=${m.CLS} TBT=${m.TBT_ms}ms JS=${(m.JS_bytes / 1024).toFixed(0)}KB CSS=${(m.CSS_bytes / 1024).toFixed(0)}KB IMG=${(m.IMG_bytes / 1048576).toFixed(2)}MB TOTAL=${(m.TOTAL_bytes / 1048576).toFixed(2)}MB`,
    )
  }
}
