"""Independent top-level JSON-LD blocks from visible content and actual site data."""
from html.parser import HTMLParser
from urllib.parse import urljoin
import json, re
CONTEXT="https://schema.org"
BRAND="Kipas eFootball"
EDITORIAL="Kipas eFootball Editorial"

def clean(s):
    return " ".join(s.split())

class VisiblePage(HTMLParser):
    """Read exactly the visible H1, breadcrumb labels, and FAQ Q&A."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.h1=[]; self.in_h1=False
        self.in_crumb=False; self.crumb_depth=0; self.crumbs=[]; self.in_crumb_name=False; self.crumb_text=[]
        self.in_detail=False; self.in_summary=False; self.q=[]; self.a=[]; self.faq=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="h1": self.in_h1=True
        if tag=="nav" and "breadcrumbs" in a.get("class","").split(): self.in_crumb=True
        if self.in_crumb and tag in ("a","span") and (tag=="a" or a.get("aria-current")=="page"):
            self.in_crumb_name=True;self.crumb_text=[]
        if tag=="details":
            self.in_detail=True;self.q=[];self.a=[]
        if self.in_detail and tag=="summary":self.in_summary=True
    def handle_endtag(self,tag):
        if tag=="h1":self.in_h1=False
        if self.in_crumb_name and tag in ("a","span"):
            v=clean("".join(self.crumb_text))
            if v:self.crumbs.append(v)
            self.in_crumb_name=False
        if self.in_crumb and tag=="nav": self.in_crumb=False
        if tag=="summary":self.in_summary=False
        if tag=="details" and self.in_detail:
            q=clean("".join(self.q));a=clean("".join(self.a))
            if q and a:self.faq.append((q,a))
            self.in_detail=False
    def handle_data(self,data):
        if self.in_h1:self.h1.append(data)
        if self.in_crumb_name:self.crumb_text.append(data)
        if self.in_detail:
            (self.q if self.in_summary else self.a).append(data)

def emit_schemas(route,title,description,body,site,guide_rows,guide_asset=None):
    parser=VisiblePage();parser.feed(body)
    h1=clean(" ".join(parser.h1)) or title
    prefix="../"*len([i for i in route.split("/") if i]) or "./"
    def href(path=""):
        return site.rstrip("/")+"/"+path if site else prefix+path
    page=href(route)
    # Relative references in development resolve against the page URL;
    # production SITE_URL renders absolute canonical-domain URLs.
    page_id=page+"#webpage"
    website=href("")+"#website"
    organization=href("")+"#organization"
    article=route.startswith("blog/") and route!="blog/"
    typ={"about/":"AboutPage","contact/":"ContactPage","blog/":"CollectionPage"}.get(route,"WebPage")
    schemas=[]
    def add(t,**fields):schemas.append({"@context":CONTEXT,"@type":t,**fields})
    if not route:
        add("WebSite",**{"@id":website,"name":BRAND,"url":href(""),"inLanguage":"en","description":"Independent Android football and gaming guide","publisher":{"@id":organization}})
        add("Organization",**{"@id":organization,"name":EDITORIAL,"url":href(""),"logo":{"@type":"ImageObject","url":href("assets/brand-mark.svg"),"width":256,"height":256}})
    page_data={"@id":page_id,"url":page,"name":h1,"description":description,"isPartOf":{"@id":website},"inLanguage":"en"}
    if route:
        page_data["breadcrumb"]={"@id":page+"#breadcrumb"}
    if article:page_data["mainEntity"]={"@id":page+"#article"}
    if route=="blog/":page_data["mainEntity"]={"@id":page+"#guide-list"}
    add(typ,**page_data)
    if route:
        labels=parser.crumbs or ["Home",h1]
        paths=["","blog/",route] if article else ["",route]
        if len(labels)!=len(paths):
            labels=["Home","Guides",h1] if article else ["Home",h1]
        add("BreadcrumbList",**{"@id":page+"#breadcrumb","itemListElement":[{"@type":"ListItem","position":i,"name":label,"item":href(path)} for i,(label,path) in enumerate(zip(labels,paths),1)]})
    if article:
        art_path="assets/images/"+guide_asset+".webp"
        add("Article",**{"@id":page+"#article","headline":h1,"description":description,"mainEntityOfPage":{"@id":page_id},"author":{"@type":"Organization","@id":organization,"name":EDITORIAL,"url":href("about/")},"publisher":{"@type":"Organization","@id":organization,"name":EDITORIAL},"image":[href(art_path)],"datePublished":"2026-12-29","dateModified":"2026-12-29","inLanguage":"en"})
    if route=="blog/":
        add("ItemList",**{"@id":page+"#guide-list","name":"Kipas eFootball guides","numberOfItems":len(guide_rows),"itemListElement":[{"@type":"ListItem","position":i,"name":row[1],"url":href("blog/"+row[0]+"/")} for i,row in enumerate(guide_rows,1)]})
    if parser.faq:
        # On ordinary gaming sites FAQ markup is semantic only, not a promise of Google FAQ results.
        add("FAQPage",**{"@id":page+("#download-faq" if route=="download/" else "#faq"),"url":page,"mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in parser.faq]})
    # Each independent schema is a different script. No array or @graph is emitted.
    return "\n".join('<script type="application/ld+json">'+json.dumps(obj,ensure_ascii=False).replace("<","\\u003c")+'</script>' for obj in schemas)
