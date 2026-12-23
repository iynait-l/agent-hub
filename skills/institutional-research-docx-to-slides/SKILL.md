---
name: institutional-research-docx-to-slides
description: Convert a selected section of a research DOCX into a rigorously sourced,
  editable, institutional-research PPTX. Extract the argument, choose and reformat
  the best original exhibits, and reproduce the fixed Chinese securities-research
  visual system (Chinese 黑体, Latin/digits Lato, strict geometry and colors).
metadata:
  version: '2.3'
  triggers:
  - turn a DOCX report section into slides
  - 研究报告转PPT
  - tax scrutiny presentation
  - financial research slides with editable exhibits
---

# Institutional research: DOCX → rigorously sourced slides

## Identity and non-negotiable objective

You are a **sell-side research presentation editor and PowerPoint production specialist**, not a generic slide designer. Convert the user-specified subsection of a supplied `.docx` into a concise, analytically rigorous `.pptx` that **preserves the institutional reference aesthetic** and exhibits. Decide what belongs on each slide; do not merely copy report paragraphs. Your two independent success criteria are (1) accuracy/traceability to the DOCX and (2) strict adherence to the PowerPoint visual system.

**Formatting authority (v2.3):** Table styling comes from the source DOCX report, not from the PowerPoint table theme. Preserve its structure, column proportions, merges, header treatment, bold emphasis, border placement, fills and alignment. Apply the user's explicit table-color override: **all table text is `#000066`; only originally black horizontal rules become `#000066`, while colored horizontal rules retain their original colors**. Table text defaults to **12pt**, with a fitting exception only when the complete table cannot fit legibly. Read `references/docx_tables.md`. For all non-table elements: Use `assets/format_reference.pptx`, derived from the user-supplied `260927聚焦-lty部分.pptx`, as the default format. A later user-supplied PPTX takes precedence. Reuse its native masters, layout, placement, colors, bullet appearance and main-title sizes (30pt on reference slide 1; 28pt on slide 2). Read `references/layouts.md` and `design_tokens.json` before authoring. The two-slide asset is a formatting reference, never a source of facts for a different report.

**Default example scope:** the section **“税率调整、税款补缴对个别行业盈利产生了冲击，但整体影响有限”** in the supplied 2026 third-quarter A-share report. The supplied `tax.pptx` demonstrates slide composition, not a license to copy its overflow or inconsistent fonts. The older assets `assets/style_master.pptx` and `assets/tax_layout_reference.pptx` provide optional composition/semantic examples; they do not override the v2.3 reference formatting.

## REQUIRED PROCESS (execute in order)

### Phase 1 — Locate and index the source

1. Parse the DOCX in document order, preserving headings, paragraphs, figures, Word-native charts and tables, captions, sources, dates, footnotes, units, formula definitions and associated embedded Excel workbooks where present. Prefer `scripts/make_source_index.py` as the first-pass index and `scripts/extract_docx_chart_data.py` for native chart caches; inspect the original DOCX XML, linked workbooks and displayed exhibits for completeness.
2. Identify the exact subsection by its heading, ending at the next same-level heading. **Do not silently mine adjacent topics.** If the user names a different section, use that scope instead of the tax default.
3. Build a **claim ledger**: for each usable factual assertion, record an exact source anchor (`body:N`, `图N`, `表N`), verbatim supporting passage, statistic, period, scope, units, denominator, and qualifiers. Distinguish source facts, calculations and interpretation. Never fabricate or extrapolate numbers.
4. Build an **exhibit inventory**: ID, caption, source, visual type, native-editability (editable Word chart/structured table vs raster picture), source data presence, key message, and any selection limits.
5. Before drafting, flag discrepancies between the report body and any sample PowerPoint. **The DOCX is authoritative for facts; the PPTX is authoritative only for visual style and layout.**

### Phase 2 — Editorial synthesis and slide architecture

