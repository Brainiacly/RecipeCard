from pathlib import Path
from threading import Thread
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 import re
 html=(root/'index.html').read_text()
 html=re.sub(r'<script src="([^"]+)"></script>',lambda m:'<script>'+ (root/m[1].split('?')[0]).read_text()+'</script>',html)
 html=html.replace('<link rel="stylesheet" href="css/editor.css?v=5">','<style>'+ (root/'css/editor.css').read_text()+'</style>')
 for w,h in [(320,568),(390,844),(768,1024),(844,390),(1440,900)]:
  page=b.new_page(viewport={'width':w,'height':h});page.set_content(html);page.wait_for_function('typeof state!=="undefined" && state.objects.length>0')
  page.evaluate("setSelect([state.objects.find(o=>o.role==='title').id])");page.click('[data-panel=fontPanel]');f=page.locator('[data-property=size]');
  for value,expected in [('1.25','1.25'),('6.25','6.25'),('17.266','17.27')]:
   f.fill(value);f.press('Tab');assert f.input_value()==expected;assert page.evaluate('selected()[0].size')==float(expected);assert f.get_attribute('step')=='0.01'
   assert page.evaluate('textPlan(ctx,{...selected()[0],autoFit:false},100,100).size')==float(expected)
  check=page.locator('[data-property=bold]');assert check.evaluate('(e)=>Math.abs(e.getBoundingClientRect().left-e.parentElement.getBoundingClientRect().left)<3');check.check();assert page.evaluate('selected()[0].bold')
  rect=page.locator('#actionFooter').bounding_box();assert abs(rect['y']+rect['height']-h)<2
  page.click('#all');assert page.evaluate('selection.length')==7
  page.emulate_media(media='print');assert not page.locator('#actionFooter').is_visible();page.close();print('PASS footer and typography',w,h)
 b.close()
server.shutdown()
