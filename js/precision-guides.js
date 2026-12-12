/* Build 11.1 — editor-only alignment guides, optional snapping and grid. */
(()=>{
'use strict';
const key='recipe-studio-guides-v1';
const defaults={smart:true,snap:false,objects:true,center:true,margins:true,spacing:true,grid:false,snapGrid:false,step:.25,tolerance:7,rulers:false};
let prefs={...defaults};try{const saved=JSON.parse(localStorage.getItem(key)||'null');if(saved)for(const k of Object.keys(defaults))if(typeof saved[k]===typeof defaults[k])prefs[k]=saved[k]}catch{}
prefs.step=Math.max(.0625,Math.min(2,prefs.step||.25));prefs.tolerance=Math.max(2,Math.min(20,prefs.tolerance||7));
let marks=[],measurements=[];
function geometry(){return {w:state.width*base,h:state.height*base,sw:Math.max(1,canvas.clientWidth),sh:Math.max(1,canvas.clientHeight)}}
function visibleBox(o,g){const a=(o.rotation||0)*Math.PI/180,co=Math.abs(Math.cos(a)),si=Math.abs(Math.sin(a)),w=o.w*co+o.h*g.h/g.w*si,h=o.h*co+o.w*g.w/g.h*si;return {x:o.x+(o.w-w)/2,y:o.y+(o.h-h)/2,w,h}}
function union(a){if(!a.length)return null;const x=Math.min(...a.map(b=>b.x)),y=Math.min(...a.map(b=>b.y));return {x,y,w:Math.max(...a.map(b=>b.x+b.w))-x,h:Math.max(...a.map(b=>b.y+b.h))-y}}
function boxAt(b,dx,dy){return {...b,x:b.x+dx,y:b.y+dy}}
const coord=(b,axis)=>axis==='x'?b.x:b.y, size=(b,axis)=>axis==='x'?b.w:b.h;
function anchors(b,axis){const p=coord(b,axis),n=size(b,axis);return [p,p+n/2,p+n]}
function otherBoxes(d,g){const ids=new Set(d.original.map(o=>o.id));return state.objects.filter(o=>!o.hidden&&!ids.has(o.id)&&!selection.includes(o.id)).map(o=>visibleBox(o,g))}
function targets(axis,b,others,g,grid=true){const out=[],dim=axis==='x'?g.w:g.h,add=(v,kind,source=null)=>out.push({v,kind,source});
 if(prefs.objects)for(const o of others)for(const v of anchors(o,axis))add(v,'object',o);
 if(prefs.center)add(.5,'center');
 if(prefs.margins){const m=borderSafe(state)/dim;add(0,'margin');add(1,'margin');if(m>0&&m<.5){add(m,'margin');add(1-m,'margin')}}
 if(grid&&prefs.snapGrid){const step=prefs.step*base/dim;for(const a of anchors(b,axis)){const v=Math.round(a/step)*step;if(v>=0&&v<=1)add(v,'grid')}}
 return out;
}
// Adjacent, non-overlapping neighbors provide equal-gap placement candidates.
function gaps(b,axis,others){if(!prefs.spacing)return [];const perp=axis==='x'?'y':'x',p=coord(b,axis),n=size(b,axis),cross=coord(b,perp),crossEnd=cross+size(b,perp);const row=others.filter(o=>Math.min(crossEnd,coord(o,perp)+size(o,perp))>Math.max(cross,coord(o,perp))).sort((a,c)=>coord(a,axis)-coord(c,axis));const left=row.filter(o=>coord(o,axis)+size(o,axis)<=p+.025).at(-1),right=row.find(o=>coord(o,axis)>=p+n-.025);let out=[];const add=(v,a,c)=>out.push({v,kind:'spacing',neighbors:[a,c]});
 if(left&&right){const l=coord(left,axis)+size(left,axis),r=coord(right,axis);if(r-l>=n)add((l+r-n)/2,left,right)}
 // Repeat an existing gap when positioning before or after a pair.
 for(let i=1;i<row.length;i++){const a=row[i-1],c=row[i],end=coord(a,axis)+size(a,axis),start=coord(c,axis),gap=start-end;if(gap<0)continue;add(coord(c,axis)+size(c,axis)+gap,a,c);add(coord(a,axis)-n-gap,a,c)}
 return out;
}
const priority={object:0,center:1,margin:2,spacing:3,grid:4};
function candidates(b,axis,others,g,allowSpacing=true){const values=anchors(b,axis),out=[];for(const t of targets(axis,b,others,g)){for(let i=0;i<3;i++){// Page center aligns centers; printable margins align outer edges.
 if(t.kind==='center'&&i!==1||t.kind==='margin'&&i===1)continue;
 out.push({...t,delta:t.v-values[i],anchor:i});}}
 if(allowSpacing)for(const t of gaps(b,axis,others))out.push({...t,delta:t.v-values[0],anchor:0});return out;
}
function best(candidates,scale,tolerance=prefs.tolerance){return candidates.filter(t=>Math.abs(t.delta)*scale<=tolerance).sort((a,b)=>Math.abs(a.delta)-Math.abs(b.delta)||priority[a.kind]-priority[b.kind])[0]}
function adjust(d,dx,dy,event){if(!prefs.snap||event.altKey)return {dx,dy};const g=geometry(),other=otherBoxes(d,g),h=d.handle,b=d.b;
 if(!h){const original=union(d.original.map(o=>visibleBox(o,g)))||b;let proposed=boxAt(original,dx,dy);let x=best(candidates(proposed,'x',other,g),g.sw);if(x)dx+=x.delta;proposed=boxAt(original,dx,dy);let y=best(candidates(proposed,'y',other,g),g.sh);if(y)dy+=y.delta;return {dx,dy}}
 // Side handles move one edge; corner handles retain proportional scaling.
 const [a,c]=h,corner=a!==.5&&c!==.5,ax=a!==.5,ay=c!==.5,ex=b.x+a*b.w,ey=b.y+c*b.h;
 let sx=ax?Math.max(.08,1+(a===0?-dx:dx)/b.w):1,sy=ay?Math.max(.08,1+(c===0?-dy:dy)/b.h):1;
 if(corner){const wx=b.w*g.sw,hy=b.h*g.sh,k=Math.max(.08,(sx*wx*wx+sy*hy*hy)/(wx*wx+hy*hy));sx=sy=k}
 const proposal={x:b.x+(a===0?b.w*(1-sx):0),y:b.y+(c===0?b.h*(1-sy):0),w:b.w*sx,h:b.h*sy};
 const choices=[];for(const [axis,on,side,scale] of [['x',ax,a,g.sw],['y',ay,c,g.sh]]){if(!on)continue;const v=coord(proposal,axis)+side*size(proposal,axis),old=size(b,axis),anchor=side===0?-1:1;
 const list=targets(axis,proposal,other,g).filter(t=>t.kind!=='center').map(t=>({...t,delta:t.v-v}));if(prefs.objects)for(const o of other)list.push({kind:'object',delta:anchor*(size(o,axis)-size(proposal,axis))});const match=best(list,scale);if(match)choices.push({axis,match,pixels:Math.abs(match.delta)*scale,k:(size(proposal,axis)+anchor*match.delta)/old})}
 if(corner){const chosen=choices.sort((a,b)=>a.pixels-b.pixels)[0];if(chosen&&chosen.k>=.08){dx=(a===0?-1:1)*b.w*(chosen.k-1);dy=(c===0?-1:1)*b.h*(chosen.k-1)}}else for(const q of choices)if(q.k>=.08){if(q.axis==='x')dx=(a===0?-1:1)*b.w*(q.k-1);else dy=(c===0?-1:1)*b.h*(q.k-1)}
 return {dx,dy};
}
function observe(d,event){marks=[];measurements=[];if(!prefs.smart||event.altKey)return;const g=geometry(),other=otherBoxes(d,g),moving=state.objects.filter(o=>d.original.some(old=>old.id===o.id)),b=union(moving.map(o=>visibleBox(o,g)));if(!b)return;
 for(const [axis,scale] of [['x',g.sw],['y',g.sh]]){const list=candidates(b,axis,other,g,!d.handle);const aligned=list.filter(t=>Math.abs(t.delta)*scale<=1.5);const seen=new Set();for(const t of aligned.sort((a,b)=>priority[a.kind]-priority[b.kind])){const hash=Math.round(t.v*scale);if(seen.has(hash))continue;seen.add(hash);if(t.kind==='spacing'){measurements.push({axis,kind:'gap',b,neighbors:t.neighbors});continue}if(t.kind!=='grid')marks.push({axis,v:t.v,kind:t.kind});if(seen.size>=6)break}
 if(d.handle&&prefs.objects){for(const o of other){if(Math.abs(size(b,axis)-size(o,axis))*scale<=1.5){measurements.push({axis,kind:'size',b,other:o});break}}}
 }
}
function clear(){marks=[];measurements=[]}
function overlay(c,w,h){if(!state)return;c.save();const g=geometry();c.setTransform(canvas.width/w,0,0,canvas.height/h,0,0);const line=(x1,y1,x2,y2)=>{c.beginPath();c.moveTo(x1,y1);c.lineTo(x2,y2);c.stroke()};
 if(prefs.grid){const step=prefs.step*base;c.lineWidth=.65/zoom;c.setLineDash([]);for(let x=step;x<w;x+=step){c.strokeStyle=Math.round(x/step)%4===0?'#42596e65':'#42596e32';line(x,0,x,h)}for(let y=step;y<h;y+=step){c.strokeStyle=Math.round(y/step)%4===0?'#42596e65':'#42596e32';line(0,y,w,y)}}
 if(prefs.rulers){const step=base/4,band=13/zoom;c.fillStyle='#1b2939e8';c.fillRect(0,0,w,band);c.fillRect(0,0,band,h);c.strokeStyle='#fff';c.fillStyle='#fff';c.lineWidth=.7/zoom;c.font=`${9/zoom}px sans-serif`;c.textBaseline='top';for(let i=1;i*step<w;i++){const x=i*step;line(x,band,x,band-(i%4===0?8:4)/zoom);if(i%4===0)c.fillText(String(i/4),x+2/zoom,0)}for(let i=1;i*step<h;i++){const y=i*step;line(band,y,band-(i%4===0?8:4)/zoom,y);if(i%4===0)c.fillText(String(i/4),1/zoom,y+1/zoom)}}
 if(drag&&prefs.smart){for(const t of marks){c.setLineDash([]);c.lineWidth=3/zoom;c.strokeStyle='#fff';if(t.axis==='x')line(t.v*w,0,t.v*w,h);else line(0,t.v*h,w,t.v*h);c.strokeStyle=t.kind==='center'?'#08a9d3':t.kind==='margin'?'#00a46c':'#e32f8b';c.lineWidth=1.4/zoom;if(t.kind==='margin')c.setLineDash([4/zoom,3/zoom]);if(t.axis==='x')line(t.v*w,0,t.v*w,h);else line(0,t.v*h,w,t.v*h)}c.setLineDash([]);
 const dimension=(axis,start,end,cross,label)=>{const f=axis==='x'?w:h,p=axis==='x'?h:w,a=start*f,b=end*f,y=Math.max(10/zoom,Math.min(p-10/zoom,cross*p));c.strokeStyle='#7e2cdc';c.lineWidth=1.5/zoom;if(axis==='x'){line(a,y,b,y);line(a,y-4/zoom,a,y+4/zoom);line(b,y-4/zoom,b,y+4/zoom)}else{line(y,a,y,b);line(y-4/zoom,a,y+4/zoom,a);line(y-4/zoom,b,y+4/zoom,b)}c.font=`${10/zoom}px sans-serif`;const tw=c.measureText(label).width,tx=axis==='x'?(a+b-tw)/2:y+4/zoom,ty=axis==='x'?y-15/zoom:(a+b)/2-6/zoom;c.fillStyle='#59209e';c.fillRect(tx-2/zoom,ty-1/zoom,tw+4/zoom,13/zoom);c.fillStyle='white';c.textBaseline='top';c.fillText(label,tx,ty)};
 for(const t of measurements){const axis=t.axis,perp=axis==='x'?'y':'x',dim=axis==='x'?w:h,units=v=>`${(v*dim/base).toFixed(2)} in`;if(t.kind==='size'){const p=coord(t.b,axis),n=size(t.b,axis);dimension(axis,p,p+n,coord(t.b,perp),units(n));continue}const row=[...t.neighbors,t.b].sort((a,b)=>coord(a,axis)-coord(b,axis));for(let i=1;i<row.length;i++){const a=coord(row[i-1],axis)+size(row[i-1],axis),b=coord(row[i],axis);if(b>=a)dimension(axis,a,b,coord(t.b,perp)+size(t.b,perp)/2,units(b-a))}}
 }c.restore();
}
function save(){try{localStorage.setItem(key,JSON.stringify(prefs))}catch{}clear();syncControls();draw()}
const panel=document.createElement('details');panel.id='precisionPanel';panel.hidden=true;panel.innerHTML=`<summary>Guides &amp; snapping</summary><p class="hint">Pink: object alignment. Blue: card center. Green: margins. Purple: measurements. Guides never print or export.</p><div class="precision-options"></div><p class="hint">Hold Alt while dragging to temporarily disable guides and snapping. Corner resizing remains proportional. Locked and hidden objects are treated separately: hidden objects are excluded; visible locked objects can be alignment targets.</p>`;$('panelbody').append(panel);
const controls=new Map(),options=panel.querySelector('.precision-options');
function check(k,label){const l=document.createElement('label');l.className='precision-check';const input=document.createElement('input');input.type='checkbox';input.id='precision-'+k;input.checked=prefs[k];l.append(input,document.createTextNode(label));options.append(l);controls.set(k,input);input.onchange=()=>{prefs[k]=input.checked;save()}}
function num(k,label,min,max,step){const l=document.createElement('label');l.textContent=label;const input=document.createElement('input');input.type='number';input.min=min;input.max=max;input.step=step;input.value=prefs[k];l.append(input);options.append(l);controls.set(k,input);input.onchange=()=>{prefs[k]=Math.max(min,Math.min(max,Number(input.value)||defaults[k]));save()}}
check('smart','Show smart alignment guides');check('snap','Snap in place');check('objects','Object edges and centers');check('center','Card center');check('margins','Card edges and printable margins');check('spacing','Equal spacing and matching dimensions');check('grid','Show grid');check('snapGrid','Snap to grid');num('step','Grid spacing (inches)',.0625,2,.0625);num('tolerance','Snap sensitivity (screen pixels)',2,20,1);check('rulers','Show inch rulers');
const open=document.createElement('button');open.type='button';open.dataset.target='precisionPanel';open.title='Guides & snapping';open.textContent='⌖ Guides & snapping';open.setAttribute('aria-label','Guides and snapping');open.onclick=()=>showFly('precisionPanel','Guides & snapping');$('rightRail').append(open);
const footer=$('actionFooter').querySelector('nav');const quick={};for(const [k,label,icon] of [['snap','Snap','⌖'],['grid','Grid','▦']]){const b=document.createElement('button');b.type='button';b.id='precisionQuick-'+k;b.textContent=icon+' '+label;b.title=k==='snap'?'Toggle snapping in place':'Show or hide the editing grid';b.onclick=()=>{prefs[k]=!prefs[k];save()};footer.insertBefore(b,$('fit'));quick[k]=b;}
function syncControls(){for(const [k,input] of controls){if(input.type==='checkbox')input.checked=prefs[k];else input.value=prefs[k]}for(const [k,b] of Object.entries(quick))b.setAttribute('aria-pressed',String(prefs[k]));}
window.precisionGuides={adjust,observe,clear,overlay,preferences:()=>({...prefs}),active:()=>({marks:[...marks],measurements:[...measurements]})};syncControls();draw();
})();
