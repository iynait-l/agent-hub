# Editorial synthesis and figure selection policy

## Unit of reasoning

Every slide is an argument, not a paragraph summary: `claim → 2–3 verified reasons → direct visual proof → limits`. Extract claims and evidence from the DOCX before selecting a chart. State what is happening, whose data it is, when, why it matters and what cannot be inferred.

## Source fidelity rules

- Record the exact measure: `tax payments + late fees + fines` is **not** interchangeable with tax expense or tax revenue.
- `现金税负率 TTM = 支付的各项税费 TTM 合计 / 营业收入 TTM 合计` and `有效所得税率 TTM = 所得税费用 TTM 合计 / 利润总额 TTM 合计`; do not mix or relabel.
- Translate 114.6 亿元 only with explicit conversion; never write “114.6 billion RMB”. 114.6 亿元 corresponds to 11.46 billion RMB, if conversion is needed.
- Distinguish changes in `%` from changes in percentage points. For 4.84% versus 4.85%, write `环比−0.01个百分点`.
- Maintain exact data cut-offs and effective dates (e.g., 2026-11-06, 2026Q3, 2026-09-01). A figure's time horizon may differ from the narrative date.
- Preserve qualifying sample restrictions (e.g., company set, 2025 parent-attributable profit denominator). Never describe a median sample-company impact as the market-wide impact.
- “历史税务审查” does not mechanically imply retrospective earnings restatement; prior-period correction only follows applicable accounting materiality/standards.
- A chart may substantiate association without showing policy causality. Avoid “金税四期导致所有企业税负上升”; the report says aggregate burden is basically stable.

## Exhibit decision tree

1. Does the candidate figure directly answer the slide claim? If not, reject.
2. Can its series/rows and units be recovered from the DOCX native chart, table or linked workbook? If yes, reconstruct natively.
3. Is the original a diagram/bitmap but semantically exact? Rebuild as shapes only when all text, arrows and branching semantics are verified; otherwise reuse original high-resolution asset with citation and flag as non-editable.
4. Is a table too dense? Keep its DOCX format, start at 12pt, redistribute row heights and adjust the table font size when needed for fit. Preserve the full table where possible. Select rows only when analytically justified, keeping qualifiers and effective dates visible; do not remove exceptions to create a misleading conclusion.
5. When two exhibits repeat the same fact, prefer a single clearer visual. When multiple exhibits support different aspects of one claim, use the `bar_plus_table` or `dual_line` layout.
6. If the exhibit conflicts with textual description, do not choose a winner silently; record conflict and follow DOCX authoritative period/definition or request review.

## Rewriting discipline

- Titles: short, strong, and accurate. Aim at a single line at 30pt (prefer <=34 fullwidth Chinese characters, depending on glyph width). Never force a fixed number if fit is compromised.
- Bullet statements: one substantiated point per bullet, ideally <=50 fullwidth-equivalent characters each. Keep the total within the bullet box; in two-chart layouts, 3 single-line bullets is the ceiling. Use two bullets for dense topics.
- Explanatory prose should contain the conclusion and one decisive number, rather than all figures from the report.
- Use Chinese financial research terminology and limit Latin abbreviations to standard terms (TTM, ROE, etc.).
- Exclude tangential facts from other sections, marketing claims and unsupported extrapolations.

## Private QA records

For each slide include `source_anchors`, `exhibit_ids`, `source_note`, `data_quality`, `editability_status`, and `review_notes`. Record whether a figure was (a) rebuilt from native data, (b) edited table, (c) redrawn diagram, or (d) unchanged image. All numbers in slides must be traceable to source anchors or documented calculations. 


## Delivery and annotation rule (v2.3)

Deliver only the requested presentation by default. Retain source captions and essential original qualifications, keeping 注 in the same paragraph as 资料来源. Keep selection, implementation, source-discrepancy and QA records outside the presentation and speaker notes. Do not add extra notes or automatically deliver workpapers. The current reference formatting overrides older sizes and geometry in examples.


Table format is governed by the source DOCX, not the PPTX table theme. Preserve its structure and emphasis, with table text in `#000066`, only source-black horizontal rules recolored to `#000066`, and all other rule colors preserved. Use 12pt initially; adjust table font size only if needed to fit. See `references/docx_tables.md`.
