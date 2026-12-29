#!/usr/bin/env python3
"""Generate static pages; no runtime dependencies. SITE_URL optional, only set for owned production domain."""
from pathlib import Path
from html import escape
from urllib.parse import urlparse
import os, json
from guide_data import GUIDES
from schemas import emit_schemas
from guide_photos import GUIDE_PHOTOS
from guide_expansions import EXPANSIONS
assert set(EXPANSIONS)=={g[0] for g in GUIDES}, "Every article must have its detailed expansion"
ROOT=Path(__file__).resolve().parent
SITE=os.environ.get("SITE_URL","").rstrip("/")
if SITE and (urlparse(SITE).scheme not in ("https","http") or not urlparse(SITE).netloc or urlparse(SITE).path not in ("","/")):
    raise ValueError("SITE_URL must be an origin without a path")
BRAND="Kipas eFootball"
OFFICIAL="https://www.konami.com/efootball/en-us/"
OVERVIEW="https://www.konami.com/efootball/en-us/page/overview"
DREAM="https://www.konami.com/efootball/en/page/dreamteam"
PLAY="https://play.google.com/store/apps/details?id=jp.konami.pesam"
WARNING="https://www.konami.com/efootball/en/topic/news/6033"
ANDROID="https://support.google.com/android/answer/9457058"
PROTECT="https://support.google.com/android/answer/2812853"
VERSION="https://www.konami.com/efootball/en-us/page/versioninfo"
NOW="December 29, 2026"
ALT={"formation-tactics":"Football coach explaining tactics with a pitch board", "team-building":"Football players and a coach discussing tactics on a field at night", "mobile-football":"Hands using a smartphone in a dark room", "training-ball":"Football and pink training cones on a grass pitch", "controller-setup":"Hands holding a white wireless gaming controller", "corner-flag":"Football beside a red corner flag on a grass pitch", "kipas-efootball":"Football player in a green kit dribbling a ball in an outdoor match"}
CREDIT={"formation-tactics":"Ali Bensoula","team-building":"Quyn Phạm","mobile-football":"Jaroslav Maléř","training-ball":"Itiel Cd","controller-setup":"Mahmoud Yahyaoui","corner-flag":"Kerem Taşer","kipas-efootball":"Omar Ramadan"}
ICONS={
"download":'<path d="M12 3v12m-5-5 5 5 5-5M4 17v4h16v-4"/>',
"phone":'<rect x="6" y="2" width="12" height="20" rx="2"/><path d="M10 18h4"/>',
"ball":'<circle cx="12" cy="12" r="9"/><path d="m12 7 4 3-1.5 5h-5L8 10l4-3Zm0 0V3m4 7 4-1m-5.5 6 3.5 4m-8.5-4L6 19m2-9L4 9"/>',
"shield":'<path d="m12 3 8 3v6c0 5-4 8-8 10-4-2-8-5-8-10V6l8-3Z"/><path d="m8 12 3 3 5-6"/>',
"book":'<path d="M12 6c-3-3-6-3-9-2v15c3-1 6-1 9 2 3-3 6-3 9-2V4c-3-1-6-1-9 2Zm0 0v15"/>',
"check":'<path d="m5 12 4 4L19 6"/>',
"arrow":'<path d="M4 12h15m-6-6 6 6-6 6"/>',
"game":'<path d="M6 7h12c2 0 3 2 4 8 1 4-2 5-4 2l-2-2H8l-2 2c-2 3-5 2-4-2 1-6 2-8 4-8Z"/><path d="M7 10v4m-2-2h4m7 0h.01M19 14h.01"/>',
"refresh":'<path d="M20 10a8 8 0 1 0-1 7M20 4v6h-6"/>',
"info":'<circle cx="12" cy="12" r="9"/><path d="M12 11v6m0-10h.01"/>',
"flag":'<path d="M5 21V3l14 2-4 5 4 5-14-2"/>'
}
def ico(name):
    return '<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+ICONS[name]+'</svg>'
def btn(url,text="Download APK",style="",icon="download",extra=""):
    return f'<a class="button {style}" href="{escape(url,quote=True)}" {extra}>{ico(icon) if icon else ""}{escape(text)}</a>'
def ext(url,text): return escape(text)
def img(prefix,key,lazy=True,title=None):
    return f'<img src="{prefix}assets/images/{key}.webp" alt="{escape(ALT[key],quote=True)}" title="{escape(title or ALT[key],quote=True)}" width="{1200 if key=="kipas-efootball" else 512}" height="{800 if key=="kipas-efootball" else 512}" {"loading=lazy" if lazy else "fetchpriority=high"} decoding="async">'
def guide_img(prefix,slug,title):
    photo=GUIDE_PHOTOS[slug]
    return f'<img src="{prefix}assets/images/{photo["asset"]}.webp" alt="{escape(photo["alt"],quote=True)}" title="{escape(title,quote=True)}" width="768" height="401" loading="lazy" decoding="async">'
def logo(prefix):
    return f'<img src="{prefix}assets/images/logo.png" alt="Kipas eFootball" width="200" height="70">'
