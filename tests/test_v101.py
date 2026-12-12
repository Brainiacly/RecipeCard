"""V10.1 focused integration. Run with Python/Playwright for testing only."""
from pathlib import Path
import base64, json, re, io, zipfile
from playwright.sync_api import sync_playwright
import fitz
ROOT=Path(__file__).resolve().parents[1]
def inline():
    h=(ROOT/'index.html').read_text()
    h=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+(ROOT/m[1]).read_text()+'</script>',h)
    h=re.sub(r'<link rel="stylesheet" href="([^"?]+)\?[^" ]+">',lambda m:'<style>'+(ROOT/m[1]).read_text()+'</style>',h)
    h=h.replace('assets/recipe-peace.svg','data:image/svg+xml;base64,'+base64.b64encode((ROOT/'assets/recipe-peace.svg').read_bytes()).decode())
    return h.replace('<body>','<body><script>Object.defineProperty(window,"localStorage",{value:{data:{},getItem(k){return this.data[k]??null},setItem(k,v){this.data[k]=String(v)},removeItem(k){delete this.data[k]}}});</script>',1)
def archive(entries):
    f=io.BytesIO()
    with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as z:
        for n,v in entries.items():z.writestr(n,v)
    return f.getvalue()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    p=b.new_page(viewport={'width':1440,'height':900});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('dialog',lambda d:d.accept());p.set_content(inline());p.wait_for_timeout(500)
    assert p.locator('#referenceNotes').count()==1,errors
    p.locator('#referenceNotes').click()
    examples=[('recipe.txt',b'Apple pie\n2 apples','Apple pie'),('recipe.docx',archive({'word/document.xml':'<w:document xmlns:w="urn:w"><w:p><w:r><w:t>Word note</w:t></w:r></w:p></w:document>'}),'Word note'),('recipe.pptx',archive({'ppt/slides/slide1.xml':'<a:sld xmlns:a="urn:a"><a:p><a:r><a:t>Slide note</a:t></a:r></a:p></a:sld>'}),'Slide note'),('recipe.xlsx',archive({'xl/worksheets/sheet1.xml':'<worksheet><row><c t="inlineStr"><is><t>Sheet note</t></is></c><c><f>1+1</f><v>2</v></c></row></worksheet>'}),'Sheet note')]
    for name,data,expect in examples:
        p.locator('#refFile').set_input_files({'name':name,'mimeType':'application/octet-stream','buffer':data});p.wait_for_function('(t)=>document.getElementById("refText").value.includes(t)',arg=expect);assert p.evaluate('(t)=>!JSON.stringify(state).includes(t)',expect)
    p.locator('#refClose').click()
    p.evaluate('setSelect(state.objects.slice(0,2).map(o=>o.id))');p.get_by_role('button',name='Group',exact=True).click();assert p.evaluate('selected()[0].groupId===selected()[1].groupId');p.evaluate('setSelect([state.objects[0].id])');assert p.evaluate('selection.length===2');p.get_by_role('button',name='Ungroup',exact=True).click();assert p.evaluate('!selected()[0].groupId')
    p.evaluate('document.getElementById("exportDpi").value=600');assert p.evaluate('exportCanvas().width')==3000
    p.evaluate('document.getElementById("exportDpi").value=1200');assert p.evaluate('(()=>{let c=exportCanvas();let v=c.width===6000&&c.height===8400;c.width=c.height=1;return v})()')
    p.evaluate('document.getElementById("exportDpi").value=300')
    result=p.evaluate('samples.map(r=>{let s=sampleProject(r),a=s.objects.find(o=>o.role==="photo"),n=s.objects.find(o=>o.role==="notes");return n.y>=a.y+a.h})');assert all(result)
    pdf=p.evaluate('''async()=>{let b=await buildEditablePDF([pageSnapshot()],150);let a=new Uint8Array(await b.arrayBuffer());return Array.from(a)}''');doc=fitz.open(stream=bytes(pdf),filetype='pdf');assert len(doc)==1 and doc[0].rect.width==360 and doc[0].rect.height==504;assert 'Crispy Carnitas Burritos' in doc[0].get_text();assert len(doc[0].get_images())>=2;doc[0].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save('/tmp/recipe-v101-editable.png')
    p.evaluate('state.backgroundOpacity=0;state.border=0;state.objects=[]');assert p.evaluate('exportCanvas().getContext("2d").getImageData(0,0,1,1).data[3]')==0
    assert not errors,errors
    print('PASS: TXT/DOCX/PPTX/XLSX notes and isolation, group and ungroup, 600/1200 DPI canvas dimensions, 24 image-caption positions, editable PDF text and image objects, transparent background; no page errors')
    b.close()
