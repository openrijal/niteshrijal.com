import type { CollectionEntry } from "astro:content"

// @spec specs/journal-projects.md#public-index
export const groups = [
  "Parents in Tech", "Personal tools", "Pasa", "Community", "Experiments", "More I’ve built",
] as const

type Action = { label: string; href: string }
type Category = { id: string; kind: string; group: typeof groups[number] }
export type Project = Category & {
  title: string
  summary: string
  tags: string[]
  href: string
  actions: Action[]
}

// @spec JRN-008
export function hasProjectPage({ id, href }: Project) {
  return href === `/projects/${id}/`
}

type LinkProject = Category & {
  title: string
  summary: string
  tags: string[]
  href?: string
  actions: [Action, ...Action[]]
}
type MarkdownProject = Category & { label: string; article?: Action }

export const familyPosts = {
  factory: "/blog/cloudflare-adlc-balakatha-workflow-factory/",
  narration: "/blog/balakatha-multi-agent-workflows/",
  origin: "/blog/introducing-parents-in-tech/",
}
export const bookshelf = "/projects/parents-in-tech/#balakatha"
export const parentsGitHub = "https://github.com/parents-in-tech"
export const pasaGitHub = "https://github.com/worldofpasa"

const source = (repo: string, label = "View source"): Action => ({
  label, href: `https://github.com/${repo}`,
})

const curated: (LinkProject | MarkdownProject)[] = [
  {
    id: "balakatha", group: "Parents in Tech", kind: "Parents in Tech · Story library",
    title: "Balakatha",
    summary: "Illustrated stories from Hindu mythology for kids, in English, Nepali, Hindi and Telugu.",
    tags: ["For families", "children", "Cloudflare", "नेपाली", "हिन्दी", "తెలుగు", "story"],
    href: bookshelf,
    actions: [
      { label: "Read a story", href: "https://balakatha.app/stories/garuda-and-the-long-flight" },
      { label: "How I built it", href: familyPosts.narration },
    ],
  },
  {
    id: "crafty-hands", group: "Parents in Tech", kind: "Parents in Tech",
    title: "Crafty Hands",
    summary: "Animated paper crafts with folding guides and step-by-step instructions.",
    tags: ["For families", "children", "origami"],
    actions: [{ label: "Try a craft", href: "https://craftyhands.app/" }],
  },
  {
    id: "helloguru", group: "Parents in Tech", kind: "Parents in Tech · In development",
    title: "HelloGuru",
    summary: "Trace Nepali letters and numbers, one stroke at a time.",
    tags: ["For families", "children", "Devanagari", "अक्षर", "नेपाली"],
    actions: [{ label: "Try the preview", href: "https://helloguru.app/" }],
  },
  {
    id: "parents-in-tech", group: "Parents in Tech", kind: "Community I started",
    label: "See the projects", article: { label: "Why I started it", href: familyPosts.origin },
  },
  {
    id: "llmusage", group: "Personal tools", kind: "Rust CLI",
    label: "View source", article: { label: "Walkthrough", href: "/blog/introducing-llmusage/" },
  },
  {
    id: "google-subs-untangled", group: "Personal tools", kind: "Interactive calculator",
    title: "Google Subscriptions, Untangled",
    summary: "Seven questions to spot overlapping plans and compare bundles.",
    tags: ["products", "pricing", "cost", "subscriptions"],
    actions: [
      { label: "Try the calculator", href: "https://openrijal.github.io/google-subs-untangled/" },
      source("openrijal/google-subs-untangled"),
    ],
  },
  {
    id: "skills", group: "Personal tools", kind: "Open source",
    title: "Agent skills",
    summary: "Reusable tools for daily notes, a personal wiki and a shared engineering vocabulary.",
    tags: ["developer tools", "AI", "agents", "workflow"],
    actions: [
      source("openrijal/skills", "Browse the skills"),
      { label: "Read my workflow", href: "/blog/coding-workflow/" },
    ],
  },
  {
    id: "specpasa", group: "Pasa", kind: "World of Pasa · Product planning",
    title: "SpecPasa",
    summary: "A self-hosted space where product, design and engineering can write and review the same specification.",
    tags: ["Markdown", "Git", "collaboration", "PRD", "specs"],
    href: "/projects/specpasa/",
    actions: [
      source("worldofpasa/specpasa", "Read the source"),
      { label: "Read the essay", href: "/blog/why-spec-generation-must-be-collaborative/" },
    ],
  },
  {
    id: "printpasa", group: "Pasa", kind: "World of Pasa · Creative tools",
    title: "PrintPasa",
    summary: "A self-hosted workflow for turning a design idea into print-ready T-shirt artwork.",
    tags: ["design", "print"],
    actions: [source("worldofpasa/printpasa", "View on GitHub")],
  },
  {
    id: "traderpasa", group: "Pasa", kind: "World of Pasa · Trading strategies",
    title: "TraderPasa",
    summary: "A self-hosted workspace for developing and testing trading strategies.",
    tags: ["automation"],
    actions: [source("worldofpasa/traderpasa", "View on GitHub")],
  },
  {
    id: "cravecheck", group: "More I’ve built", kind: "Food & family",
    title: "CraveCheck",
    summary: "A way to share pregnancy cravings with a partner, from the first idea to “I’m getting it.”",
    tags: ["crave check", "cravings", "pregnancy"],
    actions: [{ label: "Open CraveCheck", href: "https://cravecheck.app/" }],
  },
  {
    id: "33koti", group: "More I’ve built", kind: "Culture & learning",
    title: "33Koti",
    summary: "Follow the people, places and passages that connect the stories of Sanatan Dharma.",
    tags: ["33 Koti", "Hindu", "Veda", "Ramayana", "Mahabharata", "धर्म"],
    actions: [{ label: "Explore 33Koti", href: "https://33koti.app/" }],
  },
  {
    id: "deal-check", group: "Experiments", kind: "Document review demo",
    title: "Deal Check",
    summary: "Where do the figures in a property’s rent roll, income statement and offering document disagree?",
    tags: ["real estate", "data integrity"],
    actions: [source("openrijal/cre-demo-dealcheck", "Explore the demo code")],
  },
  {
    id: "balancepal", group: "Personal tools", kind: "Group expenses",
    title: "Balance Pal",
    summary: "A shared view of who paid, what a group spent and who owes whom.",
    tags: ["balancepal", "bills", "expenses"],
    actions: [source("openrijal/balancepal")],
  },
  {
    id: "traktdb", group: "Personal tools", kind: "Media tracker",
    title: "TracktDB",
    summary: "Keep track of films, shows and the episode you left off on.",
    tags: ["TraktDB", "movies", "TV"],
    actions: [source("openrijal/traktdb")],
  },
  {
    id: "deckdeck", group: "Personal tools", kind: "Presentation toolkit",
    title: "deckdeck",
    summary: "Reusable Astro layouts for slide decks written in Markdown.",
    tags: ["developer tools", "slides"],
    actions: [source("openrijal/deckdeck")],
  },
  {
    id: "astro-drizzle-betterauth", group: "Personal tools", kind: "Starter project",
    title: "Astro starter",
    summary: "An Astro project with Drizzle, SQLite and email sign-in through Better Auth.",
    tags: ["developer tools", "BetterAuth"],
    actions: [source("openrijal/astro-drizzle-betterauth")],
  },
  {
    id: "nosk", group: "Community", kind: "Founder",
    title: "Nepal Open Source Klub",
    summary: "I founded NOSK as a student so the next class could study our code, change it and share what they built.",
    tags: ["NOSK", "teaching", "Git", "workshop"],
    href: "/story/",
    actions: [
      { label: "Visit NOSK", href: "https://nosk.org.np/" },
      source("openrijal/noskgitlab", "2014 Git workshop"),
    ],
  },
  {
    id: "ncit", group: "Community", kind: "Teaching archive",
    title: "NCIT teaching materials",
    summary: "C programming assignments, labs and past questions, plus web technology lessons for students in Nepal.",
    tags: ["education", "college"],
    actions: [
      source("openrijal/ncit-c-programming", "C course"),
      source("openrijal/ncit-web-technology", "Web technology"),
    ],
  },
  { id: "nepalmap", group: "Community", kind: "Civic data archive", label: "Browse the code" },
  { id: "edusanjal", group: "Community", kind: "Education", label: "Visit Edusanjal" },
  { id: "entreprenaari", group: "Community", kind: "Marketplace", label: "Visit Entreprenaari" },
  {
    id: "insure-ai", group: "Experiments", kind: "Prototype",
    title: "Insurance Agent AI",
    summary: "A Python experiment with navigating insurance websites and comparing quotes.",
    tags: ["agents"],
    actions: [source("openrijal/insure-ai")],
  },
  {
    id: "couchwatch", group: "Experiments", kind: "Archive · 2020",
    title: "CouchWatch",
    summary: "An earlier experiment with movie and TV show data, built with FastAPI.",
    tags: ["movies", "Python"],
    actions: [source("openrijal/couchwatch")],
  },
  {
    id: "showtimebotnepal", group: "Experiments", kind: "Archive · 2017",
    title: "Showtime Bot Nepal",
    summary: "A bot for looking up movie times at QFX cinemas in Nepal.",
    tags: ["chatbot", "movies"],
    actions: [source("openrijal/showtimebotnepal")],
  },
]