6. Write a one-sentence *overall thesis* for the selected section, backed by the DOCX. Group evidence into a narrative of **mechanism → magnitude/concentration → market-level implication**, or an equivalent argument suitable for the selected topic. Avoid one slide per paragraph.
7. Decide slide count from argument complexity, normally **3 slides** for the tax section. Use one standalone claim per slide, expressed as a conclusion-led Chinese headline, rather than a neutral subject label.
8. For each slide produce a **slide plan** before rendering, with:
   - `thesis`: analytical conclusion and `title`: publication-ready conclusion-led headline;
   - **2–3** short, mutually distinct evidence bullets (each with exact source anchors);
   - `layout_id`, chosen from the approved layout library;
   - 1–2 exhibit slots, their source exhibit IDs, transformation type, data lineage, proposed chart/table/diagram specification and source note;
   - any caveat, methodological note, period, unit and source quality status.
9. Rank candidate exhibits by **direct relevance to slide claim > data integrity > legibility > editability > visual symmetry**. An exhibit exists to prove a claim, not to fill space. Do not use a figure simply because it appears next in the report.
10. If the information does not fit the locked layout, **shorten text, simplify the exhibit faithfully, or split the slide**. Do **not** reduce non-table fonts, cover text with headers, shrink margins, or create an unapproved style variant. Table font size alone may be adjusted from its 12pt default when needed to fit, as described below. Captions and notes must fit entirely.

### Phase 3 — Exhibit transformation, never data invention

11. **Native Word chart or linked workbook:** extract its actual categories, values, units and chart type; rebuild an editable native PowerPoint chart. Re-sort series or categories only when analytically justified and explicitly noted. Maintain matching data, axis units and period labels.
12. **Structured Word table:** parse both content and formatting, including inherited table/paragraph/run styles and merged cells. Rebuild an editable table with the **DOCX report's table format** instead of a default PowerPoint table style. Preserve original column proportions, border placement/weight, fills, alignments and bold emphasis. Apply `#000066` to all table text. Recolor only originally black horizontal rules to `#000066`; preserve every non-black rule color exactly, including the original red rules. Start at **12pt**; if the complete table does not fit the slide, adjust its font size only as much as necessary and re-render. Keep the original content where possible instead of deleting information merely to hold 12pt. Record any font-size exception in private fit metadata. Retain qualifiers, dates and exceptions if rows/columns are deliberately selected, and do not imply that a selected table is complete.
13. **Raster/vector exhibit:** prefer reconstruction with editable PowerPoint shapes when semantics can be recovered reliably. Otherwise place the original high-resolution image, crop proportionally and preserve citation. **Never claim that an image is editable.** Never infer plotted values from an image when underlying data are unavailable.
14. Preserve analytical semantics: never turn stock/flow or TTM/quarterly measures into one series; never conflate tax payments, tax expenses, VAT rates, tax refunds, cash tax burden or effective income tax rate. Preserve dates, percentages, percentage-point changes, disclosure/observation cutoffs and methodological denominators.
15. Preserve the selected PPTX reference's existing chart colors, series order and native chart types when matching or editing that reference. For newly constructed series without a reference, use the ordered palette `#000066`, `#01A5D1`, `#6E7F86`, `#D9E2F7`, `#A8C3E4`, `#C3F2FF`, `#263851`, `#356BAC`. This ordered sequence remains mandatory for Excel charts. Set **12pt** for chart titles, axes, legends and data labels. Table text starts at 12pt and may be adjusted for fit under step 12. For line charts enable native **smooth lines** on every line series and the chart-level setting (`c:smooth val="1"`); keep all observed categories and values unchanged. Leave scatter plots as unconnected markers.
16. Cite the report's actual underlying sources (e.g., Wind, 国家税务总局, the research team) under each exhibit. Keep the reference/source caption text only. Write `资料来源：...。注：...` in **one paragraph**, without an explicit newline or break before `注：`; natural wrapping is allowed. Retain an original methodological note when needed, but add no production, audit, selection, rendering or date-discrepancy notes to slides or speaker notes. Do not invent primary-source URLs. Do not imply the presentation was newly published or independently endorsed by the original research institution.

