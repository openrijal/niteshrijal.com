"""Exercise the production Journal with Python Playwright and Chromium."""

import os
import re
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import expect, sync_playwright

BASE = os.getenv("JOURNAL_URL", "http://127.0.0.1:4351")
BIRTHDAY = "/blog/why-my-birthday-is-my-own-personal-floating-holiday/"
ESSAY = "/blog/introducing-llmusage/"
FAMILY = "/projects/parents-in-tech/"
expect.set_options(timeout=3000)


class Journal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def capture(self, page, name):
        evidence = os.getenv("JOURNAL_EVIDENCE")
        if evidence:
            page.evaluate("document.fonts.ready")
            page.screenshot(path=Path(evidence) / f"{name}.png", animations="disabled")

    def visit(self, path="/", width=1280, **options):
        context = self.browser.new_context(base_url=BASE, viewport={"width": width, "height": 844}, **options)
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(3500)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        self.addCleanup(self.assertEqual, errors, [])
        response = page.goto(path)
        self.assertEqual(response.status, 200)
        return page


class Shell(Journal):
    # @spec JRN-001 JRN-002
    def test_static_navigation_and_intro(self):
        for width in (320, 390, 768, 1440):
            with self.subTest(width=width):
                page = self.visit(width=width, java_script_enabled=False)
                header = page.get_by_role("banner")
                self.assertEqual(header.locator("nav a").all_inner_texts(), ["Home", "Projects", "Blog", "Career"])
                for url in ("/", "/projects/", "/blog/", "/career/", "/story/", "/search/", "/rss.xml"):
                    expect(header.locator(f'a[href="{url}"]').first).to_be_visible()
                expect(header.get_by_role("link", name=re.compile("résumé", re.I))).to_have_attribute(
                    "href", re.compile("^https://drive.google.com/file/d/"))
                expect(header.locator("nav [aria-current=page]")).to_have_text("Home")
                intro = page.get_by_role("main")
                expect(intro.get_by_role("heading", level=1)).to_contain_text("Nitesh Rijal")
                expect(intro.locator("p").first).to_contain_text("Staff Engineer")
                expect(intro.locator("p").first).to_contain_text("founded Nepal Open Source Klub")
                expect(intro.locator('a[href="/story/"]').first).to_be_visible()
                expect(intro.locator(f'a[href="{FAMILY}"]').first).to_be_visible()
                expect(intro.get_by_role("link", name=re.compile("full moon", re.I)).first).to_have_attribute("href", BIRTHDAY)
                self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), width)
                for url in ("/legal/privacy/", "/legal/terms/", "mailto:namaste@niteshrijal.com"):
                    expect(page.locator(f'footer a[href="{url}"]')).to_be_visible()
                small = page.locator("header a, footer a").evaluate_all("""links =>
                    links.filter(a => Math.min(a.offsetWidth, a.offsetHeight) < 24).map(a => a.href)""")
                self.assertEqual(small, [])

    # @spec JRN-002
    def test_keyboard_theme_and_persistence(self):
        page = self.visit(width=390, color_scheme="light", reduced_motion="reduce")
        page.keyboard.press("Tab")
        expect(page.get_by_role("link", name="Skip to content")).to_be_focused()
        page.keyboard.press("Enter")
        expect(page.get_by_role("main")).to_be_focused()
        theme = page.get_by_role("button", name=re.compile("light and dark", re.I))
        expect(theme).to_have_attribute("aria-pressed", "false")
        self.capture(page, "home-day")
        theme.press("Enter")
        self.capture(page, "home-night")
        page.locator('header a[href="/blog/"]').click()
        expect(page.locator("header nav [aria-current=page]")).to_have_text("Blog")
        expect(theme).to_have_attribute("aria-pressed", "true")
        self.assertEqual(page.locator("html").evaluate("e => getComputedStyle(e).colorScheme"), "dark")
        page.keyboard.press("/")
        expect(page).to_have_url(BASE + "/search/")
        expect(page.get_by_role("searchbox")).to_be_focused()
        page.keyboard.type("a/b")
        expect(page.get_by_role("searchbox")).to_have_value("a/b")
        page.keyboard.press("Escape")
        expect(page.get_by_role("searchbox")).to_have_value("")
        page.keyboard.press("Escape")
        expect(page).to_have_url(BASE + "/blog/")

    # @spec JRN-002 JRN-004
    def test_search_shortcuts_respect_local_query_edits(self):
        for path in ("/blog/?view=list", "/projects/?view=all"):
            for chord in ("Control+k", "Meta+k"):
                with self.subTest(path=path, chord=chord):
                    page = self.visit(path)
                    field = page.get_by_role("searchbox")
                    field.fill("balakatha")
                    field.evaluate("input => input.setSelectionRange(3, 7)")
                    field.press(chord)
                    page.keyboard.type("/")
                    self.assertEqual(urlparse(page.url).path, urlparse(path).path,
                                     "global search interrupted a local query")
                    expect(field).to_be_focused()
                    expect(field).to_have_value("bal/ha")

                    page.keyboard.press("Tab")
                    expect(field).not_to_be_focused()
                    page.keyboard.press(chord)
                    expect(page).to_have_url(BASE + "/search/")
                    expect(page.get_by_role("searchbox")).to_be_focused()

    # @spec JRN-002
    def test_shifted_shortcuts_leave_navigation_alone(self):
        for chord in ("Control+Shift+k", "Meta+Shift+k"):
            with self.subTest(chord=chord):
                page = self.visit()
                career = page.get_by_role("banner").get_by_role("link", name="Career")
                career.press(chord)
                self.assertEqual(page.url, BASE + "/", "shifted shortcut opened search")
                expect(career).to_be_focused()
                page.keyboard.press("Enter")
                expect(page).to_have_url(BASE + "/career/")

    # @spec JRN-001 JRN-002
    def test_changing_motion_preference_stops_the_flight(self):
        page = self.visit(width=390, reduced_motion="no-preference")
        page.get_by_role("link", name=re.compile("My story, from Nepal")).hover()
        plane = page.locator(".flight path")
        page.emulate_media(reduced_motion="reduce")
        page.wait_for_timeout(100)
        position = plane.bounding_box()
        page.wait_for_timeout(250)
        self.assertEqual(plane.bounding_box(), position)

    # @spec JRN-002 JRN-004 JRN-007
    def test_back_skips_in_page_links_and_restores_scroll(self):
        page = self.visit("/career/", width=390)
        story = page.locator('footer a[href="/story/"]')
        story.scroll_into_view_if_needed()
        offset = page.evaluate("scrollY")
        self.assertGreater(offset, 0)
        story.click()
        page.locator('footer a[href="#top"]').click()
        expect(page).to_have_url(BASE + "/story/#top")
        back = page.locator("[data-journal-back]")
        with page.context.expect_page() as tab:
            back.click(modifiers=["Control"])
        expect(tab.value).to_have_url(BASE + "/career/")
        tab.value.close()
        expect(page).to_have_url(BASE + "/story/#top")
        back.click()
        expect(page).to_have_url(BASE + "/career/")
        page.wait_for_function("y => Math.abs(scrollY - y) < 5", arg=offset)

    # @spec JRN-002 JRN-004
    def test_escape_and_search_toggle_return_to_previous_page(self):
        page = self.visit("/story/", width=390)
        search = page.locator('header a[href="/search/"]')
        search.click()
        expect(page.get_by_role("searchbox")).to_be_focused()
        search.click()
        expect(page).to_have_url(BASE + "/story/")
        page.keyboard.press("Escape")
        expect(page).to_have_url(BASE + "/")

    # @spec JRN-002
    def test_storage_denied_and_reduced_motion(self):
        page = self.visit(color_scheme="dark", reduced_motion="reduce")
        page.add_init_script("""Object.defineProperty(window, 'localStorage', {
            get() { throw new DOMException('Access denied', 'SecurityError') }
        })""")
        page.reload()
        theme = page.get_by_role("button", name=re.compile("light and dark", re.I))
        expect(theme).to_have_attribute("aria-pressed", "true")
        theme.click()
        expect(theme).to_have_attribute("aria-pressed", "false")
        self.assertFalse(page.locator("main").evaluate("e => e.getAnimations({subtree:true}).some(a => a.playState === 'running')"))
        page.keyboard.press("Control+k")
        expect(page.get_by_role("searchbox")).to_be_focused()


