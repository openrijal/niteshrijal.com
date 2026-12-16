"""Exercise native article media loading against a production preview."""

import os
import unittest

from playwright.sync_api import expect, sync_playwright

ORIGIN = os.environ.get("JOURNAL_URL", "http://127.0.0.1:4351")
GIF = "/images/antigravity/artifact_inline_comment.gif"


# @spec WRITING-004
class ArticleMedia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = getattr(cls.playwright, os.getenv("JOURNAL_BROWSER", "chromium")).launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def page(self, **options):
        options.setdefault("viewport", {"width": 1440, "height": 900})
        page = self.browser.new_page(**options)
        self.addCleanup(page.close)
        return page

    def test_defer_animation_and_reserve_its_height(self):
        page = self.page()
        requests = []
        page.on("request", lambda request: requests.append(request.url))
        page.goto(ORIGIN + "/blog/antigravity/")
        image = page.locator(f'.photo img[src="{GIF}"]')
        expect(image).to_be_attached()
        self.assertNotIn(ORIGIN + GIF, requests, "animation downloaded before scrolling")
        height = image.bounding_box()["height"]
        image.scroll_into_view_if_needed()
        expect(image).to_have_js_property("naturalWidth", 404)
        self.assertIn(ORIGIN + GIF, requests)
        self.assertAlmostEqual(height, image.bounding_box()["height"], delta=1)

    def test_scriptless_phone_loads_each_image_once(self):
        page = self.page(viewport={"width": 390, "height": 844},
                         device_scale_factor=3, java_script_enabled=False)
        requests = []
        page.on("request", lambda req: requests.append(req.url))
        page.goto(ORIGIN + "/blog/antigravity/")
        images = page.evaluate("""() => Array.from(document.querySelectorAll('[data-reader] img'),
          img => ({ width: img.naturalWidth, src: img.src, srcset: img.srcset }))""")
        self.assertIn(ORIGIN + GIF, [image["src"] for image in images])
        for image in images:
            self.assertGreater(image["width"], 0)
            if image["srcset"]:
                candidates = {ORIGIN + entry.split()[0] for entry in image["srcset"].split(",")}
                self.assertEqual(sum(url in candidates for url in requests), 1, "redundant screenshot requests")

    def test_enlarge_during_slow_load_respects_reduced_motion(self):
        page = self.page(reduced_motion="reduce")
        pending = []
        page.route("**" + GIF, lambda route: pending.append(route))
        page.goto(ORIGIN + "/blog/antigravity/", wait_until="domcontentloaded")
        zoom = page.get_by_role("button", name="Enlarge Inline Comment example")
        zoom.scroll_into_view_if_needed()
        zoom.press("Enter")
        dialog = page.get_by_role("dialog")
        expect(dialog).to_be_visible()
        self.assertTrue(pending)
        expect(dialog.locator("img")).to_have_css("opacity", "0")
        for route in pending:
            route.continue_()
        image = page.locator(f'.photo img[src="{GIF}"]')
        expect(image).to_have_js_property("complete", True)
        enlarged = dialog.get_by_role("img", name="Inline Comment")
        expect(enlarged, "zoom remained hidden after GIF load").to_have_css("opacity", "1")
        expect(enlarged).to_have_js_property("complete", True)
        frame = image.evaluate("img => img.currentSrc")
        self.assertTrue(frame.startswith("data:image/png"))
        self.assertTrue(enlarged.evaluate("img => img.currentSrc") == frame, "zoom did not pause")
        page.keyboard.press("Escape")
        expect(zoom).to_be_focused()
        page.keyboard.press("Shift+Tab")
        expect(page.get_by_role("button", name="Play animation")).to_be_focused()

    def test_inline_and_enlarged_use_different_candidates(self):
        page = self.page()
        page.goto(ORIGIN + "/blog/ai-design-process-over-output/")
        image = page.locator(".photo img").first
        image.scroll_into_view_if_needed()
        inline = candidate_width(image)
        self.assertGreaterEqual(inline, image.bounding_box()["width"])
        self.assertLess(inline, 1000, "inline image used a viewport-sized candidate")
        page.locator(".photo .enlarge").first.press("Enter")
        self.assertGreaterEqual(candidate_width(page.locator("dialog img")), 1440)


def candidate_width(image):
    expect(image).to_have_js_property("complete", True)
    return image.evaluate("""async img => {
        await img.decode()
        const match = img.srcset.split(", ").find(entry =>
            new URL(entry.split(" ")[0], location.href).href === img.currentSrc)
        return parseInt(match.split(" ")[1])
    }""")


if __name__ == "__main__":
    unittest.main()
