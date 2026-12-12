"""Integrated V10 browser regression. Python, Playwright, Pillow and PyMuPDF required for tests only."""
from pathlib import Path
import base64, json, re, tempfile, os
from playwright.sync_api import sync_playwright
from PIL import Image
import fitz
ROOT=Path(__file__).resolve().parents[1]

def inline(name,storage=None):
    h=(ROOT/name).read_text()
    h=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+(ROOT/m[1]).read_text()+'</script>',h)
    h=re.sub(r'<link rel="stylesheet" href="([^"?]+)\?[^" ]+">',lambda m:'<style>'+(ROOT/m[1]).read_text()+'</style>',h)
    h=h.replace('assets/recipe-peace.svg','data:image/svg+xml;base64,'+base64.b64encode((ROOT/'assets/recipe-peace.svg').read_bytes()).decode())
    if storage is not None:
        h=h.replace('<body>','<body><script>Object.defineProperty(window,"localStorage",{value:{data:'+json.dumps(storage)+',getItem(k){return this.data[k]??null},setItem(k,v){this.data[k]=String(v)},removeItem(k){delete this.data[k]}}});</script>',1)
    return h

def boot(browser,storage=None):
    pg=browser.new_page(viewport={'width':1440,'height':900},accept_downloads=True)
    pg.on('pageerror',lambda e:errors.append(str(e)))
    pg.on('dialog',lambda d:d.accept())
    pg.set_content(inline('index.html',storage or {}));pg.wait_for_function('typeof buildPrintFrame==="function"&&state.objects.length>0');pg.wait_for_timeout(200)
    return pg

def drag_handle(pg,ax,ay,dx,dy):
    r=pg.locator('#card').bounding_box();o=pg.evaluate('selected()[0]');x=r['x']+(o['x']+ax*o['w'])*r['width'];y=r['y']+(o['y']+ay*o['h'])*r['height']
    pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x+dx,y+dy,steps=8);pg.mouse.up()

def authorize(pg):
    pg.locator('#rightsCheck').check();pg.locator('#rightsContinue').click()

def download(pg,button,menu=True):
    if menu:pg.locator('#exportMenu summary').click()
    with pg.expect_download(timeout=20000) as d:
        pg.locator('#'+button).click();authorize(pg)
    return Path(d.value.path()).read_bytes()

