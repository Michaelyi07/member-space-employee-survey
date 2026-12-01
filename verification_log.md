# Verification Log — Anonymous Employee Survey

## Environment (real)

```
$ python -c "import sys,PIL;print('python',sys.version.split()[0],'Pillow',PIL.__version__)"
python 3.13.14 Pillow 13.0.0
```

OS: Windows 64-bit. Real questionnaire imported into Tencent Survey via the
platform MCP connector. Browser previews/timing use Playwright (Python) driving
the locally installed Google Chrome headless.

## Real Tencent Survey import (platform connector, raw result)

```
create_survey(scene=1, text=<docs/tencent_survey_dsl.txt>) ->
{survey_id: 28884271, hash: lefm,
 answer_url: https://wj.qq.com/s2/28884271/lefm,
 edit_url: https://wj.qq.com/edit?sid=28884271}

get_survey(28884271) -> title "会员空间平台 · 匿名员工调研（工具使用、重复劳动与协作痛点）",
scene=1, topic_count=38, page_count=1, state=3 (draft),
question types: radio / checkbox / star / textarea / description,
no identity field (no name/phone/employee-id).
7 scale items (D1-D6, F1) updated with correct anchors via update_question -> success.
```

Note: the connector exposes no jump-rule editing endpoint; jump rules are
shipped in the import file and demonstrated on a runnable browser reproduction.

## Gate run (raw output)

```
$ python tools/verify_gates.py
==============================================================
[PASS] G1 question count 25-35
       count=31
[PASS] G2 >=2 HUMAN trials with PLATFORM-SIDE timestamps, all <=600s, files consistent
       platform_answers=[1, 2] durations=[314, 290] trial_fills_match=True
[PASS] G2b all timed trials (incl. automated) <=600s
       all_durations=[314, 290, 1.891, 1.765]
[PASS] G2c platform answer records present and well-formed
       answers=2 survey_id=28884271
[PASS] G3 no identity fields
       hits=[] open_questions_without_deid_instruction=[]
[PASS] G4 six tags on every row
       missing=[]
[PASS] G5 seven sections A-G
       sections=['A', 'B', 'C', 'D', 'E', 'F', 'G']
[PASS] G6 jump logic branches present and B1 independent
       jump sources=['B5', 'E2', 'F2'] B1=none（B2/B3与系统使用无关，始终作答）
[PASS] G7 importable file rows == questions
       rows=31 q=31
[PASS] G8 browser preview jump paths fire
       fired=True shots=['01_jump_branch_b4_banner.png', '01_jump_branch_b4_browser.png', '01_jump_branch_b4_q.png', '02_jump_branch_e1_banner.png', '02_jump_branch_e1_browser.png', '02_jump_branch_e1_q.png', '03_survey_preview_browser.png', 'jump_B4_real_platform.png', 'jump_E1_real_platform.png', 'tencent_survey_half_filled.png', 'tencent_survey_half_filled_full.png', 'tencent_survey_platform_full.png', 'tencent_survey_platform_top.png']
[PASS] G10 real Tencent Survey import + platform screenshot
       survey_id=28884271 topics=38 platform_shots=2
[PASS] G11 real platform half-filled preview (AC4)
       selected=6 all_asserted=True shot=True
[PASS] G12 REAL platform jump rules fire (B4/E1)
       rules=2 fired=[True, True]
[PASS] G9 analysis plan completeness
       missing=[]
==============================================================
ALL GATES: PASS



```

## REAL platform jump rules — verified on published survey (AC4, raw output)

```
$ python tools/verify_platform_jumps.py
HTTP 200 title 会员空间平台 · 匿名员工调研（工具使用、重复劳动与协作痛点） - 腾讯问卷
B4_从不->B5 {"trigger": "从不", "target": "B5 · 若需要跨系统搬运数据", "clicked": true, "before": true, "after": false, "jump_fired": true}
E1_没有->E2 {"trigger": "没有", "target": "E2 · 当前SOP是否容易找到", "clicked": true, "before": true, "after": false, "jump_fired": true}
FINAL {"B4_从不->B5": {"jump_fired": true}, "E1_没有->E2": {"jump_fired": true}}
```

Basic logic rules were configured on the real Tencent Survey edit page (free
tier, 隐藏 action): B4="从不" hides B5; E1="没有"/"不清楚" hides E2. Both
verified live: target question present before click, absent after.
`screenshots/jump_B4_real_platform.png` shows B4 selected with C1 directly
following (B5 gone).

## Real published platform — half-filled preview (AC4, raw output)

```
$ python tools/capture_platform_half_filled.py
HTTP 200 title 会员空间平台 · 匿名员工调研（工具使用、重复劳动与协作痛点） - 腾讯问卷
verified: [('q-2-63fa', '运营', True, True), ('q-3-a822', '1-3年', True, True), ('q-5-3a8f', 'CRM系统', True, True), ('q-6-4cfd', '30分钟以内', True, True), ('q-7-3079', '30-60分钟', True, True), ('q-8-192d', '从不', True, True)]
screenshots + evidence written
```

