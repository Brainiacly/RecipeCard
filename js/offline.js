/* Installable app and application-level menu. No project contents are cached by the worker. */
(()=>{
 const $id=id=>document.getElementById(id), host=document.querySelector('.file-actions')||document.querySelector('header nav');
 if(!host)return;
 const menu=document.createElement('details');menu.className='app-menu';menu.innerHTML='<summary aria-label="Application menu">☰ Menu <span aria-hidden="true">▾</span></summary><div class="app-menu-body"></div>';host.append(menu);
 const body=menu.querySelector('.app-menu-body'), summary=menu.querySelector('summary');
 const close=()=>{menu.open=false};
 function move(el){if(!el)return;body.append(el);el.addEventListener('click',close)}
 const button=(label,fn)=>{const b=document.createElement('button');b.type='button';b.textContent=label;b.addEventListener('click',()=>{close();fn()});body.append(b);return b};
 move($id('samplesMenu'));move(document.querySelector('.gallery-link'));
 const tools=document.querySelector('.v12-more-body');if(tools){for(const b of [...tools.querySelectorAll('button')])if(/^(Interface preferences|Help & shortcuts)/.test(b.textContent.trim()))move(b)}
 const install=button('Install app',installApp), update=button('Apply available update',applyUpdate);update.hidden=true;
 const status=document.createElement('small');status.setAttribute('role','status');body.append(status);body.append(document.createElement('hr'));move($id('darkToggle'));move($id('aboutButton'));
 function position(){menu.style.setProperty('--app-menu-top',Math.ceil(summary.getBoundingClientRect().bottom+6)+'px')}
 menu.addEventListener('toggle',()=>{if(menu.open)position()});window.addEventListener('resize',position);document.addEventListener('pointerdown',e=>{if(menu.open&&!menu.contains(e.target))close()});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.open){close();summary.focus()}});
 let promptEvent=null,registration=null,waiting=null,activating=false;
 const standalone=()=>matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
 function sync(){status.textContent=(navigator.onLine?'Online':'Offline')+' · '+(standalone()?'Installed':registration?.active?'App cache available':'Offline cache not ready');install.textContent=standalone()?'Installation information':'Install app';update.hidden=!waiting}
 function notice(title,text){const d=document.createElement('dialog');d.className='app-install-dialog';const h=document.createElement('h2');h.textContent=title;const p=document.createElement('p');p.textContent=text;const b=document.createElement('button');b.textContent='Close';b.onclick=()=>d.close();d.append(h,p,b);document.body.append(d);d.addEventListener('close',()=>d.remove(),{once:true});d.showModal()}
 async function installApp(){if(standalone()){notice('Recipe Card Studio is installed','Save REC backups before removing the app or clearing browser data. Your recipes are stored locally.');return}if(promptEvent){const ev=promptEvent;promptEvent=null;try{await ev.prompt();await ev.userChoice}catch{}sync();return}notice('Install Recipe Card Studio',/iPhone|iPad|iPod/.test(navigator.userAgent)?'In Safari, use Share → Add to Home Screen. Open the new icon to use the app.':'Use your browser’s Install app or Add to Home Screen command. On macOS Safari, use File → Add to Dock. Installation requires a supported browser and HTTPS (or localhost).')}
 window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();promptEvent=e;sync()});window.addEventListener('appinstalled',()=>{promptEvent=null;sync()});window.addEventListener('online',sync);window.addEventListener('offline',sync);
 function available(worker){waiting=worker;sync()}
 function applyUpdate(){if(!waiting)return;if(!confirm('Save a REC backup before applying this update. The app will reload. Continue?'))return;try{if(typeof saveLocal==='function')saveLocal()}catch{}activating=true;waiting.postMessage({type:'ACTIVATE_UPDATE'})}
 if('serviceWorker' in navigator&&(location.protocol==='https:'||['localhost','127.0.0.1'].includes(location.hostname))){navigator.serviceWorker.addEventListener('controllerchange',()=>{if(activating)location.reload();else sync()});navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'}).then(r=>{registration=r;if(r.waiting)available(r.waiting);r.addEventListener('updatefound',()=>{const w=r.installing;if(w)w.addEventListener('statechange',()=>{if(w.state==='installed'&&navigator.serviceWorker.controller)available(w);sync()})});sync()}).catch(e=>{console.warn('Offline support unavailable:',e.message);sync()});navigator.serviceWorker.ready.then(sync)}
 if(window.launchQueue&&$id('file'))window.launchQueue.setConsumer(async params=>{for(const handle of params.files||[]){try{const f=await handle.getFile();if(!/\.rec$/i.test(f.name))continue;if(!confirm('Open '+f.name+' and replace the current card? Save a REC backup first if needed.'))continue;const transfer=new DataTransfer();transfer.items.add(f);const input=$id('file');input.files=transfer.files;input.dispatchEvent(new Event('change',{bubbles:true}));break}catch(e){notice('Could not open project',e.message)}}});
 sync();
})();
