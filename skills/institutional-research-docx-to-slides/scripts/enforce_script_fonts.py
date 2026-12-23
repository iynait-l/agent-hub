#!/usr/bin/env python3
"""Enforce CJK 黑体 + Latin/digits Lato in editable PPTX text, charts and theme.

Does not embed font binaries, flatten shapes or otherwise edit geometry.
"""
import argparse
from zipfile import ZipFile
from lxml import etree
from pathlib import Path
A='http://schemas.openxmlformats.org/drawingml/2006/main'
NS={'a':A}
T=lambda x: '{%s}%s'%(A,x)


def ensure_typefaces(style):
    for tag,name in [('latin','Lato'),('ea','黑体')]:
        node=style.find(T(tag))
        if node is None:
            node=etree.Element(T(tag));style.append(node)
        node.set('typeface',name)


def patch(root,part_name):
    changed=0
    for r in root.xpath('//a:r[a:t] | //a:fld[a:t]',namespaces=NS):
        rpr=r.find(T('rPr'))
        if rpr is None:
            rpr=etree.Element(T('rPr'))
            r.insert(0,rpr)
        ensure_typefaces(rpr);changed+=1
    for node in root.xpath('//a:defRPr | //a:endParaRPr',namespaces=NS):
        ensure_typefaces(node);changed+=1
    # Titles/body in placeholders sometimes inherit runs through a font theme.
    if '/theme/' in part_name:
        for f in root.xpath('//a:majorFont | //a:minorFont',namespaces=NS):
            ensure_typefaces(f);changed+=1
            for script in f.findall(T('font')):
                if script.get('script') in ('Hans','Hant'):
                    script.set('typeface','黑体')
    return changed


def process(src,dst):
    count=0
    with ZipFile(src,'r') as read,ZipFile(dst,'w') as write:
        for info in read.infolist():
            data=read.read(info.filename)
            if info.filename.startswith('ppt/') and info.filename.endswith('.xml'):
                try:
                    root=etree.fromstring(data)
                    n=patch(root,info.filename)
                    if n:
                        count+=n
                        data=etree.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
                except etree.XMLSyntaxError:pass
            write.writestr(info,data)
    return count


def main():
    p=argparse.ArgumentParser()
    p.add_argument('pptx',type=Path)
    p.add_argument('--output',required=True,type=Path)
    a=p.parse_args()
    if a.pptx.resolve()==a.output.resolve():p.error('output must differ from input')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    c=process(a.pptx,a.output)
    print(f'Enforced 黑体/Lato on {c} text styles in {a.output}')

if __name__=='__main__': main()
