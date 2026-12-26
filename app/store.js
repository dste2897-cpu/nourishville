/* Where the log is kept. One record per day plus one called "profile", each {items:{id:{...,u}}}; u is when it was last changed.
   Everything is kept on this device at once, and in the person's own private space on their Claude account when that is there,
   so a Mac and a phone show the same town. Each item is sent alone, so two devices never wipe each other's work. */
function makeStore(changed){
const KEY='nourishville-v2',docs={},remote={},flying={},wait={};let uid=null,col=null,status='opening',problem='',timer;
const okLocal=(()=>{try{localStorage.setItem(KEY+'-t','1');localStorage.removeItem(KEY+'-t');return true}catch(e){return false}})();
const read=()=>{try{return JSON.parse(localStorage.getItem(KEY)||'null')}catch(e){return null}};
/* photos are only thumbnails; on the device just the last two weeks of them are kept, the rest come from the account */
function keep(){if(!okLocal)return;/* never put an empty log where one might still turn up */if(!Object.values(docs).some(d=>Object.keys(d.items||{}).length)&&!read())return;const cut=CORE.add(CORE.iso(new Date()),-14),lite={};for(const k in docs){lite[k]=k==='profile'||k>=cut||!col?docs[k]:{...docs[k],items:Object.fromEntries(Object.entries(docs[k].items).map(([i,x])=>[i,x.th?{...x,th:undefined}:x]))}}
 const put=d=>localStorage.setItem(KEY,JSON.stringify({uid,docs:d}));
 try{put(lite);if(problem==='full'&&!col)problem=''}catch(e){/* out of room: the words matter more than the little photos */try{put(Object.fromEntries(Object.entries(lite).map(([k,d])=>[k,{...d,items:Object.fromEntries(Object.entries(d.items).map(([i,x])=>[i,x.th?{...x,th:undefined}:x]))}])));if(problem==='full'&&!col)problem=''}catch(e2){if(!col)problem='full'}}}
/* another tab on this device */
if(okLocal)addEventListener('storage',e=>{if(e.key!==KEY||!e.newValue)return;try{const j=JSON.parse(e.newValue);if((j.uid||null)===uid||!j.uid){for(const k in j.docs)docs[k]=mix(docs[k],j.docs[k]);changed()}}catch(x){}});
/* always a fresh copy: what the account sends is frozen, and must never be the same object we edit */
const mix=(a,b)=>{const j=CORE.merge(a,b),m={...j,items:{...j.items}};for(const i in m.items){const o=a?.items[i],n=m.items[i];if(n.th===undefined&&o?.th&&!n.del)m.items[i]={...n,th:o.th}}return m};
const first=read();if(first)for(const k in first.docs||{})docs[k]=first.docs[k];
const dirty=k=>{const r=remote[k]?.items||{},o={};for(const[i,x]of Object.entries(docs[k]?.items||{}))if(!r[i]||(x.u||0)>(r[i].u||0))o[i]=JSON.parse(JSON.stringify(x));return o};
async function push(k,again=0){if(!col||flying[k])return;const o=dirty(k);if(!Object.keys(o).length)return;flying[k]=true;
 try{const ref=col.doc(k==='profile'?k:'day-'+k);if(remote[k])await ref.update({items:o});else{const s=await ref.get();if(s.exists){const d=s.data();remote[k]={items:{...d.items}};docs[k]=mix(docs[k],{d:k,items:d.items});await ref.update({items:dirty(k)})}else await ref.set({d:k,items:o})}
  remote[k]={items:{...(remote[k]?.items||{}),...o}};if(problem!=='full')problem='';flying[k]=false;tell();if(Object.keys(dirty(k)).length)push(k)}
 catch(e){flying[k]=false;if(e?.code==='quota_exceeded')problem='full';else if(['revoked','not_granted','capability_disabled','capability_removed'].includes(e?.code)||(e?.code==='invalid_argument'&&again>1)){col=null;status=okLocal?'device':'none';problem='lost'}else{problem='waiting';clearTimeout(wait[k]);wait[k]=setTimeout(()=>push(k,again+1),Math.min(60000,2500*2**again)*(1+Math.random()/3))}tell()}}
const soon=k=>{clearTimeout(wait[k]);wait[k]=setTimeout(()=>push(k),350)};
let told='';const tell=()=>{const t=status+problem+pend();if(t!==told){told=t;changed(true)}},pend=()=>col?Object.keys(docs).filter(k=>Object.keys(dirty(k)).length).length:0;
const api={docs,get status(){return status},get problem(){return problem},get pending(){return pend()},
 item:(k,i)=>docs[k]?.items[i],
 /* ops: [[record, id, value or null]]. Returns what is needed to undo it */
 write(ops){const back=[];for(const[k,i,v]of ops){const d=docs[k]??={d:k,items:{}},was=d.items[i],u=Math.max(Date.now(),(was?.u||0)+1);back.push([k,i,was&&!was.del?structuredClone(was):null]);d.items[i]=v?{...v,u}:{...(was||{}),th:undefined,del:true,u};if(!v)d.items[i]=JSON.parse(JSON.stringify(d.items[i]));if(v&&was?.del)d.items[i].del=false;soon(k)}keep();return back},
 wipe(){const ops=[];for(const k in docs)for(const i in docs[k].items)if(!docs[k].items[i].del)ops.push([k,i,null]);api.write(ops);for(const k in docs)for(const i in docs[k].items)docs[k].items[i]={del:true,u:docs[k].items[i].u};keep();
  /* the account copy is really deleted, then tombstones stop an old device bringing it back */
  if(col)for(const k in docs){clearTimeout(wait[k]);const x=docs[k];delete remote[k];col.doc(k==='profile'?k:'day-'+k).set(x).then(()=>{remote[k]=structuredClone(x);tell()}).catch(()=>soon(k))}},
 dump:()=>({app:'NourishVille',v:2,saved:new Date().toISOString(),docs}),
 load(j){if(j?.app!=='NourishVille'||j.v!==2||typeof j.docs!=='object')throw Error("That isn't a NourishVille backup.");let n=0;for(const k in j.docs){if(k!=='profile'&&!/^\d{4}-\d\d-\d\d$/.test(k))continue;const it=j.docs[k]?.items;if(!it||typeof it!=='object')continue;docs[k]??={d:k,items:{}};/* settings come from the backup, above all the foods to avoid */if(k==='profile'&&it.set)for(const i in docs[k].items)if(i.startsWith('set-')&&!it[i])docs[k].items[i]={del:true,u:Math.max(Date.now(),(docs[k].items[i].u||0)+1)};for(const i in it){if(!/^[\w:.-]{1,80}$/.test(i)||typeof it[i]!=='object'||!it[i]||it[i].del)continue;const cur=docs[k].items[i];if(!/^set(-|$)/.test(i)&&cur&&!cur.del&&(cur.u||0)>=(it[i].u||0))continue;docs[k].items[i]={...it[i],del:false,u:Math.max(Date.now(),(cur?.u||0)+1)};n++}soon(k)}keep();return n},
 retry(){for(const k in docs)push(k)}};
api.ready=new Promise(done=>{const fin=()=>{clearTimeout(timer);done();keep();tell()};
 /* a slow or missing account must not keep anyone out of their own log */
 timer=setTimeout(()=>{if(status==='opening')status=okLocal?'device':'none';fin()},first?.docs?.profile?900:9000);
 (async()=>{let db=null,id=null;try{const[a,b]=await Promise.all([window.claude?.use?.('db'),window.claude?.use?.('user')]);db=a;id=await b?.id()}catch(e){}
  if(!db||!id){status=okLocal?'device':'none';fin();return}
  if(first?.uid&&first.uid!==id)for(const k in docs)delete docs[k]; /* someone else's log on a shared computer */
  uid=id;col=db.collection('data/users/'+id);let heard=false;
  col.onSnapshot(s=>{for(const x of s.docs){const k=x.id==='profile'?'profile':x.id.startsWith('day-')?x.id.slice(4):null;if(!k)continue;const d=x.data();if(!d?.items)continue;if(!s.metadata.fromCache&&!x.metadata?.hasPendingWrites)remote[k]={items:d.items};docs[k]=mix(docs[k],{d:k,items:d.items})}
   if(!s.metadata.fromCache){status='account';if(!heard){heard=true;if(problem==='lost')problem='';for(const k in docs)soon(k)}fin()}changed()},
   e=>{col=null;status=okLocal?'device':'none';problem=e?.code==='revoked'||e?.code==='unavailable'?'lost':'';fin()})})()});
addEventListener('online',()=>api.retry());return api}
if(typeof module!=='undefined')module.exports=makeStore;
