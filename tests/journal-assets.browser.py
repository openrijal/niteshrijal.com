"""Run against pnpm preview after pnpm build."""

import os
import unittest
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("JOURNAL_URL", "http://127.0.0.1:4351")
ARTICLE = "/blog/coding-workflow/"


class SharedAssets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.driver = sync_playwright().start()
        cls.browser = getattr(cls.driver, os.getenv("JOURNAL_BROWSER", "chromium")).launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.driver.stop()

    def page(self, **options):
        context = self.browser.new_context(base_url=BASE, **options)
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(4000)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        self.addCleanup(self.assertEqual, errors, [])
        return page

    # @spec JRN-002
    def test_first_body_frame_and_restore(self):
        for system, saved, expected in [
            ("light", "dark", True), ("dark", "light", False),
            ("dark", "invalid", True), ("dark", "denied", True),
        ]:
            with self.subTest(system=system, saved=saved):
                page = self.page(color_scheme=system)
                page.add_init_script("""(() => {
                    const value = '%s'
                    if (value === 'denied') {
                        Object.defineProperty(window, 'localStorage', {get() { throw new Error('denied') }})
                    } else {
                        localStorage.setItem('theme', value)
                    }
                    const body = new MutationObserver(() => {
                        if (!document.body) return
                        body.disconnect()
                        window.beforeBodyPaint = document.documentElement.classList.contains('dark')
                    })
                    body.observe(document, {childList: true, subtree: true})
                })()""" % saved)
                page.goto("/")
                self.assertEqual(page.evaluate("window.beforeBodyPaint"), expected)
                switch = page.locator("#theme-switch")
                expect(switch).to_have_attribute("aria-pressed", str(expected).lower())
                switch.press("Space")
                expect(switch).to_have_attribute("aria-pressed", str(not expected).lower())
                if saved != "denied":
                    page.evaluate("value => localStorage.setItem('theme', value)", "dark" if expected else "light")
                page.evaluate("window.dispatchEvent(new PageTransitionEvent('pageshow', {persisted:true}))")
                restored = not expected if saved == "denied" else expected
                expect(switch).to_have_attribute("aria-pressed", str(restored).lower())

    # @spec JRN-002 JRN-006
    def test_shared_portrait_and_preferred_fonts(self):
        for width, dpr, scripts in [(390, 3, True), (1280, 1, False)]:
            with self.subTest(width=width):
                page = self.page(viewport={"width": width, "height": 844},
                                 device_scale_factor=dpr, java_script_enabled=scripts)
                paths = []
                page.on("request", lambda req: paths.append(urlsplit(req.url).path))
                page.goto(ARTICLE)
                if not scripts:
                    expect(page.locator("#theme-switch")).to_be_hidden()
                for selector, size, crop in [(".author img", 28, "17%"), (".person img", 38, "18%")]:
                    image = page.locator(selector)
                    image.scroll_into_view_if_needed()
                    if scripts:
                        expect(image).not_to_have_js_property("naturalWidth", 0)
                        image.evaluate("img => img.decode()")
                    else:
                        self.assertTrue(page.evaluate("s => document.querySelector(s).naturalWidth > 0", selector))
                    expect(image).to_have_attribute("alt", "")
                    expect(image).to_have_css("width", f"{size}px")
                    expect(image).to_have_css("height", f"{size}px")
                    expect(image).to_have_css("object-position", f"50% {crop}")
                    expect(image).to_have_css("object-fit", "cover")
                self.assertNotIn("/brand.png", paths)
                self.assertEqual(len([p for p in paths if p.startswith("/_astro/brand.")]), 1)
                self.assertNotIn("/js/theme.js", paths)
                self.assertEqual(page.evaluate("document.fonts.status"), "loaded")
                # WebKit revalidates preloads on Astro preview's no-cache responses.
                fonts = [path for path in paths if path.startswith("/fonts/")]
                self.assertEqual(set(fonts), {"/fonts/atkinson-regular.woff2", "/fonts/atkinson-bold.woff2"})
                if self.browser.browser_type.name != "webkit":
                    self.assertEqual(len(fonts), 2)


if __name__ == "__main__":
    unittest.main()
