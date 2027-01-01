import unittest
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


class WebsiteTests(unittest.TestCase):
    def test_open_a_section_from_the_homepage(self):
        site = Path("_site").resolve()

        def serve_asset(route):
            path = urlsplit(route.request.url).path
            asset = (site / path.lstrip("/")).resolve()
            if asset.is_dir():
                asset /= "index.html"
            if asset.is_relative_to(site) and asset.is_file():
                route.fulfill(path=asset)
            else:
                route.abort()

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page()
            page.route("https://website.test/**", serve_asset)
            page.goto("https://website.test/")
            page.get_by_role("link", name="Beavers").click()
            expect(page.get_by_role("heading", level=1, name="Beavers")).to_be_visible()
            browser.close()
