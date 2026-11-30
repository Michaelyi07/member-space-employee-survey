# Analysis plan — anonymous employee survey

## Response-rate target (响应率目标)

- Target response rate (响应率) **>= 80%** of invited employees.
- Response rate (响应率) = valid submissions / distributed invites x 100.
- Valid = all required questions answered and duration >= 120s (screens out accidental submissions).
- Progress is tracked daily; a reminder is sent when rate < 60% at the midpoint.

## Charts to output

| Chart | Data source | Purpose |
|---|---|---|
| 频数分布条形图 (bar) | A1/A2, B1-B5, C1-C5, E1-E5, F2-F5 | Tool usage and time bands by frequency |
| 均值柱状图 (bar with mean line) | D1-D6 matrix (1-5, "不适用" excluded from mean) | Collaboration smoothness across six roles |
| 堆叠柱状图 (stacked bar) | F1 (1-5 scale) | AI willingness distribution |
| 分组柱状图 (grouped bar) | Every question in B/C/D/E/F cross-tabulated by A1 (job role) | Role-based differences |
| 横向对比条形图 | C1/C2/C3 | Weekly time on repetitive entry / search / reporting |
| 词频/主题归类表 | G1-G3 open questions | Qualitative themes (coded, no identifying text) |

## Cross-tabulation by job role

All quantitative questions in sections B, C, D, E and F are cross-tabulated
(交叉分析) by A1 (job role: front desk / operations / membership manager / BD /
finance / management / other). For each cell report frequency and mean where
applicable. D1-D6 are the collaboration 矩阵量表 (matrix-scale) questions;
report the "不适用" rate per role for each.

## Metrics and calculations

- 频次 (frequency): count and share of each option, overall and by role.
- 均值 (mean): arithmetic mean of 1-5 scale responses; "不适用" excluded.
- 差异解读: the difference in mean between the two lowest-scoring handoff
  pairs and the overall mean is used to prioritize collaboration fixes.
- 开放题: coded into themes; any identifying detail is removed at coding time.

## Privacy and quality controls

- No name, phone, employee ID or email is collected in any question (gate G3).
- Open questions explicitly instruct respondents not to write names or
  enterprise names; coding removes any such detail before reporting.
- Minimum cell size for role cross-tabs is 5; smaller cells are merged into
  "other" to avoid deductive disclosure.
- Duration distribution is reported to confirm the 10-minute design target.
