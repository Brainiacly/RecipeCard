from pathlib import Path
from playwright.sync_api import sync_playwright
import re
root=Path(__file__).resolve().parents[1]
html=(root/'index.html').read_text()
html=re.sub(r'<script src="([^"]+)"></script>',lambda m:'<script>'+ (root/m[1].split('?')[0]).read_text()+'</script>',html)
html=re.sub(r'<link rel="stylesheet" href="[^"]+">',lambda m:'<style>'+ (root/'css/editor.css').read_text()+'</style>',html)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900});page.set_content(html);page.wait_for_timeout(200)
 page.evaluate("setSelect([state.objects.find(o=>o.role==='title').id])")
 page.click('#showObject');page.click('[data-panel=arrangePanel]');page.get_by_role('button',name='Center X',exact=True).click();page.get_by_role('button',name='Center Y',exact=True).click()
 assert page.evaluate('Math.abs(selected()[0].x+selected()[0].w/2-.5)<1e-8 && Math.abs(selected()[0].y+selected()[0].h/2-.5)<1e-8')
 page.evaluate("selected()[0].x=.12;selected()[0].y=.12;state.objects=selected();draw()")
 r=page.locator('#card').bounding_box();o=page.evaluate('selected()[0]');x=r['x']+(o['x']+o['w']/2)*r['width'];y=r['y']+(o['y']+o['h']/2)*r['height'];page.mouse.move(x,y);page.mouse.down();page.mouse.move(r['x']+r['width']/2,r['y']+r['height']/2,steps=6)
 assert page.evaluate("centerGuides.includes('x') && centerGuides.includes('y')")
 page.mouse.up();assert page.evaluate('centerGuides.length===0');print('PASS alignment and center guides');b.close()
