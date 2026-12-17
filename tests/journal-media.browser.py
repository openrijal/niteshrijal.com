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

    def open_with_detail_stalled(self):
        page = self.page(viewport={"width": 1280, "height": 920}, device_scale_factor=2)
        page.goto(ORIGIN + "/blog/ai-design-process-over-output/")
        inline = page.locator(".photo img").first
        inline.scroll_into_view_if_needed()
        expect(inline).to_have_js_property("complete", True)
        preview, original = inline.evaluate("img => [img.currentSrc, img.src]")
        self.assertNotEqual(preview, original)
        pending = []
        page.route(original, lambda route: pending.append(route))
        opener = page.locator(".photo .enlarge").first
        with page.expect_request(original):
            opener.press("Enter")
        dialog = page.get_by_role("dialog")
        image = dialog.get_by_role("img", name="Antigravity Design")
        expect(image, "missing inline preview during zoom").to_have_js_property("currentSrc", preview)
        self.assertTrue(pending)
        return page, pending

    def test_zoom_keeps_the_inline_image_until_full_detail_is_available(self):
        page, pending = self.open_with_detail_stalled()
        opener = page.locator(".photo .enlarge").first
        dialog = page.get_by_role("dialog")
        image = dialog.get_by_role("img", name="Antigravity Design")
        preview = image.evaluate("img => img.currentSrc")
        original = pending[0].request.url
        height = image.bounding_box()["height"]
        with page.expect_event("requestfailed", lambda req: req.url == original):
            pending.pop().abort()
        expect(image).to_have_js_property("currentSrc", preview)
        self.assertGreater(image.evaluate("img => img.naturalWidth"), 0)
        page.keyboard.press("Escape")
        expect(opener).to_be_focused()
        with page.expect_request(original):
            opener.press("Enter")
        expect(image).to_have_js_property("currentSrc", preview)
        dialog.locator(".zoom").evaluate("el => el.scrollTop = 300")
        pending.pop().continue_()
        expect(image).to_have_js_property("currentSrc", original)
        expect(image).to_have_js_property("complete", True)
        self.assertAlmostEqual(height, image.bounding_box()["height"], delta=1)
        self.assertEqual(dialog.locator(".zoom").evaluate("el => el.scrollTop"), 300)

    def test_close_drops_pending_detail_without_disturbing_the_next_zoom(self):
        page, pending = self.open_with_detail_stalled()
        openers = page.locator(".photo .enlarge")
        page.keyboard.press("Escape")
        expect(openers.first).to_be_focused()
        expect(page.locator("dialog img"), "closed dialog retained its image").to_have_count(0)
        second = page.locator(".photo img").nth(1)
        alt = second.get_attribute("alt")
        openers.nth(1).press("Enter")
        dialog = page.get_by_role("dialog")
        close = dialog.get_by_role("button", name="Close")
        expect(close).to_be_focused()
        pending.pop().continue_()
        image = dialog.locator("img[srcset]")
        expect(image).to_have_js_property("complete", True)
        expect(image).to_have_attribute("alt", alt)
        expect(close).to_be_focused()
        page.keyboard.press("Escape")
        expect(openers.nth(1)).to_be_focused()

    def test_resize_can_reselect_detail_during_load(self):
        page, pending = self.open_with_detail_stalled()
        page.set_viewport_size({"width": 390, "height": 720})
        page.evaluate("new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
        pending.pop().continue_()
        detail = page.locator("dialog img[srcset]")
        expect(detail, "zoom stayed on preview after resize").to_be_visible()
        self.assertGreaterEqual(candidate_width(detail), 920 * 2)

    def test_inline_and_enlarged_use_different_candidates(self):
        page = self.page()
        page.goto(ORIGIN + "/blog/ai-design-process-over-output/")
        image = page.locator(".photo img").first
        image.scroll_into_view_if_needed()
        inline = candidate_width(image)
        self.assertGreaterEqual(inline, image.bounding_box()["width"])
        self.assertLess(inline, 1000, "inline image used a viewport-sized candidate")
        page.locator(".photo .enlarge").first.press("Enter")
        self.assertGreaterEqual(candidate_width(page.locator("dialog img[srcset]")), 1440)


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