def page_prefix(route): return "../"*len([p for p in route.split("/") if p]) or "./"
def render_header(prefix,route):
    nav=[("Home",""),("Guides","blog/"),("FAQ","#faq"),("About","about/")]
    links="".join(f'<a href="{prefix}{link}"{" aria-current=page" if (route.startswith(link) and link and not link.startswith("#")) or (route=="" and link=="") else ""}>{label}</a>' for label,link in nav)
    return f'<a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="wrap nav-row"><a class="brand" href="{prefix}" aria-label="Kipas eFootball home">{logo(prefix)}</a><button class="menu-toggle" aria-expanded="false" aria-controls="navigation">☰ Menu</button><nav class="nav-links" id="navigation" aria-label="Main navigation">{links}{btn(prefix+"download/")}</nav></div></header>'
def render_footer(prefix):
    groups=[("Explore",[("Home",""),("Download APK","download/"),("Guides","blog/"),("FAQ","#faq")]),("Help",[("About us","about/"),("Editorial method","how-we-review/"),("Contact","contact/")]),("Legal",[("Privacy","privacy-policy/"),("Terms","terms-of-use/")])]
    return f'<footer class="footer"><div class="wrap"><div class="footer-grid"><div><a class="footer-logo" href="{prefix}">{logo(prefix)}</a><p>Independent football gaming information for Android players. We are not KONAMI and do not endorse unofficial software.</p></div>'+''.join(f'<div><h2>{h}</h2><ul>'+''.join(f'<li><a href="{prefix}{u}">{t}</a></li>' for t,u in links)+'</ul></div>' for h,links in groups)+f'</div><div class="foot-bottom"><span>© 2026 Kipas eFootball guide. All product names belong to their respective owners.</span><a href="{prefix}how-we-review/">Sources &amp; editorial standards</a></div></div></footer><button class="backtop" aria-label="Back to top">↑</button>'
def sourcebox(sources):
    return '<section class="source-list" aria-label="Sources"><h2>Sources consulted</h2><ul>'+''.join(f'<li>{ext(u,t)}</li>' for u,t in sources)+'</ul></section>'
def accordion(items):
    return '<div class="accordion">'+''.join(f'<details><summary>{escape(q)}</summary><div><p>{a}</p></div></details>' for q,a in items)+'</div>'
def toc(items):
    return '<nav class="toc panel" aria-label="On this page"><h2>On this page</h2><ol>'+''.join(f'<li><a href="#{id}">{escape(title)}</a></li>' for id,title in items)+'</ol></nav>'
def panelhead(title,icon,id=None):
    return f'<div class="panel-header"><span class="symbol">{ico(icon)}</span><h2{f" id={json.dumps(id)}" if id else ""}>{title}</h2></div>'
def table(rows,heading=False):
    if heading:
        first,*body=rows
        return '<div class="table-wrap"><table class="data-table"><thead><tr>'+''.join(f'<th scope="col">{x}</th>' for x in first)+'</tr></thead><tbody>'+''.join(f'<tr><th scope="row">{x[0]}</th>'+''.join(f'<td>{v}</td>' for v in x[1:])+'</tr>' for x in body)+'</tbody></table></div>'
    return '<div class="table-wrap"><table class="data-table"><tbody>'+''.join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a,b in rows)+'</tbody></table></div>'
def steps(items):
    return '<ol class="steps">'+''.join(f'<li><span class="step-number" aria-hidden="true">{i}</span><div><strong>{t}</strong><p>{p}</p></div></li>' for i,(t,p) in enumerate(items,1))+'</ol>'
def callout(title,body,warning=False):
    return f'<aside class="callout{" warning" if warning else ""}">{ico("info" if warning else "shield")}<div><h3>{title}</h3><p>{body}</p></div></aside>'
def breadcrumbs(prefix,title,guide=False):
    return f'<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="{prefix}">Home</a><span>/</span>'+ (f'<a href="{prefix}blog/">Guides</a><span>/</span>' if guide else '')+f'<span aria-current="page">{escape(title)}</span></nav>'
def titleblock(title,desc,kicker=None):
    return f'<header class="page-title">{f"<div class=kicker>{escape(kicker)}</div>" if kicker else ""}<h1>{escape(title)}</h1><p>{escape(desc)}</p></header>'
def card(g,prefix,filterable=False):
    slug,title,cat,art,desc,answer,sections=g
    url=f'{prefix}blog/{slug}/'
    return f'<article class="card"{" data-guide data-category="+json.dumps(cat) if filterable else ""}><a href="{url}" tabindex="-1" aria-hidden="true">{guide_img(prefix,slug,title)}</a><div class="card-body"><span class="eyebrow">{escape(cat)}</span><h3><a href="{url}">{escape(title)}</a></h3><p>{escape(desc)}</p><a class="read-more" href="{url}" aria-label="Read {escape(title,quote=True)}">Read guide →</a></div></article>'
