"""Run against a production preview with Python Playwright and Chromium."""
import re
import sys
import unittest

from playwright.sync_api import expect, sync_playwright


ORIGIN = sys.argv.pop(1).rstrip("/")
MOON = "/blog/why-my-birthday-is-my-own-personal-floating-holiday/"


class Writing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()
        expect.set_options(timeout=2500)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def visit(self, path, **options):
        page = self.browser.new_page(**options)
        self.addCleanup(page.close)
        page.set_default_timeout(2500)
        self.assertEqual(page.goto(ORIGIN + path).status, 200)
        return page

    # @spec WRITING-001
    def test_home_pin_and_three_latest_links(self):
        page = self.visit("/", java_script_enabled=False)
        section = page.get_by_role("region", name="From the blog")
        expect(section).to_be_visible()
        links = section.locator('a[href^="/blog/"]:not([href="/blog/"])')
        latest = self.visit("/blog/", java_script_enabled=False).get_by_role("region", name="Blog posts")
        hrefs = latest.locator("a").evaluate_all("nodes => nodes.map(a => a.pathname)")
        expected = ([MOON] if MOON in hrefs else []) + [url for url in hrefs if url != MOON][:3]
        self.assertEqual(links.evaluate_all("nodes => nodes.map(a => a.pathname)"), expected)

    # @spec WRITING-002
    def test_tapping_the_search_icon_focuses_the_input(self):
        page = self.visit("/blog/", viewport={"width": 390, "height": 844}, has_touch=True)
        icon = page.get_by_role("search", name="Find articles").locator("svg").bounding_box()
        page.touchscreen.tap(icon["x"] + icon["width"] / 2, icon["y"] + icon["height"] / 2)
        search = page.get_by_role("searchbox")
        expect(search).to_be_focused()
        self.assertGreaterEqual(search.bounding_box()["height"], 44)

    # @spec WRITING-002
    def test_keyboard_search_and_back(self):
        page = self.visit("/blog/", reduced_motion="reduce")
        posts = page.get_by_role("region", name="Blog posts")
        expect(page.get_by_role("button", name="Grid", exact=True)).to_have_attribute("aria-pressed", "true")
        page.get_by_role("button", name="List", exact=True).press("Space")
        expect(posts.get_by_role("heading", name="2026")).to_be_visible()
        page.get_by_role("button", name="Tools", exact=True).press("Enter")
        search = page.get_by_role("searchbox")
        search.fill("Kojagrat Poornima")
        expect(page.get_by_text("No matches", exact=True)).to_be_visible()
        page.get_by_role("button", name="Clear search and filters").press("Enter")
        expect(search).to_be_focused()
        expect(search).to_have_value("")
        page.get_by_role("button", name="Tools", exact=True).press("Enter")
        search.fill("sync --provider claude_code")
        expect(posts.locator("a:visible")).to_have_count(1)
        hit = posts.locator("a:visible")
        expect(hit.locator("mark").first).to_be_visible()
        hit.press("Enter")
        expect(page).to_have_url(ORIGIN + "/blog/introducing-llmusage/")
        page.go_back()
        expect(search).to_have_value("sync --provider claude_code")
        expect(page.get_by_role("button", name="List", exact=True)).to_have_attribute("aria-pressed", "true")
        expect(page.get_by_role("button", name="Tools", exact=True)).to_have_attribute("aria-pressed", "true")
        expect(posts.locator("a:visible")).to_have_count(1)

    # @spec WRITING-002
    def test_repeated_back_restores_the_activated_result(self):
        page = self.visit("/blog/?view=list&q=ai", viewport={"width": 390, "height": 720}, reduced_motion="reduce")
        posts = page.get_by_role("region", name="Blog posts")
        expect(posts.locator("mark").first).to_be_visible()
        page.evaluate("document.fonts.ready")
        last = posts.locator("a:visible").last
        last.focus()
        target = last.get_attribute("href")
        offset = page.evaluate("scrollY")
        last.press("Enter")
        page.wait_for_url(ORIGIN + target)
        result = posts.locator(f'a[href="{target}"]')
        for visit in range(2):
            if visit:
                page.go_forward()
                expect(page).to_have_url(ORIGIN + target)
            page.go_back()
            expect(result).to_be_focused()
            page.wait_for_function("before => Math.abs(scrollY - before) < 5", arg=offset)

        page.get_by_role("button", name="Grid", exact=True).click()
        page.get_by_role("banner").get_by_role("link", name="Career").click()
        page.go_back()
        expect(posts.locator("mark").first).to_be_visible()
        expect(result).not_to_be_focused()

    # @spec WRITING-002
    def test_delayed_results_respect_new_keyboard_focus(self):
        page = self.visit("/blog/?q=Kojagrat")
        result = page.locator(f'a[href="{MOON}"]')
        expect(result.locator("mark").first).to_be_visible()
        result.press("Enter")
        page.wait_for_url(ORIGIN + MOON)
        pending = []
        page.route("**/blog-index.json", lambda route: pending.append(route))
        page.go_back()
        search = page.get_by_role("searchbox")
        search.focus()
        self.assertEqual(len(pending), 1)
        pending[0].continue_()
        expect(result.locator("mark").first).to_be_visible()
        expect(search).to_be_focused()

    # @spec WRITING-003
    def test_no_eager_body_request_and_recovery(self):
        page = self.visit("/blog/")
        expect(page.get_by_role("searchbox")).to_be_visible()
        self.assertFalse(page.evaluate("performance.getEntriesByType('resource').some(e => e.name.includes('/blog-index.json'))"))
        page.route("**/blog-index.json", lambda route: route.abort(), times=1)
        page.get_by_role("searchbox").fill("llmusage")
        retry = page.get_by_role("button", name="Retry full-text search")
        expect(retry).to_be_visible()
        expect(page.locator('a[href="/blog/introducing-llmusage/"]')).to_be_visible()
        retry.press("Enter")
        expect(retry).to_be_hidden()
        page.get_by_role("searchbox").fill("Kojagrat")
        expect(page.locator(f'a[href="{MOON}"] mark').first).to_have_text(re.compile("Kojagrat", re.I))

    # @spec WRITING-003
    def test_incomplete_index_keeps_static_results_and_offers_retry(self):
        page = self.visit("/blog/")
        page.route("**/blog-index.json", lambda route: route.fulfill(json=[{"id": "old-entry"}]))
        page.get_by_role("searchbox").fill("llmusage")
        expect(page.get_by_role("button", name="Retry full-text search")).to_be_visible()
        expect(page.locator('a[href="/blog/introducing-llmusage/"]')).to_be_visible()

    # @spec WRITING-004
    def test_reader_copy_zoom_and_sections(self):
        page = self.visit("/blog/introducing-llmusage/", viewport={"width": 390, "height": 844})
        page.context.grant_permissions(["clipboard-read", "clipboard-write"])
        toc = page.locator("summary").filter(has_text="In this article")
        expect(toc).to_be_visible()
        self.assertGreater(toc.evaluate("el => el.closest('details').getBoundingClientRect().height"), 0)
        toc.press("Enter")
        page.locator('details a[href="#the-commands"]').press("Enter")
        expect(page).to_have_url(re.compile("#the-commands$"))
        page.get_by_role("button", name="Copy code", exact=True).first.press("Enter")
        expect(page.get_by_text("Copied", exact=True).first).to_be_visible()
        self.assertEqual(page.evaluate("navigator.clipboard.readText()"), page.locator("pre code").first.text_content())
        opener = page.get_by_role("button", name=re.compile("^Enlarge")).first
        opener.press("Enter")
        expect(page.get_by_role("dialog")).to_be_visible()
        page.keyboard.press("Escape")
        expect(page.get_by_role("dialog")).to_be_hidden()
        expect(opener).to_be_focused()
        expect(page.get_by_role("region", name=re.compile("Article table")).first).to_have_attribute("tabindex", "0")
        self.assertFalse(page.evaluate("document.documentElement.scrollWidth > innerWidth"))

    # @spec WRITING-004
    def test_clipboard_fallback_selects_the_code(self):
        page = self.visit("/blog/introducing-llmusage/")
        page.evaluate('Object.defineProperty(navigator, "clipboard", {value: undefined})')
        page.get_by_role("button", name="Copy code", exact=True).first.press("Enter")
        expect(page.get_by_text("Selected · copy manually", exact=True)).to_be_visible()
        self.assertEqual(page.evaluate("getSelection().toString()"), page.locator("pre code").first.text_content())

    # @spec WRITING-004
    def test_animation_respects_reduced_motion_and_can_be_played(self):
        page = self.visit("/blog/antigravity/", reduced_motion="reduce")
        image = page.get_by_role("img", name="Inline Comment", exact=True)
        image.scroll_into_view_if_needed()
        play = page.get_by_role("button", name="Play animation")
        expect(play).to_be_visible()
        self.assertNotIn(".gif", image.evaluate("img => img.currentSrc"))
        play.press("Enter")
        page.wait_for_function("document.querySelector('img[src$=\".gif\"]').currentSrc.endsWith('.gif')")
        page.get_by_role("button", name="Pause animation").press("Enter")
        expect(play).to_be_visible()
        self.assertNotIn(".gif", image.evaluate("img => img.currentSrc"))

    # @spec WRITING-005
    def test_publishing_controls_match_their_touch_targets(self):
        page = self.visit("/blog/cloudflare-adlc-balakatha-workflow-factory/",
                          viewport={"width": 390, "height": 844}, has_touch=True)
        for name in ("Audio ready", "Quota reached"):
            radio = page.get_by_role("radio", name=name)
            self.assertGreaterEqual(radio.bounding_box()["height"], 32)
            self.assertGreaterEqual(radio.bounding_box()["width"], 80)
            radio.tap()
            expect(radio).to_be_checked()

    # @spec WRITING-005
    def test_both_publishing_scenarios(self):
        for slug in ("balakatha-multi-agent-workflows", "cloudflare-adlc-balakatha-workflow-factory"):
            page = self.visit(f"/blog/{slug}/")
            flow = page.get_by_role("region", name=re.compile("Balakatha publishing"))
            expect(flow.get_by_text("Save progress")).to_be_visible()
            flow.get_by_text("Audio ready").click()
            expect(flow.get_by_text("All clips saved")).to_be_visible()
            expect(flow.get_by_text("Story & audio")).to_be_visible()
            expect(flow.get_by_text("Read or listen.", exact=True)).to_be_visible()
            flow.get_by_text("Quota reached").click()
            expect(flow.get_by_text("Story only")).to_be_visible()
            expect(flow.get_by_text("Read now.", exact=True)).to_be_visible()

    # @spec WRITING-006
    def test_scriptless_browsing(self):
        page = self.visit("/blog/", java_script_enabled=False)
        posts = page.get_by_role("region", name="Blog posts")
        expect(posts.locator('a[href="/blog/introducing-llmusage/"]')).to_be_visible()
        posts.locator('a[href="/blog/introducing-llmusage/"]').click()
        expect(page.locator("article pre code").first).to_be_visible()
        expect(page.get_by_role("link", name=re.compile("Back to Blog", re.I))).to_have_attribute("href", "/blog/")
        expect(page.locator('a[href="/projects/llmusage/"]').first).to_be_visible()
        page.goto(ORIGIN + "/blog/balakatha-multi-agent-workflows/")
        page.get_by_role("radio", name="Quota reached").press("ArrowRight")
        expect(page.get_by_text("Read or listen.", exact=True)).to_be_visible()


if __name__ == "__main__":
    unittest.main(verbosity=2)
