"""Real HTTP startup and offline cache regression test (requires Playwright/Chromium)."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{server.server_port}'
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);ctx=b.new_context(viewport={'width':1440,'height':900});page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(url+'/index.html');page.wait_for_function('window.recipeRec2 && document.querySelector("#v11Quick")');page.evaluate('navigator.serviceWorker.ready');page.wait_for_function('!!navigator.serviceWorker.controller');assert page.locator('#rightRail .v12-tool-group').count()>=3
  page.evaluate('''()=>{let o=state.objects.find(o=>o.type==='text');o.text='one two three';o.richSource=o.text;o.richRuns=[{start:4,end:7,color:'#ff0000',font:'Arial',size:14}];updateRichText(o,'zero one two three');if(o.richRuns[0].start!==9||o.richRuns[0].end!==12)throw Error('Run shift failed');saveLocal()}''')
  ctx.set_offline(True);page.reload();page.wait_for_function('window.recipeRec2 && document.querySelector("#v11Quick")');assert page.evaluate('state.objects.find(o=>o.type==="text").text')=='zero one two three';page.goto(url+'/gallery.html');page.wait_for_function('document.querySelectorAll("#gallery article").length===24');print('PASS real HTTP, service worker activation, offline editor reload with saved project, 24 offline gallery cards, rich text mapping')
  ctx.set_offline(False);page.goto(url+'/index.html');page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(200);page.locator('.v12-more>summary').click();assert page.get_by_role('button',name='Find command · Ctrl+K').is_visible();page.get_by_role('button',name='Find command · Ctrl+K').click();assert page.get_by_role('dialog',name='Find a command').is_visible();assert not errors,errors;print('PASS mobile Tools menu and command palette; no uncaught JS errors');b.close()
finally:server.shutdown();server.server_close()
