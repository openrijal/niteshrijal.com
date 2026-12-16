"""Run against a local Astro preview using the workflow-verify Playwright Python."""

import os
import re
import unittest

from playwright.sync_api import expect, sync_playwright


BASE = os.getenv("JOURNAL_BASE_URL", "http://127.0.0.1:4321").rstrip("/")
HOME = os.getenv("JOURNAL_FEATURE_ROUTE", "/")


def expect_decoded(image):
    # Firefox can reject decode() before it schedules a newly visible lazy image.
    expect(image).not_to_have_js_property("naturalWidth", 0)
    image.evaluate("img => img.decode()")


class ProjectJourneys(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = sync_playwright().start()
        cls.browser = getattr(cls.engine, os.getenv("JOURNAL_BROWSER", "chromium")).launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.engine.stop()

    def visit(self, path, *, width=390, scripts=True, touch=False):
        page = self.browser.new_page(
            viewport={"width": width, "height": 844},
            java_script_enabled=scripts,
            reduced_motion="reduce",
            has_touch=touch,
        )
        self.addCleanup(page.close)
        page.set_default_timeout(4000)
        page.goto(BASE + path)
        return page

    # @spec specs/journal-projects.md#featured-projects
    def test_blocked_module_retains_native_art_and_navigation(self):
        for block in ("module", "inline"):
            with self.subTest(block=block):
                page = self.browser.new_page(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
                self.addCleanup(page.close)

                def restrict_scripts(route):
                    response = route.fetch()
                    if block == "inline":
                        headers = {**response.headers, "content-security-policy": "script-src 'self'"}
                        route.fulfill(response=response, headers=headers)
                    else:
                        # Simulate a browser that runs classic scripts but ignores modules.
                        html = response.text().replace('type="module"', 'type="application/inert"')
                        route.fulfill(response=response, body=html)

                page.route(BASE + HOME, restrict_scripts)
                page.goto(BASE + HOME)
                strip = page.locator(".slides")
                self.assertTrue(page.evaluate("matchMedia('(scripting: enabled)').matches"))
                expect(page.locator(".controls")).to_be_hidden()
                strip.locator("a").first.focus()
                for project in ("specpasa", "cravecheck", "33koti"):
                    slide = strip.locator(f'[data-project="{project}"]')
                    for _ in range(strip.locator("a").count()):
                        page.keyboard.press("Tab")
                        if slide.locator("a:focus").count():
                            break
                    expect(slide.locator("a:focus")).to_have_count(1)
                    expect(slide.locator("img:visible").first).to_be_in_viewport(timeout=2000)
                    for image in slide.locator("img:visible").all():
                        expect_decoded(image)
                page.close()

    # @spec specs/journal-projects.md#featured-projects
    def test_only_active_art_downloads(self):
        for scheme in ("light", "dark"):
            with self.subTest(scheme=scheme):
                page = self.browser.new_page(color_scheme=scheme, viewport={"width": 390, "height": 844})
                self.addCleanup(page.close)
                requests = []
                page.on("request", lambda request: requests.append(request.url))
                page.goto(BASE + HOME, wait_until="networkidle")
                self.assertFalse(any(re.search(r"33koti|cravecheck|specpasa-", url) for url in requests),
                                 f"inactive artwork requested: {requests}")
                active = page.locator('.slide[aria-hidden=false]')
                self.assertEqual(active.locator("img").count(), 3)
                for image in active.locator("img").all():
                    expect_decoded(image)
                page.get_by_role("button", name="Show SpecPasa").click()
                editor = active.locator("img:visible")
                expect_decoded(editor)
                self.assertIn(f"specpasa-{scheme}", editor.evaluate("img => img.currentSrc"))
                other = "dark" if scheme == "light" else "light"
                self.assertFalse(any(f"specpasa-{other}" in url for url in requests))
                page.locator("#theme-switch").click()
                expect_decoded(editor)
                self.assertIn(f"specpasa-{other}", editor.evaluate("img => img.currentSrc"))
                page.locator(".pickers button").evaluate_all("p => [4, 3, 0, 4].forEach(i => p[i].click())")
                expect(active).to_have_attribute("data-project", "33koti")
                for image in active.locator("img").all():
                    expect_decoded(image)
                self.assertEqual(active.locator("img").count(), 2)
                page.get_by_role("button", name="Show CraveCheck").click()
                expect_decoded(active.locator("img"))
                page.close()

    # @spec specs/journal-projects.md#featured-projects
    def test_native_strip_art_without_scripts(self):
        page = self.browser.new_page(java_script_enabled=False, viewport={"width": 390, "height": 844})
        self.addCleanup(page.close)
        images = []
        page.on("response", lambda r: images.append(r.url) if r.ok and r.request.resource_type == "image" else None)
        page.goto(BASE + HOME, wait_until="networkidle")
        for slide in page.locator(".slide").all():
            slide.scroll_into_view_if_needed()
            if slide.get_attribute("data-project") != "llmusage":
                expect(slide.locator("img:visible").first).to_be_in_viewport()
        for art in ("chandra-and", "specpasa-light", "cravecheck", "33koti"):
            self.assertTrue(any(art in url for url in images), art)

    # @spec specs/journal-projects.md#featured-projects
    def test_manual_controls_keyboard_focus_and_stable_height(self):
        page = self.visit(HOME, width=1280)
        carousel = page.get_by_role("region", name="Featured projects")
        next_button = carousel.get_by_role("button", name="Next project")
        expect(next_button).to_be_visible()
        page.evaluate("document.fonts.ready")
        height = carousel.bounding_box()["height"]
        next_button.click()
        expect(carousel.get_by_role("heading", name="SpecPasa")).to_be_visible()
        next_button.press("End")
        expect(carousel.get_by_role("heading", name="33Koti")).to_be_visible()
        next_button.press("ArrowRight")
        expect(carousel.get_by_role("heading", name="Balakatha")).to_be_visible()
        carousel.get_by_role("button", name="Previous project").click()
        expect(carousel.get_by_role("heading", name="33Koti")).to_be_visible()
        for name in ["Balakatha", "SpecPasa", "llmusage", "CraveCheck", "33Koti"]:
            button = carousel.get_by_role("button", name=f"Show {name}")
            button.click()
            expect(button).to_have_attribute("aria-pressed", "true")
            expect(carousel.get_by_role("heading")).to_have_text(name)
            self.assertAlmostEqual(height, carousel.bounding_box()["height"], delta=1)
        button.press("Home")
        expect(carousel.get_by_role("button", name="Show Balakatha")).to_be_focused()
        self.assertEqual(carousel.evaluate("el => el.getAnimations({subtree:true}).length"), 0)

    def test_back_restores_the_featured_project(self):
        page = self.visit(HOME)
        carousel = page.get_by_role("region", name="Featured projects")
        carousel.get_by_role("button", name="Show SpecPasa").click()
        carousel.get_by_role("link", name=re.compile("Inside SpecPasa")).click()
        expect(page).to_have_url(BASE + "/projects/specpasa/")
        page.go_back()
        expect(carousel.get_by_role("heading")).to_have_text("SpecPasa")
        expect_decoded(carousel.locator("img:visible"))
        page.reload()
        expect(carousel.get_by_role("heading")).to_have_text("SpecPasa")
        expect_decoded(carousel.locator("img:visible"))

    def test_touch_swipe_on_artwork_does_not_activate_its_link(self):
        if self.browser.browser_type.name != "chromium":
            self.skipTest("Touch input uses the Chromium DevTools protocol")
        page = self.visit(HOME, touch=True)
        carousel = page.get_by_role("region", name="Featured projects")
        artwork = carousel.get_by_role("link", name=re.compile("illustrated story"))
        artwork.scroll_into_view_if_needed()
        rect = artwork.bounding_box()
        session = page.context.new_cdp_session(page)
        for kind, ratio in [("touchStart", .8), ("touchMove", .45), ("touchMove", .2), ("touchEnd", None)]:
            points = [] if ratio is None else [{
                "x": rect["x"] + rect["width"] * ratio,
                "y": rect["y"] + rect["height"] / 2,
            }]
            session.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": points})
        expect(carousel.get_by_role("heading", name="SpecPasa")).to_be_visible()
        expect(page).to_have_url(BASE + HOME)
        carousel.get_by_role("link", name=re.compile("Inside SpecPasa")).tap()
        expect(page).to_have_url(BASE + "/projects/specpasa/")

    # @spec specs/journal-projects.md#discovery
    def test_filter_clear_and_return_from_detail(self):
        page = self.visit("/projects/")
        page.get_by_role("link", name=re.compile(r"^All \d+$")).click()
        catalogue = page.get_by_role("region", name="Project catalogue")
        search = catalogue.get_by_role("searchbox")
        self.assertGreaterEqual(search.bounding_box()["height"], 40, "search field has a narrow tap target")
        catalogue.locator("label svg").click()
        expect(search).to_be_focused()
        search.fill("33 koti")
        expect(catalogue.get_by_role("link", name=re.compile("Explore 33Koti"))).to_be_visible()
        catalogue.get_by_role("button", name="Community", exact=True).click()
        expect(catalogue.get_by_role("heading", name="No matches")).to_be_visible()
        catalogue.get_by_role("button", name="Clear search and filters").click()
        expect(search).to_be_focused()
        expect(catalogue.get_by_role("link", name=re.compile("Try the calculator"))).to_be_visible()
        search.fill("नेपाली")
        expect(catalogue.get_by_role("heading", name="HelloGuru")).to_be_visible()
        search.fill("Rust SQLite")
        catalogue.get_by_role("button", name="Personal tools").click()
        query_url = page.url
        catalogue.get_by_role("link", name="llmusage", exact=True).click()
        expect(page).to_have_url(BASE + "/projects/llmusage/")
        page.go_back()
        expect(page).to_have_url(query_url)
        expect(search).to_have_value("Rust SQLite")
        expect(catalogue.get_by_role("button", name="Personal tools")).to_have_attribute("aria-pressed", "true")
        expect(catalogue.get_by_role("heading", name="llmusage")).to_be_visible()
        page.reload()
        expect(search).to_have_value("Rust SQLite")
        expect(catalogue.get_by_role("heading", name="llmusage")).to_be_visible()

    # @spec specs/journal-projects.md#public-index
    def test_enlarging_a_screenshot_preserves_place_and_keyboard_focus(self):
        for slug in ["llmusage", "specpasa"]:
            with self.subTest(project=slug):
                path = f"/projects/{slug}/"
                page = self.visit(path)
                screenshot = page.get_by_role("link", name=re.compile("Enlarge"))
                screenshot.focus()
                original = screenshot.evaluate("link => link.href")
                screenshot.press("Enter")
                expect(page).to_have_url(BASE + path)
                dialog = page.get_by_role("dialog", name=re.compile(slug, re.I))
                expect(dialog).to_be_visible()
                expect(dialog.get_by_role("button", name="Close")).to_be_focused()
                image = dialog.get_by_role("img")
                image.evaluate("img => img.decode()")
                self.assertEqual(image.evaluate("img => img.currentSrc"), original, "zoom loaded a thumbnail")
                self.assertGreater(image.bounding_box()["width"], screenshot.bounding_box()["width"])
                page.keyboard.press("Escape")
                expect(dialog).not_to_be_visible()
                expect(screenshot).to_be_focused()
                screenshot.click()
                dialog.get_by_role("button", name="Close").click()
                expect(dialog).not_to_be_visible()
                expect(screenshot).to_be_focused()

    def test_copy_one_command_block_and_select_if_clipboard_fails(self):
        page = self.visit("/projects/llmusage/")
        page.evaluate("""Object.defineProperty(navigator, 'clipboard', {configurable:true, value:{
            writeText: async text => { window.copied = text }
        }})""")
        screenshot = page.get_by_role("link", name=re.compile("Enlarge.*sync", re.I))
        expect(screenshot).to_be_visible()
        original = screenshot.evaluate("link => link.href")
        self.assertEqual(original, screenshot.locator("img").evaluate("img => img.src"))
        image = page.request.get(original)
        self.assertTrue(image.ok)
        self.assertTrue(image.headers["content-type"].startswith("image/"))
        buttons = page.get_by_role("button", name=re.compile("Copy commands"))
        expect(buttons.first).to_be_visible()
        buttons.first.click()
        self.assertEqual(page.evaluate("window.copied"), "llmusage sync\nllmusage summary --days 7")
        page.evaluate("() => { navigator.clipboard.writeText = async () => { throw new Error('Clipboard denied') } }")
        buttons.last.click()
        self.assertEqual(page.evaluate("window.getSelection().toString()"), "cargo install llmusage")

    # @spec specs/journal-projects.md#family-and-community
    def test_no_script_story_selection_and_static_links(self):
        page = self.visit("/projects/", scripts=False)
        expect(page.get_by_role("link", name=re.compile("Try the calculator"))).to_be_visible()
        expect(page.get_by_role("searchbox")).not_to_be_visible()
        page.get_by_role("link", name="Browse Balakatha stories").click()
        expect(page).to_have_url(BASE + "/projects/parents-in-tech/#balakatha")
        garuda = page.get_by_role("radio", name=re.compile("Garuda and the Long Flight"))
        expect(garuda).to_be_checked()
        garuda.press("ArrowRight")
        expect(page.get_by_role("radio", name=re.compile("Hanuman and the Sun"))).to_be_checked()
        expect(page.get_by_text("Ages 5–7 · Narrated")).to_be_visible()
        expect(page.locator('a[href="https://balakatha.app/stories/hanuman-and-the-sun"]')).to_be_visible()
        page.get_by_role("radio", name=re.compile("Chandra")).check()
        expect(page.locator('a[href="https://balakatha.app/stories/chandra-and-the-night-lotus"]')).to_be_visible()
        page.goto(BASE + HOME)
        carousel = page.get_by_role("region", name="Featured projects")
        expect(carousel.get_by_role("button", name="Next project")).not_to_be_visible()
        for name in ["Read a story", "Open CraveCheck", "Explore 33Koti"]:
            expect(carousel.get_by_role("link", name=re.compile(name))).to_be_visible()


if __name__ == "__main__":
    unittest.main(verbosity=2)
