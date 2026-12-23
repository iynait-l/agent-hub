#!/usr/bin/env python3
"""Create an ordered, inspectable source index of a DOCX report.

Does not replace visual inspection: captions, floating objects, page breaks,
complex merged cells and linked-workbook calculations require review.
"""
import argparse
import json
import re
from pathlib import Path
from docx import Document

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
C = '{http://schemas.openxmlformats.org/drawingml/2006/chart}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'


def text_of(element):
    return ''.join((node.text or '') for node in element.iter(W+'t')).strip()


def rel_targets(element, document):
    out = {'images': [], 'charts': []}
    rels = document.part.rels
    for blip in element.iter(A+'blip'):
        rid = blip.get(R+'embed') or blip.get(R+'link')
        if rid and rid in rels:
            out['images'].append(str(rels[rid].target_ref))
    for chart in element.iter(C+'chart'):
        rid = chart.get(R+'id')
        if rid and rid in rels:
            out['charts'].append(str(rels[rid].target_ref))
    return {key: sorted(set(items)) for key,items in out.items()}


def table_data(element):
    rows=[]
    for tr in element.findall(W+'tr'):
        cells=[]
        for tc in tr.findall(W+'tc'):
            cells.append(text_of(tc))
        rows.append(cells)
    return rows


def extract(path, focus=None, until=None):
    doc=Document(str(path))
    body=list(doc.element.body.iterchildren())
    start=0; end=len(body)
    if focus:
        for idx,e in enumerate(body):
            if e.tag==W+'p':
                t=text_of(e)
                if focus in t and len(t)<200:
                    start=idx;break
        else:
            raise ValueError(f'No stand-alone section heading matches focus={focus!r}')
    if until:
        for idx in range(start+1,len(body)):
            if body[idx].tag==W+'p' and until in text_of(body[idx]):
                end=idx;break
        else:
            raise ValueError(f'No ending section heading matches until={until!r}')
    blocks=[]; figures={}; tables={}
    for idx in range(start,end):
        e=body[idx]
        tag=e.tag.rsplit('}',1)[-1]
        if tag not in {'p','tbl'}:continue
        txt=text_of(e)
        if not txt and tag=='p' and not list(e.iter(A+'blip')):continue
        relations=rel_targets(e,doc)
        b={'id':f'body:{idx}','body_position':idx,'type':'paragraph' if tag=='p' else 'table',
           'text':txt,'source_assets':relations}
        if tag=='tbl':
            b['grid']=table_data(e)
        blocks.append(b)
        # A Word table may contain multiple distinct exhibits in separate cells.
        # Associate each caption with only its own cell's image/chart relationship.
        caption_regions = [e]
        if tag=='tbl':
            caption_regions=[tc for tr in e.findall(W+'tr') for tc in tr.findall(W+'tc')]
        for region in caption_regions:
            region_text=text_of(region)
            region_rels=rel_targets(region,doc)
            matches=list(re.finditer(r'([图表])\s*([0-9]{1,3})\s*[：:]',region_text))
            for m_idx,match in enumerate(matches):
                endpos=matches[m_idx+1].start() if m_idx+1<len(matches) else len(region_text)
                tail=region_text[match.end():endpos]
                caption=re.split(r'资料来源[：:]|注[：:]',tail,maxsplit=1)[0].strip()
                eid=f'{match.group(1)}{match.group(2)}'
                record={'id':eid,'at':b['id'],'caption':caption,
                        'assets':region_rels}
                if match.group(1)=='图':
                    record['native_editable']=bool(region_rels['charts'])
                    figures[eid]=record
                else:
                    record['data_block']=b['id'] if tag=='tbl' else None
                    tables[eid]=record
    # When a standalone caption is immediately followed by a table, link it.
    ids={b['body_position']:b for b in blocks}
    for tid,t in tables.items():
        i=int(t['at'].split(':')[1]);n=ids.get(i+1)
        if t['data_block'] is None and n and n['type']=='table':t['data_block']=n['id']
    return {'file_name':path.name,'scope':{'focus':focus,'until':until,'start_body':start,'end_body_exclusive':end},
            'index_notes':'DOCX body positions are stable anchors only for the specific input version; page mapping needs a rendered DOCX.',
            'blocks':blocks,'figures':figures,'tables':tables}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('docx',type=Path)
    p.add_argument('--output',required=True,type=Path)
    p.add_argument('--focus',default=None)
    p.add_argument('--until',default=None)
    a=p.parse_args()
    result=extract(a.docx,a.focus,a.until)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f"Indexed {len(result['blocks'])} blocks; figures={list(result['figures'])}; tables={list(result['tables'])}")

if __name__=='__main__': main()
