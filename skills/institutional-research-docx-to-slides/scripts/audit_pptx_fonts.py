#!/usr/bin/env python3
"""Check that all explicit DrawingML text runs use 黑体 for CJK and Lato for Latin."""
import argparse
import sys
from pathlib import Path
from zipfile import ZipFile
from lxml import etree
A='http://schemas.openxmlformats.org/drawingml/2006/main';T=lambda s:'{%s}%s'%(A,s)

def main():
    p=argparse.ArgumentParser();p.add_argument('pptx',type=Path);a=p.parse_args()
    missing=[];checked=0
    with ZipFile(a.pptx) as z:
        for n in z.namelist():
            if not(n.startswith('ppt/') and n.endswith('.xml')):continue
            try:r=etree.fromstring(z.read(n))
            except etree.XMLSyntaxError:continue
            for run in list(r.iter(T('r')))+list(r.iter(T('fld'))):
                t=run.find(T('t'))
                if t is None or not t.text:continue
                checked+=1
                style=run.find(T('rPr'))
                if style is None or style.find(T('latin')) is None or style.find(T('ea')) is None:
                    missing.append((n,t.text[:40],'missing typeface'))
                elif style.find(T('latin')).get('typeface')!='Lato' or style.find(T('ea')).get('typeface')!='黑体':
                    missing.append((n,t.text[:40],'wrong typeface'))
    print(f'Checked {checked} editable text runs; violations: {len(missing)}')
    for x in missing[:20]:print('FAIL',x)
    if missing:sys.exit(1)
    print('PASS: explicit PPTX text runs carry Lato/黑体 font assignments; review appearance on a font-equipped renderer.')
if __name__=='__main__':main()
