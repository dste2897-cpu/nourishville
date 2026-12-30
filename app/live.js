/* Joins the game to its own server (nourish.py). It offers the game the same things a Claude page does: a place to keep the log, who you are, and the AI. */
const NV9=JSON.parse(document.querySelector('#nv').textContent);
/* no account yet. They can try it first, and everything stays on this device until they save it */
if(NV9.guest)(()=>{const K='nourishville-v2';let had=false,trying=true;try{had=!!localStorage.getItem(K);trying=!!localStorage.getItem('nv-guest')}catch(e){}
/* a member who was signed out has their own log here, so they sign in. It is never shown to a visitor */
if(/^#(reset|confirm)-/.test(location.hash)||had&&!trying){document.documentElement.style.visibility='hidden';location.replace('/door'+(had&&!trying?'':location.hash));throw Error('Going to the sign-in page')}
try{localStorage.setItem('nv-guest','1')}catch(e){}
window.GUEST9={invite:NV9.invite,async join(b){let r;try{r=await fetch('/api/signup',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(b)})}catch(e){throw Error("The app can't reach the internet right now.")}const j=await r.json().catch(()=>({}));if(!r.ok)throw Error(j.error||'Something went wrong. Try again.');try{localStorage.removeItem('nv-guest')}catch(e){}return j}}})();
else{window.ONLINE=(()=>{
const me=NV9,H=location.hash;try{localStorage.removeItem('nv-guest')}catch(e){}if(/^#(reset|confirm)-/.test(H)){location.replace('/door'+H)}
const err=(code,m)=>Object.assign(Error(m||code),{code});let out=false;
/* signed out, or someone else signed in here: nothing more is sent, and what was typed stays on this device until they sign in again */
const bar=()=>{if(out)return;out=true;const d=document.createElement('div');d.setAttribute('role','alert');d.style.cssText='position:fixed;left:12px;right:12px;bottom:12px;z-index:99;max-width:460px;margin:auto;padding:14px 18px;border-radius:18px;background:#fffaf0;color:#5a4025;border:3px solid #ffc93d;font:500 17px/1.4 Fredoka,system-ui,sans-serif;box-shadow:0 8px 24px #0004';d.innerHTML='You\'ve been signed out. Anything new is kept on this device until you sign in again. <a href="/door" style="color:#1f6b2a;font-weight:700;display:inline-block;padding:12px 0">Sign in</a>';document.body.append(d)};
async function call(path,b={},wait=20000){if(out)throw err('unavailable');let r;try{r=await fetch('/api/'+path,{method:'POST',headers:{'content-type':'application/json','x-nv-user':me.id},body:JSON.stringify(b),signal:AbortSignal.timeout(wait)})}catch(e){throw err('unavailable','The app can\'t reach the internet right now.')}
 const j=await r.json().catch(()=>({}));if(r.status===401){bar();throw err('unavailable')}if(!r.ok)throw err(j.code||(r.status===400?'invalid':'unavailable'),j.error||'Something went wrong. Try again.');return j}
/* ---- the log: whole records in memory, changes fetched every so often */
const docs={},subs=new Set;let rev=0,ready=false,pulling=null;
const idOf=k=>k==='profile'?k:'day-'+k,kOf=i=>i==='profile'?i:i.slice(4),snap=k=>({id:idOf(k),exists:!!docs[k],metadata:{hasPendingWrites:false},data:()=>docs[k]&&{d:k,items:{...docs[k]}}});
const pull=()=>pulling??=call('log',{since:rev}).then(j=>{rev=Math.max(rev,j.rev);for(const k in j.docs)docs[k]={...docs[k],...j.docs[k]};const first=!ready;ready=true;const ks=Object.keys(j.docs);if(first||ks.length)for(const f of subs)f({metadata:{fromCache:false},docs:(first?Object.keys(docs):ks).map(snap)})}).finally(()=>pulling=null);
let gap=0;(async function loop(){try{await pull();gap=0}catch(e){gap++}setTimeout(loop,out?6e5:!ready?Math.min(3e4,1500*2**gap):document.hidden?12e4:2e4)})();
document.addEventListener('visibilitychange',()=>{if(!document.hidden)pull().catch(()=>{})});
const put=async(k,items,replace)=>{await call('save',{doc:k,items,replace});const d=replace?{}:docs[k]||{};for(const i in items)if(!d[i]||(items[i].u||0)>=(d[i].u||0))d[i]=items[i];docs[k]=d};
const db={collection:()=>({onSnapshot(f){subs.add(f);if(ready)f({metadata:{fromCache:false},docs:Object.keys(docs).map(snap)});return()=>subs.delete(f)},doc:i=>{const k=kOf(i);return{get:async()=>{if(!ready)await pull();return snap(k)},update:o=>put(k,o.items),set:o=>put(k,o.items,true)}}})};
/* ---- the AI */
const b64=f=>new Promise((y,n)=>{const r=new FileReader;r.onload=()=>y(r.result.split(',')[1]);r.onerror=n;r.readAsDataURL(f)});
const sample={limits:async()=>({images:true}),json:async(p,o)=>(await call('meal',o.images?{photo:await b64(o.images[0])}:{text:o.typed},9e4)).meal};
return{me,call,get out(){return out},
 async coach(chat,care,tools,day){let r=await call('coach',{chat,care,day},9e4);while(r.calls){const results={};for(const c of r.calls){const t=tools.find(t=>t.name===c.name);results[c.id]=t?await t.execute(c.input):{refused:'No such tool'}}r=await call('coach_more',{turn:r.turn,results},9e4)}return r},
 async leave(path='logout',b){await window.ONLINE.bye?.();await call(path,b);out=true;location.replace('/door#bye')},
 use:async n=>({db,user:{id:async()=>me.id},sample:me.ai?sample:null})[n]??null}})();
window.claude={use:ONLINE.use}}
