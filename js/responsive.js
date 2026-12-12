/* Responsive workspace behavior, separate from recipe state and renderer. */
(()=>{
 const media=matchMedia('(min-width:850px)'), tools=$('tools'), toggle=$('collapseTools');
 let fitMode=true, scheduled=0;
 function fitSoon(){if(!fitMode)return;cancelAnimationFrame(scheduled);scheduled=requestAnimationFrame(()=>{if(!drag&&$('stage').clientHeight>0)$('fit').click()})}
 function collapsed(value){tools.classList.toggle('collapsed',value);toggle.textContent=value?'Show tools':'Hide tools';toggle.setAttribute('aria-expanded',String(!value));fitSoon()}
 collapsed(!media.matches);
 media.addEventListener('change',e=>collapsed(!e.matches));
 toggle.addEventListener('click',()=>collapsed(!tools.classList.contains('collapsed')));
 document.querySelectorAll('.paneltabs button').forEach(b=>b.addEventListener('click',()=>collapsed(false)));
 $('multi').addEventListener('click',()=>{const on=$('multi').getAttribute('aria-pressed')!=='true';$('multi').setAttribute('aria-pressed',String(on))});
 $('zoom').addEventListener('input',()=>{fitMode=false});$('fit').addEventListener('click',()=>{fitMode=true});
 new ResizeObserver(fitSoon).observe($('stage'));
 for(const k of ['paper','orientation','width','height'])$(k).addEventListener('change',fitSoon);
 const menu=$('exportMenu');document.addEventListener('pointerdown',e=>{if(!menu.contains(e.target))menu.open=false});menu.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>menu.open=false));
 document.addEventListener('keydown',e=>{if(e.key==='Escape')menu.open=false});
})();
