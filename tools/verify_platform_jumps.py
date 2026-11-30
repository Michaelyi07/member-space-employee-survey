# -*- coding: utf-8 -*-
"""Verify REAL platform jump rules on the published Tencent Survey.

The platform lazy-renders questions while scrolling, so we first force-load the
whole form, then click the trigger option and check whether the target question
node disappears from the DOM (platform basic logic hides it).
"""
from __future__ import annotations

import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "screenshots"
DOCS = ROOT / "docs"
URL = "https://wj.qq.com/s2/28884271/lefm"
EV = DOCS / "platform_jump_evidence.json"


def load_all(pg):
    h = pg.evaluate("document.body.scrollHeight")
    for y in range(0, h, 500):
        pg.evaluate(f"window.scrollTo(0,{y})")
        pg.wait_for_timeout(120)
    pg.evaluate("window.scrollTo(0,0)")
    pg.wait_for_timeout(300)


def q_present(pg, prefix: str) -> bool:
    return pg.evaluate(
        """prefix => {
          const ps = Array.from(document.querySelectorAll('p.pe-line'));
          return ps.some(p => p.textContent.includes(prefix));
        }""", prefix)


def run_rule(browser, label, trigger, target, shot):
    pg = browser.new_page(viewport={"width": 1280, "height": 1200})
    try:
        pg.goto(URL, wait_until="domcontentloaded", timeout=60000)
        pg.wait_for_timeout(2500)
        load_all(pg)
        before = q_present(pg, target)
        # click trigger option via visible text
        loc = pg.get_by_text(trigger, exact=True)
        cnt = loc.count()
        clicked = False
        for i in range(cnt):
            try:
                loc.nth(i).scroll_into_view_if_needed(timeout=3000)
                loc.nth(i).click(timeout=3000)
                clicked = True
                break
            except Exception:
                continue
        pg.wait_for_timeout(700)
        load_all(pg)
        after = q_present(pg, target)
        # Scroll back to the trigger question so the screenshot shows the
        # selected option and the (now hidden) target region together.
        try:
            pg.get_by_text("B4 · 您是否需要跨系统手工搬运同一份数据？", exact=False).first.scroll_into_view_if_needed(timeout=3000)
        except Exception:
            try:
                pg.get_by_text("E1 · 您所在岗位是否有书面SOP？", exact=False).first.scroll_into_view_if_needed(timeout=3000)
            except Exception:
                pass
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / shot), full_page=False)
        res = {"trigger": trigger, "target": target, "clicked": clicked,
               "before": before, "after": after,
               "jump_fired": bool(clicked and before and not after)}
        print(label, json.dumps(res, ensure_ascii=False))
        return res
    finally:
        pg.close()


def main() -> None:
    ev = {}
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True,
                              executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe")
        pg = b.new_page()
        resp = pg.goto(URL, wait_until="domcontentloaded", timeout=60000)
        print("HTTP", resp.status if resp else "?", "title", pg.title())
        pg.close()
        for label, trig, target, shot in [
            ("B4_从不->B5", "从不", "B5 · 若需要跨系统搬运数据", "jump_B4_real_platform.png"),
            ("E1_没有->E2", "没有", "E2 · 当前SOP是否容易找到", "jump_E1_real_platform.png"),
        ]:
            try:
                ev[label] = run_rule(b, label, trig, target, shot)
            except Exception as e:
                ev[label] = {"error": f"{type(e).__name__}: {str(e)[:160]}"}
            EV.write_text(json.dumps(ev, ensure_ascii=False, indent=2), encoding="utf-8")
        b.close()
    print("FINAL", json.dumps(ev, ensure_ascii=False))


if __name__ == "__main__":
    main()
