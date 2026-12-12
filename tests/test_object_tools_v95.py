from pathlib import Path
import re
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(viewport={'width':1440,'height':900}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+(root/m[1]).read_text()+'</script>',re.sub(r'<link rel="stylesheet" href="[^"]+">',lambda m:'<style>'+(root/'css/editor.css').read_text()+'</style>',(root/'index.html').read_text())));page.wait_for_function('state.objects.length>0')
 page.evaluate("setSelect([state.objects.find(o=>o.type==='text').id])")
 size=page.locator('#contextTools [data-key=size]');size.fill('6.25');size.press('Tab');assert page.evaluate('selected()[0].size')==6.25
 size.focus();size.press('ArrowUp');assert page.evaluate('selected()[0].size')==7.25
 for k,prop in [('b','bold'),('i','italic'),('u','underline')]:
  old=page.evaluate(f'!!selected()[0].{prop}');size.press('Control+'+k);assert page.evaluate(f'!!selected()[0].{prop}')!=old
 page.evaluate("let o=selected()[0];o.text='A long text that should wrap into multiple lines rather than overflow the box. '.repeat(4);o.w=.35;o.h=.01;o.size=18;o.autoFit=false;fitTextBox(o,true)")
 assert page.evaluate('!textPlan(ctx,selected()[0],selected()[0].w*state.width*base,selected()[0].h*state.height*base).overflow')
 page.evaluate("setSelect(state.objects.map(o=>o.id));rotateSelection(90)");assert page.evaluate('selected().every(o=>o.rotation===90)')
 page.evaluate("setSelect([state.objects.find(o=>o.type==='image').id])");page.locator('#rightRail button[data-target=objectPanel]').click();assert page.locator('#inspector [data-property=frameBorder]').is_visible();page.locator('#inspector [data-property=frameBorder]').select_option('37');assert page.evaluate('selected()[0].frameBorder')==37
 page.evaluate("setSelect([state.objects.find(o=>o.type==='image').id]);canvas.focus()")
 page.evaluate("let a=selected()[0];let r=canvas.getBoundingClientRect();canvas.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true,clientX:r.left+(a.x+a.w/2)*r.width,clientY:r.top+(a.y+a.h/2)*r.height}))");assert page.get_by_role('menuitem',name='Picture options & border').is_visible();page.keyboard.press('Escape');assert not page.get_by_role('menu').is_visible()
 page.evaluate("setSelect([state.objects.find(o=>o.type==='text').id]);canvas.focus()")
 page.keyboard.press('Shift+F10');assert page.get_by_role('menuitem',name='Fit text box').is_visible();page.get_by_role('menuitem',name='Bold  ·  Ctrl+B').click();assert not page.get_by_role('menu').is_visible()
 assert not errors,errors;print('PASS: fractional font size, one-unit stepping, formatting shortcuts, wrapped text fit, group rotation, picture frame');b.close()
