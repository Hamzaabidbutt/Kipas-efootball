#!/usr/bin/env python3
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from collections import Counter
ROOT=Path(__file__).resolve().parent
class Page(HTMLParser):
 def __init__(self):
  super().__init__();self.ids=[];self.refs=[];self.h1=0;self.images=0;self.title=0;self.desc=0;self.main=0;self.external=[]
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if t=='h1':self.h1+=1
  if t=='title':self.title+=1
  if t=='main':self.main+=1
  if t=='meta' and a.get('name')=='description':self.desc+=1
  if t=='img':
   self.images+=1
   assert a.get('alt'), 'missing alt'
  if t in ('a','img','script','iframe','source','video','audio'):
   for k in ['href','src']:
    if k in a and (urlsplit(a[k]).scheme or urlsplit(a[k]).netloc): self.external.append((t,k,a[k],a))
  for k in ['href','src']:
   if k in a:self.refs.append(a[k])
pages={}
for f in ROOT.rglob('index.html'):
 p=Page();p.feed(f.read_text());pages[f.resolve()]=p
 assert p.h1==p.title==p.desc==p.main==1, f'{f}: heading/metadata/landmark error'
 assert len(p.ids)==len(set(p.ids)),f'{f}: duplicate IDs'
 if f.parent==ROOT/'download':
  assert len(p.external)==1, f'Expected one official external link: {p.external}'
  tag,attr,url,a=p.external[0]
  assert (tag,attr,url)==('a','href','https://play.google.com/store/apps/details?id=jp.konami.pesam')
  assert a.get('target')=='_blank'
  assert {'nofollow','noopener','noreferrer'}<=set(a.get('rel','').split())
  assert a.get('id')=='official-download'
  source=f.read_text()
  assert source.index('class="download-hero"') < source.index('id="official-download"') < source.index('class="download-card"') < source.index('id="file-details"')
  assert source.index('<h1>') < source.index('id="official-download"')
 else:
  assert not p.external,f'{f}: external link/asset {p.external}'
checked=0
for f,p in pages.items():
 for ref in p.refs:
  u=urlsplit(ref)
  if u.scheme or u.netloc:continue
  target=(f.parent/unquote(u.path)).resolve() if u.path else f
  if target.is_dir():target=target/'index.html'
  assert target.exists(),f'{f}: broken reference {ref}'
  if u.fragment and target in pages:assert u.fragment in pages[target].ids,f'{f}: missing fragment {ref}'
  checked+=1
assert len(pages)==28
print(f'PASS: {len(pages)} pages, {checked} internal links/assets/anchors, one H1/title/description/main per page, all image alt text and IDs; exactly one authorized external link on download page (new tab, nofollow); zero other external clickable links/assets.')