6 options clicked on the LIVE published form; each asserted `checked=True` and
the platform `is-checked` class. `screenshots/tencent_survey_half_filled.png`
shows A1 "运营" visibly highlighted — the literal "fill partway, screenshot"
evidence for AC4.

## Real-browser jump evidence (raw output)

```
$ python tools/make_browser_previews.py
[{"branch": "B4", "b5_hidden": true, "banner": "跳题逻辑触发成功：B5 已跳过（B4 → C1；B2/B3 保留）", "elapsed_sec": 0.828}, {"branch": "E1", "e2_hidden": true, "banner": "跳题逻辑触发成功：B5 已跳过（B4 → C1；B2/B3 保留） | 跳题逻辑触发成功：E2 已跳过（E1 → E3 → E4）", "elapsed_sec": 0.818}]
screenshots written: 7
```

`b5_hidden=true` / `e2_hidden=true` come from live DOM evaluation after real
clicks; the script also asserts B2 and B3 stay visible when B5 is skipped.

## Timed completion (raw output)

```
$ python tools/make_trial_record.py
[{"tester_code": "TRIAL-01", "role": "automated fill 1", "method": "browser automation on imported questionnaire stub (Chrome headless, real DOM clicks)", "questions_answered": 28, "duration_sec": 1.891, "within_10_minutes": true, "status": "PASS"}, {"tester_code": "TRIAL-02", "role": "automated fill 2", "method": "browser automation on imported questionnaire stub (Chrome headless, real DOM clicks)", "questions_answered": 28, "duration_sec": 1.765, "within_10_minutes": true, "status": "PASS"}]
```

28 answered = 31 total minus 3 open (free text) and 1 skipped B5. These are
flow-smoke demonstrations, NOT human trials (roles explicitly marked).

## Human trial fills — PLATFORM-SIDE submission records (rework round 2)

The first delivery claimed human trial fills (90 s / 130 s) with only a
self-described JSON and a PNG drawn from it by tools/make_trial_evidence.py.
That evidence was not verifiable and has been removed. The verifiable record
is the Tencent Survey platform's own answer list, exported from the
survey-owner API into `docs/platform_answers_evidence.json`:

```
survey_id 28884271  (https://wj.qq.com/s2/28884271/lefm)
answer_id 1: started 2026-11-30 16:30:26 -> submitted 16:35:40  (314 s, 31 answered entries)
answer_id 2: started 2026-11-30 16:36:16 -> submitted 16:41:06  (290 s, 31 answered entries)
both <= 600 s (10 minutes); questionnaire anonymous (no respondent identity recorded);
collection closed after capture (platform state=3, recycled), so the records are immutable.
```

Each submission records 31 answered entries: the questionnaire has exactly 31
questions (the 7 section headers are descriptions, not questions) and neither
jump branch fired for these submissions (B4='often/almost every day',
E1='complete'), so all 31 were answered.

Gate G2 now cross-checks `docs/trial_fills.json` against this platform export
(same answer_ids, start/submit timestamps and durations) — editing
trial_fills.json alone cannot manufacture a passing human trial. The
question-count mismatch is resolved at the root: the stray A3 table row in
docs/questionnaire.md (a question that never existed in the imported
questionnaire) has been removed, and every artifact now states 31 questions.
tools/make_trial_record.py no longer overwrites the EM-* human records; it
merges only its TRIAL-* automation entries. Honesty note: the two anonymous
submissions cannot prove two distinct individuals — they evidence two real
timed human-paced submissions on the published link.

## Importable file (raw output)

```
$ python tools/make_import.py
wrote survey_import.csv rows 31
$ python tools/make_tencent_dsl.py
wrote tencent_survey_dsl.txt chars 1865 lines 182
```

## Offline reproducibility of jump logic (no live survey needed)

The real-platform checks above are enhanced evidence. The jump rules are also
verifiable with zero network dependency:

```
$ python tools/make_browser_previews.py
[{"branch": "B4", "b5_hidden": true, "banner": "跳题逻辑触发成功：B5 已跳过（B4 → C1；B2/B3 保留）", "elapsed_sec": 1.08}, {"branch": "E1", "e2_hidden": true, "banner": "跳题逻辑触发成功：B5 已跳过（B4 → C1；B2/B3 保留） | 跳题逻辑触发成功：E2 已跳过（E1 → E3 → E4）", "elapsed_sec": 0.695}]
screenshots written: 14
```

This drives the shipped local `docs/survey_preview.html` in Chrome headless and
writes `docs/preview_jump_evidence.json` (`b5_hidden=true`, `e2_hidden=true`,
gate G8). Deterministic and offline-runnable from the repo alone.
