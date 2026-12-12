from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
import re
html=(root/'index.html').read_text()
html=re.sub(r'<script src="([^"]+)"></script>',lambda m:'<script>'+ (root/m[1].split('?')[0]).read_text()+'</script>',html)
html=html.replace('<link rel="stylesheet" href="css/editor.css?v=6">','<style>'+ (root/'css/editor.css').read_text()+'</style>')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w,h in [(390,844),(768,1024),(1440,900)]:
  page=b.new_page(viewport={'width':w,'height':h});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.wait_for_timeout(250)
  assert page.evaluate("activePanel==='recipePanel'")
  assert page.evaluate("Math.abs($('card').clientHeight-($('stage').clientHeight-12))<4 || Math.abs($('card').clientWidth-($('stage').clientWidth-12))<4")
  if page.locator('#tools').evaluate("e=>e.classList.contains('collapsed')"):page.click('#collapseTools')
  page.locator('#recipeSections button',has_text='Ingredients').click()
  page.locator('#recipeForm .primary-add').click();page.locator('.recipe-row input').last.fill('Test ingredient');assert page.evaluate("state.objects.find(o=>o.role==='ingredients').text.endsWith('Test ingredient')")
  page.locator('#recipeSections button',has_text='Steps').click();page.locator('#recipeForm .primary-add').click();page.locator('.recipe-row textarea').last.fill('Test step');assert page.evaluate("state.objects.find(o=>o.role==='directions').text.endsWith('Test step')")
  page.click('#showDesign');page.click('[data-panel=design]');assert page.locator('#style').is_visible();page.click('#showObject');page.click('[data-panel=fontPanel]');assert page.locator('#fontInspector').is_visible();page.click('[data-panel=recipePanel]');assert not errors,errors
  print('PASS',w,h);page.close()
 b.close()
