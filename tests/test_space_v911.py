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
 # Check the new shapes and their frames render, and visual art can be inserted.
 assert page.evaluate("['bell','alien','ufo','crescent'].every(s=>objectShapes.includes(s))")
 result=page.evaluate("""()=>{let c=document.createElement('canvas');c.width=220;c.height=180;let t=c.getContext('2d');return ['bell','alien','ufo','crescent'].map(shape=>{t.clearRect(0,0,220,180);t.save();t.translate(30,30);pictureFrame(t,160,120,{shape,frameBorder:37,frameDepth:.14,frameColor:'#9a4630',framePlacement:'inside',frameSolid:true},state);t.restore();return t.getImageData(0,0,220,180).data.some((v,i)=>i%4===3&&v>0)})}""")
 assert all(result),result
 for name in ['Alien head','Bell','Crescent moon','Full moon','UFO flying saucer','Emoji happy','Emoji heart eyes','Emoji wink','Emoji surprised','Emoji laughing']:
  page.locator('#rightRail [data-target=addPanel]').click(); tile=page.get_by_role('button',name='Add '+name,exact=True);tile.wait_for();assert tile.locator('img').evaluate('(e)=>e.complete&&e.naturalWidth>0');tile.click();assert page.evaluate('selected()[0].name')==name
  assert page.evaluate('state.objects.some(o=>o.name=== '+repr(name)+')')
 assert not errors,errors
 print('PASS: four new shapes and ten portable artwork thumbnails and insertion')
 b.close()