errors=[]
with sync_playwright() as p,tempfile.TemporaryDirectory() as tmp:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=boot(b)
    assert page.locator('#sideControls').is_hidden()
    assert page.evaluate('samples.length')==24
    # All sample boxes are tight, within their card, non-overlapping, and fit at their stored sizes.
    report=page.evaluate('''samples.map(r=>{let s=sampleProject(r),c=document.createElement('canvas').getContext('2d');return {title:r.title,warning:paint(c,480,672,s),bad:s.objects.filter(o=>o.x<0||o.y<0||o.x+o.w>1||o.y+o.h>1||o.w<=0||o.h<=0||o.type==='text'&&(o.autoFit||Math.abs(textPlan(c,o,o.w*480,o.h*672).needed-o.h*672)>2)).map(o=>o.role),overlap:s.objects.flatMap((a,i)=>s.objects.slice(i+1).filter(b=>Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x)>.001&&Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y)>.001).map(b=>[a.role,b.role]))}})''')
    assert all(not (x['warning'] or x['bad'] or x['overlap']) for x in report),report
    print('PASS: 24 sample designs, tight boxes, no overlaps or reported overflow',flush=True)
    catalogs=page.evaluate('''()=>{let original=clone(state),c=document.createElement('canvas').getContext('2d'),result={styles:0,borders:0,layouts:0,papers:0,overflow:[]};for(let i=0;i<styles.length;i++){state=clone(original);styleApply(i);paint(c,480,672,state);result.styles++}for(let i=0;i<borders.length;i++){state=clone(original);state.border=i;paint(c,480,672,state);result.borders++}for(let i=0;i<layouts.length;i++){state=clone(original);layoutApply(i);let a=paint(c,480,672,state);if(a.length)result.overflow.push(['layout',layouts[i],a]);result.layouts++}for(let p of Object.values(papers).filter(Boolean)){for(let [w,h] of [p,[p[1],p[0]]]){state=clone(original);resizePaper(w,h);let a=paint(c,w*96,h*96,state);if(a.length)result.overflow.push(['paper',w,h,a]);result.papers++}}state=original;refresh();return result}''')
    assert catalogs=={'styles':105,'borders':119,'layouts':18,'papers':18,'overflow':[]},catalogs
    print('PASS: all theme, border and layout choices render; nine paper sizes in both orientations have no reported text overflow on default recipe',flush=True)
    # Select a representative recipe field, type, resize sides, fit, scale corners, and undo.
    page.evaluate("setSelect([state.objects.find(o=>o.role==='ingredients').id])")
    old=page.evaluate('selected()[0]');drag_handle(page,1,.5,-22,0);new=page.evaluate('selected()[0]');assert new['w']<old['w'] and new['size']==old['size'],(old,new)
    drag_handle(page,.5,1,0,26);larger=page.evaluate('selected()[0]');assert larger['h']>new['h'] and larger['size']==old['size']
    page.get_by_role('button',name='Fit text box',exact=True).click();tight=page.evaluate('selected()[0]');assert tight['h']<larger['h'] and tight['size']==old['size']
    drag_handle(page,1,1,24,24);scaled=page.evaluate('selected()[0]');assert scaled['size']>tight['size'] and scaled['w']>tight['w']
    page.click('#undo');assert page.evaluate('selected().length')==0;assert page.evaluate("state.objects.find(o=>o.role==='ingredients').size")==tight['size']
    # Numeric size, vertical centering, border padding and mixed styles.
    page.evaluate("setSelect([state.objects.find(o=>o.role==='title').id]);let o=selected()[0];o.h=.15;draw()")
    assert page.evaluate('''(()=>{let o=selected()[0],p=textPlan(ctx,o,o.w*480,o.h*672);return p.top>p.pad&&!p.overflow})()''')
    size=page.locator('#contextTools [data-key=size]');size.fill('24.25');size.press('Tab');assert page.evaluate('selected()[0].size')==24.25
    page.evaluate("setSelect([state.objects.find(o=>o.role==='photo').id]);showFly('objectPanel','Picture options')")
    page.locator('#inspector [data-property=shape]').select_option('star');page.locator('#inspector [data-property=frameBorder]').select_option(label='Brushed steel')
    page.evaluate("selected()[0].framePlacement='inside';selected()[0].frameFinish='wood';draw();saveLocal();closeFly()")
    page.evaluate("setSelect([state.objects.find(o=>o.role==='directions').id]);showFly('objectPanel','Text options')")
    page.get_by_label('Section border',exact=True).select_option('6');assert page.evaluate('selected()[0].frameBorder')==6;page.evaluate('selected()[0].size=15;fitTextBox(selected()[0],true);draw();saveLocal();closeFly()')
    # Move through artwork, dividers, texture, and advanced typography in the same project.
    page.evaluate("showFly('dividerPanel','Dividers')");page.get_by_label('Divider category').select_option('Symbols');page.get_by_role('button',name='Add divider to card').click();assert page.evaluate('!!selected()[0].divider')
    page.evaluate("closeFly();selected()[0].y=.79;selected()[0].h=.025;selected()[0].w=.34;selected()[0].x=.095;showFly('design','Themes')")
    page.get_by_label('Texture category').first.select_option('Architecture');page.locator('.decoration-tools fieldset').first.locator('select').nth(1).select_option('brick');page.evaluate("state.textureLayers[0].opacity=.18;closeFly()")
    page.evaluate("let note=textObj('Typography test','Once upon a time, a recipe.');Object.assign(note,{font:'Georgia',size:14,w:.62,x:.18,y:.88,dropCap:true,dropCapScale:2,dropCapGap:3,richSource:note.text,richRuns:[{start:5,end:9,font:'Arial',size:15,color:'#442222'}]});add(note);draw();saveLocal()")
    assert page.evaluate('''(()=>{let o=selected()[0],p=textPlan(ctx,o,o.w*480,o.h*672);return p.rich&&p.cap&&p.richLines.flatMap(l=>l.items).some(g=>g.s.font==='Arial')&&!p.overflow})()''')
    page.evaluate('rotateSelection(5);flipSelection("x")');assert page.evaluate('selected()[0].flipX')
    # Remove test note after proving mixed styles and rotation, to avoid overlap with sample footnote.
    page.click('#delete');page.evaluate("setSelect([]);saveLocal()");assert page.evaluate('layoutIssues(state).overlaps.length===0&&layoutIssues(state).outside.length===0')
    page.on('dialog',lambda d:None) if False else None
    # Save via actual UI and verify binary format. A single-sided export must be one page.
    rec=download(page,'save',False);assert rec[:4]==b'REC1';recpath=Path(tmp)/'front.rec';recpath.write_bytes(rec)
    pdf=download(page,'print');doc=fitz.open(stream=pdf,filetype='pdf');assert len(doc)==1 and tuple(doc[0].rect)[2:]==(360,504);doc[0].get_pixmap().save(str(Path(tmp)/'single.png'))
    for fmt in ['png','jpg']:
        data=download(page,fmt);f=Path(tmp)/('front.'+fmt);f.write_bytes(data)
        with Image.open(f) as im:assert im.size==(1500,2100) and all(abs(a-300)<1 for a in im.info['dpi']),im.info
    print('PASS: side/corner drags, fit, font precision, text and picture frames, divider, texture, rich text, rotation, binary REC, one-page PDF, PNG/JPEG dimensions and 300-dpi metadata',flush=True)
    # Optional reverse: edit, save, restore, export back images and front-first PDF.
    page.click('#duplexToggle');assert page.locator('#sideControls').is_visible();page.click('#sideBack');page.evaluate("add(Object.assign(textObj('Back','Reverse side of the integrated recipe'),{x:.12,y:.12,w:.76,size:22,align:'center'}))")
    assert page.evaluate('state.duplex.active')=='back'
    storage=page.evaluate('localStorage.data');page.close();page=boot(b,storage);assert page.evaluate("state.duplex.active==='back'&&state.objects[0].text.includes('Reverse side')")
    data=download(page,'save',False);path=Path(tmp)/'both.rec';path.write_bytes(data)
    page.click('#duplexToggle');assert page.locator('#sideControls').is_hidden();page.click('#duplexToggle');page.click('#sideBack');assert page.evaluate("state.objects[0].text.includes('Reverse side')")
    page.locator('#file').set_input_files(str(path));page.wait_for_function('state.duplex.active==="back"');pdf=download(page,'print');doc=fitz.open(stream=pdf,filetype='pdf');assert len(doc)==2 and all(tuple(x.rect)[2:]==(360,504) for x in doc)
    for i,pg in enumerate(doc):pg.get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(str(Path(tmp)/f'duplex-{i}.png'))
    # Native print layout uses the same ordered full-resolution image pages. Render its real DOM with headless Chromium printing.
    html=page.evaluate('''async()=>{let f=await buildPrintFrame(),html=f.contentDocument.documentElement.outerHTML;f.remove();return html}''');pr=b.new_page();pr.set_content(html);pr.wait_for_function('[...document.images].every(i=>i.complete&&i.naturalWidth===1500)');pr.pdf(path=str(Path(tmp)/'native.pdf'),prefer_css_page_size=True,print_background=True);native=fitz.open(str(Path(tmp)/'native.pdf'));assert len(native)==2 and all(abs(x.rect.width-360)<1 and abs(x.rect.height-504)<1 for x in native),[(x.rect.width,x.rect.height) for x in native];pr.close()
    # Check native print button calls the actual print-frame builder after approval; intercept only OS print dialog.
    page.evaluate('window.printTest=false;printRecipePages=async()=>{const f=await buildPrintFrame();window.printTest=f.contentDocument.images.length===2;f.remove()}');page.locator('#exportMenu summary').click();page.click('#nativePrint');authorize(page);page.wait_for_function('window.printTest')
    print('PASS: both sides, simulated refresh, REC reopen, two-page PDF and Chromium print layout (correct physical page size)',flush=True)
    # Responsive: check whole app, toggles, accessible form, no body horizontal overflow.
    for w,h in [(320,568),(390,844),(768,1024),(844,390),(1024,768),(1440,900),(2560,1440)]:
        page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(150);page.click('#fit');page.wait_for_timeout(100)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,h)
        assert page.locator('#stage').bounding_box()['height']>25,(w,h)
        assert page.evaluate('''()=>{let a=$('stage'),c=$('card'),r=c.getBoundingClientRect();return r.width<=a.clientWidth+1&&r.height<=a.clientHeight+1}'''),(w,h)
    gallery=b.new_page(viewport={'width':1440,'height':900});gallery.on('pageerror',lambda e:errors.append(str(e)));gallery.set_content(inline('gallery.html',{}));assert gallery.locator('.tile').count()==24;gallery.locator('#search').fill('cherry');assert gallery.locator('.tile').count()==2;gallery.locator('.preview').first.click();assert gallery.locator('#modal').is_visible();assert 'index.html?sample=' in gallery.locator('#use').get_attribute('href');gallery.locator('#close').click();gallery.click('#darkToggle');assert gallery.locator('html').get_attribute('data-theme')=='light'
    assert not errors,errors
    print('PASS: seven responsive viewports, gallery search/preview/link, theme switch; no uncaught browser errors',flush=True)
    # Optional QA artifacts for visual inspection.
    if os.environ.get('RECIPE_QA_OUTPUT'):
        output=Path(os.environ['RECIPE_QA_OUTPUT']);output.mkdir(parents=True,exist_ok=True)
        for i,pg in enumerate(doc):pg.get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(str(output/f'pdf-{i}.png'))
        for i,pg in enumerate(native):pg.get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(str(output/f'print-{i}.png'))
    b.close()
