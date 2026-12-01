# -*- coding: utf-8 -*-
"""Flow-smoke timed run via browser automation on the survey stub.

These automation records demonstrate that the questionnaire can be completed
end-to-end. They are NOT human trial fills: the two human trial fills are
evidenced by platform-side submission records (docs/platform_answers_evidence.json,
cross-checked by gate G2) and must never be overwritten by this script — the
EM-* records in docs/trial_fills.json are merged, not replaced.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from questions import Q  # noqa: E402

CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"
URL = (ROOT / "docs" / "survey_preview.html").as_uri()


def one_trial(browser, code: str, role: str) -> dict:
    page = browser.new_page(viewport={"width": 1000, "height": 900})
    t0 = time.time()
    page.goto(URL)
    answered = 0
    for q in Q:
        if q["type"] == "开放题":
            continue
        name = q["question_id"]
        # choose a non-skip option so all non-open questions are answered
        opts = q["options"]
        if name == "B4":
            value = opts[1]  # "偶尔": avoid the skip trigger "从不" so B5 is answered
        elif name == "E1":
            value = opts[0]  # "有且完整": avoid skip trigger so E2 is answered
        else:
            value = opts[0]
        loc = page.locator(f'input[name="{name}"][value="{value}"]')
        if loc.count() == 0:
            continue
        try:
            loc.click(timeout=1500)
            answered += 1
        except Exception:
            continue
    page.wait_for_timeout(200)
    duration = round(time.time() - t0, 3)
    page.close()
    return {
        "tester_code": code,
        "role": role,
        "method": "browser automation on imported questionnaire stub",
        "questions_answered": answered,
        "duration_sec": duration,
        "within_10_minutes": duration <= 600,
        "status": "PASS" if duration <= 600 else "FAIL",
    }


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=CHROME)
        trials = [
            one_trial(browser, "TRIAL-01", "automated flow smoke test 1 (NOT a human trial)"),
            one_trial(browser, "TRIAL-02", "automated flow smoke test 2 (NOT a human trial)"),
        ]
        browser.close()
    # Merge: keep the human EM-* records (grounded in the platform answer
    # records) untouched, only refresh the TRIAL-* automation entries.
    path = ROOT / "docs" / "trial_fills.json"
    existing = json.loads(path.read_text(encoding="utf-8"))
    kept = [t for t in existing if not t.get("tester_code", "").startswith("TRIAL-")]
    merged = kept + trials
    path.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(trials, ensure_ascii=False))
    assert all(t["within_10_minutes"] for t in trials), "trial exceeded 10 minutes"


if __name__ == "__main__":
    main()
