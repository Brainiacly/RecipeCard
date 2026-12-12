/* IndexedDB recovery with localStorage fallback. Never includes temporary reference notes. */
(()=>{
'use strict';
const fallback=saveLocal;let db=null,ready=false,failed=false,timer=0,dirty=false,sequence=0;
const key='recipe-studio-v1', stampKey='recipe-v13-local-stamp';
window.recipeRecoveryReady=false;
function warn(){const el=$('status');if(el)el.textContent='Recovery storage unavailable. Save a REC backup.';}
function smallBackup(){try{const raw=JSON.stringify(state);if(raw.length>2*1024*1024)return false;localStorage.setItem(key,raw);localStorage.setItem(stampKey,String(Date.now()));localStorage.setItem('recipe-studio-v8','1');localStorage.setItem('recipe-studio-v98','1');return true}catch{return false}}
function flush(){clearTimeout(timer);if(!ready||!dirty)return Promise.resolve(false);if(failed||!db){dirty=false;fallback();return Promise.resolve(false)}dirty=false;smallBackup();const snapshot=clone(state),stamp=Date.now();return new Promise(resolve=>{try{const tx=db.transaction('draft','readwrite');tx.objectStore('draft').put({snapshot,stamp},'active');tx.oncomplete=()=>{resolve(true)};tx.onabort=tx.onerror=()=>{failed=true;fallback();warn();resolve(false)}}catch{failed=true;fallback();warn();resolve(false)}})}
window.recipeFlushRecovery=flush;
saveLocal=function(){sequence++;dirty=true;if(!ready)return;if(failed){dirty=false;fallback();return}clearTimeout(timer);timer=setTimeout(flush,150)};
function unavailable(){if(ready)return;ready=true;failed=true;window.recipeRecoveryReady=true;if(dirty)fallback()}
if(!globalThis.indexedDB){unavailable();return}
let open;try{open=indexedDB.open('recipe-card-studio-v13',1)}catch{unavailable();return}
open.onupgradeneeded=()=>{if(!open.result.objectStoreNames.contains('draft'))open.result.createObjectStore('draft')};open.onerror=unavailable;open.onblocked=unavailable;
open.onsuccess=()=>{if(failed){open.result.close();return}db=open.result;const request=db.transaction('draft','readonly').objectStore('draft').get('active');request.onsuccess=()=>{const v=request.result;let localStamp=0;try{localStamp=Number(localStorage.getItem(stampKey))||0}catch{};ready=true;window.recipeRecoveryReady=true;if(v&&valid(v.snapshot)&&v.stamp>=localStamp&&sequence===0&&!window.recipeV13ExplicitSample&&!hasLegacyContent(v.snapshot)){state=v.snapshot;selection=[];refresh()}else{dirty=true;flush()}};request.onerror=()=>{ready=true;window.recipeRecoveryReady=true;dirty=true;flush()};db.onversionchange=()=>{db.close();failed=true;warn()}};
if(window.recipeV13ExplicitSample){dirty=true;sequence++;smallBackup()}
window.addEventListener('pagehide',flush);document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')flush()});
})();