def wrap_page(route,title,desc,body,structured=None,guide_asset=None):
    prefix=page_prefix(route)
    # Canonical URL belongs to the user's eventual domain, not the reference site.
    canon=f'<link rel="canonical" href="{SITE}/{route}"><meta property="og:url" content="{SITE}/{route}">' if SITE else ""
    if SITE:
        ogimg=f'<meta property="og:image" content="{SITE}/assets/images/{guide_asset or "kipas-efootball"}.webp">'
    else: ogimg=""
    schema=emit_schemas(route,title,desc,body,SITE,GUIDES,guide_asset)
    html=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title><meta name="description" content="{escape(desc,quote=True)}"><meta name="theme-color" content="#174e31"><meta property="og:type" content="{"article" if guide_asset else "website"}"><meta property="og:site_name" content="Kipas eFootball"><meta property="og:title" content="{escape(title,quote=True)}"><meta property="og:description" content="{escape(desc,quote=True)}">{canon}{ogimg}<link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{prefix}assets/style.css"><script defer src="{prefix}assets/site.js"></script><noscript><style>@media(max-width:740px){{.nav-links{{display:flex}}.menu-toggle{{display:none}}}}</style></noscript>{schema}</head><body>{render_header(prefix,route)}<main id="main">{body}</main>{render_footer(prefix)}</body></html>'''
    path=ROOT/route/"index.html";path.parent.mkdir(parents=True,exist_ok=True);path.write_text(html,encoding="utf-8")
    return route
def simple(route,title,desc,body,sections=None):
    prefix=page_prefix(route)
    return wrap_page(route,f"{title} | {BRAND}",desc,f'<div class="wrap">{breadcrumbs(prefix,title)}{titleblock(title,desc)}<div class="article-text">{body}</div></div>')
