# Research DOCX → Institutional-Style PowerPoint Skill (v2.3)

This is a **prompt-driven production skill** for an AI presentation agent. It performs editorial synthesis from a research DOCX and enforces a strict securities-research PPTX design. It is **not** a standalone one-command AI DOCX→PPTX converter: substantive argument extraction, exhibit selection and final slide construction must be performed by a capable agent/model using the supplied instructions, references and tools. The included scripts help index source content and check enforceable constraints.

## Inputs

- A DOCX research report. The sample source used to validate the prompt is `“盈利洞察录”系列·A股2026年三季报分析—成长的阵痛，白马的重估.docx` (user-supplied; **not** redistributed here).
- `assets/format_reference.pptx`: current formatting authority derived from `260927聚焦-lty部分.pptx`. Older assets are optional composition examples.
- `assets/tax_layout_reference.pptx`: exemplar tax slides illustrating diagram, bar + table, and paired-line layouts. This source deck contains typography/overflow defects and should **not** be reused without correction.
- User-selected section and slide count; default tax section, 3 slides.

## Quick start with an AI agent

Add this folder as a skill to the agent, then ask:

> Read `SKILL.md` and convert the section “税率调整、税款补缴对个别行业盈利产生了冲击，但整体影响有限” of the attached DOCX into three editable investment-research slides. Use `assets/format_reference.pptx` as the locked format. Follow the latest user reference if supplied. First generate a source ledger, an exhibit inventory and a slide plan; then build the PPTX and validate it. Use 黑体 for all Chinese glyphs, Lato for Latin letters/digits, and the mandated eight-color chart sequence. Preserve source definitions and dates. If an original exhibit is a bitmap, disclose its non-editability or redraw it as verified editable shapes.

## Script-assisted workflow

```bash
python scripts/make_source_index.py report.docx \
  --focus '税率调整、税款补缴对个别行业盈利产生了冲击' \
  --until '远期盈利增速的下修和当期盈利质量的担忧' \
  --output report_index.json

python scripts/extract_docx_chart_data.py report.docx \
  --source-index report_index.json --output chart_data.json

# An agent creates/edits slide_plan.json based on the indexed material.
python scripts/validate_slide_plan.py --index report_index.json --plan slide_plan.json

# An agent builds output.pptx using appropriate PPTX tools and the native templates.
python scripts/enforce_script_fonts.py output.pptx --output output_font_checked.pptx
python scripts/audit_pptx_fonts.py output_font_checked.pptx

# Render with the platform's slide renderer, then inspect each slide visually.
```

See `examples/tax_source_index.json`, `examples/tax_native_chart_data.json` and `examples/tax_slide_plan.json` for a source-grounded editorial benchmark. `references/editorial_and_exhibit_policy.md` and `references/layouts.md` specify evidence selection and composition rules.

## Strict appearance rules

- Native PowerPoint 16:9 (~14.701 × 8.269 in), white background, navy headline, red rule and institutional branding only where authorized.
- Reference main-title size, 16pt body with explicit 30.375pt hanging indents, 15pt bold panel titles, 12pt chart interiors; DOCX-format tables with a 12pt default and a table-only fit exception and 9pt inline source captions. Line charts use native smooth curves. Add no extra notes.
- **Chinese: 黑体. Latin and digits: Lato.** Set East Asian (`a:ea`) and Latin (`a:latin`) separately in Office XML and the theme. Do not bundle or distribute font binaries.
- Preserve a supplied PPTX reference's existing chart colors. For Excel charts and new PPTX charts without a reference, use these series colors: `#000066`, `#01A5D1`, `#6E7F86`, `#D9E2F7`, `#A8C3E4`, `#C3F2FF`, `#263851`, `#356BAC`.
- No unsupported stats, misrepresented numerator/denominator, title/header collision, illegible table or uncited source exhibit.

## Important limitations

- 图15 in the reference DOCX is a raster image; the font-normalizer cannot change text baked into that image. Rebuild the diagram from verified labels if fully editable typography is mandatory.
- Native chart labels and text can be assigned font faces, but the local rendering environment may lack 黑体. Final visual font fidelity requires a compatible computer with the specified fonts installed.
- Structural slide-plan validation verifies source IDs, not the truth of financial assertions. The agent still must compare original paragraphs, the chart workbook/data values and visual output.
- Logos and layouts derived from supplied research decks should be reused only with appropriate authorization.

Default delivery is the final PPTX only. Claim ledgers, slide plans and QA records stay private unless requested. Run `scripts/audit_reference_format.py` before delivery.


Table format is governed by the source DOCX, not the PPTX table theme. Preserve its structure and emphasis, with table text in `#000066`, only source-black horizontal rules recolored to `#000066`, and all other rule colors preserved. Use 12pt initially; adjust table font size only if needed to fit. See `references/docx_tables.md`.

PPTX metadata defaults: author `publications@clsa.com`, last saved by `Tianyi Lu`, application `Microsoft Office PowerPoint`. Set and verify these values after the final export.
