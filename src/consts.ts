import type { Site, Page, Links, Socials } from "@types"

// Global
export const SITE: Site = {
  TITLE: "PLANET-N 🇳🇵 ✈️ 🇺🇸 👨‍💻",
  DESCRIPTION: "Nitesh Rijal, Staff Engineer and builder. Open-source tools, apps for families, and stories from Nepal to Texas.",
  AUTHOR: "Nitesh Rijal",
}

// Blog Page
export const BLOG: Page = {
  TITLE: "Blog",
  DESCRIPTION: "Notes on engineering, AI systems, tools, life and community.",
}

// Projects Page
export const PROJECTS: Page = {
  TITLE: "Projects",
  DESCRIPTION: "Projects for families, developer tools, experiments and community work.",
}

// Work Page
export const WORK: Page = {
  TITLE: "Work",
  DESCRIPTION: "Places I have worked.",
}

// Search Page
export const SEARCH: Page = {
  TITLE: "Search",
  DESCRIPTION: "Search all posts and projects by keyword.",
}

// @spec JRN-002
export const RESUME_URL = "https://drive.google.com/file/d/1-mjqEv-7mQEDvgD5j631XiAfAmseUL8c/view?usp=sharing"

export const LINKS: Links = [
  { TEXT: "Home", HREF: "/" },
  { TEXT: "Projects", HREF: "/projects/" },
  { TEXT: "Blog", HREF: "/blog/" },
  { TEXT: "Career", HREF: "/career/" },
]

// Socials
export const SOCIALS: Socials = [
  {
    NAME: "Email",
    ICON: "email",
    TEXT: "namaste@niteshrijal.com",
    HREF: "mailto:namaste@niteshrijal.com",
  },
  {
    NAME: "GitHub",
    ICON: "github",
    TEXT: "openrijal",
    HREF: "https://github.com/openrijal"
  },
  {
    NAME: "LinkedIn",
    ICON: "linkedin",
    TEXT: "openrijal",
    HREF: "https://www.linkedin.com/in/openrijal/",
  },
  {
    NAME: "X",
    ICON: "twitter-x",
    TEXT: "openrijal",
    HREF: "https://x.com/openrijal",
  },
]