FAQ=[
("What is Kipas eFootball?", "The name refers to unofficial football-app packages described in online communities. KONAMI publishes the official eFootball game separately. The name does not establish that a file is licensed or safe."),
("Where is the Kipas eFootball APK download?", 'Our <a href="./download/">download page</a> shows the current file availability and Android preparation guidance. No APK is currently hosted.'),
("Is Kipas eFootball an official KONAMI game?", "No official publisher source reviewed identifies the Kipas package as KONAMI's supported Android app."),
("What is the file size?", "No hosted APK is available, so there is no verified installer size. The size of any legitimate app can increase after additional data is downloaded."),
("Can I play offline?", "My League is described by KONAMI as an AI league. Connection requirements still depend on the mode and game version; we have not confirmed offline behavior of a Kipas file."),
("Can I install it on iPhone?", "An Android APK does not run on iOS. Use the official iOS listing if your device and region support the game."),
("How can I keep my account safe?", "Use the official game and its recognized login flow. Keep Play Protect enabled and do not share passwords or verification codes."),
("Does it work on low-end phones?", "Official eFootball has published minimum Android specifications, but those do not guarantee smooth play. Lower visual settings if the supported official game offers them."),
("How do I get a newer release?", "Check Google Play and KONAMI's official version information. A season label on an unrelated file host does not prove that a package is current."),
("Does this website verify downloaded files?", 'No. No APK file has been published or tested. See <a href="./how-we-review/">our editorial method</a>.'),
("Can I keep game progress if I change phones?", "The official game has supported data-linking and transfer options. Link the old device using the official in-game flow before moving to a new one. Unofficial package compatibility is not established."),
("Can I use a Bluetooth controller on Android?", "The official game supports some controllers in eligible matches, not all modes or menus. Check the current controls manual and supported device list."),
("Why is the game downloading more files after setup?", "The initial download may not include all game resources. Check free storage and use a stable connection while official game data downloads.")
]
def home():
    prefix="./"
    sections=[("app-details","Android details"),("about-game","What is Kipas?"),("game-comparison","Official game comparison"),("game-modes","Game modes"),("mode-selector","Which mode suits you?"),("install-update","Install and update"),("preview","Visual preview"),("requirements","Device compatibility"),("storage-and-progress","Storage and account progress"),("safety","Safety and verification"),("troubleshooting","Troubleshooting"),("guides","Guides"),("faq","FAQs")]
    hero=f'''<section class="hero"><div class="wrap hero-grid"><div class="hero-copy"><div class="kicker">Independent football gaming guide</div><h1>Kipas eFootball APK<br>for Android</h1><p>Discover the football package discussed online, compare its claims with the official game, and find practical help for modes, settings and safe downloads.</p><p class="lead">No APK is currently hosted here. Kipas is an unofficial community name, separate from KONAMI’s supported Android game.</p><div class="cta-row">{btn("./download/")}{btn("./blog/","Explore guides","outline","arrow")}</div><small>Check the download page for current file availability.</small></div><figure class="hero-visual">{img(prefix,"kipas-efootball",False,title="Kipas eFootball APK for Android")}<figcaption>Football photography · Omar Ramadan / Pexels</figcaption></figure></div></section>'''
    labels=[("phone","Platform","Android phones & tablets"),("ball","Category","Football gaming"),("game","Base game","eFootball by KONAMI"),("shield","APK status","Currently unavailable")]
    strip='<div class="strip"><div class="wrap strip-grid">'+''.join(f'<div class="strip-item">{ico(ic)}<div><b>{a}</b><span>{b}</span></div></div>' for ic,a,b in labels)+'</div></div>'
    facts=[("Name","Kipas eFootball (community label)"),("Official base game",ext(OFFICIAL,"eFootball by KONAMI")),("Category","Football / sports"),("Platform","Android"),("Official app",ext(PLAY,"Google Play · jp.konami.pesam")),("APK file size","Not available"),("Version","Not independently confirmed"),("Price","Official game free to download; optional purchases"),("Status","Unofficial file; no binary hosted or tested")]
    modes=[("Dream Team","Sign and develop players in the official game; manage your team and compete."),("Authentic Team","Play with the club or national team options offered in the official game."),("My League","Play a league against AI teams. This is not a promise of full offline access."),("Friend Match / Co-op","Play with other users where the official game supports the mode."),("Events and divisions","Check the in-game schedule, rules and rewards for current availability.")]
    install=[("Check your device","Make sure Android, storage and hardware meet the official game requirements."),("Open the download page","Check whether an authorized file is available."),("Install the official game","Confirm KONAMI as publisher and let Google Play install the supported app."),("Keep it current","Use the store for updates and check publisher maintenance notices.")]
    b=hero+strip+f'''<div class="wrap">
<section class="section home-overview">{toc(sections)}<section class="panel">{panelhead("Android details","phone","app-details")}<div class="facts-layout"><div>{table(facts)}</div><figure>{img(prefix,"corner-flag",title="Android football game details")}</figure></div></section></section>
<section class="section panel" id="about-game">{panelhead("What is Kipas eFootball?","ball")}<p>Players use the Kipas name for unofficial Android football packages presented with familiar eFootball imagery and season updates. A third-party release may claim fresh kits, player squads, a transfer screen or offline modes. These are claims about that package, not proof of official features.</p><p>The official football game is published by KONAMI. Its normal release channels, game modes and device requirements can be checked directly with the publisher. <a href="./blog/kipas-vs-efootball/">Compare Kipas with official eFootball</a> before choosing a source.</p><div class="two-col"><div class="callout"><div><h3>Why players look for it</h3><p>Season changes, football squads and the possibility of playing AI matches attract interest.</p></div></div><div class="callout warning"><div><h3>What remains unverified</h3><p>Current community versions, actual installer identity, login behavior, assets and offline access.</p></div></div></div></section>
<section class="section panel" id="game-comparison">{panelhead("Kipas and official eFootball: key differences","info")}<p>The two names should not be treated as interchangeable. KONAMI publishes and maintains the official game. A community package may appear similar, but the file, signing identity and supported functions are separate questions.</p>{table([("What to compare","Official eFootball","Kipas community package"),("Publisher","KONAMI","Not independently established"),("Distribution","Supported store and publisher channels","No authorized file hosted here"),("Updates","Official version notices and store updates","A season label alone does not establish the build version"),("Online modes","Publisher-supported modes subject to service availability","Unconfirmed"),("Account progress","Official account-linking and transfer features","Compatibility and data recovery unverified"),("Device support","Published Android minimums","Unverified")],True)}<p>Before judging a file, distinguish a verified publisher listing from screenshots, release names and promises. See our <a href="./blog/kipas-vs-efootball/">complete comparison guide</a> for source, update and account differences.</p></section>
<section class="section two-col"><section class="panel" id="game-modes">{panelhead("Game modes","game")}<p class="muted">These are official eFootball mode descriptions; availability in a community file is not confirmed.</p><ul class="mode-list">'''+''.join(f'<li>{ico("check")}<div><strong>{t}</strong><p>{d}</p></div></li>' for t,d in modes)+f'''</ul></section><section class="panel" id="install-update">{panelhead("Install &amp; update","download")}{steps(install)}<div class="cta-row">{btn("./download/")}</div></section></section>
<section class="section panel" id="mode-selector">{panelhead("Choose the right match mode","flag")}<p>Different modes answer different goals. Start with the mode that gives you the kind of match you want, then check its current requirements in the official game.</p>{table([("Player goal","Mode to look for","What to expect"),("Practice the controls","Tutorial or practice match","Learn passing, shooting, movement and defending"),("Play as a ready-made club","Authentic Team / Exhibition","A preset squad and an AI match option"),("Create your own squad","Dream Team","Sign players, configure the game plan and build around roles"),("Play a league against AI","My League","A season-style AI league, not proof of offline access"),("Compete against other players","eFootball League / Friend Match","Division play or online matches; connection and mode rules apply")],True)}<p><strong>Example:</strong> If you want to improve defensive positioning, begin in a suitable AI match before entering competitive divisions. Track where you concede chances rather than changing formation after one loss. For squad planning, read our <a href="./blog/dream-team/">Dream Team guide</a>.</p><p>Online and offline are connection questions, while AI and PvP describe your opponent. For the distinction, see <a href="./blog/offline-mode/">the offline mode guide</a>.</p></section>
<section class="section" id="preview"><div class="section-title"><div><h2>Visual preview</h2><p class="muted">Real football and mobile-device photography. These are not screenshots of the game.</p></div></div><div class="gallery">'''+''.join(f'<figure>{img(prefix,k)}<figcaption>{cap} · {CREDIT[k]} / Pexels</figcaption></figure>' for k,cap in [("mobile-football","Mobile device use"),("formation-tactics","A football coach discusses tactics"),("team-building","Players plan their next match")])+f'''</div></section>
<section class="section two-col" id="requirements"><div class="panel">{panelhead("Device compatibility","phone")}<p>For the official Android game, KONAMI lists the following minimum requirements. These are not independently verified for Kipas.</p>{table([("Android","7.0 or later"),("RAM","2 GB or more"),("Processor","64-bit Arm quad-core, 1.5 GHz or faster"),("Storage","Check the official app and additional downloads on your phone"),("Internet","Depends on the mode and service requirements")])}<small>Source: {ext(OFFICIAL,"KONAMI official eFootball website")}. Minimum hardware does not guarantee smooth play.</small></div><div class="panel">{panelhead("Season updates and alternatives","refresh")}<p>Official season information comes from KONAMI. Unofficial “new season” or “old version” names may not match the actual binary.</p><h3>Advantages of the official route</h3><ul><li>Publisher-supported update path and documentation.</li><li>Known source and recognized account flow.</li><li>Published device requirements and game mode details.</li></ul><h3>Trade-offs</h3><ul><li>Large additional data downloads may require free space and Wi-Fi.</li><li>Online modes require a reliable connection.</li><li>Compatibility and performance vary by device.</li></ul><p>Other games to compare include FC Mobile and Dream League Soccer; use their publishers' official stores.</p></div></section>
<section class="section panel" id="storage-and-progress">{panelhead("Storage, updates and account progress","phone")}<div class="two-col"><div><h3>Prepare enough storage</h3><p>The size of an installation file is only one part of the total space needed. The installed app may add resource data, cache and future updates. Android Settings can show how much storage the official game occupies on your phone.</p><p>For example, a phone with limited available storage may successfully download an installer but fail during the next resource download. Clear old downloads that you no longer need, not your game data. See the <a href="./blog/storage-guide/">storage guide</a> for a before-and-after measurement routine.</p></div><div><h3>Protect progress before changing devices</h3><p>For the official game, use its supported data-linking and recovery options before reinstalling or switching phones. KONAMI's transfer guidance describes linking existing game data on the old phone and selecting Data Transfer on the new device. Never provide your credentials on an unrelated page.</p><p>A new season label does not prove that a package is newer. Use official update channels and review the current maintenance information rather than substituting an unknown installer. Read the <a href="./blog/update-guide/">update guide</a> for the full process.</p></div></div><h3>Prepare for performance differences</h3><p>Minimum Android specifications do not predict every phone's frame rate or temperature. A lower visual quality setting may reduce stutter on a supported phone. Test one graphics change at a time in a similar match, and stop if your device becomes too hot.</p></section>
<section class="section" id="safety">{callout("Safety and verification",f"Do not run modified or unknown packages on your main device. KONAMI explicitly warns against program tampering and distribution of modified versions. Read the {ext(WARNING,'publisher notice')} and {ext(PROTECT,'Google Play Protect guidance')}. We have not tested the third-party APK.",True)}</section>
<section class="section panel" id="troubleshooting">{panelhead("Common problems and what to do","refresh")}{table([("Problem","First action"),("Cannot install","Check official compatibility and free space; do not bypass Play Protect."),("More data required","Use a reliable connection and check storage before continuing."),("Game will not connect","Review official maintenance notices, then reconnect to reliable Wi-Fi."),("Login problems","Use the supported sign-in and recovery flow; never share passwords with file hosts."),("Stuttering or overheating","Try lower in-game graphics settings and pause background downloads.")],True)}<p><a href="./blog/not-working/">Read the troubleshooting guide →</a></p></section>
<section class="section" id="guides"><div class="section-title"><div><h2>Popular guides</h2><p class="muted">Sensible football tips, setup and account help.</p></div><a href="./blog/" class="read-more">All 20 guides →</a></div><div class="cards">'''+''.join(card(GUIDES[i],prefix) for i in [0,2,3,4,7,14])+f'''</div></section>
<section class="section" id="faq"><div class="section-title"><h2>Frequently asked questions</h2></div>{accordion(FAQ)}</section>
<section class="section panel"><h2>Choose the source you can trust</h2><p>Use the download page to see the current file availability and device preparation guidance. Our coverage is educational and independent; we do not claim an APK is safe simply because it is available online.</p>{btn("./download/")}<div>{sourcebox([(OFFICIAL,"eFootball – official website"),(DREAM,"Dream Team – official explanation"),(OVERVIEW,"Official gameplay overview"),(ANDROID,"Google Android installation guidance")])}</div></section>
</div>'''
    schema={"@context":"https://schema.org","@type":"WebSite","name":BRAND,"description":"Independent Android football guide"}
    if SITE: schema["url"]=SITE+"/"
    return wrap_page("", "Kipas eFootball APK for Android – Download & Game Guide", "Learn what Kipas eFootball APK is, compare official Android features, check current APK availability and discover football setup and gameplay guides.",b,schema)
