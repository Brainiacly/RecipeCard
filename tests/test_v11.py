from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(viewport={'width':1440,'height':900}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 import re,base64
 html=(ROOT/'index.html').read_text()
 html=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+(ROOT/m[1]).read_text()+'</script>',html)
 html=re.sub(r'<link rel="stylesheet" href="([^"?]+)\?[^" ]+">',lambda m:'<style>'+(ROOT/m[1]).read_text()+'</style>',html)
 html=html.replace('assets/recipe-peace.svg','data:image/svg+xml;base64,'+base64.b64encode((ROOT/'assets/recipe-peace.svg').read_bytes()).decode())
 html=html.replace('<body>','<body><script>Object.defineProperty(window,"localStorage",{value:{data:{},getItem(k){return this.data[k]??null},setItem(k,v){this.data[k]=String(v)},removeItem(k){delete this.data[k]}}});</script>',1)
 page.set_content(html);page.wait_for_timeout(600)
 print('initial errors',errors);assert page.locator('#v11Quick').count()==1
 page.evaluate('setSelect([state.objects[0].id,state.objects[1].id])');page.locator('#v11Quick').get_by_role('button',name='Group',exact=True).click();assert page.evaluate('selected().every(o=>o.groupId===selected()[0].groupId&&o.groupId)')
 page.evaluate('setSelect([]);setSelect([state.objects[0].id])');assert page.evaluate('selection.length')==2
 # A real canvas click on the group member should select both; move them together.
 page.evaluate('setSelect([])')
 pos=page.evaluate('''()=>{let r=canvas.getBoundingClientRect(),o=state.objects[0];return [r.left+(o.x+o.w/2)*r.width,r.top+(o.y+o.h/2)*r.height]}''')
 page.mouse.click(*pos);assert page.evaluate('selection.length')==2
 old=page.evaluate('selected().map(o=>[o.x,o.y])');page.mouse.move(*pos);page.mouse.down();page.mouse.move(pos[0]+18,pos[1]+12,steps=5);page.mouse.up();new=page.evaluate('selected().map(o=>[o.x,o.y])');assert abs((new[0][0]-old[0][0])-(new[1][0]-old[1][0]))<1e-8;assert abs(new[0][0]-old[0][0])>.001

 page.locator('#v11Quick').get_by_role('button',name='Ungroup',exact=True).click();assert page.evaluate('selected().every(o=>!o.groupId)')
 page.evaluate('setSelect([state.objects.find(o=>o.type==="image").id])');assert page.locator('#v11Quick').get_by_role('button',name='Picture & frame').is_visible()
 page.evaluate('setSelect([state.objects.find(o=>o.type==="text").id])');assert page.locator('#v11Quick').get_by_role('button',name='Text properties').is_visible()
 page.locator('#previewButton').click();page.wait_for_timeout(300);assert page.locator('.v11-preview').is_visible();assert page.locator('.v11-preview canvas').evaluate('(c)=>c.width>100');page.locator('[data-view=close]').click()
 if page.evaluate('!!crypto.subtle'): assert page.evaluate('''async()=>{let a=await recipeRec2.encode(state), c=await recipeRec2.encode(state), b=await recipeRec2.decode(a.buffer), old=encodeRec(state), legacy=await recipeRec2.decode(old.buffer);a[a.length-1]^=1;let rejected=false;try{await recipeRec2.decode(a.buffer)}catch{rejected=true}return rejected&&b.objects.length===state.objects.length&&legacy.objects.length===state.objects.length&&a.slice(5,21).some((v,i)=>v!==c[i+5])}''')
 for w,h in [(1440,900),(768,1024),(390,844)]:
  page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(250); print(w,page.evaluate('({stage:$("stage").clientHeight,card:canvas.clientHeight,body:document.body.scrollWidth})'));assert page.evaluate('$("stage").clientHeight>0');assert page.locator('#collapseTools').is_visible();assert page.locator('#toggleRight').is_visible()
 print('errors',errors);assert not errors,errors
 print('PASS grouping, contextual selection, preview, three viewports; browser crypto tested only when available (see test_rec2.cjs for codec tests)')
 b.close()
