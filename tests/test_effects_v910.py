from pathlib import Path
import re, base64
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
def inline(name):
 text=(root/name).read_text()
 text=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+(root/m[1]).read_text()+'</script>',text)
 text=re.sub(r'<link rel="stylesheet" href="([^"?]+)\?[^" ]+">',lambda m:'<style>'+(root/m[1]).read_text()+'</style>',text)
 return text
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(inline('index.html'));page.wait_for_function('state.objects.length>0')
 page.evaluate('''()=>{let o=state.objects.find(o=>o.type==='image');setSelect([o.id]);}''')
 page.evaluate('''()=>{let e=document.querySelector('[data-property=shape]');e.value='heart';e.dispatchEvent(new Event('input'));if(selected()[0].shape!=='heart')throw Error('shape not applied');}''')
 page.evaluate('''()=>{let o=selected()[0];for(let shape of objectShapes){o.shape=shape;o.frameBorder=37;o.framePlacement='outside';o.shadow=true;draw();} }''')
 page.evaluate('''()=>{let o=state.objects.find(o=>o.type==='text');setSelect([o.id]);let e=document.querySelector('[data-property=letterStyle]');e.value='boxed';e.dispatchEvent(new Event('change'));if(o.letterStyle!=='boxed')throw Error('style not applied');for(let style of ['normal','boxed','raised','playful','outline','fancy']){o.letterStyle=style;o.shadow=true;draw()}o.shape='oval';fitTextBox(o,true);draw();if(!Number.isFinite(o.h))throw Error('invalid height');}''')
 page.evaluate("""()=>{let o=state.objects.find(o=>o.type==='image');setSelect([o.id]);let e=document.querySelector('[data-property=surfaceEffect]');e.value='tie-dye';e.dispatchEvent(new Event('change'));if(o.surfaceEffect!=='tie-dye')throw Error('finish not applied');for(let [name,value] of surfaceChoices){o.surfaceEffect=value;state.surfaceEffect=value;draw()}let c=document.createElement('canvas');c.width=100;c.height=100;let x=c.getContext('2d');surfacePaint(x,100,100,'tie-dye');if(x.getImageData(50,50,1,1).data[3]===0)throw Error('no texture');let e2=document.querySelector('#surfaceEffect');e2.value='gold';e2.dispatchEvent(new Event('change'));if(state.surfaceEffect!=='gold')throw Error('background not applied');let t=state.objects.find(o=>o.type==='text');for(let effect of ['gold','metallic','rainbow','neon']){t.letterStyle=effect;draw()}}""")
 assert not errors,errors
 print('PASS: 15 picture shapes, ten letter effects, surface finishes, shadow rendering, text shape and fit; no page errors')
 b.close()
