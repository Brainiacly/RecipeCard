from pathlib import Path
from threading import Thread
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--allow-file-access-from-files'])
 page=browser.new_page(viewport={'width':1400,'height':900},accept_downloads=True)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 html=(root/'index.html').read_text(); import re
 html=re.sub(r'<script src="([^"]+)"></script>',lambda m:'<script>'+ (root/m[1].split("?")[0]).read_text()+'</script>',html)
 html=html.replace('<link rel="stylesheet" href="css/editor.css?v=6">','<style>'+ (root/'css/editor.css').read_text()+'</style>')
 page.set_content(html);page.wait_for_function("photo(starterImages[0]).naturalWidth>0")
 assert page.locator('#layout option').count()==18
 assert page.locator('#style option').count()==81
 for i in range(18):page.select_option('#layout',str(i))
 for i in range(81):page.select_option('#style',str(i))
 page.click('[data-panel=borderPanel]')
 for i in range(97):page.select_option('#border',str(i))
 page.locator('#borderInset').fill('0.2');page.locator('#borderInset').press('Tab');assert page.evaluate('state.borderInset')==.2
 page.locator('#borderDepth').fill('0.24');page.locator('#borderDepth').press('Tab');assert page.evaluate('state.borderDepth')==.24
 page.click('#fitBorder');assert page.evaluate('bounds(state.objects.filter(o=>!o.hidden)).x >= borderSafe(state)/(state.width*96)-.0001')
 page.click('[data-panel=paperPanel]')
 for i in range(9):page.select_option('#paper',str(i))
 page.select_option('#paper','2');page.click('[data-panel=design]');page.select_option('#style','0');page.select_option('#layout','0');page.select_option('#columns','2');assert page.evaluate("state.objects.find(o=>o.role==='ingredients').columns")==2
 page.click('#all');assert page.evaluate('selection.length')==7
 page.click('#copy');page.click('#paste');assert page.evaluate('state.objects.length')==14
 page.click('#delete');assert page.evaluate('state.objects.length')==7
 page.click('#undo');assert page.evaluate('state.objects.length')==14
 page.click('#redo');assert page.evaluate('state.objects.length')==7
 page.click('#all'); before=page.evaluate('state.objects[0].w');page.click('[data-panel=arrangePanel]');page.locator('#arrangeInspector input[type=number]').first.fill('90');page.get_by_role('button',name='Apply scale').click();assert abs(page.evaluate('state.objects[0].w')-before*.9)<.001
 page.click('#undo');page.evaluate("setSelect([state.objects.find(o=>o.role==='directions').id])");page.click('[data-panel=objectPanel]');page.get_by_role('button',name='Add step').click();assert page.evaluate("selected()[0].text.endsWith('New entry')")
 page.locator('[data-property=text]').fill('Mix.\nBake.');assert page.evaluate("selected()[0].text")== 'Mix.\nBake.'
 page.click('#fit');page.evaluate('setSelect([])');page.screenshot(path=str(root/'tests'/'preview.png'))
 page.on('dialog',lambda d:d.accept())
 page.locator('#exportMenu summary').click()
 with page.expect_download() as d:page.click('#png')
 assert d.value.suggested_filename=='recipe-card.png'
 with page.expect_download() as d:page.click('#save')
 d.value.save_as(str(root/'tests'/'test-project.json'))
 page.locator('#file').set_input_files(str(root/'tests'/'test-project.json'))
 page.wait_for_timeout(300);assert page.evaluate('state.objects.length')==7
 assert not errors,errors
 print('PASS: 18 layouts, 81 themes, 97 border choices, 9 sizes, border inset/depth and fit, toolbar panels, columns, selection, group scaling, copy/paste/delete, undo/redo, step editing, PNG export, project save/load; no browser exceptions.')
 browser.close()
server.shutdown()