class Search(Journal):
    # @spec JRN-002 JRN-004
    def test_search_bar_accepts_taps_across_the_field_and_icon(self):
        page = self.visit("/search/", width=390, has_touch=True)
        field = page.get_by_role("searchbox")
        self.assertGreaterEqual(field.bounding_box()["height"], 40)
        page.get_by_role("heading", name="Search", exact=True).tap()
        expect(field).not_to_be_focused()
        page.locator("#site-search svg").tap()
        expect(field).to_be_focused()

    # @spec JRN-004
    def test_static_directory(self):
        page = self.visit("/search/", java_script_enabled=False)
        for url in (ESSAY, BIRTHDAY, FAMILY):
            expect(page.locator(f'main a[href="{url}"]').first).to_be_visible()

    # @spec JRN-004 WRITING-002 WRITING-003
    def test_archive_headline_matches_the_article_without_index(self):
        page = self.visit("/blog/")
        headline = page.locator(f'a[href="{ESSAY}"] .headline').inner_text()
        page.locator('header a[href="/search/"]').click()
        page.route("**/blog-index.json", lambda route: route.fulfill(status=503))
        page.get_by_role("searchbox").fill(headline)
        expect(page.get_by_role("button", name="Retry")).to_be_visible()
        expect(page.locator(f'li[data-article] a[href="{ESSAY}"]')).to_be_visible()

    # @spec JRN-004
    def test_body_search_and_return(self):
        page = self.visit("/search/", width=390)
        field = page.get_by_role("searchbox")
        field.fill("LLMUSAGE_INSTALL_DIR")
        result = page.locator(f'li[data-article] a[href="{ESSAY}"]')
        expect(result).to_be_visible()
        expect(result).to_contain_text(re.compile("LLMUSAGE_INSTALL_DIR", re.I))
        expect(result.locator("mark").first).to_be_visible()
        expect(page.locator(f'main a[href="{BIRTHDAY}"]')).not_to_be_visible()
        self.assertEqual(parse_qs(urlparse(page.url).query)["q"], ["LLMUSAGE_INSTALL_DIR"])
        self.capture(page, "code-search")
        result.click()
        expect(page).to_have_url(BASE + ESSAY)
        page.go_back()
        expect(field).to_have_value("LLMUSAGE_INSTALL_DIR")
        expect(result).to_be_visible()
        field.fill("some-no-results-query-94607")
        expect(page.get_by_role("heading", name="No matches")).to_be_visible()
        page.get_by_role("button", name="Clear", exact=True).click()
        expect(field).to_be_focused()
        expect(page.locator(f'main a[href="{BIRTHDAY}"]')).to_be_visible()
        self.assertNotIn("q", parse_qs(urlparse(page.url).query))

    # @spec JRN-004
    def test_repeated_return_to_a_late_full_text_result(self):
        page = self.visit("/search/?q=the", width=390)
        expect(page.locator("#search-status")).to_have_text(re.compile(r"^\d+ matches$"))
        page.evaluate("history.replaceState({...history.state, other: 42}, '')")
        rows = page.locator("li[data-article] a:visible")
        self.assertGreater(rows.count(), 5)
        target = rows.nth(-3)
        href = target.get_attribute("href")
        target.scroll_into_view_if_needed()
        target.focus()
        offset = target.bounding_box()["y"]
        self.assertGreater(page.evaluate("scrollY"), 0)
        target.press("Enter")
        expect(page).to_have_url(BASE + href)
        pending = []
        page.route("**/blog-index.json", lambda route: pending.append(route))
        returned = page.locator(f'li[data-article] a[href="{href}"]')
        for visit in range(2):
            if visit:
                page.go_forward()
                expect(page).to_have_url(BASE + href)
            with page.expect_request("**/blog-index.json"):
                page.go_back()
            expect(page.get_by_role("searchbox")).to_have_value("the")
            self.assertEqual(page.evaluate("history.state.other"), 42)
            self.assertEqual(len(pending), 1)
            pending.pop().fallback()
            expect(returned, "Back lost the selected result").to_be_focused()
            self.assertAlmostEqual(returned.bounding_box()["y"], offset, delta=4)

        page.unroute("**/blog-index.json")
        page.reload()
        expect(returned.locator("mark").first).to_be_visible()
        expect(page.get_by_role("searchbox")).to_be_focused()

    # @spec JRN-004
    def test_slow_index_uses_current_query(self):
        page = self.visit("/search/")
        pending = []
        page.route("**/blog-index.json", lambda route: pending.append(route))
        field = page.get_by_role("searchbox")
        with page.expect_request("**/blog-index.json"):
            field.fill("Kojagrat")
        field.fill("archived_sessions")
        self.assertEqual(len(pending), 1)
        pending[0].fallback()
        expect(page.locator(f'li[data-article] a[href="{ESSAY}"]')).to_be_visible()
        expect(page.locator(f'main a[href="{BIRTHDAY}"]')).not_to_be_visible()

    # @spec JRN-004
    def test_clear_during_loading_restores_directory(self):
        page = self.visit("/search/")
        pending = []
        page.route("**/blog-index.json", lambda route: pending.append(route))
        with page.expect_request("**/blog-index.json"):
            page.get_by_role("searchbox").fill("Kojagrat")
        page.get_by_role("button", name="Clear", exact=True).click()
        with page.expect_response("**/blog-index.json") as response:
            pending[0].fallback()
        self.assertTrue(response.value.ok)
        expect(page.get_by_role("searchbox")).to_have_value("")
        expect(page.locator(f'li[data-article] a[href="{ESSAY}"]')).to_be_visible()
        expect(page.locator(f'main a[href="{BIRTHDAY}"]')).to_be_visible()

    # @spec JRN-004
    def test_edit_while_retry_is_pending(self):
        page = self.visit("/search/")
        pending = []
        page.route("**/blog-index.json", lambda route: pending.append(route))
        field = page.get_by_role("searchbox")
        with page.expect_request("**/blog-index.json"):
            field.fill("Kojagrat")
        field.fill("llmusage")
        pending.pop().fulfill(status=503)
        retry = page.get_by_role("button", name="Retry")
        expect(retry).to_be_visible()
        expect(field).to_have_value("llmusage")
        expect(page.locator(f'li[data-article] a[href="{ESSAY}"]')).to_be_visible()
        with page.expect_request("**/blog-index.json"):
            retry.click()
        field.fill("Kojagrat")
        pending.pop().fallback()
        expect(page.locator(f'main a[href="{BIRTHDAY}"] mark').first).to_be_visible()
        expect(page.locator(f'li[data-article] a[href="{ESSAY}"]')).to_be_hidden()
        self.assertEqual(parse_qs(urlparse(page.url).query)["q"], ["Kojagrat"])

    # @spec JRN-004
    def test_edit_cancels_pending_restore_even_after_forward_and_back(self):
        page = self.visit("/search/?q=Kojagrat")
        result = page.locator(f'main a[href="{BIRTHDAY}"]')
        expect(result.locator("mark").first).to_be_visible()
        result.press("Enter")
        expect(page).to_have_url(BASE + BIRTHDAY)
        pending = []
        page.route("**/blog-index.json", lambda route: pending.append(route))
        with page.expect_request("**/blog-index.json"):
            page.go_back()
        field = page.get_by_role("searchbox")
        field.fill("Kojagrat Poornima")
        self.assertIsNone(page.evaluate("history.state.journalSearch"))
        pending.pop().fallback()
        expect(result.locator("mark").first).to_be_visible()
        expect(field).to_be_focused()
        page.go_forward()
        expect(page).to_have_url(BASE + BIRTHDAY)
        with page.expect_request("**/blog-index.json"):
            page.go_back()
        pending.pop().fallback()
        expect(result.locator("mark").first).to_be_visible()
        expect(field).to_have_value("Kojagrat Poornima")
        expect(field).to_be_focused()

    # @spec JRN-004
    def test_failed_index_still_searches_then_retries(self):
        page = self.visit("/search/")
        page.route("**/blog-index.json", lambda route: route.fulfill(status=503), times=1)
        field = page.get_by_role("searchbox")
        field.fill("llmusage")
        retry = page.get_by_role("button", name=re.compile("retry", re.I))
        expect(retry).to_be_visible()
        self.capture(page, "search-retry")
        expect(page.locator(f'li[data-article] a[href="{ESSAY}"]')).to_be_visible()
        field.fill("Kojagrat Poornima")
        retry.click()
        expect(page.locator(f'main a[href="{BIRTHDAY}"]')).to_be_visible()
        expect(retry).to_be_hidden()

    # @spec JRN-004 JRN-006 WRITING-003
    def test_retry_button_is_separate_from_the_failure_message(self):
        for path in ("/search/", "/blog/"):
            with self.subTest(path=path):
                page = self.visit(path, width=1440)
                page.route("**/blog-index.json", lambda route: route.fulfill(status=503))
                page.get_by_role("searchbox").fill("llmusage")
                retry = page.get_by_role("button", name=re.compile("retry", re.I))
                expect(retry).to_be_visible()
                self.capture(page, path.strip("/") + "-unavailable")
                gap = retry.evaluate("""button => {
                    const text = document.createRange()
                    text.selectNodeContents(button.parentNode)
                    text.setEndBefore(button)
                    return button.getBoundingClientRect().left - text.getBoundingClientRect().right
                }""")
                self.assertGreaterEqual(gap, 6, "Retry is touching the preceding text")

    # @spec JRN-004 WRITING-003
    def test_incomplete_index_keeps_metadata_and_can_retry(self):
        page = self.visit("/search/")
        page.route("**/blog-index.json", lambda route: route.fulfill(json=[]), times=1)
        field = page.get_by_role("searchbox")
        field.fill("llmusage")
        retry = page.get_by_role("button", name="Retry")
        expect(retry).to_be_visible()
        expect(page.locator(f'li[data-article] a[href="{ESSAY}"]')).to_be_visible()
        field.fill("Kojagrat")
        expect(page.get_by_role("heading", name="No matches")).to_be_hidden()
        retry.press("Enter")
        expect(page.locator(f'main a[href="{BIRTHDAY}"] mark').first).to_be_visible()
        expect(field).to_be_focused()

    # @spec JRN-004
    def test_delayed_return_respects_a_new_focus_choice(self):
        page = self.visit("/search/?q=Kojagrat")
        result = page.locator(f'main a[href="{BIRTHDAY}"]')
        expect(result.locator("mark").first).to_be_visible()
        result.press("Enter")
        expect(page).to_have_url(BASE + BIRTHDAY)
        pending = []
        page.route("**/blog-index.json", lambda route: pending.append(route))
        with page.expect_request("**/blog-index.json"):
            page.locator("main [data-journal-back]").click()
        field = page.get_by_role("searchbox")
        field.focus()
        pending[0].fallback()
        expect(result.locator("mark").first).to_be_visible()
        page.evaluate("new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
        expect(field).to_be_focused()

    # @spec JRN-004 JRN-005
    def test_back_distinguishes_matching_articles_from_project_actions(self):
        page = self.visit("/search/?q=llmusage", width=390)
        expect(page.locator("#search-status")).to_have_text(re.compile(r"^\d+ matches$"))
        action = page.locator(f'[data-kind="project"] a[href="{ESSAY}"]')
        article = page.locator(f'[data-kind="article"] a[href="{ESSAY}"]')
        for result in (article, action):
            result.press("Enter")
            expect(page).to_have_url(BASE + ESSAY)
            page.locator("main [data-journal-back]").click()
            expect(page).to_have_url(BASE + "/search/?q=llmusage")
            expect(result).to_be_focused()


class Integration(Journal):
    # @spec JRN-002 JRN-003 JRN-005
    def test_no_script_menu_and_carousel_keyboard_focus(self):
        page = self.visit(width=390, java_script_enabled=False, has_touch=True)
        page.locator('header nav a[href="/projects/"]').tap()
        views = page.get_by_role("navigation", name="Project views")
        views.get_by_role("link", name=re.compile(r"^All \d+$")).tap()
        expect(page).to_have_url(BASE + "/projects/?view=all#catalogue")
        expect(page.get_by_role("region", name="Project catalogue")).to_be_in_viewport()
        page.locator('header nav a[href="/"]').tap()
        carousel = page.get_by_role("region", name="Featured projects")
        target = carousel.get_by_role("link", name=re.compile("Inside SpecPasa"))
        carousel.get_by_role("link").first.focus()
        for _ in range(carousel.get_by_role("link").count()):
            if target.evaluate("a => a === document.activeElement"):
                break
            page.keyboard.press("Tab")
        expect(target).to_be_focused()
        expect(target).to_be_in_viewport(ratio=0.99)
        self.assertTrue(target.evaluate("""link => {
            const css = getComputedStyle(link)
            const reach = parseFloat(css.outlineOffset) + parseFloat(css.outlineWidth)
            const frame = link.closest(".slides").getBoundingClientRect()
            const box = link.getBoundingClientRect()
            return css.outlineStyle !== "none" && box.left - reach >= frame.left - 1 &&
                box.bottom + reach <= frame.bottom + 1
        }"""), "Focus ring clipped inside the native carousel")
        target.press("Enter")
        expect(page).to_have_url(BASE + "/projects/specpasa/")
        page.locator("main [data-journal-back]").tap()
        expect(page).to_have_url(BASE + "/projects/")

    # @spec JRN-003 JRN-005 JRN-006
    def test_home_journeys(self):
        page = self.visit(width=390, has_touch=True)
        headings = page.locator("main h2").all_inner_texts()
        self.assertEqual(headings[:3], ["What I’m building", "From the blog", "Community"])
        page.get_by_role("link", name=re.compile("full moon", re.I)).first.tap()
        expect(page).to_have_url(BASE + BIRTHDAY)
        page.go_back()
        page.get_by_role("link", name=re.compile("Nepal Open Source Klub")).first.tap()
        expect(page).to_have_url(BASE + "/story/")
        page.go_back()
        page.get_by_role("link", name="Parents in Tech", exact=True).first.tap()
        expect(page).to_have_url(BASE + FAMILY)

    # @spec JRN-004 JRN-005
    def test_mixed_results_and_query_link(self):
        page = self.visit("/search/?q=balakatha")
        expect(page.get_by_role("searchbox")).to_have_value("balakatha")
        projects = page.locator('[data-kind="project"]')
        expect(projects.locator('a[href^="/projects/parents-in-tech/"]').first).to_be_visible()
        expect(projects.locator('a[href^="https://balakatha.app/stories/"]').first).to_be_visible()
        expect(projects.locator('a[href^="/blog/"]').first).to_be_visible()
        expect(page.locator('[data-kind="article"] a[href="/blog/balakatha-multi-agent-workflows/"]')).to_be_visible()
        page.get_by_role("searchbox").fill("SpecPasa")
        expect(page.locator('main a[href="/projects/specpasa/"]').first).to_be_visible()

    # @spec JRN-002 JRN-005
    def test_project_controls_clear_the_header(self):
        for width in (390, 1440):
            with self.subTest(width=width):
                page = self.visit("/projects/", width=width, has_touch=True)
                mast = page.get_by_role("banner").bounding_box()
                for name in (re.compile(r"^All \d+$"), "Selected"):
                    choice = page.get_by_role("main").get_by_text(name, exact=True).first
                    expect(choice).to_be_visible()
                    self.assertGreaterEqual(choice.bounding_box()["y"], mast["y"] + mast["height"])
                    choice.tap()
                    if name == "Selected":
                        expect(page.get_by_role("heading", name="For families")).to_be_visible()
                    else:
                        expect(page.get_by_role("searchbox")).to_be_visible()
                        page.get_by_role("searchbox").fill("33 koti")
                        expect(page.get_by_role("region", name="Project catalogue").get_by_role(
                            "heading", name="33Koti", exact=True)).to_be_visible()

    # @spec JRN-002 JRN-007
    def test_story_back_and_resume_clear_the_header(self):
        for width in (390, 1440):
            with self.subTest(width=width):
                page = self.visit("/story/", width=width, java_script_enabled=False, has_touch=True)
                back = page.locator("main [data-journal-back]")
                expect(back).to_have_attribute("href", "/")
                back.tap()
                expect(page).to_have_url(BASE + "/")
                page.locator('header a[href="/career/"]').tap()
                resume = page.locator('main a[href^="https://drive.google.com/"]').first
                expect(resume).to_have_attribute("href", page.locator('header a[href^="https://drive.google.com/"]').get_attribute("href"))
                page.context.route("https://drive.google.com/**", lambda route: route.fulfill(status=204))
                with page.context.expect_event("request", predicate=lambda r: r.url.startswith("https://drive.google.com/")):
                    resume.tap()
                page = self.visit("/career/", width=width)
                page.locator('header a[href="/story/"]').click()
                page.locator("main [data-journal-back]").click()
                expect(page).to_have_url(BASE + "/career/")

    # @spec JRN-007 JRN-008
    def test_work_redirect_and_metadata(self):
        rules = Path("dist/_redirects").read_text().splitlines()
        for url in ("/work", "/work/"):
            self.assertIn([url, "/career/", "301"], [line.split() for line in rules])
            page = self.visit(url)
            expect(page).to_have_url(BASE + "/career/")
        for url in ("/career/", "/story/", BIRTHDAY, "/legal/terms/", "/projects/specpasa/", "/search/"):
            page = self.visit(url)
            canonical = "https://niteshrijal.com" + url
            expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", canonical)
            expect(page.locator('meta[property="og:url"]')).to_have_attribute("content", canonical)
            expect(page.locator('meta[property="og:image"]')).to_have_attribute("content", re.compile("^https://niteshrijal.com/"))
            expect(page.locator('meta[property="og:type"]')).to_have_attribute("content", "article" if url == BIRTHDAY else "website")
            expect(page.get_by_role("heading", level=1)).to_have_count(1)


if __name__ == "__main__":
    unittest.main()
