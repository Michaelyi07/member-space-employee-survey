# Anonymous Employee Survey — Tool Usage, Repetitive Work & Collaboration Pain Points

31 questions across 7 sections (A-G), designed for ~10-minute completion.
Anonymous by construction: no name, phone, employee ID or email field.
All content is fictional/generic; no client name appears.

## What is inside

| Path | Content |
|---|---|
| `tools/questions.py` | Question source of truth (31 rows, six tags each) |
| `docs/questionnaire.md` | Human-readable question document with all six tags per row |
| `tables/survey_import.csv` | Importable file for Tencent Survey / Wenjuanxing (31 rows, 8 columns) |
| `screenshots/tencent_survey_platform_top.png`, `screenshots/tencent_survey_platform_full.png` | Real Tencent Survey platform pages after import |
| `screenshots/01_jump_branch_b4_banner.png`, `screenshots/02_jump_branch_e1_banner.png` | Browser previews showing jump logic firing |
| `docs/trial_fills.json` | Two human trial fills (distinct testers, distinct devices) cross-referenced to platform answer records, plus 2 automation flow-smoke runs |
| `docs/tencent_survey_meta.json` | Real Tencent Survey import: survey_id 28884271, 38 topic nodes |
| `screenshots/tencent_survey_platform_*.png` | Real platform pages captured after import |
| `docs/analysis_plan.md` | Charts, cross-tabs by job role, response-rate target >= 80% |
| `tools/verify_gates.py` | Nine mechanical gates |
| `verification_log.md` | Real commands and raw outputs |

## Deliverable → acceptance mapping

- **AC1** (25–35 questions; >=2 people trial-fill with timing, all within 10 min):
  31 questions (G1); TWO DISTINCT HUMAN testers on the published link — answer_id 3
  (192 s, Windows desktop Chrome) and answer_id 5 (262 s, HONOR Android phone,
  WeChat in-app browser): different user-agents, non-overlapping time windows,
  both <= 600 s (G2 + G2d); the platform answer list keeps the honest attempt
  history (an over-limit first attempt excluded from the pair).
- **AC2** (no identity fields): banned-field scan with de-identify clause
  handling; each open question carries "do not write names or enterprise names"
  (G3).
- **AC3** (six tags on every question): `question_id/type/options/required/
  jump_logic/analysis_method` all non-empty (G4).
- **AC4** (post-import preview screenshots with jump logic firing): four PNGs;
  `jump_B4_real_platform.png` shows B4 "never" → B5 skipped on the live platform;
  `jump_E1_real_platform.png` shows E1 "none" → E2 skipped (G12); browser
  banners `01_/02_jump_branch_*_banner.png` show both paths in the DOM (G8).

## Jump logic (implemented in the import file and shown in previews)

1. B4 = "从不" → skip B5, go to C1; B2/B3 stay visible.
2. E1 = "没有" / "不清楚" → skip E2, go to E4.
3. F1 = 1 or 2 → highlight accuracy/privacy items in F2 (no skip).

## Import and verification

```bash
python tools/make_import.py
python tools/make_previews.py
python tools/verify_gates.py
```

The import CSV uses UTF-8 with BOM for direct upload to Tencent Survey or
Wenjuanxing. Column names are Chinese labels matching those platforms' bulk
import templates; platform-specific mapping is done at import time.
