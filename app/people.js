/* ---------- Real people, only on our own server (window.ONLINE). You are hidden until you choose to be seen ---------- */
const LVP=window.ONLINE&&(()=>{
let list=[],busy=false,soon=0,sent='',shown='';const hid=new Set(own.LS.get('hid')||[]);
const seen=()=>!!own.P?.set.seen&&own.P.set.done&&!own.example;
function state(){const b={show:seen()&&!plain9()};if(!b.show)return b;const inR=!food?.on&&GY.SPOTS[at],sit=S.me?.sit;Object.assign(b,{name:own.P.set.name,look:S.me.look,pets:own.P.mine,st:FR.stat()});
 if(inR)Object.assign(b,{place:at,room:GY.srv,spot:sit?sit.spot:GY.seat,act:sit?GY.kindNow():'',on:!!ses&&!ses.paused&&!(GY.rest>Date.now())});
 else{const w=food?.where?.()||{};Object.assign(b,{place:'town',x:w.x||0,z:w.z||0,act:w.run||'',on:!!w.run})}return b}
async function ping(){clearTimeout(soon);soon=setTimeout(ping,document.hidden||ONLINE.out?15000:4000);if(busy||ONLINE.out||document.hidden||!own.P)return;busy=true;try{const b=state(),j=await ONLINE.call('here',b,8000);list=j.people.filter(p=>!hid.has(p.id));
 if(j.clash&&!S.me?.sit&&GY.seat>=0&&!food?.on){GY.seat=-1;say('Someone just took that spot. Pick another.');draw()}
 for(const n of j.waves){const m=`${n} waved at you!`;food?.on?food.note(m):say(m)}food?.others?.(list);if(cur&&GY.SPOTS[at]){people();if(view==='who'&&who?.real&&!list.some(p=>p.id===who.real.id)){say(`${who.name} just left.`);draw('room')}const k=at+GY.srv+LVP.in(at,GY.srv).map(p=>p.id+p.spot);if(k!==shown){shown=k;if(view==='room'&&['spot','start'].includes(GY.step))draw()}}}catch(e){list=[];food?.others?.(list)}finally{busy=false}}
const now=()=>{clearTimeout(soon);soon=setTimeout(ping,250)};setTimeout(ping,1500);document.addEventListener('visibilitychange',()=>{if(!document.hidden)now()});
/* walking and choosing a spot should reach others quickly */
setInterval(()=>{if(document.hidden||!own.P)return;const b=state(),k=[b.show,b.place,b.room,b.spot,b.act,b.on]+'';if(k!==sent){sent=k;now()}},500);
return{get list(){return list},seen,now,in:(id,r)=>list.filter(p=>p.place===id&&(r==null||p.room===r)&&(id==='town'||p.spot>=0)),
 async wave(to,name){try{await ONLINE.call('wave',{to});return name?`You waved at ${name}.`:''}catch(e){return e.message}},
 hide(p,tellUs){hid.add(p.id);own.LS.set('hid',[...hid]);list=list.filter(q=>q.id!==p.id);food?.others?.(list);if(tellUs)ONLINE.call('report',{id:p.id}).catch(()=>{})}}})();
