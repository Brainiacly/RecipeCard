from pathlib import Path
import re,base64
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
def inline():
 s=(root/'index.html').read_text()
 s=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+(root/m[1]).read_text()+'</script>',s)
 s=re.sub(r'<link rel="stylesheet" href="([^"?]+)\?[^" ]+">',lambda m:'<style>'+(root/m[1]).read_text()+'</style>',s)
 return s.replace('assets/recipe-peace.svg','data:image/svg+xml;base64,'+base64.b64encode((root/'assets/recipe-peace.svg').read_bytes()).decode())
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(inline());page.wait_for_function('state.objects.length>0');page.wait_for_timeout(350)
 for typ in ['text','image']:
  page.evaluate('(t)=>setSelect([state.objects.find(o=>o.type===t).id])',typ)
  assert page.evaluate("()=>{let o=selected()[0],x=o.x,y=o.y;flipSelection('x');return o.flipX&&Math.abs(x-o.x)<1e-9&&Math.abs(y-o.y)<1e-9}")
  assert page.evaluate("()=>{let o=selected()[0];flipSelection('y');return o.flipY}")
  assert page.evaluate("()=>{let q=decodeRec(encodeRec(state).buffer);return q.objects.some(o=>o.flipX&&o.flipY)}")
 # Render mirrored asymmetrical picture independently of the selected controls.
 assert page.evaluate('''()=>{let c=document.createElement('canvas');c.width=100;c.height=100;let t=c.getContext('2d');let o=textObj('Test','ABC');o.x=.1;o.y=.1;o.w=.8;o.h=.8;o.size=15;o.autoFit=false;let s={...state,border:0,objects:[o]};paint(t,100,100,s);let before=c.toDataURL();o.flipX=true;paint(t,100,100,s);return before!==c.toDataURL()}''')
 page.evaluate("setSelect([state.objects.find(o=>o.type==='image').id])")
 page.locator('#rightRail [data-target=objectPanel]').click(); page.locator('#inspector [data-property=frameBorder]').select_option(label='Brushed steel');before=page.evaluate('canvas.toDataURL()');page.locator('[data-property=frameFinish]').select_option('wood');assert page.evaluate('canvas.toDataURL()')!=before;assert page.evaluate("selected()[0].surfaceEffect!=='wood'")
 page.evaluate('closeFly();canvas.focus()');page.evaluate('''()=>{const d=new DataTransfer();d.setData('text/plain','Text from another application');canvas.dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))}''');assert page.evaluate("selected()[0].text==='Text from another application'")
 page.evaluate('''()=>{const d=new DataTransfer();d.items.add(new File([Uint8Array.from(atob('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jWl8AAAAASUVORK5CYII='),c=>c.charCodeAt(0))],'tiny.png',{type:'image/png'}));canvas.dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))}''');assert page.locator('#rightsCheck').is_visible();assert page.locator('#rightsContinue').is_disabled();page.locator('#rightsCheck').check();page.locator('#rightsContinue').click();page.wait_for_function("selected()[0].name==='Pasted picture'")
 page.locator('#save').click();assert page.locator('#rightsContinue').is_disabled();page.locator('#rightsCheck').check();with_download=page.expect_download();
 with with_download as d: page.locator('#rightsContinue').click()
 assert d.value.suggested_filename.endswith('.rec')
 page.locator('#aboutButton').click();assert page.get_by_text('Created by Brian Phillips').is_visible();assert page.locator('.about-head img').is_visible();page.locator('.studio-about form button').click()
 for w,h in [(1440,900),(1024,768),(768,1024),(390,844),(320,568),(844,390)]:
  page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(120)
  for id in ['collapseTools','toggleRight']:
   el=page.locator('#'+id);assert el.is_visible(),(w,h,id);t=el.inner_text();el.click();assert el.inner_text()!=t,(w,h,id);el.click()
  dims=page.evaluate('''()=>({screen:innerWidth,body:document.body.scrollWidth,stage:document.querySelector('#stage').getBoundingClientRect().toJSON(),main:document.querySelector('main').getBoundingClientRect().toJSON()})''');assert dims['body']<=w+1,(w,h,dims);assert dims['stage']['height']>0,(w,h,dims)
  print('Viewport',w,h,'workspace',round(dims['stage']['width']),round(dims['stage']['height']))
 assert not errors,errors
 print('PASS flips, frame material, text/image paste, consent, REC download, About, and pane toggles')
 b.close()