def download():
    p="../";title="Download Kipas eFootball APK"
    desc="Check the current Kipas APK availability, Android requirements and preparation steps."
    body=f"""<div class="wrap">{breadcrumbs(p,"Download")}{titleblock(title,desc,"Android download information")}<div class="article-grid"><article class="download-card"><div class="download-top">{logo(p)}<div><span class="badge">File currently unavailable</span><h2>APK download status</h2><p>No authorized APK has been added to this site.</p></div></div><div class="section">{callout("Download unavailable","We do not currently host an APK file. We will not display a fake download button or send you to an unrelated website.",True)}</div><div class="download-actions"><button type="button" class="button download-disabled" disabled>{ico("download")} Download APK — unavailable</button>{btn(p+"blog/install-android/","Read Android setup guide","outline","book")}</div><section id="file-details"><h2>File details</h2>{table([("App name","Kipas eFootball"),("Platform","Android"),("APK size","Not available"),("Version","Not confirmed"),("Download status","No file hosted")])}</section><section class="section" id="before-download"><h2>Before installing an app</h2><p>Check your phone and installation source before proceeding.</p><ul class="checklist">"""+''.join(f'<li><input type="checkbox" id="check-{i}" data-safety-check><label for="check-{i}">{t}</label></li>' for i,t in enumerate(["Check the publisher and legitimate distribution channel.","Review Android version and available storage.","Keep Play Protect enabled; stop if Android warns you.","Do not share passwords, payment details or verification codes."],1))+f"""</ul><p id="check-status" class="status" aria-live="polite"></p></section><section class="section" id="download-faq"><h2>Download FAQs</h2>{accordion([("Is the APK available on this site?","No. No authorized APK is currently hosted."),("What is the current file size?","The file size is not available because no installer has been added."),("Can I use an Android APK on iOS?","No. APK is an Android package format."),("Where can I find help with Android setup?",'<a href="../blog/install-android/">Read the Android installation guide</a> for device preparation and supported installation advice.')])}</section><section class="section"><h2>Keep learning</h2><p>Explore Android setup, gameplay and troubleshooting guides on this site.</p>{btn(p+"blog/","Browse all guides","secondary","book")}</section></article><aside>{toc([("file-details","File details"),("before-download","Before installing"),("download-faq","Download FAQs")])}<div class="panel section"><h3>Related guides</h3><ul><li><a href="../blog/install-android/">Install on Android safely</a></li><li><a href="../blog/account-safety/">Protect your account</a></li><li><a href="../blog/update-guide/">Keep the game updated</a></li></ul></div></aside></div></div>"""
    return wrap_page("download/","Download Kipas eFootball APK – File Availability & Android Guide",desc,body)
