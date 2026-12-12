from pathlib import Path
from playwright.sync_api import sync_playwright
import json,re
root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'manifest.webmanifest').read_text())
assert manifest['file_handlers'][0]['accept']['application/octet-stream']==['.rec']
assets=json.loads(re.search(r'const ASSETS=(\[.*?\]);',(root/'sw.js').read_text()).group(1))
assert all((root/a.split('?')[0]).exists() for a in assets)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--allow-file-access-from-files']); page=b.new_page(viewport={'width':1440,'height':900}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto((root/'index.html').as_uri());page.wait_for_function('window.recipeRec2 && document.querySelector(".app-menu")')
 for w,h in [(1440,900),(768,1024),(390,844)]:
  page.set_viewport_size({'width':w,'height':h});page.locator('.app-menu>summary').click();assert page.locator('#aboutButton').is_visible();assert page.locator('#darkToggle').is_visible();assert page.locator('.app-menu-body').evaluate('(e)=>e.lastElementChild.id')=='aboutButton';r=page.locator('.app-menu-body').bounding_box();assert r['x']>=0 and r['x']+r['width']<=w+1;page.locator('#darkToggle').click();assert not page.locator('.app-menu').evaluate('(e)=>e.open')
 page.locator('.app-menu>summary').click();page.get_by_role('button',name='Install app',exact=True).click();assert page.get_by_role('dialog').is_visible();page.get_by_role('button',name='Close',exact=True).click();assert not errors,errors
 page.goto((root/'gallery.html').as_uri());page.locator('.app-menu>summary').click();assert page.locator('#aboutButton').is_visible();assert not errors,errors
 b.close()
print('PASS app menu, 3 viewport sizes, theme, install instructions, gallery, manifest and cache inventory')
