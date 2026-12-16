"""Build real content fixtures without touching the working tree or preview."""

import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MOON = "blog/why-my-birthday-is-my-own-personal-floating-holiday"
FAMILY = "projects/parents-in-tech"
CLI = "projects/llmusage"
NEW = "blog/journal-fixture"
HIDDEN = "unpublished-journal-fixture"


def fixture(root):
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
    for slug in (MOON, FAMILY, CLI):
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
    def test_withdrawn_features_drafts_and_new_writing(self):
        with tempfile.TemporaryDirectory(prefix="journal-fixture-") as tmp:
            root = Path(tmp)
            fixture(root)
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


if __name__ == "__main__":
    unittest.main()
