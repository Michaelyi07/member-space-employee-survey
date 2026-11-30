# -*- coding: utf-8 -*-
"""Build the Tencent Survey plain-text DSL from the question source.

Maps our question types to the platform's DSL syntax. No identifying fields.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from questions import Q, SECTIONS  # noqa: E402

SECTION_TITLES = {
    "A": "A · 基本信息（仅岗位类别与年限区间，不采集身份信息）",
    "B": "B · 工具使用",
    "C": "C · 重复劳动与信息查找",
    "D": "D · 协作痛点（1-5量表）",
    "E": "E · SOP与知识",
    "F": "F · 员工AI助手意愿与顾虑",
    "G": "G · 开放题（请勿填写姓名或企业名）",
}

TYPE_MAP = {
    "单选": "单选题",
    "多选": "多选题",
    "量表1-5": "量表题",
    # D1-D6 are six independent 1-5 scales; together they form the 6x5 matrix.
    # Import each as a scale question (avoids duplicating six sub-rows x6).
    "量表1-5（D段构成6x5矩阵）": "量表题",
    "开放题": "多行文本题",
}


def build() -> str:
    lines = [
        "会员空间平台 · 匿名员工调研（工具使用、重复劳动与协作痛点）",
        "本问卷匿名，仅用于改进工作流程。请勿填写姓名、手机号、工号或企业名。预计用时不超过 10 分钟。",
        "",
    ]
    current = None
    for q in Q:
        sec = q["section"]
        if sec != current:
            current = sec
            # A paragraph-description question is a legal DSL type and serves
            # as the section heading (only "=== 分页 ===" is a legal page break).
            lines.append(f"{SECTION_TITLES[sec]}[段落说明]")
            lines.append("")
        dtype = TYPE_MAP[q["type"]]
        req = "必答" if q["required"] == "是" else "选答"
        title = f'{q["question_id"]} · {q["question"]}[{dtype}][{req}]'
        lines.append(title)
        if q["type"] == "开放题":
            pass
        elif dtype == "量表题":
            lines.append("1~5")
        elif dtype == "矩阵量表题":
            # Each D1-D6 is an independent 1-5 scale; the six items together
            # form the collaboration matrix. Use a plain scale per item so the
            # import does not duplicate six sub-rows into each question.
            lines.append("1~5")
        else:
            for opt in q["options"]:
                lines.append(opt)
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    dsl = build()
    out = ROOT / "docs" / "tencent_survey_dsl.txt"
    out.write_text(dsl, encoding="utf-8")
    print("wrote", out.name, "chars", len(dsl), "lines", len(dsl.splitlines()))


if __name__ == "__main__":
    main()
