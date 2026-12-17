"""Validate links and publishing outputs on the built site with the standard library."""

import json
import re
import unittest
import xml.etree.ElementTree as XML
from fnmatch import fnmatchcase
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

SITE = "https://niteshrijal.com"
DIST = Path("dist")


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links = []
        self.anchors = set()
        self.headings = []
        self.meta = {}
        self.canonical = []
        self.feeds = []
        self.articles = []
        self.projects = []
        self.markup = path.read_text()
        self.feed(self.markup)

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if tag == "li" and "data-article" in attrs:
            self.articles.append(attrs["data-article"])
        if tag == "li" and "data-group" in attrs:
            self.projects.append(attrs["data-terms"].split()[0])
        if "id" in attrs:
            self.anchors.add(attrs["id"])
        if re.fullmatch("h[1-6]", tag):
            self.headings.append(int(tag[1]))
        if tag == "meta":
            self.meta[attrs.get("property", attrs.get("name"))] = attrs.get("content")
        if tag in ("a", "link") and "href" in attrs:
            self.links.append(attrs["href"])
        if tag in ("img", "script", "source") and "src" in attrs:
            self.links.append(attrs["src"])
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical.append(attrs["href"])
        if tag == "link" and attrs.get("type") == "application/rss+xml":
            self.feeds.append(attrs["href"])


def collection_paths():
    for collection in ("blog", "projects"):
        root = Path("src/content", collection)
        for source in root.rglob("*"):
            if source.suffix not in (".md", ".mdx"):
                continue
            slug = source.relative_to(root).with_suffix("").as_posix().removesuffix("/index")
            frontmatter = source.read_text().split("---", 2)[1]
            yield f"/{collection}/{slug}/", bool(re.search(r"(?mi)^draft:\s*true\b", frontmatter))


# @spec JRN-008
class Publishing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {"/" + str(p.parent.relative_to(DIST)).strip(".") + ("/" if p.parent != DIST else ""): Document(p)
                    for p in DIST.rglob("index.html")}

    def test_every_published_route_has_one_canonical_url(self):
        urls = [loc.text for loc in XML.parse(DIST / "sitemap.xml").findall(".//{*}loc")]
        self.assertCountEqual(urls, [SITE + path for path in self.docs if path != "/work/"])
        self.assertTrue({"/", "/search/", "/blog/", "/projects/", "/career/", "/story/",
                         "/legal/terms/", "/legal/privacy/", "/projects/specpasa/"} <= self.docs.keys())
        self.assertIn(f"Sitemap: {SITE}/sitemap.xml", (DIST / "robots.txt").read_text())
        for path, doc in self.docs.items():
            if path != "/work/":
                self.assertEqual(doc.canonical, [SITE + path], path)
                self.assertEqual(doc.feeds, [SITE + "/rss.xml"], path)
                self.assertEqual(doc.meta.get("og:url"), SITE + path, path)
                self.assertEqual(doc.meta.get("twitter:url"), SITE + path, path)
                image = doc.meta.get("og:image", "")
                self.assertTrue(image.startswith(SITE + "/") and (DIST / image.removeprefix(SITE + "/")).is_file(), path)
                self.assertEqual(image, doc.meta.get("twitter:image"), path)

    def test_legal_pages_have_a_navigable_outline(self):
        for path, doc in self.docs.items():
            if path.startswith("/legal/"):
                with self.subTest(path=path):
                    self.assertEqual(doc.headings[:1], [1])
                    self.assertEqual(doc.headings.count(1), 1)
                    for previous, level in zip(doc.headings, doc.headings[1:]):
                        self.assertLessEqual(level, previous + 1)

    def test_links_and_assets_resolve(self):
        for path, doc in self.docs.items():
            for href in doc.links:
                url = urlparse(urljoin(SITE + path, href))
                if url.hostname != "niteshrijal.com":
                    continue
                target = unquote(url.path)
                if (DIST / target.lstrip("/")).is_file():
                    continue
                page = target.rstrip("/") + "/"
                self.assertIn(page, self.docs.keys(), f"Broken link {path} => {href}")
                if url.fragment:
                    self.assertIn(unquote(url.fragment), self.docs[page].anchors, f"Broken anchor {path} => {href}")

    # @spec JRN-003 JRN-005 JRN-006
    def test_family_updates_link_directly_to_both_sources(self):
        for path in ("/", "/projects/parents-in-tech/", "/blog/introducing-parents-in-tech/",
                     "/blog/cloudflare-adlc-balakatha-workflow-factory/", "/blog/balakatha-multi-agent-workflows/"):
            with self.subTest(path=path):
                links = self.docs[path].links
                for post in ("7350197987383394306", "2132974102176584092"):
                    self.assertEqual(sum(post in href for href in links), 1, f"Missing or repeated update {post}")

    def test_published_collections_match_feed_and_search(self):
        paths = dict(collection_paths())
        feed = [node.text for node in XML.parse(DIST / "rss.xml").findall("./channel/item/link")]
        self.assertCountEqual(feed, [SITE + path for path, draft in paths.items() if not draft])
        articles = json.loads((DIST / "blog-index.json").read_text())
        self.assertCountEqual([row["href"] for row in articles],
                              [path for path, draft in paths.items() if path.startswith("/blog/") and not draft])
        for path, draft in paths.items():
            self.assertEqual(path in self.docs, not draft, path)
            if draft:
                for doc in self.docs.values():
                    self.assertNotIn(path, doc.markup)
            else:
                self.assertIn(path, self.docs["/search/"].links)

    # @spec JRN-004 JRN-005 JRN-008
    def test_directory_and_related_links(self):
        search = self.docs["/search/"]
        published = [path for path, draft in collection_paths() if not draft]
        self.assertCountEqual(search.articles, [p.removeprefix("/blog/").rstrip("/") for p in published if p.startswith("/blog/")])
        for path in published + ["/projects/specpasa/"]:
            if path.startswith("/projects/"):
                self.assertEqual(search.projects.count(path.removeprefix("/projects/").rstrip("/")), 1)
        self.assertIn("crafty-hands", search.projects)
        self.assertNotIn("/projects/crafty-hands/", self.docs)
        story, project = "/blog/introducing-parents-in-tech/", "/projects/parents-in-tech/"
        self.assertIn(story, self.docs[project].links)
        self.assertIn(project, self.docs[story].links)

    # @spec JRN-007 JRN-008
    def test_host_and_static_work_redirects_terminate(self):
        rules = [line.split() for line in (DIST / "_redirects").read_text().splitlines()
                 if line.strip() and not line.lstrip().startswith("#")]
        for path in ("/work", "/work/", "/career", "/career/"):
            matches = [rule for rule in rules if fnmatchcase(path, rule[0])]
            self.assertEqual(matches, [[path, "/career/", "301"]] if path.startswith("/work") else [])
        self.assertEqual(self.docs["/work/"].canonical, [SITE + "/career/"])
        self.assertNotRegex(self.docs["/career/"].markup, r'(?i)http-equiv=["\']?refresh')


if __name__ == "__main__":
    unittest.main()
