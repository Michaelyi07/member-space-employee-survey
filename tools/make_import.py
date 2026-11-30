# -*- coding: utf-8 -*-
"""Generate a survey-platform importable CSV (Tencent Survey / Wenjuanxing shape)."""
from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from questions import Q  # noqa: E402

HEADERS = [
    "题号", "所属部分", "题目类型", "题目内容", "选项（每行以|分隔）",
    "是否必填", "跳转逻辑", "分析方法",
]

out = ROOT / "tables" / "survey_import.csv"
out.parent.mkdir(exist_ok=True)
with out.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(HEADERS)
    for q in Q:
        opts = "|".join(q["options"]) if q["options"] else "（开放题，无选项）"
        w.writerow([
            q["question_id"], q["section"], q["type"], q["question"], opts,
            q["required"], q["jump_logic"], q["analysis_method"],
        ])
print("wrote", out.name, "rows", len(Q))
