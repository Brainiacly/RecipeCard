from pathlib import Path
import re, base64
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
def inline(name):
 text=(root/name).read_text()
 text=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+(root/m[1]).read_text()+'</script>',text)
 text=re.sub(r'<link rel="stylesheet" href="([^"?]+)\?[^" ]+">',lambda m:'<style>'+(root/m[1]).read_text()+'</style>',text)
 icon='data:image/svg+xml;base64,'+base64.b64encode((root/'assets/recipe-peace.svg').read_bytes()).decode()
 return text.replace('assets/recipe-peace.svg',icon)
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':900},color_scheme='light');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content(inline('index.html'));page.wait_for_function('state.objects.length>0');page.set_default_timeout(5000)
  assert not errors,errors
  assert page.locator('html').get_attribute('data-theme')=='dark'
  page.locator('#darkToggle').click();assert page.locator('html').get_attribute('data-theme')=='light'
  # This inline test has no real browser origin; localStorage refresh persistence is not exercised.
  page.locator('#aboutButton').click();assert page.get_by_text('Created by Brian Phillips',exact=True).is_visible();page.get_by_role('button',name='Close',exact=True).click()
  assert page.evaluate("document.querySelector('.brand-mark img').naturalWidth>0")
  assert page.evaluate('borders.includes("Brushed steel")&&borders.includes("Dark walnut wood")')
  assert page.evaluate("[...document.querySelectorAll('#border optgroup')].every(g=>[...g.children].map(o=>o.text).every((n,i,a)=>!i||catalogSort(a[i-1],n)<=0))")
  page.evaluate("setSelect([state.objects.find(o=>o.type==='image').id])")
  page.locator('#rightRail button[data-target=objectPanel]').click()
  page.locator('#inspector select').filter(has=page.locator('option[value=Metalwork]')).select_option('Metalwork')
  select=page.locator('#inspector [data-property=frameBorder]');select.select_option(label='Brushed steel')
  placement=page.locator('#inspector [data-property=framePlacement]');placement.select_option('outside')
  assert page.evaluate('selected()[0].framePlacement')=='outside'
  assert page.evaluate('pictureFrameGeometry(100,100,selected()[0]).outside>0')
  # Pixel test: same image, independent frame placement, solid outer ring.
  result=page.evaluate('''()=>{let c=document.createElement('canvas');c.width=c.height=180;let t=c.getContext('2d');let samples={};for(let pos of ['inside','center','outside']){t.clearRect(0,0,180,180);t.fillStyle='#00ff00';t.fillRect(40,40,100,100);t.save();t.translate(40,40);pictureFrame(t,100,100,{frameBorder:24,frameDepth:.1,frameColor:'#ff0000',framePlacement:pos,frameInset:0},state);t.restore();let px=(x,y)=>Array.from(t.getImageData(x,y,1,1).data);samples[pos]=[px(35,90),px(43,90),px(90,90)]}return samples}''')
  assert result['inside'][0][3]==0 and result['inside'][1][0]>200,result
  assert result['outside'][0][0]>200 and result['outside'][1][1]>200,result
  assert result['center'][1][0]>200 and result['center'][0][3]>0,result
  assert all(v[2][1]==255 for v in result.values()),result
  page.locator('#inspector select').filter(has=page.locator('option[value=Metalwork]')).select_option('Woodwork');select.select_option(label='Dark walnut wood')
  assert page.evaluate('borders[selected()[0].frameBorder]')=='Dark walnut wood'
  assert page.evaluate("decodeRec(encodeRec(state).buffer).objects.find(o=>o.type==='image').framePlacement")=='outside'
  page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(inline('gallery.html'));page.wait_for_function('document.querySelectorAll(".tile").length===24');assert page.locator('html').get_attribute('data-theme')=='dark';assert not errors,errors
  print('PASS: default dark, light toggle, About, icon, sorted groups, material frames, placements, pixel checks, gallery');browser.close()
finally:pass
