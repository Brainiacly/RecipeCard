/* V9 project persistence and workspace controls. REC1: magic, little-endian length, UTF-8 payload. */
const recMagic=new Uint8Array([82,69,67,49]);
function encodeRec(s){const bytes=new TextEncoder().encode(JSON.stringify(s)),out=new Uint8Array(8+bytes.length);out.set(recMagic);new DataView(out.buffer).setUint32(4,bytes.length,true);out.set(bytes,8);return out;}
function decodeRec(buf){const a=new Uint8Array(buf);if(a.length<8||!recMagic.every((v,i)=>a[i]===v)||new DataView(buf).getUint32(4,true)!==a.length-8)throw Error('Invalid REC file');const s=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(a.subarray(8)));if(!valid(s))throw Error('Invalid project');return s;}
$('open').hidden=false;$('save').hidden=false;$('save').textContent='Save';$('file').accept='.rec';
$('save').onclick=()=>download(new Blob([encodeRec(state)],{type:'application/octet-stream'}),'recipe-card.rec');
$('file').onchange=async()=>{try{const s=decodeRec(await $('file').files[0].arrayBuffer());action(()=>{state=s;selection=[]});}catch(e){alert('Could not open this REC project.')}finally{$('file').value=''}};
function viewPrefs(){try{localStorage.setItem('recipe-view-v9',JSON.stringify({zoom,autoFitView,left:$('tools').classList.contains('collapsed'),right:$('rightRail').classList.contains('collapsed')}))}catch(e){}}
let fill=$('fillView');fill.onclick=()=>{autoFitView=false;const t=$('stage'),c=getComputedStyle(t);zoom=Math.max((t.clientWidth-parseFloat(c.paddingLeft)-parseFloat(c.paddingRight)-2)/(state.width*base),(t.clientHeight-parseFloat(c.paddingTop)-parseFloat(c.paddingBottom)-2)/(state.height*base));$('zoom').max=Math.max(400,Math.ceil(zoom*100));$('zoom').value=zoom*100;draw();viewPrefs()};
$('fitContent').onclick=()=>action(()=>{let a=state.objects.filter(o=>!o.hidden),b=bounds(a);if(!b||!b.w||!b.h)return;let m=borderSafe(state),mx=m/(state.width*96),my=m/(state.height*96),k=Math.min((1-2*mx)/b.w,(1-2*my)/b.h);if(k<=0)return;for(let o of a){o.x=(1-b.w*k)/2+(o.x-b.x)*k;o.y=(1-b.h*k)/2+(o.y-b.y)*k;o.w*=k;o.h*=k;if(o.size)o.size=fontSize(o.size*k)}});
$('toggleRight').onclick=()=>{closeFly();$('rightRail').classList.toggle('collapsed');requestViewFit();viewPrefs()};
for(let k of ['fit','zoom','collapseTools'])$(k).addEventListener(k==='zoom'?'input':'click',viewPrefs);
try{let p=JSON.parse(localStorage.getItem('recipe-view-v9'));if(p){$('tools').classList.toggle('collapsed',p.left);$('rightRail').classList.toggle('collapsed',p.right);$('collapseTools').textContent=p.left?'Show recipe':'Hide recipe';if(!p.autoFitView&&Number.isFinite(p.zoom)){autoFitView=false;zoom=p.zoom;$('zoom').value=zoom*100;draw()}}}catch(e){}
for(const b of $('rightRail').children)b.textContent=b.title;

$('recExport').onclick=()=>$('save').click(); for(const k of ['undo','redo','zoom','fit','collapseTools']){let e=$(k);$('actionFooter').querySelector('nav').prepend(k==='zoom'?e.parentElement:e)} $('toolbar').style.display='none';
