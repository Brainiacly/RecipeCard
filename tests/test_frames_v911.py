from pathlib import Path
import re, base64
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
def inline(name):
 text=(root/name).read_text()
 text=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+(root/m[1]).read_text()+'</script>',text)
 text=re.sub(r'<link rel="stylesheet" href="([^"?]+)\?[^" ]+">',lambda m:'<style>'+(root/m[1]).read_text()+'</style>',text)
 return text.replace('assets/recipe-peace.svg','data:image/svg+xml;base64,'+base64.b64encode((root/'assets/recipe-peace.svg').read_bytes()).decode())
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(inline('index.html'));page.wait_for_function('state.objects.length>0')
 # Verify every catalog ID produces visible pixels, with and without a backing.
 results=page.evaluate('''()=>{let c=document.createElement('canvas');c.width=220;c.height=180;let t=c.getContext('2d'),out={};for(let shape of ['rect','oval','heart','star','bell','alien','ufo','crescent'])for(let solid of [true,false]){let hashes=new Map(),empty=[];for(let id=1;id<borders.length;id++){t.clearRect(0,0,220,180);t.save();t.translate(30,30);pictureFrame(t,160,120,{shape,frameBorder:id,frameDepth:.14,frameColor:'#9a4630',framePlacement:'inside',frameSolid:solid},state);t.restore();let data=t.getImageData(0,0,220,180).data,n=0,hash=2166136261;for(let i=0;i<data.length;i++){if(i%4===3&&data[i])n++;hash=Math.imul(hash^data[i],16777619)}if(!n)empty.push(borders[id]);let names=hashes.get(hash)||[];names.push(borders[id]);hashes.set(hash,names)}out[shape+' '+solid]={count:borders.length-1,distinct:hashes.size,empty,duplicates:[...hashes.values()].filter(a=>a.length>1)}}return out}''')
 for k,v in results.items():
  print(k,v)
  assert not v['empty'] and v['distinct']==v['count'],(k,v)
 # Real control changes should affect both the preview and card.
 page.evaluate('''()=>{const o=state.objects.find(o=>o.type==='image');setSelect([o.id]);}''')
 page.locator('#rightRail [data-target=objectPanel]').click()
 def hashes(): return page.evaluate("[document.querySelector('.picture-frame-preview').toDataURL(),canvas.toDataURL()]")
 select=page.locator('#inspector [data-property=frameBorder]')
 previous=hashes()
 for name in ['Brushed steel','Dark walnut wood','Fancy gilded filigree','Southwestern woven diamonds','Mesmerizing spiral']:
  select.select_option(label=name);after=hashes();assert all(a!=b for a,b in zip(previous,after)),name;previous=after
 # Shape changes refresh the frame preview, too.
 page.locator('#inspector [data-property=shape]').select_option('heart');assert hashes()[0]!=previous[0]
 # When switching object, the visible panel and controls follow the selection.
 page.evaluate("setSelect([state.objects.find(o=>o.type==='text').id])")
 assert page.locator('#flyTitle').inner_text()=='Text options'
 assert page.locator('#inspector [data-property=text]').is_visible()
 assert page.locator('#inspector [data-property=frameBorder]').is_visible()
 assert page.get_by_label('Section border',exact=True).count()==1
 page.evaluate("setSelect([state.objects.find(o=>o.type==='image').id])")
 assert page.locator('#flyTitle').inner_text()=='Picture options & border'
 assert page.locator('#inspector [data-property=frameBorder]').is_visible()
 page.evaluate('setSelect([])');assert not page.locator('#flyout').is_visible()
 # Switching from a page border panel to a photo opens picture-specific settings.
 page.locator('#rightRail [data-target=borderPanel]').click()
 page.evaluate("setSelect([state.objects.find(o=>o.type==='image').id])")
 assert page.locator('#inspector [data-property=frameBorder]').is_visible()
 assert not errors,errors
 print('PASS: catalog rendering, preview and canvas changes, shape changes and contextual panel selection')
 b.close()
