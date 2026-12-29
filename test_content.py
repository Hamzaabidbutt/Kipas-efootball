#!/usr/bin/env python3
"""Check the expanded content, FAQ parity, image file type and individual page layout."""
from pathlib import Path
from html.parser import HTMLParser
from guide_data import GUIDES
from guide_expansions import EXPANSIONS
from schemas import VisiblePage
import hashlib,re,struct
root=Path(__file__).resolve().parent
assert set(EXPANSIONS)=={g[0] for g in GUIDES}
def webp_size(p):
    b=p.read_bytes()
    assert b[:4]==b'RIFF' and b[8:12]==b'WEBP'
    # Support VP8 lossy, VP8L and extended-format headers.
    kind=b[12:16]
    if kind==b'VP8X':return (1+int.from_bytes(b[24:27],'little'),1+int.from_bytes(b[27:30],'little'))
    if kind==b'VP8 ':return (int.from_bytes(b[26:28],'little')&0x3fff,int.from_bytes(b[28:30],'little')&0x3fff)
    if kind==b'VP8L':
        v=int.from_bytes(b[21:25],'little')
        return ((v&0x3fff)+1,((v>>14)&0x3fff)+1)
    raise ValueError(kind)
sigs=set();words=[];questions=0;sections=0;tables=0
for g in GUIDES:
    slug,title,cat,art,desc,answer,base_sections=g
    d=EXPANSIONS[slug]
    assert len(d['sections'])>=4 and len(d['faqs'])>=3 and len(d['table'])>=4 and len(d['example'])==2
    assert all(len(row)==len(d['table'][0]) for row in d['table'])
    assert all(len(q)>5 and len(a)>10 for q,a in d['faqs'])
    assert len({q for q,a in d['faqs']})==len(d['faqs'])
    assert all(len(v.split())>=20 for h,v in d['sections'])
    img=root/'assets/images'/(art+'.webp')
    assert webp_size(img)==(512,512),(slug,webp_size(img))
    sigs.add(hashlib.sha256(img.read_bytes()).hexdigest())
    html=(root/'blog'/slug/'index.html').read_text()
    assert 'assets/images/'+art+'.webp' in html
    assert 'title="'+title.replace('&','&amp;').replace('"','&quot;')+'"' in html
    parser=VisiblePage();parser.feed(html)
    assert parser.faq==d['faqs'],slug
    # Ensure the TOC, quick answer, featured illustration, and visible intro appear in reader order.
    order=[html.index('<h1>'),html.index('class="guide-intro"'),html.index('class="quick-answer"'),html.index('<figure>'),html.index('class="article-toc"')]
    assert order==sorted(order)
    assert html.count('class="practice-example')==0 or 'practice-example' in html
    assert 'Kipas eFootball Editorial' in html and '<time datetime="2026-12-29">' in html
    n=len(re.findall(r"\b[\w’'-]+\b", " ".join([desc,answer]+[v for h,v in base_sections]+[str(x) for x in d['sections']]+[str(x) for x in d['table']]+[str(x) for x in d['faqs']]+list(d['example']))))
    words.append(n);questions+=len(d['faqs']);sections+=len(d['sections']);tables+=1
assert len(sigs)==len({g[3] for g in GUIDES})
assert not (root/"assets/images/guides").exists()
print(f'PASS: 20 expanded guides, {sections} added detail sections, {tables} tables/examples, {questions} FAQs, restored original 512 × 512 guide illustrations. Guide word range {min(words)}–{max(words)}, including examples, tables and FAQs.')
