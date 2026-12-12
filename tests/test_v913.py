from pathlib import Path
import re,base64
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
s=(root/'index.html').read_text()
s=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+(root/m[1]).read_text()+'</script>',s)
s=re.sub(r'<link rel="stylesheet" href="([^"?]+)\?[^" ]+">',lambda m:'<style>'+(root/m[1]).read_text()+'</style>',s)
s=s.replace('assets/recipe-peace.svg','data:image/svg+xml;base64,'+base64.b64encode((root/'assets/recipe-peace.svg').read_bytes()).decode())
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(s);page.wait_for_function('state.objects.length>0');page.locator('#drawArtwork').click();page.locator('#drawingBoard').select_option('blank');page.locator('#drawingTool').select_option('Rectangle');page.locator('#drawingFill').check();r=page.locator('#drawingInk').bounding_box();page.mouse.move(r['x']+r['width']*.2,r['y']+r['height']*.2);page.mouse.down();page.mouse.move(r['x']+r['width']*.7,r['y']+r['height']*.5,steps=8);page.mouse.up();assert page.locator('#drawingInsert').is_enabled();page.locator('#drawingUndo').click();assert page.locator('#drawingInsert').is_disabled();page.locator('#drawingRedo').click();page.locator('#drawingTool').select_option('Eyedropper');page.mouse.click(r['x']+r['width']*.3,r['y']+r['height']*.3);assert page.locator('#drawingColor').input_value()=='#a84732';page.locator('#drawingInsert').click();assert page.evaluate("selected()[0].name==='Drawing'&&selected()[0].src.startsWith('data:image/png')");assert page.evaluate("decodeRec(encodeRec(state).buffer).objects.some(o=>o.name==='Drawing')");assert page.locator('#layers').get_by_text('Drawing',exact=True).count()==1
 assert page.evaluate('''()=>{let o=textObj('Rich test','Once upon a time there was a recipe.\u005cnA second paragraph.');o.dropCap=true;o.dropCapFont='Georgia';o.dropCapScale=3;o.indentLeft=3;o.paragraphGap=6;o.richSource=o.text;o.richRuns=[{start:5,end:9,font:'Arial',size:20,color:'#005500'}];let p=advancedTextPlan(ctx,o,200,Infinity);return p.cap.ch==='O'&&p.richLines.flatMap(l=>l.items).some(g=>g.s.font==='Arial')&&p.needed>0}''')
 page.evaluate("let richTest=textObj('Rich test','Once upon a time, there was a recipe.');richTest.dropCap=true;richTest.w=.6;fitTextBox(richTest,true);add(richTest)");assert page.evaluate("selected()[0].dropCap&&selected()[0].h>0");page.evaluate('draw()');page.on('dialog',lambda dialog:dialog.accept('37'));page.evaluate('customRotation(1)');assert page.evaluate('selected()[0].rotation===37')
 for w,h in [(390,844),(768,1024),(844,390)]:
  page.set_viewport_size({'width':w,'height':h});page.locator('#drawArtwork').click();assert page.locator('#drawingInk').is_visible();r=page.locator('#drawingInk').bounding_box();assert r['width']>0 and r['height']>0;page.locator('#drawingClose').click()
 assert not errors,errors
 print('PASS drawing, undo/redo, color sample, layer, REC, advanced text plan, angle, mobile viewports');b.close()
