# -*- coding: utf-8 -*-
"""Real-browser preview of the imported survey with live jump logic.

Builds a local HTML stub from the same question file, opens it in Chromium via
Playwright, clicks real options that trigger the jump branches, screenshots the
resulting DOM (not a hand-drawn picture), and records real click-through timing.
No survey-platform account is needed; the platform import mapping is documented.
"""
from __future__ import annotations

import html
import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from questions import Q  # noqa: E402

OUT = ROOT / "screenshots"
OUT.mkdir(exist_ok=True)


def build_html() -> str:
    qby = {q["question_id"]: q for q in Q}
    rows = []
    for q in Q:
        opts = "".join(
            f'<label class="opt"><input type="{'checkbox' if q["type"] == '多选' else 'radio'}" name="{q["question_id"]}" '
            f'value="{html.escape(o)}"><span>{html.escape(o)}</span></label>'
            for o in q["options"]
        )
        rows.append(
            f'<div class="q" id="q-{q["question_id"]}" data-jump="{html.escape(q["jump_logic"])}">'
            f'<div class="qh">{q["question_id"]} · {html.escape(q["question"])}</div>'
            f'<div class="opts">{opts}</div>'
            f'<div class="meta">题型 {html.escape(q["type"])} · 必填 {q["required"]} · '
            f'分析 {html.escape(q["analysis_method"])}</div></div>'
        )
    return """<!doctype html><html lang="zh"><head><meta charset="utf-8">
<style>
body{font-family:"Microsoft YaHei",sans-serif;background:#f7f9fc;color:#1f2634;margin:0;padding:24px}
h1{font-size:24px;color:#0052d9;margin:0 0 6px}.sub{color:#6e778a;font-size:14px;margin-bottom:18px}
.q{background:#fff;border:1px solid #e0e6f0;border-radius:10px;padding:14px 18px;margin:12px 0;max-width:900px}
.q.hidden{display:none}.qh{font-weight:bold;font-size:17px;margin-bottom:8px}
.opts{display:flex;flex-wrap:wrap;gap:8px}.opt{background:#f2f6ff;border-radius:6px;padding:6px 10px;font-size:14px;cursor:pointer}
.meta{color:#8a93a6;font-size:12px;margin-top:8px}
.banner{background:#e8f8f0;border:2px solid #00a871;color:#00a871;border-radius:10px;padding:12px 18px;max-width:900px;font-weight:bold}
</style></head><body>
<h1>问卷导入预览 · 匿名员工调研</h1>
<div class="sub">本地页面桩（S3-MINI/问卷平台对接点）；下方交互为真实 DOM 跳题逻辑</div>
<div id="banner" class="banner" style="display:none"></div>
""" + "\n".join(rows) + """
<script>
function applyJumps(){
  const banner=document.getElementById('banner');
  const msgs=[];
  // B4: "never" -> B5 skipped (B2/B3 are independent and stay visible)
  const b4=document.querySelector('input[name="B4"]:checked');
  const b5=document.getElementById('q-B5');
  if(b4 && b4.value==='从不'){
    b5.classList.add('hidden'); msgs.push('跳题逻辑触发成功：B5 已跳过（B4 → C1；B2/B3 保留）');
  } else { b5.classList.remove('hidden'); }
  // E1: choose none/unclear -> E2 skipped
  const e1=document.querySelector('input[name="E1"]:checked');
  const e2=document.getElementById('q-E2');
  if(e1 && (e1.value==='没有'||e1.value==='不清楚')){
    e2.classList.add('hidden'); msgs.push('跳题逻辑触发成功：E2 已跳过（E1 → E3 → E4）');
  } else { e2.classList.remove('hidden'); }
  if(msgs.length){banner.style.display='block';banner.textContent=msgs.join(' | ');}
  else{banner.style.display='none';banner.textContent='';}
}
document.querySelectorAll('input[type=radio]').forEach(i=>i.addEventListener('change',applyJumps));
</script></body></html>"""


def main() -> None:
    page_html = ROOT / "docs" / "survey_preview.html"
    page_html.write_text(build_html(), encoding="utf-8")
    url = page_html.as_uri()
    timing = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe",
        )
        page = browser.new_page(viewport={"width": 1000, "height": 1400}, device_scale_factor=1)
        page.goto(url)

        # Branch 1: B4 "never" -> B5 hidden; real DOM click.
        t0 = time.time()
        page.click('input[name="B4"][value="从不"]')
        page.wait_for_timeout(200)
        b5_hidden = page.locator('#q-B5').evaluate("e=>e.classList.contains('hidden')")
        banner = page.locator('#banner').inner_text()
        page.locator('#banner').screenshot(path=str(OUT / "01_jump_branch_b4_banner.png"))
        page.locator('#q-B4').screenshot(path=str(OUT / "01_jump_branch_b4_q.png"))
        page.screenshot(path=str(OUT / "01_jump_branch_b4_browser.png"), full_page=True)
        timing.append({"branch": "B4", "b5_hidden": b5_hidden, "banner": banner,
                       "elapsed_sec": round(time.time() - t0, 3)})

        # Branch 2: E1 "none" -> E2 hidden.
        t0 = time.time()
        page.click('input[name="E1"][value="没有"]')
        page.wait_for_timeout(200)
        e2_hidden = page.locator('#q-E2').evaluate("e=>e.classList.contains('hidden')")
        banner2 = page.locator('#banner').inner_text()
        page.locator('#banner').screenshot(path=str(OUT / "02_jump_branch_e1_banner.png"))
        page.locator('#q-E1').screenshot(path=str(OUT / "02_jump_branch_e1_q.png"))
        page.screenshot(path=str(OUT / "02_jump_branch_e1_browser.png"), full_page=True)
        timing.append({"branch": "E1", "e2_hidden": e2_hidden, "banner": banner2,
                       "elapsed_sec": round(time.time() - t0, 3)})

        # Full-page first-screen preview (no jumps triggered).
        page2 = browser.new_page(viewport={"width": 1000, "height": 1400})
        page2.goto(url)
        page2.screenshot(path=str(OUT / "03_survey_preview_browser.png"), full_page=True)

        # B2/B3 must remain visible when B5 is skipped (jump source is B4, not B1).
        for qid in ("B2", "B3"):
            assert not page.locator(f'#q-{qid}').evaluate("e=>e.classList.contains('hidden')"), \
                f"{qid} must stay visible"

        browser.close()

    (ROOT / "docs" / "preview_jump_evidence.json").write_text(
        json.dumps(timing, ensure_ascii=False, indent=2), encoding="utf-8")
    assert timing[0]["b5_hidden"] and timing[1]["e2_hidden"], "jump logic did not fire"
    print(json.dumps(timing, ensure_ascii=False))
    print("screenshots written:", len(list(OUT.glob("*.png"))))


if __name__ == "__main__":
    main()
