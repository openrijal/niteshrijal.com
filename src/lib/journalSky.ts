// @spec JRN-001. Generate the artwork at build time. The seed and drawing order
// keep the same stars, ridgelines and lit windows across themes and visits.
type Point = [number, number]
type Tower = [number, number, number, number?]

const downtown: Tower[] = [
  [840,119,32], [869,92,14], [893,78,26,6], [918,105,12], [941,116,19],
  [967,89,18], [995,88,23,7], [1020,67,24], [1046,113,15], [1063,79,20,5],
  [1086,91,23], [1117,58,25,5], [1145,82,20], [1174,69,32],
]

const rectangle = (x: number, y: number, w: number, h: number) => `M${x} ${y}h${w}v${h}h-${w}Z`

export function journalSky() {
  let seed = 3719
  const random = () => (seed = seed * 16807 % 2147483647) / 2147483647
  const integer = (max: number) => Math.floor(random() * max)

  const stars = Array.from({ length: 96 }, () => ({
    left: `${(random() * 100).toFixed(1)}%`,
    top: `${(random() * 91).toFixed(1)}%`,
    opacity: (random() * .66 + .16).toFixed(2),
    width: `${(random() * .96 + .8).toFixed(1)}px`,
    "animation-delay": `${(random() * 1.8).toFixed(1)}s`,
  }))

  function hills(points: Point[], jitter: number) {
    let path = "M0 190"
    for (let i = 1; i < points.length; i++) {
      const [x, y] = points[i - 1]
      const [endX, endY] = points[i]
      for (let n = 0; n < endX - x; n += 4) {
        const height = y + (endY - y) * n / (endX - x) + random() * jitter
        path += `L${x + n} ${Math.round(height)}`
      }
    }
    return path + `L1200 ${points[points.length - 1][1]}V190Z`
  }

  const peaks = hills([
    [0,45], [50,71], [100,34], [165,72], [202,64], [296,97], [323,84], [424,116],
    [478,103], [581,130], [702,106], [801,117], [952,81], [1000,96], [1120,92], [1200,85],
  ], 4)
  const ridge = hills([
    [0,70], [47,85], [132,64], [163,85], [187,79], [238,99], [259,85], [310,108],
    [371,88], [397,103], [417,101], [459,122], [515,119], [611,136], [708,125],
    [760,117], [833,133], [904,113], [1200,105],
  ], 3)
  const valley = hills([
    [0,98], [61,95], [113,102], [184,103], [210,111], [293,117], [346,114],
    [450,135], [498,126], [560,141], [655,146], [730,142], [820,118], [862,126], [1200,100],
  ], 2)

  function building([x, y, w, roof = 0]: Tower) {
    let warm = "", cool = ""
    for (let row = 0; row < Math.floor((158 - y) / 6); row++) {
      for (let col = 0; col < Math.floor((w - 3) / 4); col++) {
        if (random() <= .64) continue
        const window = rectangle(x + 2 + 4 * col, y + 4 + 6 * row, 1.8, 2)
        if (random() > .46) warm += window
        else cool += window
      }
    }
    return {
      wall: rectangle(x, y, w, 183 - y) + (roof ? rectangle(x + 3, y - roof, w - 6, roof) : ""),
      shadow: rectangle(x + w - 5, y, 4, 176 - y),
      warm, cool,
    }
  }
  const city = Array.from({ length: 41 }, (_, i) => building([783 + i * 11, 98 + integer(38), 9 + integer(18)]))
  const towers = downtown.map(building)
  const village = Array.from({ length: 60 }, (_, i) => {
    const x = i * 7
    const y = 112 + Math.floor(17 * Math.sin(i * .1)) + integer(16) + Math.floor(i * .3)
    return { wall: rectangle(x, y, 10 + integer(6), 30), light: random() > .4 ? rectangle(x + 1, y + 3, 3, 2) : "" }
  })
  const trees = Array.from({ length: 46 }, () => {
    const x = integer(370), h = 7 + integer(18), y = 130 + integer(14) + Math.floor(x * .05)
    return `M${x} ${y - h}l${(h / 3).toFixed(2)} ${h}h-${(h * 2 / 3).toFixed(2)}Z`
  }).join("")
  const land = hills([
    [0,118], [85,127], [118,120], [174,130], [259,146], [332,148], [387,140], [408,151],
    [529,161], [620,153], [707,156], [792,143], [877,151], [974,128], [1016,144], [1130,140], [1200,120],
  ], 3)
  const lights = Array.from({ length: 145 }, () => {
    const x = integer(1200)
    const y = Math.round(136 + (60 - Math.abs(x - 600) * .1) * .52) + integer(11)
    return { x, y, r: random() > .5 ? 1 : .8, fill: random() > .6 ? "#ffca82aa" : "#ffdc9066" }
  })
  return { stars, peaks, ridge, valley, city, towers, village, trees, land, lights }
}
