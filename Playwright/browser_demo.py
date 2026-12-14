"""Playwright core: drive a real browser, print every action.

Works fully offline: the page is a local HTML string served via set_content —
no network, no fake data. Every action prints [pw] ... and the DOM snapshot
teaching point happens in the notebook (locators vs DOM).
Run: .venv/bin/python Playwright/browser_demo.py
"""
from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent

PAGE = """
<html><body>
  <h1 id="title">MasterLearning demo page</h1>
  <input id="city" placeholder="city name" />
  <button id="go">Look up</button>
  <p id="result"></p>
  <script>
    document.getElementById('go').onclick = () => {
      const c = document.getElementById('city').value;
      document.getElementById('result').textContent = 'Weather for ' + c + ': sunny (demo page)';
    };
  </script>
</body></html>
"""


def run_demo(headless: bool = True) -> str:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=headless)
        page = browser.new_page()
        print("[pw] browser launched headless=", headless)
        page.set_content(PAGE)
        print(f"[pw] title={page.title()!r} h1={page.text_content('#title')!r}")
        print("[pw] filling #city with 'Paris' (locator: #city)")
        page.fill("#city", "Paris")
        print("[pw] clicking #go")
        page.click("#go")
        page.wait_for_selector("#result:text('Paris')")
        result = page.text_content("#result")
        print(f"[pw] result text={result!r}")
        shot = HERE / "demo_screenshot.png"
        page.screenshot(path=str(shot))
        print(f"[pw] screenshot saved -> {shot.name}")
        browser.close()
    return result


if __name__ == "__main__":
    print(run_demo())