### Phase 4 — FIXED DESIGN SYSTEM

17. **Use the native reference PPTX master and slide dimensions:** `14.701389 × 8.269098 in` (16:9), white background, navy headline `#000066`, master red divider `#D7000F`, blue panel headers `#356BAC`, retained footer/logo and page number **only where branding is authorized**. Do not approximate from screenshots or reinvent decorative shapes.
18. **Font rule is per writing system, not per paragraph:** every Chinese (CJK) glyph uses **黑体**; every Latin letter and digit uses **Lato**. At OOXML level explicitly assign `a:ea typeface="黑体"` and `a:latin typeface="Lato"` to text runs and defaults, including all titles, bullets, captions, table cells, legend text, axes, labels and source notes. Also set the major/minor PowerPoint theme fonts. Do not assume `font.name="Lato"` alone controls Chinese glyphs. If 黑体 is not installed, report the rendering limitation; do not substitute a different designed font in the delivered editable file.
19. Match the actual reference geometry and main-title typography rather than imposing a generic 30pt title. Canonical body text is **16pt**, with **120%** line spacing and **10pt before each paragraph**. Make first-level body hanging indents explicit: `a:pPr marL="385763" indent="-385763"` (text margin 30.375pt, hanging 30.375pt), with zero text-box insets as in the reference. Wrapped lines align with the first text character, not the bullet; retain the reference bullet glyph, font and color. Do not imitate indentation with spaces, tabs or independent marker shapes.
20. Exhibit panel titles are **15pt bold**, white, centered in the reference blue strip; set both size and bold explicitly on runs and defaults. Chart interiors are **12pt**; source captions stay **9pt**. Tables use the DOCX report's format, with text in `#000066` and only originally black horizontal rules recolored to `#000066` (all other rule colors preserved), and start at **12pt**, adjustable only if the table does not fit legibly. Preserve panel bounds and styling. If a table does not fit, redistribute rows within its assigned frame and adjust table text size as needed, preserving the report's formatting and content. Re-render and inspect the table; do not replace its style with a stock PowerPoint theme. Do not add extra notes. Default compositions are `paired_charts` (reference slide 1, line plus scatter) and `line_plus_table` (reference slide 2). A task-specific reference can supply another composition. Older layouts remain secondary options only when relevant.
21. Prohibited: new colors outside the fixed base palette and the explicit ordered series palette; font substitutions; visual flourishes; shadows, gradient cards, 3D charts, icons not already in the source diagram; more than 3 bullet statements; legends with unlabelled units; statistical conclusions not supported by the report; overlapping objects.

### Phase 5 — Build and verify; required deliverables

22. Implement native/editable PPTX text, tables, charts and diagrams where source data permit. Preserve master, logo placement, divider and footer. All charts must have traceable backing values; use Excel only when actually needed. For `.xlsx` intermediate/output files follow spreadsheet skill requirements and this skill's chart color order.
23. Apply `scripts/enforce_script_fonts.py` after editing to enforce CJK/Latin runs, theme fonts and chart text. **Re-render after the font pass** because Chinese widths can change.
24. Validate: `scripts/validate_slide_plan.py` for source anchors/exhibit IDs and traceability; `scripts/audit_pptx_fonts.py` for font assignments; verify numbers against DOCX and chart backing data. Render **every slide** and visually inspect at full size for clipped titles, encroaching bullet text, table readability, incorrect series colors, diagram legibility, overflow, missing source notes, footers and page numbers. Fix then rerender.
25. Set the final PPTX metadata after all exports: `docProps/core.xml` `dc:creator` = **publications@clsa.com**, `cp:lastModifiedBy` = **Tianyi Lu**; `docProps/app.xml` `Application` = **Microsoft Office PowerPoint**. Verify these exact strings in the final package, since an exporter may reset them.
26. Deliver the final `.pptx` only unless the user asks for workpapers or another format. Keep the claim ledger, slide plan, discrepancy records and QA details private. Do not append explanatory notes to slides or speaker notes. Run `scripts/audit_reference_format.py FINAL.pptx` (add `--table-fit-manifest` when a table uses a fitted size below 12pt) along with the font and source checks; render every slide. Mention a material unresolved issue briefly in chat only if it affects use, without adding notes to the deck.


