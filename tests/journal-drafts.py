"""Build real content fixtures without touching the working tree or preview."""

import json
import re
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as XML
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MOON = "blog/why-my-birthday-is-my-own-personal-floating-holiday"
FAMILY = "projects/parents-in-tech"
FAMILY_POSTS = ("blog/cloudflare-adlc-balakatha-workflow-factory", "blog/balakatha-multi-agent-workflows",
                "blog/introducing-parents-in-tech")
CLI = "projects/llmusage"
NEW = "blog/journal-fixture"
HIDDEN = "unpublished-journal-fixture"


def fixture(root, withdrawn):
    for name in ("src", "public"):
        shutil.copytree(ROOT / name, root / name)
    for name in ("astro.config.mjs", "package.json", "tsconfig.json"):
        shutil.copy(ROOT / name, root)
    # Keep Astro's cache private while using the project's pinned dependencies.
    (root / "node_modules").mkdir()
    for dep in (ROOT / "node_modules").iterdir():
        if not dep.name.startswith(".") or dep.name == ".bin":
            (root / "node_modules" / dep.name).symlink_to(dep)

    content = root / "src/content"
    for slug in withdrawn:
        path = content / slug / "index.md"
        frontmatter, body = path.read_text().split("\n---", 1)
        frontmatter = re.sub(r"(?m)^draft:.*$", "", frontmatter)
        path.write_text(frontmatter + "\ndraft: true\n---" + body)

    for collection in ("blog", "projects", "work"):
        fields = ("role: Example\ndateStart: 2001\ndateEnd: 2002" if collection == "work"
                  else "title: Example\nsummary: Example\ndate: 2001-01-01\ntags: []")
        (content / collection / f"{HIDDEN}.md").write_text(
            f"---\n{fields}\ndraft: true\n---\n{HIDDEN}\n")
    (content / f"{NEW}.mdx").write_text(
        "---\ntitle: New writing\nsummary: An example\ndate: 2099-01-01\ntags: []\n---\n"
        "A new article with **a searchable passage**.\n")


# @spec JRN-001 JRN-003 JRN-004 JRN-008 WRITING-004
class Publication(unittest.TestCase):
    # @spec JRN-004 JRN-005 JRN-008 WRITING-003
    def test_mixed_publication_and_related_links(self):
        with tempfile.TemporaryDirectory(prefix="journal-fixture-") as tmp:
            root = Path(tmp)
            story = FAMILY_POSTS[-1]
            fixture(root, (story, CLI))
            subprocess.run(["pnpm", "exec", "astro", "build", "--silent"], cwd=root, check=True)
            dist = root / "dist"
            pages = {str(p.parent.relative_to(dist)): p.read_text() for p in dist.rglob("index.html")}
            feed = [item.text for item in XML.parse(dist / "rss.xml").findall("./channel/item/link")]
            sitemap = [loc.text for loc in XML.parse(dist / "sitemap.xml").findall(".//{*}loc")]
            bodies = [row["href"] for row in json.loads((dist / "blog-index.json").read_text())]
            self.assertEqual(len(sitemap), len(set(sitemap)))
            for slug in (story, CLI, MOON, NEW, FAMILY, "projects/specpasa", "projects/crafty-hands"):
                with self.subTest(slug=slug):
                    path = f"/{slug}/"
                    url = "https://niteshrijal.com" + path
                    public = slug in (MOON, NEW, FAMILY, "projects/specpasa")
                    self.assertEqual(slug in pages, public)
                    self.assertEqual(sitemap.count(url), int(public))
                    self.assertEqual(feed.count(url), int(slug in (MOON, NEW, FAMILY)))
                    self.assertEqual(bodies.count(path), int(slug in (MOON, NEW)))
                    if public:
                        self.assertIn(f'href="{path}"', pages["search"])
                        self.assertEqual(re.findall(r'rel="canonical" href="([^"]+)"', pages[slug]), [url])
                    else:
                        self.assertFalse(any(path in html for html in pages.values()))
            self.assertIn(f'/{FAMILY_POSTS[0]}/', pages[FAMILY])
            self.assertNotIn(f'data-article="{story.split("/")[1]}"', pages["search"])
            self.assertNotIn('data-terms="llmusage ', pages["search"])
            self.assertIn('data-terms="crafty-hands ', pages["search"])

    def test_withdrawn_features_drafts_and_new_writing(self):
        with tempfile.TemporaryDirectory(prefix="journal-fixture-") as tmp:
            root = Path(tmp)
            fixture(root, (MOON, FAMILY, CLI))
            subprocess.run(["pnpm", "exec", "astro", "build", "--silent"], cwd=root, check=True)
            dist = root / "dist"
            files = {str(p.relative_to(dist)): p.read_text() for p in dist.rglob("*")
                     if p.suffix in (".html", ".xml", ".json", ".js")}
            for token in (HIDDEN, f"/{MOON}/", f"/{FAMILY}/", f"/{CLI}/"):
                with self.subTest(hidden=token):
                    self.assertEqual([p for p, data in files.items() if token in data or token in "/" + p], [])
            for name in ("index.html", "blog/index.html", "search/index.html", "sitemap.xml", "rss.xml", "blog-index.json"):
                with self.subTest(surface=name):
                    self.assertTrue(f"/{NEW}/" in files.get(name, ""), f"Missing public MDX link in {name}")
            self.assertIn("a searchable passage", files[f"{NEW}/index.html"])

    # @spec JRN-005 JRN-007 JRN-008
    def test_withdrawn_story_group_and_same_year_roles(self):
        with tempfile.TemporaryDirectory(prefix="journal-fixture-") as tmp:
            root = Path(tmp)
            fixture(root, FAMILY_POSTS)
            for i, end in enumerate((2003, 2005, "Present")):
                (root / f"src/content/work/check-{i}.md").write_text(
                    f"---\ncompany: Timeline example\nrole: Example {i}\ndateStart: 2000\ndateEnd: {end}\n---\n")
            subprocess.run(["pnpm", "exec", "astro", "build", "--silent"], cwd=root, check=True)
            dist = root / "dist"
            for path in ("index.html", "projects/index.html", f"{FAMILY}/index.html"):
                with self.subTest(surface=path):
                    html = (dist / path).read_text()
                    self.assertFalse('class="stories"' in html, "Empty family story group is still rendered")
                    self.assertIn('href="https://www.linkedin.com/posts/', html)

            career = (dist / "career/index.html").read_text()
            text = " ".join(re.sub("<[^>]+>", " ", career).split())
            self.assertRegex(text, r"Timeline example 2000 – Present .*Example 2 .*Example 1 .*Example 0")


if __name__ == "__main__":
    unittest.main()
