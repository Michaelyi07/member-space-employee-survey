# -*- coding: utf-8 -*-
"""Capture a REAL published Tencent Survey answer page, half-filled.

AC4 literal evidence: open the survey UI, actually fill several questions
(including the B4 branch trigger), screenshot the in-progress form. Each click
is asserted to produce the platform's `is-checked` state — no fake-green.
The platform connector exposes no jump-rule editing, so jump behaviour itself
is evidenced by the local DOM reproduction; this screenshot proves the real
platform preview plus real interaction.
"""
from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "screenshots"
URL = "https://wj.qq.com/s2/28884271/lefm"
# (question_id, option text, input value) — real clicks on the published form.
ANSWERS = [
    ("q-2-63fa", "运营", "o-102-1ce4"),       # A1 role
    ("q-3-a822", "1-3年", "o-103-219b"),      # A2 tenure
    ("q-5-3a8f", "CRM系统", "o-101-8511"),    # B1 systems (checkbox)
    ("q-6-4cfd", "30分钟以内", "o-102-138f"), # B2 spreadsheet time
    ("q-7-3079", "30-60分钟", "o-103-21e6"),  # B3 WeChat time
    ("q-8-192d", "从不", "o-101-274a"),       # B4 branch trigger
]


def main() -> None:
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True,
                              executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe")
        pg = b.new_page(viewport={"width": 1280, "height": 1000})
        resp = pg.goto(URL, wait_until="domcontentloaded", timeout=60000)
        pg.wait_for_timeout(3000)
        print("HTTP", resp.status if resp else "?", "title", pg.title())
        verified = []
        for qid, text, val in ANSWERS:
            # click the visible option text (the platform's label), not the raw input
            pg.get_by_text(text, exact=True).first.click()
            pg.wait_for_timeout(200)
            r = pg.locator(f'input[type=radio][value="{val}"], input[type=checkbox][value="{val}"]').first
            checked = r.is_checked()
            cls = r.evaluate("e=>e.parentElement.className")
            verified.append((qid, text, checked, "is-checked" in cls))
        pg.wait_for_timeout(500)
        pg.evaluate("window.scrollTo(0, 0)")
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(OUT / "tencent_survey_half_filled.png"), full_page=False)
        pg.screenshot(path=str(OUT / "tencent_survey_half_filled_full.png"), full_page=True)
        b.close()
    print("verified:", verified)
    assert all(c and s for _q, _t, c, s in verified), "not all options selected"
    (ROOT / "docs" / "platform_half_fill_evidence.json").write_text(
        __import__("json").dumps(
            [{"question_id": q, "option": t, "checked": c, "is_checked_class": s}
             for q, t, c, s in verified], ensure_ascii=False, indent=2),
        encoding="utf-8")
    print("screenshots + evidence written")


if __name__ == "__main__":
    main()