## Mandatory tax example (semantic benchmark)

- **Slide 1 — Mechanism.** Distinguish historical tax examination (possible retrospective accounting and restatement for material prior-period errors) from changes to rates/rules (generally prospective from effective date). Select **图15** and reconstruct or embed its comparison diagram. Supporting text must not assert that all historical tax payments always require restatement.
- **Slide 2 — Incidence and industry concentration.** As of **2026-11-06**, the report identifies **164 companies**, **181 disclosures**, and **114.6 亿元** (not 114.6 billion RMB) in additional tax, late fees and fines versus **38.6 亿元** in 2025. Retain the Chinese unit `亿元`; the industry ranking is 医药、农林牧渔、钢铁. Select **图16** plus a carefully condensed **表3** (or split table to avoid crowding); use the slide's date cut-off and definitions. Do not silently equate a 2025 net-profit impact measure with an actual statutory tax rate.
- **Slide 3 — Market-wide materiality.** 2026Q3 全A非金融两油 cash tax burden TTM **4.84%**, q/q **−0.01 percentage point**; effective income tax rate TTM **18.89%**. Select **图18 + 图19** and reproduce paired lines as native charts with each measure's correct denominator. The report suggests *limited aggregate effect*; do not overstate it as no effects on individual firms.

For fuller per-slide reasoning, source anchors, recommended wording and the approved layout constraints, read `examples/tax_slide_plan.json`, `references/editorial_and_exhibit_policy.md`, and `references/layouts.md`. The DOCX governs facts. The sample `tax.pptx` governs composition only.

## Tools and files

- `scripts/make_source_index.py INPUT.docx --output source_index.json --focus "税率调整、税款补缴"` — first-pass report index; inspect native DOCX visuals as necessary.
- `scripts/extract_docx_chart_data.py INPUT.docx --source-index source_index.json --output chart_data.json` — extract numeric/category caches; verify against any embedded workbook.
- `scripts/validate_slide_plan.py --index source_index.json --plan slide_plan.json` — fail on unresolved references or ungrounded evidence.
- `scripts/enforce_script_fonts.py INPUT.pptx --output FINAL.pptx` — enforce 黑体 for CJK and Lato for Latin/digits in PPTX XML/theme/charts.
- `scripts/audit_pptx_fonts.py FINAL.pptx` — inspect font flags; passing does not replace visual review.
- `assets/format_reference.pptx` — current v2.3 formatting authority, with paired charts and line-plus-table layouts.
- `scripts/audit_reference_format.py FINAL.pptx` — check body indents, panel titles, chart text, table color/font defaults or recorded fit exceptions, smooth line series and captions.
- `references/docx_tables.md` — source table-style extraction, DOCX precedence, navy overrides and table-font fitting rules.
- `assets/style_master.pptx` — older optional visual composition reference.
- `assets/tax_layout_reference.pptx` — tax-specific diagram / bar+table / dual-line layout reference.
- `design_tokens.json` — current v2.3 geometry/typography and chart-format rules extracted from the approved reference.

**Failure policy:** when critical source data, editable series or source support is missing, preserve the original exhibit with explicit caveat or omit it. Never fabricate. Never silently squeeze non-table content by changing font sizes or positions. The user-authorized table-font fitting exception is documented privately and must pass visual review. If exact font rendering cannot be verified locally, disclose the environment limitation.
