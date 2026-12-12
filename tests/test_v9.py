from pathlib import Path
from playwright.sync_api import sync_playwright
import re
root=Path(__file__).resolve().parents[1]
def inline(name):
 h=(root/name).read_text();h=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+(root/m[1]).read_text()+'</script>',h);return re.sub(r'<link rel="stylesheet" href="([^"?]+)\?[^" ]+">',lambda m:'<style>'+(root/m[1]).read_text()+'</style>',h)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.set_content(inline('index.html'));assert not errors,errors
 page.wait_for_function('photo(state.objects.find(o=>o.role==="photo").src).naturalWidth>0');assert page.evaluate('state.objects.find(o=>o.role==="title").text')=='Crispy Carnitas Burritos';assert page.evaluate('samples.length')==24;assert page.evaluate('borders.length')==119;assert page.evaluate('styles.length')==105
 before=page.evaluate('state.background');page.click('#darkToggle');assert page.locator('html').get_attribute('data-theme')=='light';assert page.evaluate('state.background')==before;page.locator('#recipeSections button').last.click();alt=page.locator('#recipeForm textarea');alt.fill('Golden burrito, rice and beans');assert 'Golden burrito, rice and beans' in page.locator('#accessibleCard').text_content();assert page.evaluate('decodeRec(encodeRec(state).buffer).objects.find(o=>o.role==="photo").alt')=='Golden burrito, rice and beans'
 with page.expect_download() as d:page.click('#save')
 rec=Path(d.value.path());assert rec.read_bytes()[:4]==b'REC1';page.locator('#file').set_input_files(str(rec));page.wait_for_timeout(100);assert page.evaluate('state.objects.find(o=>o.role==="photo").alt')=='Golden burrito, rice and beans'
 warnings=page.evaluate('samples.map(r=>({title:r.title,warnings:paint(document.createElement("canvas").getContext("2d"),480,672,sampleProject(r))})).filter(r=>r.warnings.length)');assert not warnings,warnings
 for w,h in [(390,844),(768,1024),(1440,900)]:
  page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(180);assert page.evaluate('document.body.scrollWidth<=innerWidth');assert page.locator('#card').is_visible()
 gallery=b.new_page(viewport={'width':1440,'height':900});gallery.on('pageerror',lambda e:errors.append(str(e)));gallery.set_content(inline('gallery.html'));assert gallery.locator('.tile').count()==24;gallery.locator('#search').fill('cherry');assert gallery.locator('.tile').count()==2;gallery.locator('.preview').first.click();assert gallery.locator('#modal').is_visible();assert 'index.html?sample=' in gallery.locator('#use').get_attribute('href');gallery.click('#close');gallery.click('#darkToggle');assert gallery.locator('html').get_attribute('data-theme')=='light';assert not errors,errors;print('PASS: 24 samples, 119 borders, 105 themes, dark mode toggle, alt text, REC round trip, gallery search/modal/link, no text overflow, three viewport sizes.');b.close()
