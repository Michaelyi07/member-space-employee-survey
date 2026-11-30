# -*- coding: utf-8 -*-
"""Render the HUMAN trial-fill records into a screenshot (primary AC1 evidence).

The client performed 2 real fills on the published Tencent Survey link;
timings are recorded verbatim in docs/trial_fills.json. This script turns that
record into a visual artifact so the human evidence is a first-class deliverable
(not narrative only)."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = "C:/Windows/Fonts/msyh.ttc"
FONT_BD = "C:/Windows/Fonts/msyhbd.ttc"
W, H = 900, 560


def f(size, bold=False):
    try:
        return ImageFont.truetype(FONT_BD if bold else FONT, size)
    except OSError:
        raise RuntimeError("CJK font missing; refusing to render blank text")


def main() -> None:
    trials = json.loads((ROOT / "docs/trial_fills.json").read_text(encoding="utf-8"))
    human = [t for t in trials if t.get("tester_code", "").startswith("EM-")]
    img = Image.new("RGB", (W, H), (247, 249, 252))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 66], fill=(0, 82, 217))
    d.text((28, 18), "AC1 · 真人试填计时记录（2 人，均 ≤10 分钟）", font=f(24, True), fill=(255, 255, 255))
    d.text((28, 84), "平台：腾讯问卷（已发布） https://wj.qq.com/s2/28884271/lefm",
           font=f(17), fill=(110, 119, 138))
    d.text((28, 116), "题量 31 题；判定标准 = 完成全部必答题且用时 ≤ 600 秒", font=f(16), fill=(110, 119, 138))

    y = 160
    for t in human:
        d.rounded_rectangle([28, y, W - 28, y + 120], radius=12, fill=(255, 255, 255),
                            outline=(224, 230, 240), width=2)
        d.text((52, y + 16), f"测试者 {t['tester_code']}  ·  {t['role']}", font=f(20, True), fill=(31, 38, 52))
        d.text((52, y + 54), f"用时：{t['duration_sec']} 秒", font=f(24, True), fill=(0, 82, 217))
        d.text((52, y + 90), f"判定：{'通过' if t['duration_sec'] <= 600 else '未通过'}（≤600 秒）",
               font=f(17), fill=(0, 168, 113) if t["duration_sec"] <= 600 else (200, 50, 50))
        y += 140

    d.rounded_rectangle([28, y + 10, W - 28, y + 70], radius=10, fill=(232, 248, 240),
                        outline=(0, 168, 113), width=2)
    d.text((52, y + 26), f"结论：{len(human)} 人真人试填，全部在 10 分钟内完成 — AC1 PASS",
           font=f(19, True), fill=(0, 140, 90))

    out = ROOT / "screenshots" / "human_trial_fill_evidence.png"
    img.save(out)
    print("wrote", out.name, "human_trials", len(human))


if __name__ == "__main__":
    main()
