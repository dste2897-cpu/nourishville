/* ---------- Reminders on the person's own phone (Web Push). Works only on the app's own server, after they say yes ---------- */
const PH9=(()=>{let sub=null,ready=false;const ok=()=>!!window.ONLINE&&!own.example&&location.protocol.startsWith('http'),ios=/iPhone|iPad|iPod/.test(navigator.userAgent)||navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1,alone=()=>matchMedia('(display-mode: standalone)').matches||navigator.standalone===true,can=()=>'serviceWorker'in navigator&&'PushManager'in window&&'Notification'in window;
const b64=s=>Uint8Array.from(atob(s.replace(/-/g,'+').replace(/_/g,'/')+'==='.slice((s.length+3)%4)),c=>c.charCodeAt(0)),tz=()=>Intl.DateTimeFormat().resolvedOptions().timeZone||'';
const send=op=>ONLINE.call('push',{op,sub:sub?.toJSON?.()||null,tz:tz()});
const p={get on(){return!!sub},state(){return!ok()?'page':!can()?ios&&!alone()?'home':'none':Notification.permission==='denied'?'no':sub?'on':'off'},
async start(){if(await Notification.requestPermission()!=='granted')throw Error('Reminders need your permission.');const r=await navigator.serviceWorker.register('/sw.js');await navigator.serviceWorker.ready;const{key}=await ONLINE.call('push',{op:'key'});sub=await r.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:b64(key)});try{await send('on')}catch(e){await sub.unsubscribe().catch(()=>{});sub=null;throw e}},
async stop(){const s=sub;try{await send('off')}catch(e){}sub=null;await s?.unsubscribe().catch(()=>{})},async test(){return(await send('test')).message},sync(){if(sub)send('on').catch(()=>{})}};
if(ok()&&can())navigator.serviceWorker.getRegistration('/').then(async r=>{sub=await r?.pushManager.getSubscription()||null;ready=true;p.sync()}).catch(()=>{});
if(ok())ONLINE.bye=()=>sub?p.stop():0;/* signing out stops this phone's reminders */
return p})();
