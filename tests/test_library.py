from pathlib import Path
from playwright.sync_api import sync_playwright
import re
root=Path(__file__).resolve().parents[1]
html=(root/'index.html').read_text();html=re.sub(r'<script src="([^"?]+)\?[^" ]+"></script>',lambda m:'<script>'+ (root/m[1]).read_text()+'</script>',html);html=re.sub(r'<link rel="stylesheet" href="[^"]+">','<style>'+ (root/'css/editor.css').read_text()+'</style>',html)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.set_content(html);page.wait_for_function('photo(starterImages[0]).naturalWidth>0');assert page.evaluate('state.objects[0].text')=='Old-Fashioned Apple Pie';assert page.locator('#border option').count()==97;assert page.locator('#style option').count()==81;assert page.locator('#border optgroup[label=Southwestern] option').count()==6
 for i in range(3):
  page.select_option('#samplePicker',str(i));assert page.evaluate('state.objects.find(o=>o.role===\"title\").text')==page.evaluate(f'samples[{i}].title')
 page.click('#showClipart');assert page.locator('#clipGallery button').count()==9;page.locator('#clipGallery button').first.click();assert page.evaluate('state.objects.length')==8
 page.route('https://commons.wikimedia.org/**',lambda route:route.fulfill(json={'query':{'pages':{}}}));page.locator('#query').fill('flower');page.wait_for_function("document.querySelector('#clipStatus').textContent.includes('No reusable')");assert not errors,errors
 print('PASS: 3 samples, 97 borders, 81 themes, Southwestern category, 9 built-in art items, simulated online search; no browser exceptions.');b.close()
