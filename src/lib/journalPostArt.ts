export const birthday = "why-my-birthday-is-my-own-personal-floating-holiday"
export const topics = ["Engineering", "AI systems", "Tools", "Life & community"] as const
type Topic = typeof topics[number]

const edition = {
  "coding-workflow": ["Engineering", "layers", "The rules behind my coding workflow"],
  "i-have-four-assistants-now": ["AI systems", "assistants", "Four AI assistants. Which one do I use?"],
  "cloudflare-adlc-balakatha-workflow-factory": ["AI systems", "hanuman", "Inside Balakatha’s story factory"],
  "handing-both-of-them-the-same-work": ["AI systems", "pair", "I gave two assistants the same work"],
  "so-for-300-a-month": ["AI systems", "coins", "What $300 buys on SuperGrok Heavy"],
  "balakatha-multi-agent-workflows": ["AI systems", "garuda", "How a Balakatha story goes live"],
  "why-spec-generation-must-be-collaborative": ["Engineering", "specpasa", "Who gets to write the spec?"],
  "ai-design-process-over-output": ["Engineering", "design", "What an AI design contest taught me"],
  "introducing-llmusage": ["Tools", "terminal", "What did my AI tools cost this week?"],
  "spec-driven-development-with-speckit": ["Engineering", "checklist", "Writing software with Spec Kit"],
  antigravity: ["Tools", "editor", "Inside Google Antigravity"],
  "pitfalls-deadline-resume-driven-development": ["Engineering", "calendar", "The trouble with deadline-driven development"],
  [birthday]: ["Life & community", "moon", "My birthday follows the moon"],
  "google-ai-coding-tools-confusion": ["Tools", "editor", "Making sense of Google’s AI coding tools"],
  "introducing-parents-in-tech": ["Life & community", "shelf", "Why I started Parents in Tech"],
  "bye-idx-hello-firebase-studio": ["Tools", "editor", "From Project IDX to Firebase Studio"],
  "realistic-image-generation-with-lora": ["AI systems", "photo", "Training a LoRA for realistic images"],
  "opensource-and-innersource": ["Life & community", "branches", "Open source, innersource and fair source"],
  "hello-idx": ["Tools", "editor", "Hello, Project IDX"],
} as const satisfies Record<string, readonly [Topic, string, string]>

type Cover = typeof edition[keyof typeof edition][1] | "worker"
type Treatment = readonly [topic: Topic, cover: Cover, headline: string]
const treatments = new Map<string, Treatment>(Object.entries(edition))
const productImages: Partial<Record<Cover, string>> = {
  hanuman: "/images/journal/hanuman-finds-sita.webp",
  garuda: "/images/journal/garuda-and-the-long-flight.webp",
  specpasa: "/images/journal/specpasa-light.webp",
}

function automatic(title: string, tags: string[]): Treatment {
  const has = (...terms: string[]) => tags.some((tag) => terms.includes(tag.toLowerCase()))
  const ai = has("ai", "agents", "llm", "genai")
  if (has("workers", "cloudflare")) return [ai ? "AI systems" : "Engineering", "worker", title]
  if (has("community", "nepal", "culture", "family", "parenting", "life")) return ["Life & community", "branches", title]
  if (has("cli", "ide", "developer-tools", "tools")) return ["Tools", "terminal", title]
  if (ai) return ["AI systems", "assistants", title]
  return ["Engineering", "layers", title]
}

// @spec WRITING-006
export function postArt(id: string, title: string, tags: string[]) {
  const [group, cover, headline] = treatments.get(id) ?? automatic(title, tags)
  return { group, cover, headline, image: productImages[cover] }
}
