# Playwright

**Plain words:** a real browser you drive with code — open, click, type, assert, screenshot.

**Behind the scenes:** `page.fill("#city", ...)` resolves a locator against the live DOM
at call time. Stable locators (id, role, label) survive redesigns; brittle ones
(deep CSS paths) break. The notebook prints a DOM snapshot so you can see what the
locator matched.

**When NOT to use it:** a plain HTTP GET works (no JS needed). Browser automation is
for JavaScript-rendered pages and real user flows — it is slower and heavier.

## Files

| File | What |
|---|---|
| `browser_demo.py` | Sync API: local demo page, fill → click → wait → assert text → screenshot. Prints every action `[pw]` |
| `01_playwright.ipynb` | Notebook: L0 requests-vs-browser → L1 demo → L2 locator/DOM → L3 sync/async, headless → L5 broken locator fix |

## Ladder

L0 raw `requests` scraping (fails on JS page — shown) → L1 smallest working script →
L2 locators and DOM snapshots → L3 sync vs async, headed vs headless → L4 waits (no sleeps),
network interception note, auth-state note → L5 selector breaks after a "redesign", fix with role/label locator.

Run: `.venv/bin/python Playwright/browser_demo.py` (Chromium installed via `playwright install chromium`).
Feeds `../ComputerUse/`.

**Jupyter gotcha (hit live):** Playwright's sync API refuses to run inside Jupyter's
asyncio loop. The notebook runs sync calls in a thread (`_in_thread` helper);
in plain `.py` programs there is no loop, so sync API is fine.
