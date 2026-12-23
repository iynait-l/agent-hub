#!/usr/bin/env python3
"""Export cached numerical/category data from Word-native OOXML charts.

Raw values are unscaled (0.0484 means 4.84% when chart formatted as %).
Check linked Excel workbook and the report before publication: caches may be stale.
"""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile
from lxml import etree
C='{http://schemas.openxmlformats.org/drawingml/2006/chart}'

def cached_values(element):
    if element is None:return []
    caches=[node for tag in ('strCache','numCache','multiLvlStrCache') for node in element.iter(C+tag)]
    if not caches:return []
    cache=caches[0]
    by_index={}
    for pt in cache.iter(C+'pt'):
        v=pt.find(C+'v')
        if v is not None and v.text is not None:
            idx=int(pt.get('idx','0'))
            by_index[idx]=v.text
    if not by_index:return []
    return [by_index.get(i) for i in range(max(by_index)+1)]

def name_of(series):
    tx=series.find(C+'tx')
    values=cached_values(tx)
    if values:return values[0]
    if tx is not None:
        sv=tx.find(C+'v')
        if sv is not None:return sv.text
    return None

def parse_chart(xml):
    root=etree.fromstring(xml)
    series=[]
    for ser in root.iter(C+'ser'):
        categories=cached_values(ser.find(C+'cat')) or cached_values(ser.find(C+'xVal'))
        raw=cached_values(ser.find(C+'val')) or cached_values(ser.find(C+'yVal'))
        vals=[]
        for val in raw:
            if val is None:vals.append(None)
            else:
                try:vals.append(float(val))
                except ValueError: vals.append(val)
        series.append({'name':name_of(ser),'categories':categories,'raw_values':vals})
    fmts=list(dict.fromkeys(node.get('formatCode') for node in root.iter(C+'numFmt') if node.get('formatCode')))
    return {'series':series,'number_formats':fmts,
            'note':'Numeric values are raw OOXML cache values, not necessarily the chart displayed unit; audit number formats, source definitions and the linked workbook.'}

def main():
    p=argparse.ArgumentParser();p.add_argument('docx',type=Path)
    p.add_argument('--source-index',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    index=json.loads(a.source_index.read_text(encoding='utf-8'))
    output={'file_name':a.docx.name,'charts':{}}
    with ZipFile(a.docx) as z:
        for fid,fig in index['figures'].items():
            rels=fig['assets'].get('charts',[])
            if not rels:continue
            charts=[]
            for r in rels:
                location='word/'+r.lstrip('/')
                if location not in z.namelist():
                    charts.append({'source':r,'error':'chart part unavailable'})
                else:
                    item=parse_chart(z.read(location));item['source']=location;charts.append(item)
            output['charts'][fid]=charts
    a.output.parent.mkdir(exist_ok=True,parents=True)
    a.output.write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Extracted native data for',', '.join(output['charts']))
if __name__=='__main__':main()
