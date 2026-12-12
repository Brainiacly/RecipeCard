from pathlib import Path
import re, json
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
def inline(name):
    text=(root/name).read_text()
    text=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+(root/m[1]).read_text()+'</script>',text)
    return re.sub(r'<link rel="stylesheet" href="([^"?]+)\?[^" ]+">',lambda m:'<style>'+(root/m[1]).read_text()+'</style>',text)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(viewport={'width':1440,'height':900},accept_downloads=True)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
    # Navigation is restricted here; use a storage mock and restart scripts in a new document.
    html=inline("index.html")
    def boot(page, storage):
        init="<script>Object.defineProperty(window, 'localStorage', {value: {data:"+json.dumps(storage)+",getItem(k){return this.data[k]??null},setItem(k,v){this.data[k]=String(v)},removeItem(k){delete this.data[k]}}});</script>"
        page.set_content(html.replace("<body>","<body>"+init,1))
    boot(page,{})
    page.wait_for_function('typeof syncDuplex==="function"');assert not errors,errors
    assert page.locator('#sideTabs').is_hidden()
    front=page.evaluate('state.objects.find(o=>o.role==="title").text')
    page.click('#duplexToggle');page.click('#sideBack');assert page.evaluate('state.objects.length')==0
    page.locator('#recipeForm button').click();page.locator('#recipeForm input').fill('Reverse side notes');assert page.evaluate('state.objects.find(o=>o.role==="title").text')=='Reverse side notes'
    page.click('#sideFront');assert page.evaluate('state.objects.find(o=>o.role==="title").text')==front
    page.click('#sideBack');assert page.evaluate('state.objects.find(o=>o.role==="title").text')=='Reverse side notes'
    storage=page.evaluate("localStorage.data");page.close();page=b.new_page(viewport={"width":1440,"height":900},accept_downloads=True);page.on("pageerror",lambda e:errors.append(str(e)));page.on("dialog",lambda d:d.accept());boot(page,storage);page.wait_for_function('typeof syncDuplex==="function"');assert page.evaluate('state.duplex.active')=='back';assert page.evaluate('state.objects.find(o=>o.role==="title").text')=='Reverse side notes'
    page.evaluate('action(()=>resizePaper(4,6))');assert page.evaluate('state.duplex.other.width===4&&state.duplex.other.height===6&&valid(state)')
    with page.expect_download() as d:page.click('#save')
    rec=d.value.path();assert Path(rec).read_bytes()[:4]==b'REC1'
    page.click('#duplexToggle');assert page.evaluate('state.duplex.active==="front"&&!state.duplex.enabled');assert page.locator('#sideTabs').is_hidden()
    page.click('#duplexToggle');page.click('#sideBack');assert page.evaluate('state.objects.find(o=>o.role==="title").text')=='Reverse side notes'
    page.locator('#file').set_input_files(str(rec));page.wait_for_function('state.duplex.active==="back"');assert page.evaluate('valid(decodeRec(encodeRec(state).buffer))')
    page.wait_for_function('photo(state.duplex.other.objects.find(o=>o.type==="image").src).naturalWidth>0')
    page.locator('#exportMenu summary').click()
    with page.expect_download() as d:page.click('#print')
    pdf=Path(d.value.path()).read_bytes();assert b'/Count 2' in pdf and pdf.count(b'/MediaBox [0 0 288 432]')==2
    # Check raster side exports and filenames.
    page.locator("#exportMenu summary").click()
    with page.expect_download() as d:page.click('#png')
    assert d.value.suggested_filename=='recipe-card-back.png'
    page.click('#sideFront');with_front=page.evaluate('state.objects.find(o=>o.role==="title").text');assert with_front==front
    page.click('#duplexToggle');with_disabled=page.evaluate('exportPages().length');assert with_disabled==1
    for w,h in [(390,844),(768,1024),(1440,900)]:
        page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(150);assert page.evaluate('document.body.scrollWidth<=innerWidth');assert page.locator('#duplexToggle').is_visible()
    assert not errors,errors
    print('PASS: independent sides, front/back switching, simulated restart restoration, shared size, REC, retained back on disable, two-page PDF, PNG filename, responsive controls');b.close()
