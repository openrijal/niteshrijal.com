import { defineConfig } from "astro/config"
import mdx from "@astrojs/mdx"
import solidJs from "@astrojs/solid-js"
import tailwindcss from "@tailwindcss/vite"

// @spec WRITING-004
const articleMedia = {
  name: "article-media",
  hooks: {
    "astro:config:setup"({ config }) {
      const { processor } = config.markdown
      if (processor.name !== "satteri" || !Array.isArray(processor.options.hastPlugins)) return
      const blog = new URL("content/blog/", config.srcDir)
      const plugins = processor.options.hastPlugins
      if (plugins.some(plugin => plugin.name === "reader-images")) return
      plugins.push({
        name: "reader-images",
        element: {
          filter: ["img"],
          visit(node, ctx) {
            if (!ctx.fileURL?.href.startsWith(blog.href)) return
            const { src, sizes } = node.properties
            if (typeof src !== "string") return
            if (src === "/images/antigravity/artifact_inline_comment.gif") {
              ctx.setProperty(node, "width", 404)
              ctx.setProperty(node, "height", 300)
              ctx.setProperty(node, "loading", "lazy")
            } else if (!sizes && ctx.data.astro.localImagePaths.has(decodeURI(src))) {
              // Allow for 19px gutters and a 66ch reader. The 580px height cap needs JS.
              ctx.setProperty(node, "sizes", "min(100vw - 38px, 700px)")
            }
          },
        },
      })
    },
  },
}

// https://astro.build/config
export default defineConfig({
  site: "https://niteshrijal.com",
  integrations: [articleMedia, mdx(), solidJs()],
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
