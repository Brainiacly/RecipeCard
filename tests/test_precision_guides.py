"""Build 11.1: real pointer interactions, export isolation, browser refresh."""
from pathlib import Path
import re,base64,json
from playwright.sync_api import sync_playwright
import math
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':900});errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    html=(ROOT/'index.html').read_text()
    html=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+(ROOT/m[1]).read_text()+'</script>',html)
    html=re.sub(r'<link rel="stylesheet" href="([^"?]+)\?[^" ]+">',lambda m:'<style>'+(ROOT/m[1]).read_text()+'</style>',html)
    html=html.replace('assets/recipe-peace.svg','data:image/svg+xml;base64,'+base64.b64encode((ROOT/'assets/recipe-peace.svg').read_bytes()).decode())
    def load(target,data=None):
        boot='<script>Object.defineProperty(window,"localStorage",{value:{data:'+json.dumps(data or {})+',getItem(k){return this.data[k]??null},setItem(k,v){this.data[k]=String(v)},removeItem(k){delete this.data[k]}}});</script>'
        target.set_content(html.replace('<body>','<body>'+boot,1));target.wait_for_function('window.precisionGuides && state.objects.length>0');target.wait_for_timeout(250)
    load(page)
    def fixture():
        page.evaluate('''()=>{const a=textObj('Moving','A'),b=textObj('Reference','B');Object.assign(a,{id:'move',x:.10,y:.12,w:.20,h:.13,size:12});Object.assign(b,{id:'reference',x:.55,y:.55,w:.22,h:.13,size:12});state.objects=[a,b];selection=[];refresh();}''')
        page.wait_for_timeout(60)
    def pref(key,value):
        if not page.locator('#precisionPanel').is_visible():
            tool=page.get_by_role('button',name='Guides and snapping',exact=True)
            if not tool.is_visible():
                group=page.locator('#rightRail .v12-tool-group > summary',has_text='Arrange & guides')
                if group.is_visible():group.click()
            tool.click()
        page.locator('#precision-'+key).set_checked(value)
    def close_panel():
        if page.locator('#precisionPanel').is_visible():page.locator('#flyClose').click()
    def drag_to(start,end,alt=False,check=None):
        r=page.locator('#card').bounding_box();pt=lambda q:(r['x']+q[0]*r['width'],r['y']+q[1]*r['height'])
        if alt:page.keyboard.down('Alt')
        page.mouse.move(*pt(start));page.mouse.down();page.mouse.move(*pt(end),steps=9)
        if check:check(r)
        page.mouse.up()
        if alt:page.keyboard.up('Alt')
        assert page.evaluate('precisionGuides.active().marks.length===0')
    def near(v,target,tol=.004):assert abs(v-target)<tol,(v,target)
    def x():return page.evaluate('state.objects.find(o=>o.id==="move").x')
    def marks():return page.evaluate('precisionGuides.active().marks')
    fixture();assert page.evaluate('precisionGuides.preferences().smart && !precisionGuides.preferences().snap')
    # Guide-only behavior: exact object edge is indicated without magnetic movement.
    def assert_guide(ms,axis,value):assert any(m['axis']==axis and abs(m['v']-value)<1e-7 for m in ms),ms
    drag_to((.20,.185),(.65,.185),check=lambda r:assert_guide(marks(),'x',.55));near(x(),.55)
    fixture();page.locator('#precisionQuick-snap').click();assert page.evaluate('precisionGuides.preferences().snap')
    drag_to((.20,.185),(.653,.185),check=lambda r:assert_guide(marks(),'x',.55));near(x(),.55,1e-8)
    # Alt bypasses snapping and transient guides.
    def assert_no_marks(ms):assert not ms,ms
    fixture();drag_to((.20,.185),(.657,.185),alt=True,check=lambda r:assert_no_marks(marks()));near(x(),.557)
    # Group movement preserves internal offsets when snapping.
    fixture();page.evaluate('''()=>{const a=state.objects[0],c=textObj('Companion','C');Object.assign(c,{id:'companion',x:.12,y:.29,w:.10,h:.08,size:12,groupId:'test-group'});a.groupId='test-group';state.objects.push(c);refresh();setSelect([a.id]);}''')
    drag_to((.20,.185),(.653,.185));near(x(),.55,1e-8);near(page.evaluate('state.objects.find(o=>o.id==="companion").x'),.57,1e-8)
    # Resize with side handles: align right edge, do not scale text.
    fixture();page.evaluate('setSelect(["move"])');drag_to((.30,.185),(.545,.185),check=lambda r:assert_guide(marks(),'x',.55));near(page.evaluate('state.objects[0].x+state.objects[0].w'),.55,1e-8);assert page.evaluate('state.objects[0].size===12')
    # Grid visibility and grid snapping are separate options.
    for k in ['objects','center','margins','spacing']:pref(k,False)
    pref('snapGrid',True);pref('grid',True);close_panel();fixture()
    drag_to((.20,.185),(.304,.185));near(x(),.20,1e-8) # 0.25 in steps / 5 in card
    # Grid is editor-only, and preview/print/export use paint without overlays.
    before=page.evaluate('''()=>{const c=document.createElement('canvas');c.width=480;c.height=672;paint(c.getContext('2d'),480,672,state,[],false);return c.toDataURL()}''')
    page.locator('#precisionQuick-grid').click();assert not page.evaluate('precisionGuides.preferences().grid')
    after=page.evaluate('''()=>{const c=document.createElement('canvas');c.width=480;c.height=672;paint(c.getContext('2d'),480,672,state,[],false);return c.toDataURL()}''');assert before==after
    page.locator('#precisionQuick-grid').click();saved=page.evaluate('localStorage.data');page.close();page=browser.new_page(viewport={'width':1440,'height':900});page.on('pageerror',lambda e:errors.append(str(e)));load(page,saved);assert page.evaluate('precisionGuides.preferences().grid && precisionGuides.preferences().snap && precisionGuides.preferences().snapGrid');near(x(),.2,1e-8)
    for w,h in [(1440,900),(768,1024),(390,844)]:
        page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(200);assert page.evaluate('document.body.scrollWidth<=innerWidth+1');assert page.locator('#card').is_visible();assert page.locator('#precisionQuick-grid').count()==1
    page.set_viewport_size({'width':1440,'height':900})
    page.locator('#referenceNotes').click()
    assert page.locator('#refLoad').count()==0
    page.locator('#refLoadIdea').click()
    assert 'Recipe planning notes' in page.locator('#refText').input_value()
    assert not page.evaluate('JSON.stringify(state).includes("Recipe planning notes")')
    page.locator('#refFile').set_input_files({'name':'notes.txt','mimeType':'text/plain','buffer':b'Imported reference note'})
    page.wait_for_function('document.getElementById("refText").value.includes("Imported reference note")')
    assert not page.evaluate('JSON.stringify(state).includes("Imported reference note")')
    page.locator('#refClose').click()
    assert not errors,errors
    print('PASS smart object guides, optional snapping, Alt bypass, groups, side resizing, grid, clean render, simulated refresh, three viewports')
    browser.close()

