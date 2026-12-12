"""Build 11.2: rotated text frame and handles."""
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
    page.evaluate("""()=>{let o=textObj('Rotated text','A short line');Object.assign(o,{id:'rotated',x:.28,y:.30,w:.35,h:.14,size:12,rotation:35,frameBorder:1,frameColor:'#aa6633',framePlacement:'inside',frameDepth:.04,autoFit:false});state.objects=[o];selection=[];refresh();setSelect([o.id]);}""")
    def point_at(a,d):
        return page.evaluate("""([a,d])=>{let b=bounds(selected()),q=selectionPoint(b,selectionAngle(selected()),state.width*base,state.height*base,a,d),r=canvas.getBoundingClientRect();return [r.left+q.x*r.width/(state.width*base),r.top+q.y*r.height/(state.height*base)]}""",[a,d])
    def drag(start,end):
        page.mouse.move(*start);page.mouse.down();page.mouse.move(*end,steps=8);page.mouse.up()
    old=page.evaluate('clone(selected()[0])');anchor=point_at(0,.5);start=point_at(1,.5)
    drag(start,[start[0]+25*math.cos(math.radians(35)),start[1]+25*math.sin(math.radians(35))]);new=page.evaluate('clone(selected()[0])');assert new['w']>old['w'];assert new['size']==old['size'];assert math.dist(anchor,point_at(0,.5))<2
    old=page.evaluate('clone(selected()[0])');start=point_at(1,1);anchor=point_at(0,0);drag(start,[start[0]+(start[0]-anchor[0])*.15,start[1]+(start[1]-anchor[1])*.15]);new=page.evaluate('clone(selected()[0])');assert new['size']>old['size'];assert math.dist(anchor,point_at(0,0))<2
    start=page.evaluate("""()=>{let a=selected(),b=bounds(a),q=selectionPoint(b,selectionAngle(a),state.width*base,state.height*base,.5,-22/zoom/(b.h*state.height*base)),r=canvas.getBoundingClientRect();return [r.left+q.x*r.width/(state.width*base),r.top+q.y*r.height/(state.height*base)]}""");center=point_at(.5,.5);x=start[0]-center[0];y=start[1]-center[1];drag(start,[center[0]-y,center[1]+x]);assert abs(page.evaluate('selected()[0].rotation')-125)<2
    assert page.evaluate("""()=>{let c=document.createElement('canvas');c.width=480;c.height=672;let g=c.getContext('2d');paint(g,480,672,state,[],false);let a=c.toDataURL();paint(g,480,672,state,selection,false);return a===c.toDataURL()}""")
    assert not errors,errors
    print('PASS rotated side resizing, corner scaling, anchored geometry, rotation handle, clean render')
    browser.close()
