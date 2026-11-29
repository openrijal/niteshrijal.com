import { defineConfig } from "astro/config"
import mdx from "@astrojs/mdx"
import solidJs from "@astrojs/solid-js"
import tailwindcss from "@tailwindcss/vite"

// https://astro.build/config
export default defineConfig({
  site: "https://niteshrijal.com",
  integrations: [mdx(), solidJs()],
  // Responsive images: markdown images get automatic srcset + dimensions,
  // so browsers download ~700px files instead of ~1920px originals.
  image: {
    layout: "constrained",
    responsiveStyles: true,
    breakpoints: [420, 640, 750, 828, 1080, 1280, 1668, 2048],
  },
  vite: {
    plugins: [tailwindcss()],
  },
})
