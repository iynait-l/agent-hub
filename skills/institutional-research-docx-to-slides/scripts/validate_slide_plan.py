#!/usr/bin/env python3
"""Check that an editorial slide plan has resolved source and exhibit anchors.

This is a structural/traceability gate, not a semantic or numeric fact checker.
"""
import json
import argparse
import sys
from pathlib import Path
APPROVED={'paired_charts','line_plus_table','diagram_fullwidth','bar_plus_table','dual_line','stacked_bar_plus_line','line_plus_stacked_bar'}
PALETTE=['#000066','#01A5D1','#6E7F86','#D9E2F7','#A8C3E4','#C3F2FF','#263851','#356BAC']

def main():
    p=argparse.ArgumentParser();p.add_argument('--index',type=Path,required=True);p.add_argument('--plan',type=Path,required=True);a=p.parse_args()
    ix=json.loads(a.index.read_text(encoding='utf-8'));plan=json.loads(a.plan.read_text(encoding='utf-8'))
    anchor_set={b['id'] for b in ix['blocks']};exhibit_set=set(ix['figures'])|set(ix['tables'])
    errors=[];slides=plan.get('slides',[])
    if not slides: errors.append('no slides')
    if plan.get('slide_count')!=len(slides):errors.append('slide count does not match')
    if plan.get('quality_gates',{}).get('chart_series_color_order')!=PALETTE:
        errors.append('ordered series palette is not exactly the required palette')
    for s in slides:
        no=s.get('slide_number');prefix=f'slide {no}'
        if s.get('layout_id') not in APPROVED:errors.append(f'{prefix}: unauthorized layout')
        bullets=s.get('bullets',[])
        if not 2<=len(bullets)<=3:errors.append(f'{prefix}: expected 2 or 3 bullets')
        if not s.get('title'):errors.append(f'{prefix}: missing title')
        for i,b in enumerate(bullets,1):
            if not b.get('text') or not b.get('source_anchors'):errors.append(f'{prefix} bullet {i}: ungrounded or blank')
            for ref in b.get('source_anchors',[]):
                if ref not in anchor_set:errors.append(f'{prefix} bullet {i}: unknown source {ref}')
        exs=s.get('exhibits',[])
        if not 1<=len(exs)<=2:errors.append(f'{prefix}: needs one or two evidence exhibits')
        for e in exs:
            key=e.get('source_id')
            if key not in exhibit_set:errors.append(f'{prefix}: unknown exhibit {key}')
            if not e.get('source_note'):errors.append(f'{prefix}: missing source for exhibit {key}')
            colors=e.get('series_order_colors')
            if colors is not None and colors!=PALETTE[:len(colors)]:
                errors.append(f'{prefix}: chart {key} palette violates series order')
    print('Validated slides:',len(slides),'source blocks:',len(anchor_set),'source exhibits:',len(exhibit_set))
    for e in errors:print('FAIL',e)
    if errors:sys.exit(1)
    print('PASS: structural references resolve. Manual semantic, layout and chart-value QA still required.')
if __name__=='__main__':main()