def blog():
    p="../";desc="Browse original football gameplay, setup, safety and game-mode guides for Android players."
    body=f'<div class="wrap">{breadcrumbs(p,"Guides")}{titleblock("Kipas eFootball guides",desc,"Football knowledge base")}<div class="panel section"><div class="filters"><div class="field"><label for="guide-search">Find a guide</label><input id="guide-search" type="search" placeholder="Try storage, formation, controller…"></div><div class="field"><label for="guide-category">Category</label><select id="guide-category"><option value="">All categories</option>'+''.join(f'<option>{escape(x)}</option>' for x in sorted({g[2] for g in GUIDES}))+'</select></div><button class="button outline" id="clear-filters" type="button">Clear filters</button></div><p class="result-count" id="guide-count" aria-live="polite">20 guides</p><p id="guide-empty" hidden>No matching guides. Try another search or clear your filters.</p></div><div class="cards">'+''.join(card(g,p,True) for g in GUIDES)+'</div></div>'
    return wrap_page("blog/","Kipas eFootball Guides – Gameplay, Setup & Safety",desc,body)
RELATED={'what-is-kipas-efootball': ['kipas-vs-efootball', 'install-android', 'offline-mode'], 'offline-mode': ['my-league', 'not-working', 'controller-setup'], 'dream-team': ['player-signing', 'formations', 'young-players'], 'install-android': ['storage-guide', 'account-safety', 'update-guide'], 'account-safety': ['install-android', 'kipas-vs-efootball', 'update-guide'], 'kipas-vs-efootball': ['what-is-kipas-efootball', 'account-safety', 'update-guide'], 'touch-controls': ['skill-moves', 'defending', 'graphics-camera-settings'], 'formations': ['dream-team', 'defending', 'player-signing'], 'not-working': ['storage-guide', 'update-guide', 'low-end-phones'], 'storage-guide': ['install-android', 'update-guide', 'not-working'], 'player-signing': ['dream-team', 'young-players', 'formations'], 'update-guide': ['storage-guide', 'account-safety', 'not-working'], 'controller-setup': ['touch-controls', 'graphics-camera-settings', 'offline-mode'], 'my-league': ['offline-mode', 'dream-team', 'formations'], 'low-end-phones': ['graphics-camera-settings', 'storage-guide', 'not-working'], 'skill-moves': ['touch-controls', 'formations', 'defending'], 'defending': ['formations', 'touch-controls', 'my-league'], 'events': ['dream-team', 'player-signing', 'update-guide'], 'young-players': ['player-signing', 'dream-team', 'formations'], 'graphics-camera-settings': ['touch-controls', 'low-end-phones', 'controller-setup']}
def guide(g):
    slug,title,cat,art,desc,answer,sections=g;p="../../"
    expansion=EXPANSIONS.get(slug)
    extra_sections=expansion.get("sections",[]) if expansion else []
    faq_data=expansion.get("faqs",[]) if expansion else []
    ids=[("section-"+str(i),h) for i,(h,v) in enumerate(sections,1)]
    ids += [("detail-"+str(i),h) for i,(h,v) in enumerate(extra_sections,1)]
    if expansion:
        ids += [("decision-table",expansion["table_title"]),("example",expansion["example"][0])]
    if faq_data: ids += [("faq","Frequently asked questions")]
    sources=[(OFFICIAL,"KONAMI eFootball"),(OVERVIEW,"Official gameplay overview")]
    if cat=="Safety" or slug in {"install-android","not-working","kipas-vs-efootball","what-is-kipas-efootball","update-guide"}:
        sources += [(ANDROID,"Android installation guidance"),(WARNING,"Publisher notice about modified software")]
    if cat=="Game modes" or slug in {"young-players","formations","player-signing"}: sources += [(DREAM,"Official Dream Team documentation")]
    if slug in {"account-safety","update-guide","not-working","install-android"}:
        sources += [("https://www.konami.com/efootball/mobile_support/en/transfer/about","KONAMI official data-transfer support")]
    if slug in {"controller-setup","touch-controls","skill-moves","defending","graphics-camera-settings"}:
        sources += [("https://www.konami.com/efootball/en/page/mobile_controller","KONAMI official mobile controls manual")]
    if slug in {"install-android","account-safety","kipas-vs-efootball","not-working","update-guide"}:
        sources += [(PROTECT,"Google Play Protect guidance")]
    lookup={x[0]:x for x in GUIDES}
    related=[lookup[x] for x in RELATED[slug]]
    def section(id,h,v):
        content=('<ol class="guide-steps">'+''.join(f'<li>{escape(str(x))}</li>' for x in v)+'</ol>') if isinstance(v,list) else f'<p>{escape(str(v))}</p>'
        return f'<section class="guide-section"><h2 id="{id}">{escape(h)}</h2>{content}</section>'
    body=f'<div class="wrap">{breadcrumbs(p,title,True)}<div class="article-grid"><article class="article-text full-guide"><header class="guide-header"><div class="kicker">{escape(cat)}</div><h1>{escape(title)}</h1><p class="guide-intro">{escape(desc)}</p></header><div class="quick-answer"><strong>Quick answer</strong><p>{escape(answer)}</p></div><figure>{guide_img(p,slug,title)}<figcaption>Photo: {GUIDE_PHOTOS[slug]["credit"]} / Pexels. Not a game screenshot.</figcaption></figure><div class="article-toc">{toc(ids)}</div><div class="guide-byline"><span>Kipas eFootball Editorial</span> · <time datetime="2026-12-29">Updated December 29, 2026</time></div>'
    for (id,h),(_,v) in zip(ids,sections):
        body+=section(id,h,v)
    for i,(h,v) in enumerate(extra_sections,1):
        body+=section("detail-"+str(i),h,v)
    if expansion:
        rows=[tuple(escape(str(x)) for x in row) for row in expansion["table"]]
        title_table=escape(expansion["table_title"])
        grid=table(rows,True).replace('<table class="data-table">',f'<table class="data-table"><caption>{title_table}</caption>',1)
        body+=f'<section class="guide-section"><h2 id="decision-table">{title_table}</h2>{grid}</section>'
        eh,ev=expansion["example"]
        body+=f'<section class="guide-section practice-example"><span class="eyebrow">Practical scenario</span><h2 id="example">{escape(eh)}</h2><p>{escape(ev)}</p></section>'
    if faq_data:
        body+=f'<section class="guide-section" id="faq"><h2>Frequently asked questions</h2>{accordion([(q,escape(v)) for q,v in faq_data])}</section>'
    body+=f'<section class="section"><h2>Next steps</h2><p>Continue with these related guides:</p><ul>'+''.join(f'<li><a href="{p}blog/{x[0]}/">{escape(x[1])}</a> — {escape(x[4])}</li>' for x in related)+f'</ul><p>For file availability, see the <a href="{p}download/">APK download page</a>.</p></section>{sourcebox(sources)}</article><aside><div class="panel"><h3>Related guides</h3><ul>'+''.join(f'<li><a href="{p}blog/{x[0]}/">{escape(x[1])}</a></li>' for x in related)+'</ul></div></aside></div><section class="section"><div class="section-title"><h2>Keep learning</h2></div><div class="cards">'+''.join(card(x,p) for x in related)+'</div></section></div>'
    return wrap_page("blog/"+slug+"/",title+" | Kipas eFootball",desc,body,guide_asset=GUIDE_PHOTOS[slug]["asset"])
