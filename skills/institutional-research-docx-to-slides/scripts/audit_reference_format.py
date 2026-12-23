#!/usr/bin/env python3
"""Check the v2.3 institutional PPTX formatting contract without rendering slides."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
P='{http://schemas.openxmlformats.org/presentationml/2006/main}'
C='{http://schemas.openxmlformats.org/drawingml/2006/chart}'
def audit(path, table_fit_manifest=None, table_rule_manifest=None):
 rule_manifest=json.loads(Path(table_rule_manifest).read_text(encoding="utf-8")) if table_rule_manifest else {}
 fit=json.loads(Path(table_fit_manifest).read_text(encoding="utf-8")) if table_fit_manifest else {"tables":{}}
 errors=[];counts={'bodies':0,'panel_titles':0,'captions':0,'charts':0,'tables':0}
 with ZipFile(path) as z:
  core=E.fromstring(z.read('docProps/core.xml'));app=E.fromstring(z.read('docProps/app.xml'))
  for tag,value in [('{http://purl.org/dc/elements/1.1/}creator','publications@clsa.com'),('{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}lastModifiedBy','Tianyi Lu')]:
   if core.findtext(tag)!=value:errors.append('PPTX core metadata does not match the requested defaults')
  if app.findtext('{http://schemas.openxmlformats.org/officeDocument/2006/extended-properties}Application')!='Microsoft Office PowerPoint':errors.append('PPTX Application metadata does not match the requested default')
  for n in z.namelist():
   if not n.startswith('ppt/') or not n.endswith('.xml'):continue
   root=E.fromstring(z.read(n))
   if root.tag==C+'chartSpace':
    counts['charts']+=1
    for rp in root.findall('.//'+A+'rPr')+root.findall('.//'+A+'defRPr'):
     if rp.get('sz') and rp.get('sz')!='1200':errors.append(f'{n}: exhibit text must be 12pt')
    for chart in root.findall('.//'+C+'lineChart'):
     nodes=[chart]+chart.findall(C+'ser')
     for node in nodes:
      sm=node.find(C+'smooth')
      if sm is None or sm.get('val') not in ['1','true']:errors.append(f'{n}: native line smoothing is disabled')
   if root.tag==P+'sld':
    for sp in root.findall('.//'+P+'sp'):
     nv=sp.find(P+'nvSpPr/'+P+'cNvPr');body=sp.find(P+'txBody')
     if nv is None or body is None:continue
     name=nv.get('name','');text=''.join(t.text or '' for t in body.iter(A+'t'))
     if name=='内容占位符 9':
      counts['bodies']+=1
      for p in body.findall(A+'p'):
       if not ''.join(t.text or '' for t in p.iter(A+'t')).strip():continue
       pp=p.find(A+'pPr')
       if pp is None or pp.get('marL')!='385763' or pp.get('indent')!='-385763':errors.append(f'{n}: body hanging indent must be explicit')
     elif name=='单圆角矩形 3' and text.strip():
      counts['panel_titles']+=1
      for rp in body.findall('.//'+A+'rPr'):
       if rp.get('sz')!='1500' or rp.get('b') not in ['1','true']:errors.append(f'{n}: panel title must be 15pt bold')
     if text.startswith('资料来源'):
      counts['captions']+=1
      nonempty=[p for p in body.findall(A+'p') if ''.join(t.text or '' for t in p.iter(A+'t')).strip()]
      if len(nonempty)!=1 or body.findall('.//'+A+'br'):errors.append(f'{n}: source and 注 must share one paragraph without a hard break')
    for ti,table in enumerate(root.findall('.//'+A+'tbl'),1):
     counts['tables']+=1
     exception=fit.get('tables',{}).get(f'{n}#{ti}',{})
     chosen=float(exception.get('font_pt',12))
     if chosen!=12 and (not exception.get('fit_reason') or not 0<chosen<=12):errors.append(f'{n}: invalid or unexplained table font-size exception')
     expected=str(round(chosen*100))
     for rp in table.findall('.//'+A+'rPr'):
      if rp.get('sz')!=expected:errors.append(f'{n}: table text differs from its 12pt default or recorded fit size')
      color=rp.find(A+'solidFill/'+A+'srgbClr')
      if color is None or color.get('val','').upper()!='000066':errors.append(f'{n}: table text must use #000066')
     source_rules=rule_manifest.get('tables',{}).get(f'{n}#{ti}',{}).get('horizontal_rule_colors')
     for ri,row in enumerate(table.findall(A+'tr')):
      for ci,tc in enumerate(row.findall(A+'tc')):
       cell=tc.find(A+'tcPr')
       if cell is None:continue
       for tag in ['lnT','lnB']:
        line=cell.find(A+tag)
        if line is not None and line.find(A+'noFill') is None:
         color=line.find(A+'solidFill/'+A+'srgbClr')
         actual=color.get('val','').upper() if color is not None else ''
         if source_rules:
          original=source_rules[ri][ci][tag]['source'].upper()
          expected_color='000066' if original in rule_manifest.get('black_source_colors',['000000','0D0D0D']) else original
          if actual!=expected_color:errors.append(f'{n}: horizontal rule differs from its source-preserving color mapping')
         elif not actual or actual in ['000000','0D0D0D']:
          errors.append(f'{n}: source-black horizontal rules must use #000066; compare colored rules against the DOCX')
   if root.tag==P+'notes' and any((t.text or '').strip() for t in root.iter(A+'t')):errors.append(f'{n}: extra speaker notes are present')
 return sorted(set(errors)),counts
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('pptx');p.add_argument('--table-fit-manifest');p.add_argument('--table-rule-manifest');a=p.parse_args()
 errors,counts=audit(a.pptx,a.table_fit_manifest,a.table_rule_manifest)
 print('Checked:',counts)
 for error in errors:print('FAIL',error)
 if errors:raise SystemExit(1)
 print('PASS: v2.3 reference formatting. Visual review remains required.')
