from pathlib import Path
import re, base64
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
text=(root/'index.html').read_text()
text=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+(root/m[1]).read_text()+'</script>',text)
text=re.sub(r'<link rel="stylesheet" href="([^"?]+)\?[^" ]+">',lambda m:'<style>'+(root/m[1]).read_text()+'</style>',text)
text=text.replace('assets/recipe-peace.svg','data:image/svg+xml;base64,'+base64.b64encode((root/'assets/recipe-peace.svg').read_bytes()).decode())
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(text);page.wait_for_function('state.objects.length>0')
 page.evaluate("setSelect([state.objects.find(o=>o.type==='image').id])")
 page.locator('#rightRail [data-target=objectPanel]').click()
 frame=page.locator('#inspector [data-property=frameBorder]')
 cat=page.get_by_label('Frame category',exact=True)
 frame.select_option(label='Brushed steel');cat.select_option('Woodwork')
 assert frame.input_value()==''
 assert page.evaluate("[...document.querySelectorAll('#inspector [data-property=frameBorder] option')].every(x=>!x.value||x.value==='0'||catalogBorderCategory(+x.value)==='Woodwork')")
 assert page.evaluate("borders[selected()[0].frameBorder]==='Brushed steel'")
 frame.select_option(label='Dark walnut wood');assert page.evaluate("borders[selected()[0].frameBorder]==='Dark walnut wood'")
 page.locator('#inspector [data-property=frameFinish]').select_option('wood');page.get_by_role('button',name='Remove picture border',exact=True).click()
 assert page.evaluate("selected()[0].frameBorder===0&&selected()[0].frameFinish==='none'")
 assert frame.input_value()=='0'
 frame.select_option(label='Dark walnut wood');frame.select_option('0');assert page.evaluate('selected()[0].frameBorder===0')
 page.evaluate("setSelect([])");page.locator('#rightRail [data-target=borderPanel]').click()
 page.get_by_label('Border category',exact=True).select_option('Metalwork')
 assert page.evaluate("[...$('border').options].every(x=>!x.value||x.value==='0'||catalogBorderCategory(+x.value)==='Metalwork')")
 page.locator('#border').select_option(label='Brushed steel')
 assert page.evaluate("borders[state.border]==='Brushed steel'")
 assert page.evaluate("[...$('border').options].every(x=>!x.value||x.value==='0'||catalogBorderCategory(+x.value)==='Metalwork')")
 # Test all shape/placement combinations with thin and normal material/ornament frames.
 result=page.evaluate('''()=>{let c=document.createElement('canvas');c.width=260;c.height=220;let t=c.getContext('2d'),fail=[],count=0;for(let shape of objectShapes)for(let place of ['inside','center','outside'])for(let id of [1,24,37,42,118])for(let solid of [true,false]){t.clearRect(0,0,260,220);t.save();t.translate(40,40);pictureFrame(t,180,140,{shape,frameBorder:id,framePlacement:place,frameDepth:.08,frameSolid:solid,frameColor:'#893a30'},state);t.restore();let d=t.getImageData(0,0,260,220).data;let n=0;for(let i=3;i<d.length;i+=4)if(d[i]>32)n++;if(n<20)fail.push([shape,place,id,solid,n]);count++}return {fail,count}}''')
 assert not result['fail'],result
 assert not errors,errors
 print('PASS: strict category filtering, remove border, material reset, page border filtering; '+str(result['count'])+' shaped frame combinations visible')
 b.close()