def extras():
    p="../"
    about=simple("about/","About Kipas eFootball","An independent guide for Android football players, separating community claims from official facts.",
      f'<h2>Our purpose</h2><p>We help readers understand community football-app listings and make informed decisions about the supported eFootball game. Our guides cover modes, phone compatibility, team-building, safe installation and troubleshooting in plain English.</p><h2>Independent coverage</h2><p>This website is not owned, operated, sponsored or authorized by KONAMI. We are not a distributor of unofficial game files. The Kipas name is discussed because readers encounter it online.</p><h2>Our sources</h2><p>We use publisher documentation, Android support information and clearly attributed public listings. We do not invent reviewers, device tests, rankings or file hashes. Real stock photographs are used for editorial context, not as game screenshots. Photo credits: Omar Ramadan, Ali Bensoula, Quyn Phạm, Jaroslav Maléř, Itiel Cd, Mahmoud Yahyaoui and Kerem Taşer (Pexels).</p><p><a href="../how-we-review/">Read our editorial method</a> or <a href="../blog/">browse our guides</a>.</p>')
    review=simple("how-we-review/","How we review","Our editorial method explains what was checked, which claims remain unverified and how we use sources.",
      f'<h2>What has been checked</h2><p>We compared official eFootball mode and device information with KONAMI documentation and Android guidance on {NOW}.</p><h2>What has not been checked</h2><p>We did not download, execute, scan, reverse engineer, install or test the Kipas APK. No statement on this website is a malware verdict. We have not verified its signing identity, version, checksum, permissions, licensing or offline behavior.</p><h2>How we handle claims</h2><ol><li>Identify whether a statement applies to official eFootball or an unofficial package.</li><li>Prefer publisher or Android support sources for technical and account advice.</li><li>Only publish measurements that can be verified.</li><li>Label stock photographs as editorial photography, not gameplay screenshots.</li><li>Correct factual errors when reliable new evidence is available.</li></ol>{sourcebox([(OFFICIAL,"KONAMI official website"),(WARNING,"KONAMI notice"),(ANDROID,"Android support"),])}')
    contact=simple("contact/","Contact and feedback","Prepare a feedback report about a guide or listing without sharing private game credentials.",
     '<h2>Report an error</h2><p>For incorrect content or a broken internal link, prepare a brief note with the page address, the issue and supporting source if you have one. A public support inbox has not been configured for this site yet, so this form saves a local text draft only and never transmits it.</p><form class="contact-form" id="report-form"><div class="field"><label for="topic">Topic</label><select id="topic" name="topic"><option>Incorrect content</option><option>Broken link</option><option>Safety concern</option><option>Other feedback</option></select></div><div class="field"><label for="page">Page URL (optional)</label><input id="page" name="page" type="url" placeholder="https://..."></div><div class="field"><label for="details">Details</label><textarea id="details" name="details" rows="5" required maxlength="2000" placeholder="Describe what happened. Do not include account credentials."></textarea></div><button class="button secondary" type="submit">Save feedback draft</button><p id="report-status" class="status" aria-live="polite"></p></form><noscript><p>JavaScript is required to export a draft. You can copy your note manually instead.</p></noscript><h2>Game account support</h2><p>For lost progress or an actual game error, contact KONAMI through its official support channels. Never send passwords or verification codes.</p>')
    privacy=simple("privacy-policy/","Privacy policy","Information about how this static guide handles your browser and feedback drafts.",
      '<h2>Information this site handles</h2><p>This static version has no account registration, payments, server-side contact form, third-party advertising scripts or analytics code. The feedback form creates a text file locally on your device and does not submit information to us.</p><h2>Hosting</h2><p>The hosting provider may process ordinary access logs such as IP address, browser and request time according to its service policies. This site uses local assets and internal navigation only.</p><h2>Cookies and storage</h2><p>The included site scripts do not set cookies or retain your search filters or checklist after a reload. If hosting, advertising or analytics services are added, this policy must be updated to reflect them before launch.</p><h2>Private credentials</h2><p>Do not include passwords, payment data or verification codes in a feedback draft. See <a href="../contact/">contact and feedback</a> for the available reporting method.</p>')
    terms=simple("terms-of-use/","Terms of use","Conditions for using this independent football guide.",
      f'<h2>Informational use</h2><p>This guide provides general football-gaming information. Third-party claims may change and are not warranties of safety, compatibility, performance or availability. Use official sources for current product information.</p><h2>Third-party files and game rights</h2><p>We do not host modified game APKs. No third-party files or external download redirects are provided. All game names and marks belong to their rights holders. This site is not affiliated with KONAMI.</p><h2>Account and device responsibility</h2><p>Follow the game publisher’s rules and your device’s security guidance. Do not attempt to bypass warnings or distribute modified applications. KONAMI’s terms of use apply to the official game.</p><h2>Corrections</h2><p>If a page is inaccurate, use our <a href="../contact/">feedback draft</a> to record the issue. The site owner should adapt these policies to the final host and jurisdiction before public launch.</p>')
    return [about,review,contact,privacy,terms]
def main():
    pages=[home(),download(),blog(),*[guide(g) for g in GUIDES],*extras()]
    robots="User-agent: *\nAllow: /\n"
    if SITE:
        robots+=f"Sitemap: {SITE}/sitemap.xml\n"
        (ROOT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{escape(SITE+"/"+p)}</loc></url>' for p in pages)+'</urlset>\n')
    elif (ROOT/"sitemap.xml").exists(): (ROOT/"sitemap.xml").unlink()
    (ROOT/"robots.txt").write_text(robots)
    print(f"Built {len(pages)} static pages")
if __name__=="__main__": main()
