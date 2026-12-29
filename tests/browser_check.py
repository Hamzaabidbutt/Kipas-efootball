from playwright.sync_api import sync_playwright
import os,json
from pathlib import Path
ROOT=str(Path(__file__).resolve().parents[1])
OUT=os.environ.get('PREVIEW_DIR', os.path.join(ROOT,'test-previews'))
os.makedirs(OUT,exist_ok=True)
errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,args=['--no-sandbox'],**({'executable_path':os.environ['CHROMIUM_PATH']} if os.environ.get('CHROMIUM_PATH') else {}))
 desktop=b.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1,accept_downloads=True)
 desktop.on('pageerror',lambda err:errors.append(str(err)))
 desktop.goto('http://127.0.0.1:8765/',wait_until='networkidle')
 assert desktop.title().startswith('Kipas eFootball')
 desktop.evaluate("Promise.all([...document.images].map(i=>{i.loading='eager';return i.decode()}))")
 assert desktop.evaluate("Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)")
 desktop.screenshot(path=OUT+'/Kipas-home-desktop.png',full_page=True)
 desktop.locator('.hero-copy a.button').first.click()
 assert desktop.url.endswith('/download/')
 assert desktop.locator('h1').inner_text()=='Download Kipas eFootball APK'
 link=desktop.locator('#official-download')
 assert link.inner_text().strip()=='Download APK'
 assert link.get_attribute('href')=='https://play.google.com/store/apps/details?id=jp.konami.pesam'
 assert link.get_attribute('target')=='_blank'
 assert {'nofollow','noopener','noreferrer'}<=set(link.get_attribute('rel').split())
 assert desktop.locator('a[href^="https://"],a[href^="http://"],a[href^="//"]').count()==1
 desktop.locator('#check-1').check()
 assert '1 of 4' in desktop.locator('#check-status').inner_text()
 desktop.screenshot(path=OUT+'/Kipas-download-desktop.png',full_page=True)
 desktop.locator('nav#navigation').get_by_role('link',name='Guides',exact=True).click()
 assert desktop.locator('[data-guide]:visible').count()==20
 desktop.locator('#guide-search').fill('formation')
 assert 0<desktop.locator('[data-guide]:visible').count()<20
 desktop.locator('#clear-filters').click()
 desktop.locator('#guide-category').select_option('Safety')
 assert desktop.locator('[data-guide]:visible').count()==1
 desktop.locator('[data-guide]:visible a.read-more').click()
 assert 'Protect your eFootball account' in desktop.locator('h1').inner_text()
 desktop.goto('http://127.0.0.1:8765/contact/')
 desktop.locator('#details').fill('Test feedback no private data')
 with desktop.expect_download() as d: desktop.get_by_role('button',name='Save feedback draft').click()
 assert d.value.suggested_filename=='kipas-feedback.txt'
 assert 'has not been sent' in desktop.locator('#report-status').inner_text()
 mobile=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
 mobile.on('pageerror',lambda err:errors.append(str(err)))
 mobile.goto('http://127.0.0.1:8765/',wait_until='networkidle')
 assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
 mobile.screenshot(path=OUT+'/Kipas-home-mobile.png',full_page=True)
 mobile.get_by_role('button',name='Menu').click()
 assert mobile.locator('nav#navigation').is_visible()
 mobile.locator('nav#navigation').get_by_role('link',name='FAQ').click()
 assert mobile.url.endswith('#faq')
 first=mobile.locator('#faq details').first
 first.locator('summary').click()
 assert first.get_attribute('open') is not None
 mobile.goto('http://127.0.0.1:8765/download/',wait_until='networkidle')
 cta=mobile.locator('#official-download')
 rect=cta.bounding_box()
 assert rect and rect['y']>=0 and rect['y']+rect['height']<=844, 'Download button below the fold'
 small=b.new_page(viewport={'width':320,'height':568},device_scale_factor=1,is_mobile=True,has_touch=True)
 small.goto('http://127.0.0.1:8765/download/',wait_until='networkidle')
 small_rect=small.locator('#official-download').bounding_box()
 assert small_rect and small_rect['y']>=0 and small_rect['y']+small_rect['height']<=568, 'CTA not visible on compact mobile viewport'
 small.close()
 assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
 mobile.screenshot(path=OUT+'/Kipas-download-mobile.png',full_page=True)
 assert not errors,errors
 b.close()
 print('PASS: desktop/mobile CTA, menu, FAQ, guide search/category, feedback draft, safety checklist, image load and no JS errors.')
