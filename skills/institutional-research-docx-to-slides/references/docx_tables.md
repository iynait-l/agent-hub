# DOCX table formatting and fitting

The report DOCX supplies table formatting. The PowerPoint reference supplies the slide frame and all non-table styling. Do not apply a stock PowerPoint table theme, default banding, colored header fill or a generic grid.

Resolve the table's actual OOXML formatting: `w:tblPr`, `w:tblBorders`, `w:tblGrid`, `w:tblCellMar`, cell `w:tcPr`, `w:tcBorders`, `w:shd`, `w:vAlign`, paragraph alignment/spacing, run properties, and inherited named/table styles including conditional first/last row or column rules. Preserve column proportions, merged cells, horizontal/vertical rule placement and weights, shading, header treatment, alignment and original bold emphasis. Resize the source format into the assigned slide frame.

User override: set **all table text to #000066**. For horizontal rules, **change only originally black rules to #000066**. Preserve red and every other non-black color from the source DOCX. Resolve original colors before applying the conversion; do not treat every dark or gray color as black. In the current source report, `000000` and `0D0D0D` represent black; `C00000` is red and must remain red. Preserve the original rule placement and weight. Chinese glyphs remain 黑体 and Latin letters/digits Lato.

Start table text at **12pt**. If the complete table does not fit legibly, redistribute row heights and adjust the table font size only as much as needed. This exception applies to table text, not chart labels, slide body text or panel headings. Preserve source content and qualifiers; do not remove information merely to keep 12pt. Re-render after each material fit change and check every row, wrapped line, cell boundary and caption clearance.

Record a font-size change in a private fit manifest, for example:

```json
{
  "default_table_font_pt": 12,
  "tables": {
    "ppt/slides/slide2.xml#1": {
      "font_pt": 11,
      "fit_reason": "12pt overflowed the table frame; 11pt preserves every source row and fits legibly."
    }
  }
}
```

Run `scripts/audit_reference_format.py FINAL.pptx --table-fit-manifest PRIVATE.json` for a fitted table. Without a manifest the auditor expects 12pt. Keep the fit manifest and style/source checks private; add no extra on-slide or speaker notes and deliver no extra files unless requested.

For color validation, compare every horizontal rule with the resolved original DOCX rule. A private `--table-rule-manifest` can record source colors per table/row/cell/side; the auditor then checks the exact black-only conversion. Do not restore rule colors by guessing from the already recolored PPTX.
