from pathlib import Path
from threading import Thread
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w,h in [(320,568),(390,844),(768,1024),(1024,768),(1440,900),(844,390)]:
  page=browser.new_page(viewport={'width':w,'height':h},has_touch=w<1100)
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  import re
  html=(root/'index.html').read_text()
  html=re.sub(r'<script src="([^"]+)"></script>',lambda m:'<script>'+ (root/m[1].split("?")[0]).read_text()+'</script>',html)
  html=html.replace('<link rel="stylesheet" href="css/editor.css?v=6">','<style>'+ (root/'css/editor.css').read_text()+'</style>')
  page.set_content(html);page.wait_for_timeout(250)
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,h,'horizontal overflow')
  assert page.locator('#stage').bounding_box()['height']>30,(w,h,'stage')
  page.click('[data-panel=borderPanel]');page.wait_for_timeout(150)
  assert page.locator('#borderInset').is_visible()
  page.locator('#borderInset').fill('0.2');page.locator('#borderInset').press('Tab')
  assert page.evaluate('state.borderInset')==.2
  page.click('[data-panel=layerPanel]');page.click('#multi');page.locator('#layers .layer button:first-child').nth(0).click();page.locator('#layers .layer button:first-child').nth(1).click();assert page.evaluate('selection.length')==2
  page.click('#multi');page.click('#fit');page.wait_for_timeout(100)
  if w==390:page.screenshot(path=str(root/'tests'/'mobile-preview.png'))
  if w==1440:page.screenshot(path=str(root/'tests'/'desktop-preview.png'))
  assert not errors,errors
  print(f'PASS {w}x{h}: responsive workspace, border controls, touch-style multi-selection, fit')
  page.close()
 browser.close()
server.shutdown()
