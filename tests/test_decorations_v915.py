from pathlib import Path
from playwright.sync_api import sync_playwright
import re
root=Path(__file__).resolve().parents[1]
html=(root/'index.html').read_text()
html=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+(root/m[1]).read_text()+'</script>',html)
html=re.sub(r'<link rel="stylesheet" href="([^"?]+)\?[^" ]+">',lambda m:'<style>'+(root/m[1]).read_text()+'</style>',html)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.wait_for_function('typeof dividerImage === "function"')
 page.evaluate("setSelect([state.objects.find(o=>o.type==='text').id]);showFly('objectPanel','Text options')")
 page.get_by_label('Section border',exact=True).select_option('6');assert page.evaluate('selected()[0].frameBorder===6')
 page.get_by_role('button',name='Remove section border').click();assert page.evaluate('selected()[0].frameBorder===0')
 page.evaluate("showFly('dividerPanel','Dividers')");page.get_by_label('Divider category').select_option('Symbols');assert page.get_by_label('Divider design').locator('option').count()==3
 page.locator('#dividerPanel select').nth(2).select_option('vertical');page.get_by_role('button',name='Add divider to card').click();assert page.evaluate("selected()[0].divider.orientation==='vertical'")
 page.evaluate("showFly('design','Themes')");page.get_by_label('Texture category').first.select_option('Architecture');page.locator('.decoration-tools fieldset').first.locator('select').nth(1).select_option('brick');assert page.evaluate("state.textureLayers[0].kind==='brick'")
 page.locator('.decoration-tools fieldset').last.locator('select').nth(1).select_option('water');assert page.evaluate("state.textureLayers[1].kind==='water'")
 assert page.evaluate("(()=>{let c=document.createElement('canvas');c.width=c.height=100;let p=c.getContext('2d');for(let [n,k] of textureCatalog){paintTextures(p,100,100,{textureLayers:[{kind:k}]});}return textureCache.size===textureCatalog.length})()")
 assert not errors,errors
 b.close()
print('PASS: section border, removal, category filter, divider insertion, layered textures, all texture renderers')
