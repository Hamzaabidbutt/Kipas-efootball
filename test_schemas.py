#!/usr/bin/env python3
"""Validate the independent JSON-LD blocks against the actual static page content."""
from pathlib import Path
from html.parser import HTMLParser
import json
from urllib.parse import urlsplit,urljoin
from schemas import VisiblePage,clean
from guide_data import GUIDES

ROOT=Path(__file__).resolve().parent
class JsonLD(HTMLParser):
    def __init__(self):super().__init__();self.current=None;self.blocks=[]
    def handle_starttag(self,tag,attrs):
        if tag=="script" and dict(attrs).get("type")=="application/ld+json":
            assert self.current is None;self.current=[]
    def handle_data(self,data):
        if self.current is not None:self.current.append(data)
    def handle_endtag(self,tag):
        if tag=="script" and self.current is not None:
            self.blocks.append(json.loads("".join(self.current)));self.current=None

def route(f):
    r=f.parent.relative_to(ROOT).as_posix()
    return "" if r=="." else r+"/"

total=0; summary={}
for f in sorted(ROOT.rglob('index.html')):
    r=route(f);html=f.read_text();p=JsonLD();p.feed(html)
    visible=VisiblePage();visible.feed(html)
    kinds={}
    for block in p.blocks:
        assert isinstance(block,dict) and '@graph' not in block, (r,'Schema bundled')
        assert block.get('@context')=='https://schema.org'
        t=block['@type'];assert isinstance(t,str) and t not in kinds, (r,'Duplicate type',t)
        kinds[t]=block
        summary[t]=summary.get(t,0)+1
        total+=1
    if r=="":expected={"WebSite","Organization","WebPage","FAQPage"}
    elif r=="blog/": expected={"CollectionPage","BreadcrumbList","ItemList"}
    elif r.startswith("blog/"):expected={"WebPage","BreadcrumbList","Article"}|({"FAQPage"} if visible.faq else set())
    elif r=="about/":expected={"AboutPage","BreadcrumbList"}
    elif r=="contact/":expected={"ContactPage","BreadcrumbList"}
    elif r=="download/":expected={"WebPage","BreadcrumbList","FAQPage"}
    else:expected={"WebPage","BreadcrumbList"}
    assert set(kinds)==expected,(r,set(kinds),expected)
    for t in ("WebPage","AboutPage","ContactPage","CollectionPage"):
        if t in kinds:assert kinds[t]["name"]==clean(" ".join(visible.h1)),(r,t)
    if 'BreadcrumbList' in kinds:
        items=kinds['BreadcrumbList']['itemListElement']
        assert [x["position"] for x in items]==list(range(1,len(items)+1))
        assert [x["name"] for x in items]==visible.crumbs,(r,items,visible.crumbs)
    if 'Article' in kinds:
        a=kinds['Article']
        assert a['headline']==clean(" ".join(visible.h1))
        assert a['author']['name']=='Kipas eFootball Editorial'
        assert a['datePublished']=='2026-12-29'
        assert len(a['image'])==1
        assert a['mainEntityOfPage']['@id']==kinds['WebPage']['@id']
    if 'FAQPage' in kinds:
        faq=[(q['name'],q['acceptedAnswer']['text']) for q in kinds['FAQPage']['mainEntity']]
        assert faq==visible.faq,(r,'FAQ mismatch')
        assert len({q for q,a in faq})==len(faq),(r,'Duplicate FAQ questions')
    if 'ItemList' in kinds:
        itemlist=kinds['ItemList']
        assert itemlist['numberOfItems']==len(GUIDES)
        assert [x['name'] for x in itemlist['itemListElement']]==[g[1] for g in GUIDES]
print(f"PASS: {total} separate JSON-LD script blocks on 28 pages.")
print(json.dumps(summary,ensure_ascii=False,sort_keys=True))
