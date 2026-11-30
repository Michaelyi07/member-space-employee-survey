# -*- coding: utf-8 -*-
"""Capture REAL Tencent Survey platform preview screenshots (not a stub)."""
from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "screenshots"
OUT.mkdir(exist_ok=True)
URL = "https://wj.qq.com/s2/28884271/lefm"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe",
        )
        page = browser.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
        resp = page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(3500)
        print("HTTP", resp.status if resp else "?", "title", page.title())
        print("body head", page.locator("body").inner_text()[:200].replace("\n", " | "))
        page.screenshot(path=str(OUT / "tencent_survey_platform_top.png"), full_page=False)
        page.screenshot(path=str(OUT / "tencent_survey_platform_full.png"), full_page=True)
        browser.close()
    print("captured 2 platform screenshots")


if __name__ == "__main__":
    main()
