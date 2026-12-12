"""V13 integration test with embedded application resources and simulated storage.
Uses actual Chromium canvas and REC2 codec. Does not test service worker HTTP installation.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import re,base64,io
import fitz
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
html=(ROOT/'index.html').read_text()
html=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+(ROOT/m[1]).read_text()+'</script>',html)
html=re.sub(r'<link rel="stylesheet" href="([^"?]+)\?[^" ]+">',lambda m:'<style>'+(ROOT/m[1]).read_text()+'</style>',html)
html=html.replace('assets/recipe-peace.svg','data:image/svg+xml;base64,'+base64.b64encode((ROOT/'assets/recipe-peace.svg').read_bytes()).decode())
for path in (ROOT/'assets').rglob('*'):
 if path.suffix in ('.png','.jpg','.webp'):
  mime={'.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp'}[path.suffix];html=html.replace(path.relative_to(ROOT).as_posix(),'data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode())
html=html.replace('<body>','<body><script>Object.defineProperty(window,"localStorage",{value:{data:{},getItem(k){return this.data[k]??null},setItem(k,v){this.data[k]=String(v)},removeItem(k){delete this.data[k]}}});</script>',1)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.set_content(html);page.wait_for_function('window.recipeRecoveryReady');page.wait_for_timeout(250)
 assert page.evaluate('samples.length')==55
 assert page.evaluate('samples.every(r=>sampleProject(r).borderInset===0)')
 assert page.evaluate('state.borderInset')==0
 report=page.evaluate('''samples.map(r=>{let s=sampleProject(r),c=document.createElement('canvas').getContext('2d');return {title:r.title,warning:paint(c,480,672,s),bad:s.objects.filter(o=>o.x<0||o.y<0||o.x+o.w>1||o.y+o.h>1||o.w<=0||o.h<=0||o.type==='text'&&(o.autoFit||Math.abs(textPlan(c,o,o.w*480,o.h*672).needed-o.h*672)>2)).map(o=>o.role),overlap:s.objects.flatMap((a,i)=>s.objects.slice(i+1).filter(b=>Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x)>.001&&Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y)>.001).map(b=>[a.role,b.role]))}})''')
 assert all(not (x['warning'] or x['bad'] or x['overlap']) for x in report),report
 assert page.evaluate('samples.every(r=>sampleProject(r).objects.every(o=>Number.isFinite(o.x)&&Number.isFinite(o.y)&&o.w>0&&o.h>0))')
 assert page.evaluate('''()=>{const p=blankSampleProject(samples[24]);return p.objects.find(o=>o.role==='title').text==='Your recipe title'&&p.objects.find(o=>o.role==='photo').alt==='Editable picture placeholder'&&p.objects.some(o=>o.name==='Decorative rule')}''')
 assert page.evaluate('''()=>{const original=sampleProject(samples[0]),out=applySampleDesign(original,samples[24]),format=applySampleDesign(original,samples[25],true);return original.objects.every(o=>out.objects.some(n=>n.id===o.id&&n.text===o.text&&n.src===o.src))&&original.objects.every(o=>format.objects.some(n=>n.id===o.id&&n.x===o.x&&n.y===o.y&&n.w===o.w&&n.h===o.h))}''')
 assert page.locator('#recipeSections .recipe-group').count()==3
 assert page.locator('#rightRail .v12-tool-group').count()>=3
 assert page.locator('#recipePanel .hint').count()==0
 assert page.evaluate('Math.abs(document.querySelector(".v11-context-label").getBoundingClientRect().top-document.querySelector("#toggleRight").getBoundingClientRect().top)<12')
 # Optional screenshot: page.screenshot(path='workspace-preview.png')
 page.locator('.v13-picture-launch').evaluate('b=>b.click()');assert page.locator('.picture-library').is_visible();assert page.locator('.picture-tile').count()==24
 page.get_by_label('Picture category',exact=True).select_option('Chicken');assert page.locator('.picture-tile').count()==6
 page.get_by_label('Find a picture',exact=True).fill('orange');assert page.locator('.picture-tile').count()==1
 before=page.evaluate('state.objects.length');page.locator('.picture-tile').click();page.wait_for_function(f'state.objects.length==={before+1}');assert page.evaluate('selected()[0].type')=='image'
 # Upload path: use a real PNG and the actual image input, with rights acknowledgment.
 image=Image.new('RGB',(80,40),(240,30,90));buf=io.BytesIO();image.save(buf,format='PNG');content=buf.getvalue();before=page.evaluate('state.objects.length');page.locator('#image').set_input_files({'name':'test-custom.png','mimeType':'image/png','buffer':content});page.locator('#rightsCheck').check();page.locator('#rightsContinue').click();page.wait_for_function(f'state.objects.length==={before+1}');assert page.evaluate('selected()[0].src.startsWith("data:image/png")');assert page.evaluate('selected()[0].name')=='test-custom.png'
 # The original upload must survive both REC sides without original file access.
 assert page.evaluate('''async()=>{const original=selected()[0].src;const back=clone(state);delete back.duplex;back.objects=[clone(selected()[0])];state.duplex={active:'front',enabled:true,other:back};const portable=await recipeRec2.portableProject();const bytes=await recipeRec2.encode(portable);const loaded=await recipeRec2.decode(bytes.buffer);return loaded.objects.some(o=>o.src===original)&&loaded.duplex.other.objects[0].src===original}''')
 assert page.evaluate('''async()=>{let o=state.objects.find(o=>o.name==='test-custom.png');const src=o.src;let blob=await (await fetch(src)).blob();const url=URL.createObjectURL(blob);o.src=url;try{const q=await recipeRec2.portableProject();return q.objects.find(x=>x.id===o.id).src===src}finally{o.src=src;URL.revokeObjectURL(url)}}''')
 page.evaluate('saveLocal()');assert page.evaluate('JSON.parse(localStorage.getItem("recipe-studio-v1")).objects.some(o=>o.name==="test-custom.png")')
 def download(button,menu=False):
  if menu: page.locator('#exportMenu summary').click()
  with page.expect_download(timeout=30000) as result:
   page.locator('#'+button).click();page.locator('#rightsCheck').check();page.locator('#rightsContinue').click()
  return Path(result.value.path()).read_bytes()
 rec=download('save');assert rec[:4]==b'REC2'
 page.evaluate('state=sampleProject(samples[0]);refresh()');page.locator('#file').set_input_files({'name':'custom.rec','mimeType':'application/octet-stream','buffer':rec});page.wait_for_function('state.objects.some(o=>o.name==="test-custom.png")');assert page.evaluate('state.duplex.other.objects[0].src.startsWith("data:image/png")')
 page.evaluate('state=sampleProject(samples[0]);refresh()');page.locator('#exportDpi').evaluate("e=>{e.value=300;e.dispatchEvent(new Event('change'))}")
 pdf=download('print',True);doc=fitz.open(stream=pdf,filetype='pdf');assert len(doc)==1 and doc[0].rect.width==360 and doc[0].rect.height==504
 if page.locator('#exportMenu').evaluate('e=>e.open'): page.locator('#exportMenu summary').click()
 png=download('png',True)
 with Image.open(io.BytesIO(png)) as im: assert im.size==(1500,2100) and all(abs(x-300)<1 for x in im.info['dpi'])
 print('PASS actual REC save/open, PDF page size and PNG 300 DPI metadata')
 for w,h in [(1440,900),(768,1024),(390,844),(320,568)]:
  page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(100);assert page.evaluate('document.body.scrollWidth<=innerWidth+1')
 assert not errors,errors;print('PASS 55 zero-inset samples, picture category/search, insert, actual PNG upload, duplex embedded REC round-trip, blob embedding, fallback storage and 4 viewports')
 # Actual gallery DOM, pagination, searching and all four reuse links.
 gallery=(ROOT/'gallery.html').read_text()
 gallery=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+(ROOT/m[1]).read_text()+'</script>',gallery)
 gallery=re.sub(r'<link rel="stylesheet" href="([^"?]+)\?[^" ]+">',lambda m:'<style>'+(ROOT/m[1]).read_text()+'</style>',gallery)
 for path in (ROOT/'assets').rglob('*'):
  if path.suffix in ('.png','.jpg','.webp'):
   mime={'.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp'}[path.suffix];gallery=gallery.replace(path.relative_to(ROOT).as_posix(),'data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode())
 gallery=gallery.replace('<body>','<body><script>Object.defineProperty(window,"localStorage",{value:{data:{},getItem(k){return this.data[k]??null},setItem(k,v){this.data[k]=String(v)}}});</script>',1)
 gp=b.new_page(viewport={'width':1440,'height':900});gp.on('pageerror',lambda e:errors.append(str(e)));gp.set_content(gallery);assert gp.locator('#count').inner_text()=='55 recipes';assert gp.locator('.tile').count()==18;gp.locator('#nextPage').click();assert gp.locator('#pageNumber').inner_text()=='Page 2 of 4';gp.locator('#search').fill('lemon bars');assert gp.locator('#count').inner_text()=='1 recipe';gp.locator('.preview').click();assert gp.locator('#useBlank').get_attribute('href').endswith('mode=blank');assert gp.locator('#useDesign').get_attribute('href').endswith('mode=design');assert gp.locator('#useFormat').get_attribute('href').endswith('mode=format');gp.locator('#close').click();gp.locator('#collection').select_option('blank');assert gp.locator('#count').inner_text()=='1 template';gp.locator('.preview').click();assert gp.locator('#ingredients').inner_text().startswith('Ingredient one');assert not errors,errors;print('PASS gallery search, paging, blank template and design reuse links');b.close()
