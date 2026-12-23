# Reference layouts (v2.3)

Use `assets/format_reference.pptx` as the native formatting source. The latest PPTX supplied by the user wins over this default. Preserve the reference masters, canvas, red rule, logo, page numbers, blue panel strips, chart types and series colors. The older tax and cloud assets are secondary composition examples only.

| Layout | Reference slide | Exhibits |
|---|---|---|
| `paired_charts` | 1 | Left line chart, right unconnected scatter plot |
| `line_plus_table` | 2 | Left line chart, right native table |

The slide canvas is 13442950 × 7561263 EMU (14.7014 × 8.2691 in). Reuse exact bounding boxes recorded in `design_tokens.json`; never approximate from a screenshot. Main titles retain the chosen reference size (30pt on slide 1, 28pt on slide 2).

Body: 16pt, 120% line spacing, 10pt before each paragraph. Text-box insets are zero. Explicit first-level `marL=385763`, `indent=-385763`; both are EMU, equivalent to a 30.375pt text margin and 30.375pt hanging indent. Preserve the reference bullet style. Wrapped lines align under the first character.

Exhibit panel headers: 15pt **bold**, white and centered. Chart axes, legends, internal titles and labels: **12pt**. Tables inherit the source DOCX format; their text starts at 12pt and may be adjusted only when necessary to fit. Table text uses `#000066`. Only originally black horizontal rules change to `#000066`; all other horizontal-rule colors stay as in the DOCX. Source captions: 9pt. Keep the original caption and note in one paragraph (`资料来源：…。注：…`), with no manual newline before 注. Natural wrapping is allowed. Add no extra notes, captions or speaker-note commentary.

Enable native smooth curves for line charts at chart and series level. Do not smooth by interpolating new data, resampling observations or connecting scatter points. Preserve values, dates, signs, denominators and series order.

For editing a reference, preserve its chart palette. For new charts without a reference, and for Excel charts, use the ordered palette in `design_tokens.json`.


Table format is governed by the source DOCX, not the PPTX table theme. Preserve its structure and emphasis, with table text in `#000066`, only source-black horizontal rules recolored to `#000066`, and all other rule colors preserved. Use 12pt initially; adjust table font size only if needed to fit. See `references/docx_tables.md`.

PPTX metadata defaults: author `publications@clsa.com`, last saved by `Tianyi Lu`, application `Microsoft Office PowerPoint`. Set and verify these values after the final export.
