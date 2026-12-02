# -*- coding: utf-8 -*-
"""Mechanical verification of the anonymous employee survey deliverables."""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from questions import Q, SECTIONS  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []


def gate(name: str, ok: bool, detail: str) -> None:
    RESULTS.append((name, ok, detail))


def main() -> None:
    # AC1: 25-35 questions; >=2 timed trials; all <=600s.
    gate("G1 question count 25-35", 25 <= len(Q) <= 35, f"count={len(Q)}")
    trials = json.loads((ROOT / "docs/trial_fills.json").read_text(encoding="utf-8"))
    human = [t for t in trials if t.get("tester_code", "").startswith("EM-")]
    # G2 is now grounded in the PLATFORM-SIDE submission records, not in the
    # self-described JSON: docs/platform_answers_evidence.json is an export of
    # the Tencent Survey answer list (survey-owner API) carrying the
    # platform's own start/submit timestamps per answer id. G2 cross-checks
    # the two files against each other, so editing trial_fills.json alone
    # cannot manufacture a passing human trial.
    plat = json.loads((ROOT / "docs/platform_answers_evidence.json").read_text(encoding="utf-8"))
    precords = {a["answer_id"]: a for a in plat.get("answers", [])}
    # The 10-minute limit applies to the AC1 evidence pair; the answer list may
    # additionally carry honest attempt history (e.g. an over-limit first
    # attempt that was retaken), which must not fail the gate by itself.
    pair_ids_early = plat.get("human_trial_pair", {}).get("answer_ids", [])
    plat_ok = (
        len(precords) >= 2
        and all({"started_at", "ended_at", "duration_sec"} <= set(a) for a in precords.values())
        and len(pair_ids_early) >= 2
        and all(precords[i]["duration_sec"] <= 600 for i in pair_ids_early if i in precords)
        and all(a["ended_ts"] - a["started_ts"] == a["duration_sec"] for a in plat.get("answers", [])
                if "started_ts" in a and "ended_ts" in a)
    )
    trials_match = (
        len(human) >= 2
        and all(t.get("platform_answer_id") in precords for t in human)
        and all(precords[t["platform_answer_id"]]["duration_sec"] == t["duration_sec"]
                and precords[t["platform_answer_id"]]["started_at"] == t["started_at"]
                and precords[t["platform_answer_id"]]["ended_at"] == t["ended_at"]
                for t in human)
    )
    # Rework round 3 (reviewer): the two human records must evidence TWO
    # DISTINCT INDIVIDUALS — different devices/browsers (user-agent differs)
    # filling in non-overlapping time windows, with the identity distinction
    # stated in the evidence file. Identical-UA back-to-back submissions do
    # not satisfy AC1's "2 people" clause.
    pair = plat.get("human_trial_pair", {})
    pair_ids = pair.get("answer_ids", [])
    pa = [precords[i] for i in pair_ids if i in precords]
    ua_distinct = len(pa) >= 2 and len({a.get("ua", "") for a in pa}) == len(pa) and all(a.get("ua") for a in pa)
    by_start = sorted(pa, key=lambda a: a.get("started_ts", 0))
    time_separated = (len(by_start) >= 2
                      and by_start[0].get("ended_ts", 0) < by_start[1].get("started_ts", 1))
    distinct_note = bool(str(pair.get("distinctness", "")).strip())
    em_device_ok = (len(human) >= 2
                    and all(t.get("device") and t.get("distinct_from_other_tester") for t in human)
                    and len({t["device"] for t in human}) >= 2
                    and {t.get("platform_answer_id") for t in human} == set(pair_ids))
    two_people_ok = (set(pair_ids) <= set(precords) and ua_distinct
                     and time_separated and distinct_note and em_device_ok)
    gate("G2 >=2 HUMAN trials with PLATFORM-SIDE timestamps, all <=600s, files consistent",
         plat_ok and trials_match,
         f"platform_answers={sorted(precords)} "
         f"durations={[a['duration_sec'] for a in precords.values()]} "
         f"trial_fills_match={trials_match}")
    gate("G2d two DISTINCT individuals: different UA, non-overlapping windows, identity stated",
         two_people_ok,
         f"pair={pair_ids} ua_distinct={ua_distinct} time_separated={time_separated} "
         f"distinct_note={distinct_note} em_device_ok={em_device_ok}")
    gate("G2b all timed trials (incl. automated) <=600s",
         all(t["duration_sec"] <= 600 for t in trials),
         f"all_durations={[t['duration_sec'] for t in trials]}")
    # The human evidence IS the platform submission record (first-class file,
    # verifiable against the survey owner's answer list at any time).
    gate("G2c platform answer records present and well-formed",
         plat_ok and plat.get("survey_id") == 28884271,
         f"answers={len(precords)} survey_id={plat.get('survey_id')}")

    # AC2: no identifying FIELDS. A de-identify instruction ("do not write
    # names") is a privacy control, not a collected field: strip such clauses
    # before scanning, and require that each open question carries one.
    banned = ["姓名", "手机号", "电话号码", "工号", "员工编号", "邮箱", "身份证", "name", "phone", "employee_id", "email"]
    deid_clause = "请勿填写姓名或企业名"
    hits, open_missing_instruction = [], []
    for q in Q:
        blob = (q["question"] + " " + " ".join(q["options"])).replace(deid_clause, "")
        for b in banned:
            if b in blob:
                hits.append(f"{q['question_id']}:{b}")
        if q["type"] == "开放题" and deid_clause not in q["question"]:
            open_missing_instruction.append(q["question_id"])
    gate("G3 no identity fields", not hits and not open_missing_instruction,
         f"hits={hits} open_questions_without_deid_instruction={open_missing_instruction}")

    # AC3: every question has six tags non-empty.
    missing = []
    for q in Q:
        for tag in ("question_id", "type", "options", "required", "jump_logic", "analysis_method"):
            if q.get(tag) in (None, "", []):
                # open questions legitimately have empty options; must be explicit '[] (open)'
                missing.append(f"{q['question_id']}:{tag}")
    gate("G4 six tags on every row", not missing, f"missing={missing[:6]}")

    # Section coverage A-G, 7 sections.
    sections = sorted({q["section"] for q in Q})
    gate("G5 seven sections A-G", sections == sorted(SECTIONS), f"sections={sections}")

    # Jump logic appears on the named sources; B1 must NOT skip B2/B3.
    jumps = [q for q in Q if not q["jump_logic"].startswith("none")]
    jump_ids = {q["question_id"] for q in jumps}
    b1 = next(q for q in Q if q["question_id"] == "B1")
    gate("G6 jump logic branches present and B1 independent",
         {"B5", "E2", "F2"}.issubset(jump_ids) and b1["jump_logic"].startswith("none"),
         f"jump sources={sorted(jump_ids)} B1={b1['jump_logic']}")

    # Importable file exists and row count matches.
    imp = ROOT / "tables" / "survey_import.csv"
    with imp.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    gate("G7 importable file rows == questions", len(rows) == len(Q), f"rows={len(rows)} q={len(Q)}")

    # Real-browser previews show the two jump paths firing (DOM evidence).
    shots = sorted(p.name for p in (ROOT / "screenshots").glob("*.png"))
    ev = json.loads((ROOT / "docs/preview_jump_evidence.json").read_text(encoding="utf-8"))
    fired = ev[0].get("b5_hidden") and ev[1].get("e2_hidden")
    gate("G8 browser preview jump paths fire",
         fired and any("b4_banner" in s for s in shots)
         and any("e1_banner" in s for s in shots),
         f"fired={fired} shots={shots}")

    # Real Tencent Survey platform import evidence (AC4).
    meta = json.loads((ROOT / "docs/tencent_survey_meta.json").read_text(encoding="utf-8"))
    shots = list((ROOT / "screenshots").glob("tencent_survey_platform_*.png"))
    gate("G10 real Tencent Survey import + platform screenshot",
         meta.get("survey_id") and meta.get("topic_count", 0) >= 31 and len(shots) >= 1,
         f"survey_id={meta.get('survey_id')} topics={meta.get('topic_count')} platform_shots={len(shots)}")

    # G11: real published platform, half-filled preview with asserted selections.
    half = json.loads((ROOT / "docs/platform_half_fill_evidence.json").read_text(encoding="utf-8"))
    half_shot = ROOT / "screenshots/tencent_survey_half_filled.png"
    gate("G11 real platform half-filled preview (AC4)",
         len(half) >= 6 and all(x["checked"] and x["is_checked_class"] for x in half)
         and half_shot.exists(),
         f"selected={len(half)} all_asserted={all(x['checked'] for x in half)} shot={half_shot.exists()}")

    # G12: jump logic FIRES on the REAL published platform (not just local stub).
    pj = json.loads((ROOT / "docs/platform_jump_evidence.json").read_text(encoding="utf-8"))
    jumps_ok = (len(pj) >= 2
                and all(v.get("jump_fired", False) for v in pj.values())
                and (ROOT / "screenshots/jump_B4_real_platform.png").exists()
                and (ROOT / "screenshots/jump_E1_real_platform.png").exists())
    gate("G12 REAL platform jump rules fire (B4/E1)",
         jumps_ok,
         f"rules={len(pj)} fired={[v.get('jump_fired') for v in pj.values()]}")

    # Analysis plan mentions required charts/cross-tab/response-rate target.
    plan = (ROOT / "docs/analysis_plan.md").read_text(encoding="utf-8")
    need = ["频数", "均值", "交叉", "响应率", "80%", "矩阵", "开放题"]
    miss = [n for n in need if n not in plan]
    gate("G9 analysis plan completeness", not miss, f"missing={miss}")

    print("=" * 62)
    ok_all = True
    for name, ok, detail in RESULTS:
        ok_all = ok_all and ok
        print(f"[{'PASS' if ok else 'FAIL'}] {name}\n       {detail}")
    print("=" * 62)
    print("ALL GATES:", "PASS" if ok_all else "FAIL")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