type Entry = Pick<CollectionEntry<"projects">, "id" | "data">

export function catalogue(entries: Entry[], posts: Set<string>): Project[] {
  const published = new Map(entries.filter(({ data }) => !data.draft).map(entry => [entry.id, entry.data]))
  const hasShelf = published.has("parents-in-tech")
  const projects: Project[] = []
  const available = (action: Action) => !action.href.startsWith("/blog/") || posts.has(action.href)

  function addPage({ id, group, kind, label, article }: MarkdownProject) {
    const data = published.get(id)
    if (!data) return
    const { title, summary, tags, demoUrl, repoUrl, aboutUrl } = data
    const actions: Action[] = []
    if (demoUrl) actions.push({ label, href: demoUrl })
    if (repoUrl) actions.push({ label: demoUrl ? "View source" : label, href: repoUrl })
    if (aboutUrl) actions.push({ label: "Learn more", href: aboutUrl })
    if (article && available(article)) actions.push(article)
    projects.push({ id, title, summary, tags, group, kind, href: `/projects/${id}/`, actions })
    published.delete(id)
  }

  for (const item of curated) {
    if ("label" in item) {
      addPage(item)
    } else {
      const { href, actions } = item
      const needsFallback = href === bookshelf && !hasShelf
      projects.push({
        ...item,
        href: needsFallback ? actions[0].href : href ?? actions[0].href,
        actions: actions.filter(available),
      })
    }
  }
  for (const id of published.keys()) {
    addPage({ id, group: "More I’ve built", kind: "Project", label: "Visit project" })
  }
  return projects
}
