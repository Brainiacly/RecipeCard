from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
import re
html=(root/"index.html").read_text();html=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:"<script>"+(root/m[1]).read_text()+"</script>",html);html=re.sub(r'<link rel="stylesheet" href="[^"]+">',lambda m:"<style>"+(root/"css/editor.css").read_text()+"</style>",html)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.set_content(html);page.wait_for_function('photo(starterImages[0]).naturalWidth>0');assert page.evaluate('state.objects[0].text')=='Crispy Carnitas Burritos';assert page.locator('#rightRail button').count()==8
 page.locator('#recipeSections button').nth(2).click();e=page.locator('#recipeForm input').first;e.fill('3 cups cooked pork carnitas');e.focus();page.keyboard.press('End');page.keyboard.type(' fresh');assert e.evaluate('(e)=>e===document.activeElement');assert page.evaluate('selected()[0].role')=='ingredients';size=page.locator('#contextTools [data-key=size]');size.fill('6.25');assert page.evaluate('selected()[0].size')==6.25
 before=page.locator('#card').bounding_box();page.locator('#rightRail button').nth(1).click();assert page.locator('#flyout').is_visible();assert page.locator('#card').bounding_box()==before;page.click('#flyClose');page.locator('#exportMenu summary').click();with_download=page.expect_download();
 with with_download as info: page.click('#print')
 data=Path(info.value.path()).read_bytes();assert data.startswith(b'%PDF-1.4');assert b'/MediaBox [0 0 360 504]' in data
 for w,h in [(390,844),(768,1024),(1440,900)]:
  page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(120);assert page.locator('#rightRail').is_visible();assert page.evaluate('document.body.scrollWidth<=innerWidth')
 assert not errors,errors;print('PASS: default sample, recipe field focus, 6.25 font, stable flyout, PDF, three viewport widths; no page exceptions.');b.close()
