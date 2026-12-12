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
 page=browser.new_page()
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 def check():
  page.wait_for_timeout(150)
  assert page.evaluate('''()=>{let s=document.querySelector('#stage'),c=document.querySelector('#card'),p=getComputedStyle(s),a=s.clientWidth-parseFloat(p.paddingLeft)-parseFloat(p.paddingRight),b=s.clientHeight-parseFloat(p.paddingTop)-parseFloat(p.paddingBottom),r=c.getBoundingClientRect();return r.width<=a+1&&r.height<=b+1&&(Math.abs(r.width-a)<4||Math.abs(r.height-b)<4)}''')
 import re
 html=(root/'index.html').read_text()
 html=re.sub(r'<script src="([^"]+)"></script>',lambda m:'<script>'+ (root/m[1].split('?')[0]).read_text()+'</script>',html)
 html=html.replace('<link rel="stylesheet" href="css/editor.css?v=6">','<style>'+ (root/'css/editor.css').read_text()+'</style>')
 for w,h in [(320,568),(390,844),(768,1024),(844,390),(1440,900),(2560,1440)]:
  page.close();page=browser.new_page(viewport=dict(width=w,height=h));page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);check();print('PASS startup fit',w,h)
 page.click('#showDesign');page.click('[data-panel=paperPanel]');page.select_option('#paper','0');check();page.select_option('#orientation','Landscape');check();page.click('#undo');check();page.click('#new');check()
 page.evaluate("$('zoom').value=50;$('zoom').dispatchEvent(new Event('input'))");page.set_viewport_size(dict(width=1200,height=800));page.wait_for_timeout(150);assert page.evaluate('zoom')==.5;page.click('#fit');check();assert not errors,errors
 print('PASS paper changes, orientation, undo, new, manual zoom and fit')
 browser.close()
server.shutdown()
