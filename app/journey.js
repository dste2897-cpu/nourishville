/* The gym journey's rules, with no screen code (tests/journey.test.js). See ../ECONOMY.md.
   One small record holds everything: energy, bricks, what is built, and what has been credited. Habits only ever add Energy, up to a
   sensible day or week, so doing more never pays more, and undoing or fixing an entry never takes anything back.
     v: 1  g gym  t [five tiers]  br bricks  up upgrades ever  bo set bonuses  en energy  at last refill (ms)  got {day or week: credited}
     sp spins  sh shields  hs next shield (ms)  dm {pillar:1 while damaged}  hit last raid seen  ev {id,p,c}  fx {half,dbl}  bx boosts kept  cd {card:n}  rd raids on */
const JNY=(()=>{
const C=typeof CORE!=='undefined'?CORE:require('./core.js'),HR=36e5,DAY=24*HR;
const PIL=['bench','bells','rack','sauna','build'],SPLIT=[.5,.7,.9,1.1,1.3,1.5],TIERS=6,COST1=2000,GROW=1.62,PLAN=200,MADE=1;
const STEP=[[1,30,1],[25,35,1],[50,40,1.2],[150,45,1.4],[300,50,1.6],[500,60,2]];
const OPENS=[[5,'Hold to repeat'],[10,'A daily treat'],[15,'The sticker book'],[25,'2x crew, and more room for Energy'],[50,'5x crew, and Energy refills faster'],[100,'10x crew, and Bricks pay double for good'],[150,'More Energy, refilled faster'],[200,'A fourth shield'],[300,'20x crew, and more Energy'],[350,'A fifth shield'],[500,'The biggest Energy tank, and a gift of 100 Energy']];
const step=r=>STEP.filter(x=>r>=x[0]).at(-1),cap=r=>step(r)[1],rate=r=>step(r)[2],shields=r=>r>=350?5:r>=200?4:3,mults=r=>[1,...[[25,2],[50,5],[100,10],[300,20]].filter(x=>r>=x[0]).map(x=>x[1])];
const full=j=>1+j.up+j.bo*3,rank=j=>Math.max(1,full(j)-Object.keys(j.dm||{}).length),boost=r=>1+r/500+(r>=100?1:0);
const weeks=g=>Math.min(4,1+.4*(g-1)),usual=r=>1.15*(PLAN+7*27+Math.min(cap(r)*2,24*rate(r))*7);
const base=g=>{const r=48*(g-1)+24;return 30*COST1*GROW**(g-1)/(weeks(g)*usual(r))/boost(r)};
const nice=n=>{const p=10**Math.max(1,Math.floor(Math.log10(Math.max(1,n)))-2);return Math.max(1,Math.round(n/p)*p)};
const cost=(g,t)=>nice(COST1*GROW**(g-1)*SPLIT[t]),pay=j=>base(j.g)*boost(full(j)),price=(j,i,now)=>j.dm?.[i]?nice(cost(j.g,Math.max(0,j.t[i]-1))*.25):j.t[i]>=TIERS?0:nice(cost(j.g,j.t[i])*(now<(j.fx?.half||0)?.5:1));
const fresh=now=>({v:1,g:1,t:[0,0,0,0,0],br:0,up:0,bo:0,en:60,at:now,s0:C.iso(new Date(now)),got:{},sp:0,sh:3,hs:0,dm:{},hit:0,ev:{},fx:{},bx:{},cd:{},rd:false,n:0});
/* what a day or a week of habits is worth. Any day of your plan can be moved within its week */
const dayE=o=>Math.min(4,o.meals.length)*3+Math.min(5,o.cups)+(o.chest?10:0),monday=d=>C.add(d,-((C.noon(d).getDay()+6)%7));
function habits(j,S,today,n){const out={};for(let i=0;i<14;i++){const d=C.add(today,-i);if(d<j.s0)break;const o=S[d];if(o)out[d]=dayE(o)}
 for(const m of new Set([monday(today),monday(C.add(today,-7))])){let k=0;for(let i=0;i<7;i++){const d=C.add(m,i);if(d>=j.s0&&d<=today&&(S[d]?.moved||0)>=10)k++}out['w'+m]=Math.round(PLAN*Math.min(1,k/Math.max(1,Math.min(7,n||3))))}return out}
/* refill, and credit any new habits. Returns the new record and what came in */
function sync(j,S,today,n,now){j=structuredClone(j);let add=0;const H=habits(j,S,today,n);for(const k in H){const was=j.got[k]||0;if(H[k]>was){add+=H[k]-was;j.got[k]=H[k]}}const old=C.add(today,-21);for(const k in j.got)if(k.replace('w','')<old)delete j.got[k];
 const r=full(j),h=Math.max(0,Math.min(48,(now-j.at)/HR)),room=Math.max(0,cap(r)-j.en),fill=Math.min(room,Math.floor(h*rate(r)));if(fill>0||room<1||h>=48){j.at=room<=fill?now:j.at+fill/rate(r)*HR;j.en+=fill}if(now<j.at)j.at=now;
 j.en+=add;const M=shields(r);if(j.sh<M){if(!j.hs)j.hs=now+12*HR;while(j.sh<M&&now>=j.hs){j.sh++;j.hs+=12*HR}}if(j.sh>=M)j.hs=0;
 const e=event(now);if(j.ev?.id!==e.id)j.ev={id:e.id,p:0,c:0};return{j,add,fill}}
/* ---- three days on, one day off, the same for everyone */
const EP=Date.UTC(2026,0,5),LAD=(()=>{const n=35,w=Array.from({length:n},(_,i)=>(1+i/n)*(i%5===4?2.6:1)),k=230/w.reduce((a,b)=>a+b);let s=0;return w.map(x=>(s+=Math.max(1,Math.round(x*k))))})();
const SPIKE=[{en:5},{pk:1},{bx:'half'},{en:8},{bx:'dbl'},{pk:1},{en:12,pk:1}];
function event(now){const i=Math.floor((now-EP)/(4*DAY)),a=EP+i*4*DAY;return{id:i,on:now<a+3*DAY,end:a+3*DAY,next:a+4*DAY}}
const prize=i=>i%5===4?SPIKE[(i-4)/5]:i%2?{en:1}:{br:4};
/* ---- sending the crew. The load is luck, the odds are shown, and the average is always 1. Calm mode always brings a full load */
const LOAD=[[50,.4,'A small load'],[30,1,'A full load'],[15,2,'A big load'],[5,4,'A golden load']],RUN=5;
const WHEEL=[[35,{en:3},'3 Energy'],[30,{br:12},'A pile of Bricks'],[20,{en:8},'8 Energy'],[10,{pk:1},'A sticker'],[5,{en:20},'20 Energy']],CARDS=[['coach',20],['lifter',20],['swimmer',15],['gardener',15],['explorer',10],['bell',8],['tub',6],['cup',4],['gold',2]];
const pick=(L,r)=>{let x=r*L.reduce((s,q)=>s+q[0],0);for(const q of L)if((x-=q[0])<0)return q;return L.at(-1)};
function give(j,p,log,rnd){if(p.en){j.en+=p.en;log.en=(log.en||0)+p.en}if(p.br){const b=Math.round(p.br*pay(j));j.br+=b;log.br=(log.br||0)+b}if(p.bx){j.bx[p.bx]=(j.bx[p.bx]||0)+1;(log.bx??=[]).push(p.bx)}for(let i=0;i<(p.pk||0);i++){const c=pick(CARDS.map(x=>[x[1],x[0]]),rnd())[1];if(j.cd[c]){j.en+=2;log.dup=(log.dup||0)+1}j.cd[c]=(j.cd[c]||0)+1;(log.cd??=[]).push(c)}}
function crew(j,m,now,rnd=Math.random,calm=false){if(!mults(full(j)).includes(m))m=1;const e=Math.min(j.en,RUN*m);if(e<1)return null;j=structuredClone(j);const q=calm?LOAD[1]:pick(LOAD,rnd()),b=Math.max(1,Math.round(e*q[1]*pay(j)*(now<(j.fx?.dbl||0)?2:1)));j.en-=e;j.br+=b;j.n++;const won={};let steps=0;const E=event(now);
 if(E.on){if(j.ev.id!==E.id)j.ev={id:E.id,p:0,c:0};j.ev.p+=e;while(j.ev.c<LAD.length&&j.ev.p>=LAD[j.ev.c]){give(j,prize(j.ev.c),won,rnd);j.ev.c++;steps++}}return{j,b,e,load:q[2],k:LOAD.indexOf(q),won,steps}}
/* ---- building. The fifth pillar to reach a tier finishes a matching row */
function build(j,i,now){const c=price(j,i,now);if(!c||j.br<c)return null;j=structuredClone(j);j.br-=c;if(j.dm[i]){delete j.dm[i];return{j,c,fixed:true}}const was=full(j);j.t[i]++;j.up++;const set=j.t.every(t=>t>=j.t[i]);if(set){j.bo++;j.sp++}const done=j.t.every(t=>t>=TIERS),won={};if(done){j.en+=50;won.en=50}const r=full(j),open=OPENS.filter(o=>o[0]>was&&o[0]<=r);for(let k=500;k<=r;k+=100)if(k>was){j.en+=100;won.en=(won.en||0)+100}return{j,c,set,done,open,won}}
const next=j=>{if(!j.t.every(t=>t>=TIERS)||j.g>=MADE)return null;j=structuredClone(j);j.g++;j.t=[0,0,0,0,0];j.dm={};return j};
function spin(j,rnd=Math.random,calm=false){if(j.sp<1)return null;j=structuredClone(j);j.sp--;const q=calm?WHEEL[2]:pick(WHEEL,rnd()),won={};give(j,q[1],won,rnd);return{j,won,n:q[2]}}
const use=(j,k,now)=>{if(!j.bx[k])return null;j=structuredClone(j);j.bx[k]--;j.fx[k]=Math.max(now,j.fx[k]||0)+(k==='half'?15:10)*6e4;return j};
const treat=(j,today)=>{if(full(j)<10||j.tr===today)return null;j=structuredClone(j);const won={};j.tr=today;give(j,{en:3,br:6},won);return{j,won}};
/* ---- friends who both turned raids on. A shield stops damage. A heist takes a tenth of what is unspent, and never more than a small amount */
function hits(j,L){j=structuredClone(j);const out=[];for(const h of[...L].sort((a,b)=>a.id-b.id)){if(h.id<=j.hit)continue;j.hit=h.id;if(!j.rd)continue;if(h.k==='heist'){const b=Math.min(Math.floor(j.br*.1),Math.round(25*pay(j)));j.br-=b;out.push({...h,b})}else if(j.sh>0){j.sh--;out.push({...h,ok:true})}else{const C2=j.t.map((t,i)=>[t,i]).filter(x=>x[0]>0&&!j.dm[x[1]]).sort((a,b)=>b[0]-a[0]);if(C2.length){j.dm[C2[0][1]]=1;out.push({...h,i:C2[0][1]})}else out.push({...h,ok:true})}}return{j,out}}
const loot=(j,k,ok)=>{j=structuredClone(j);const b=Math.round((k==='heist'?12:ok?4:10)*pay(j));j.br+=b;return{j,b}};
/* a gym left alone gets dusty. It is only a look, and one healthy habit cleans it */
const dusty=(S,today,s0,off)=>{if(off)return false;let l=s0;for(const d in S)if(S[d].active&&d<=today&&d>l)l=d;return C.gap(l,today)>=3};
const won=j=>j.t.reduce((a,b)=>a+b,0);
return{PIL,TIERS,PLAN,MADE,RUN,OPENS,LOAD,WHEEL,LAD,CARDS,cap,rate,shields,mults,rank,full,boost,base,pay,cost,price,fresh,habits,sync,event,prize,crew,build,next,spin,use,treat,hits,loot,dusty,built:won,step}})();
if(typeof module!=='undefined')module.exports=JNY;
