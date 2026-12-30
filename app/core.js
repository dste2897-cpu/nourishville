/* The rules of the town, with no screen code, so they can be tested on their own (tests/core.test.js).
   Everything is worked out from what was logged:
     days    {'2026-12-26': {d, items:{id:item}}}   item.t is meal | water | move | rest | care | habit
     profile {name, set:{...}, led:{id:{w,c,at}}, ...}   led is everything ever bought, claimed or upgraded
   Nothing else is a score, so fixing or removing an entry always puts every total right. Removed items keep {del:true}
   so that two devices agree. */
const CORE=(()=>{
const pad=n=>String(n).padStart(2,'0'),iso=d=>`${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`;
const noon=d=>new Date(d+'T12:00'),add=(d,n)=>{const x=noon(d);x.setDate(x.getDate()+n);return iso(x)},gap=(a,b)=>Math.round((noon(b)-noon(a))/864e5);
const CAP={meals:4,move:60,cups:8,habit:0},COIN={meal:10,rest:30},XPS={meal:25,cup:5,rest:30,up:50,extra:5};
const GROUPS=['veg','fruit','protein','grain','fat','dairy','water','other'],FOOD=['veg','fruit','protein','grain','fat','dairy'];
/* the town level at which each outer place opens. Only healthy habits raise it */
const LAND={beach:1,hill:2,court:3,bike:4};
const TWN={center:'fillMove',falls:'fillWater',garden:'veg',market:'fruit',kitchen:'meals',cafe:'cooked',haven:'days'},STEP={center:100,falls:20,garden:8,market:8,kitchen:12,cafe:3,haven:7};
/* how much of its habit a building needs to leave a level, and what the finishing touch costs */
/* the first two levels come quickly, so a new village visibly grows in its first days */
const EASY=[0,.35,.65],needs=(k,lv)=>Math.max(1,Math.round(STEP[k]*(EASY[lv]??1+.2*(lv-1)))),cost=lv=>lv*10,lvNeed=lv=>lv*175+350;
/* what each pet adds. [what for, coins, times a day]. The item remembers who was with you, so swapping pets never changes the past.
   Always small and capped, and never for doing more than a sensible day */
const PERK={broccy:['veg',2,2],aqua:['cup',1,4],proteo:['protein',2,2],sunny:['breakfast',4,1],nutrina:['mix',3,1],fiberon:['grain',2,2],glowbi:['any',3,1],zenza:['rest',8,1],vitalis:['move',4,1],bunny:['fruit',2,2],dragon:['meal',1,4],dog:['move',4,1],cat:['rest',8,1],rabbit:['veg',2,2],bird:['breakfast',4,1],guinea:['fruit',2,2],tortoise:['cup',1,4]},PERKMAX=12;
const perks=L=>{const n={};let c=0;for(const i of L)for(const p in i.pk||{}){const q=PERK[p];if(!q||(n[p]||0)>=q[2])continue;const g=i.t==='meal'?new Set((i.foods||[]).map(f=>f.g)):null,w=q[0],ok=w==='any'?['meal','water','move','rest'].includes(i.t):w==='cup'?i.t==='water':w==='rest'?i.t==='rest':w==='move'?i.t==='move'&&+i.m>=10:!g?false:w==='meal'?true:w==='breakfast'?i.k==='breakfast':w==='mix'?[...g].filter(x=>FOOD.includes(x)).length>=3:g.has(w);if(ok){n[p]=(n[p]||0)+1;c+=q[1]+Math.max(0,Math.min(2,(+i.pk[p]||1)-1))}}return Math.min(PERKMAX,c)};
const live=day=>Object.entries(day?.items||{}).filter(([,i])=>i&&!i.del).map(([id,i])=>({id,...i})).sort((a,b)=>(a.at||'')<(b.at||'')?-1:(a.at||'')>(b.at||'')?1:a.id<b.id?-1:1);
/* a meal's numbers are the sum of its foods; foods without numbers are counted, never guessed */
const NUT=['k','p','c','f','fb'];
function total(foods,mult=1){const r={k:0,p:0,c:0,f:0,fb:0,known:0,unknown:0,nofb:0};for(const x of foods||[]){if(x.g==='water'&&x.k==null){continue}if(x.k==null){r.unknown++;continue}r.known++;if(x.fb==null)r.nofb++;for(const n of NUT)r[n]+=(+x[n]||0)*(x.x??1)*mult}return r}
const sum=list=>list.reduce((r,t)=>{for(const n of[...NUT,'known','unknown','nofb'])r[n]+=t[n];return r},{k:0,p:0,c:0,f:0,fb:0,known:0,unknown:0,nofb:0});
/* 5 extra XP each for veg, fruit, protein, and for three or more food groups */
const extras=m=>{const g=new Set((m.foods||[]).map(f=>f.g)),o=[];for(const k of['veg','fruit','protein'])if(g.has(k))o.push(k);if([...g].filter(x=>FOOD.includes(x)).length>=3)o.push('mix');return o};
const mealXp=m=>XPS.meal+extras(m).length*XPS.extra+Math.max(0,Math.min(150,+m.bonus||0));
const mealSum=m=>total(m.foods,m.size||1);
function day(d){const L=live(d),meals=L.filter(i=>i.t==='meal'),moves=L.filter(i=>i.t==='move'),care=L.filter(i=>i.t==='care');
 const o={d:d?.d,meals,moves,care,cups:L.filter(i=>i.t==='water').length,kg:+L.filter(i=>i.t==='weigh'&&i.kg>=30&&i.kg<=350).at(-1)?.kg||null,rest:L.some(i=>i.t==='rest'),boost:L.find(i=>i.t==='boost')||null,sleep:L.filter(i=>i.t==='sleep').at(-1)||null,moved:moves.reduce((s,m)=>s+(+m.m||0),0),nut:sum(meals.map(mealSum))};
 o.active=!!(meals.length||moves.length||o.cups||o.rest);
 const g=new Set;for(const m of meals)for(const f of m.foods||[])g.add(f.g);o.groups=g;
 /* a finished set of quests and a lesson pay once a day each, and never keep a streak by themselves */
 o.chest=L.find(i=>i.t==='chest')||null;o.learn=L.find(i=>i.t==='learn')||null;
 o.coins=(o.chest?10:0)+(o.learn?5:0)+Math.min(meals.length,CAP.meals)*COIN.meal+Math.max(Math.min(o.moved,CAP.move),o.rest?COIN.rest:0)+(o.perk=perks(L));
 o.xp=meals.slice(0,CAP.meals).reduce((s,m)=>s+mealXp(m),0)+Math.max(Math.min(o.moved,CAP.move),o.rest?XPS.rest:0)+Math.min(o.cups,CAP.cups)*XPS.cup;
 return o}
/* a sleep score from two honest inputs: the hours (up to 70) and how it felt (up to 30). 7 to 9 hours gets full marks */
const sleepScore=s=>{const h=(+s.m||0)/60,hr=Math.round(h>9?Math.max(50,70-(h-9)*7):h>=7?70:Math.max(0,70*(h-3)/4)),f=Math.max(0,Math.min(3,+s.q||0))*10,n=hr+f;return{n,h:hr,f,l:n>=85?'Great sleep':n>=70?'Good sleep':n>=50?'Fair sleep':'A rough night'}};
/* A streak counts days with anything logged. One missed day in any 7 is forgiven, then a Streak Shield, then it starts again. */
function streaks(S,today,shieldDays=[],breaks=[]){const on=new Set(Object.keys(S).filter(d=>S[d].active&&d<=add(today,1))),ds=[...on].sort();if(!ds.length)return{now:0,best:0,covered:new Set,used:0,freeNow:true,lost:null};
 let n=0,best=0,free='',used=0,lost=null;const covered=new Set,sh=[...shieldDays].sort();
 const last=ds.at(-1)>today?ds.at(-1):today;for(let d=ds[0];d<=last;d=add(d,1)){if(on.has(d)){n++;best=Math.max(best,n);continue}if(d===today)continue;if(!n)continue;if(breaks.some(b=>d>=b.from&&d<=b.to)){covered.add(d);continue}
  if(!free||gap(free,d)>=7){free=d;covered.add(d)}else if(sh.filter(x=>x<=d).length>used){used++;covered.add(d)}else{lost={d,n};n=0}}
 return{now:n,best,covered,used,lost,freeNow:!free||gap(free,today)>=7}}
function fold(profile,days,today){const WORD={beans:/bean|lentil|chickpea|hummus|edamame|dal\b|falafel|split pea/i,greens:/spinach|kale|lettuce|collard|chard|arugula|rocket|bok choy|leafy|salad|cabbage|greens/i,soup:/soup|broth|chowder|stew|chili\b|pho\b|ramen/i,smooth:/smoothie/i,fish:/fish|salmon|tuna|sardine|trout|cod\b|mackerel|tilapia|shrimp|prawn/i,yog:/yogh?urt|kefir|kimchi|sauerkraut|kombucha|miso|tempeh/i,tea:/\btea\b|matcha|chai/i},CARDIO=['Walk','Run','Cycling','Swim','Cardio','Sport','Hike','Dance'],OUT=['Walk','Run','Cycling','Hike'],mk=new Set;
 const S={},c={veg:0,fruit:0,protein:0,grain:0,fat:0,dairy:0,water:0,meals:0,breakfast:0,lunch:0,dinner:0,snack:0,plates:0,cooked:0,mindful:0,moved:0,workouts:0,fillMove:0,fillWater:0,moveDays:0,weekend:0,rests:0,care:0,days:0,goals:0,first:0,five:0,fibday:0,beans:0,greens:0,soup:0,smooth:0,fish:0,yog:0,nibble:0,tea:0,cup4:0,cupg:0,cupdays:0,cupam:0,mv10:0,mv30:0,cardio:0,str:0,flex:0,walks:0,runs:0,bikes:0,swims:0,hikes:0,dances:0,sports:0,outs:0,mkinds:0,rested:0,slept:0},kinds=new Set,tried=new Set,pets={},fp={str:0,sta:0,flex:0,fuel:0,rec:0};const bw={};let coins=0,xp=0;
 /* someone who flew west can have entries dated tomorrow: they still count */const lim=add(today,1);for(const k of Object.keys(days)){if(k>lim)continue;const o=S[k]=day({...days[k],d:k});if(!o.active&&!o.care.length&&!o.sleep&&!o.learn&&!o.chest)continue;coins+=o.coins;xp+=o.xp;/* the coin boost from the gym desk: pays after a workout, up to 5 days in a week */{const b=o.boost;if(b?.k==='coin'&&o.moves.some(m=>m.m>=10)){const w=add(k,-((noon(k).getDay()+6)%7));if((bw[w]=(bw[w]||0)+1)<=5)coins+=BOOST[Math.max(0,Math.min(3,b.l|0))]}}if(o.active){c.days++;if([0,6].includes(noon(k).getDay()))c.weekend++}
  {/* badge counters. One a day at most, so nobody is ever pushed to do more in a day */const cg=Math.max(1,Math.min(14,+profile.set?.cups||6)),K=k=>o.moves.some(m=>m.k===k);if(o.cups)c.cupdays++;if(o.cups>=4)c.cup4++;if(o.cups>=cg)c.cupg++;if(live(days[k]).some(i=>i.t==='water'&&i.at&&i.at<'10:00'))c.cupam++;if(o.moved>=10)c.mv10++;if(o.moved>=30)c.mv30++;c.cardio+=Math.min(CAP.move,o.moves.reduce((s,m)=>s+(CARDIO.includes(m.k)?+m.m||0:0),0));for(const[n,q]of[['str','Strength'],['flex','Yoga'],['walks','Walk'],['runs','Run'],['bikes','Cycling'],['swims','Swim'],['hikes','Hike'],['dances','Dance'],['sports','Sport']])if(K(q))c[n]++;if(o.moves.some(m=>OUT.includes(m.k)))c.outs++;for(const m of o.moves)if(m.k&&m.k!=='Other')mk.add(m.k);if(o.sleep){c.slept++;if(o.sleep.m>=420)c.rested++}if(o.nut.fb>=25)c.fibday++}
  c.water+=o.cups;c.moved+=o.moved;c.workouts+=o.moves.length;/* what fills buildings, badges and pets stops at a sensible day, so overdoing it never pays *//* the five stats. Each stops at 40 a day, and the weight on the bar never matters, so nobody is pushed to overdo it */
  {const d={str:0,sta:0,flex:0,fuel:0,rec:o.rest?40:Math.min(o.cups,CAP.cups)*3+(o.sleep?10:0)};for(const m of o.moves){const n=+m.m||0;if(m.k==='Strength'){const s=(m.ex||[]).reduce((a,x)=>a+(x.sets?.length||+x.s||0),0);d.str+=s?s*2:n;d.sta+=(m.ex||[]).reduce((a,x)=>a+(+x.t||0),0)}else d[m.k==='Yoga'?'flex':'sta']+=n}for(const m of o.meals.slice(0,CAP.meals))d.fuel+=6+extras(m).length*2;for(const k in fp)fp[k]+=Math.min(40,d[k])}
  c.fillMove+=Math.min(o.moved,CAP.move);c.fillWater+=Math.min(o.cups,CAP.cups);if(o.moves.length)c.moveDays++;if(o.rest)c.rests++;c.care+=o.care.length;
  for(const m of o.meals){c.meals++;if(c[m.k]!==undefined&&['breakfast','lunch','dinner','snack'].includes(m.k))c[m.k]++;const g=new Set((m.foods||[]).map(f=>f.g));for(const x of g)if(FOOD.includes(x))c[x]++;if([...g].filter(x=>FOOD.includes(x)).length>=3)c.plates++;{const names=[m.n,...(m.foods||[]).map(f=>f.n)].filter(Boolean).join(' | ');for(const w in WORD)if(WORD[w].test(names))c[w]++;if(new Set((m.foods||[]).filter(f=>f.n&&!f.any).map(f=>f.n.trim().toLowerCase())).size>=5)c.five++;if(m.k==='snack'&&['fruit','veg','fat','protein'].some(x=>g.has(x)))c.nibble++}if(m.mind)c.mindful++;if(m.rec){c.cooked++;tried.add(m.rec)}
   for(const f of m.foods||[])if(f.n&&!f.any)kinds.add(f.n.trim().toLowerCase())}}
 const led=Object.values(profile.led||{}).filter(x=>x&&!x.del),spent=led.reduce((s,x)=>s+(+x.c||0),0),own=new Set(led.map(x=>x.w)),ups={};
 for(const x of led)if(x.w.startsWith('up:')){const k=x.w.slice(3);ups[k]=(ups[k]||0)+1;xp+=XPS.up}
 c.built=Object.values(ups).reduce((a,b)=>a+b,0);c.kinds=kinds.size;c.first=c.meals;c.mkinds=mk.size;c.tried=tried.size;
 const b={};for(const k in TWN){let left=c[TWN[k]],lv=1;for(;lv<=(ups[k]||0);lv++)left-=needs(k,lv);b[k]={lv,have:Math.max(0,Math.min(needs(k,lv),left)),need:needs(k,lv),cost:cost(lv)};b[k].ready=b[k].have>=b[k].need}
 const st=streaks(S,today,led.filter(x=>x.w==='shield').map(x=>x.at?.slice(0,10)||today),profile.breaks||[]);c.best=st.best;
 let lv=1,r=xp;while(r>=lvNeed(lv)){r-=lvNeed(lv);lv++}c.lv=lv;
 const love={broccy:c.veg*10,aqua:c.fillWater*3,proteo:c.protein*10,sunny:c.breakfast*15,nutrina:c.plates*12,fiberon:c.grain*10,glowbi:c.days*10,zenza:c.rests*40,vitalis:c.moveDays*20,bunny:c.fruit*10,dragon:c.meals*5};
 for(const k in love){let x=Math.round(love[k]*(own.has('bed')?1.25:1)),l=1;while(x>=l*25){x-=l*25;l++}pets[k]={lv:l,xp:x,need:l*25}}
 const fit={};for(const k in fp){let x=fp[k],l=1;while(x>=60+l*20){x-=60+l*20;l++}fit[k]={lv:l,have:x,need:60+l*20,all:fp[k]}}
 const rt=routine(S,profile.rou,today,[...(profile.breaks||[]),...(profile.hold?[{from:profile.hold,to:today}]:[])]);coins+=rt.total*PLAN+MARKS.reduce((n,[m,x])=>n+(Math.max(rt.best,st.best)>=m?x:0),0);
 const rk=rank(S,today),town=1+Math.floor(c.built/2),shields=led.filter(x=>x.w==='shield').length-st.used;
 return{S,c,b,coins:Math.max(0,coins-spent),owe:Math.max(0,spent-coins),earned:coins,spent,xpAll:xp,xp:r,lv,need:lvNeed(lv),streak:st.now,best:st.best,lost:st.lost,covered:st.covered,freeNow:st.freeNow,shields,own,tried,pets,fit,rank:rk,gym:gyms(S,today,profile.set?.unit==='kg'?'kg':'lb'),rt,shape:shape(S,+profile.cm||0,today),town,today:S[today]||day({d:today,items:{}})}}
/* Gym levels. A star for a workout, and three for lifting more than you ever have on any lift. Stars only ever add up.
 One workout star a day, one record prize a day, and the same lift pays once a week, so nobody is pushed to max out. The first time on a lift is the starting point. */
const BOOST=[5,6,8,10],GYMS=[['Garage Gym',0],['Neighborhood Gym',10],['Rooftop Gym',25],['Beach Gym',50]],REC=3;
function gyms(S,today,unit='lb'){const B={},rec=[],paid={},lim=add(today,1),mon=d=>add(d,-((noon(d).getDay()+6)%7));let n=0,days=0;
 for(const d of Object.keys(S).filter(d=>d<=lim).sort()){if(S[d].moves.some(m=>+m.m>=10)){n++;days++}let hit=false;
  for(const m of S[d].moves){const top={};for(const x of m.ex||[]){if(!x.n||x.t||/assist/i.test(x.n))continue;const t=String(x.w||'').match(/^\s*(\d+(?:\.\d+)?)\s*(kgs?|lbs?|pounds?|kilos?)?/i),u=x.u||(/k/i.test(t?.[2]||'')?'kg':t?.[2]?'lb':unit);for(const s of x.sets?.length?x.sets:[{r:+x.r||0,w:t?+t[1]:0}]){const w=+s.w||0,lb=u==='kg'?w*2.2046:w,k=x.n.trim().toLowerCase();if(w>0&&+s.r>0&&s.r<=200&&lb<=1500&&lb>(top[k]?.lb||0))top[k]={n:x.n.trim(),w,u,lb}}}
   for(const k in top){const a=top[k],o=B[k];if(!o){B[k]=a;continue}if(a.lb<=o.lb+.9)continue;const wk=k+mon(d),st=hit||paid[wk]?0:REC;if(st){hit=true;paid[wk]=1;n+=st}rec.push({d,id:m.id,n:a.n,w:a.w,u:a.u,was:Math.round((o.u===a.u?o.w:a.u==='kg'?o.lb/2.2046:o.lb)*2)/2,st});B[k]=a}}}
 let i=0;while(GYMS[i+1]&&n>=GYMS[i+1][1])i++;const nx=GYMS[i+1];return{n,i,name:GYMS[i][0],days,rec,lifts:Object.keys(B).length,from:GYMS[i][1],to:nx?nx[1]:null,next:nx?nx[0]:null,left:nx?nx[1]-n:0}}
/* your fitness label. A week counts once you move for 10 minutes on two days, and more than two adds nothing, so only turning up week after week lifts it. It never goes down */
const RANK=[['Newbie',0],['Rookie',2],['Regular',6],['Solid',12],['Athlete',26],['Legend',52]];
function rank(S,today){const W={},mon=d=>add(d,-((noon(d).getDay()+6)%7)),now=mon(today);for(const d in S)if(d<=today&&S[d].moved>=10){const m=mon(d);W[m]=(W[m]||0)+1}const good=w=>(W[w]||0)>=2,weeks=Object.keys(W).filter(good).length;let i=0;while(RANK[i+1]&&weeks>=RANK[i+1][1])i++;let run=good(now)?1:0;for(let w=add(now,-7);good(w);w=add(w,-7))run++;const nx=RANK[i+1];return{i,n:RANK[i][0],weeks,run,days:Math.min(2,W[now]||0),next:nx?nx[0]:null,left:nx?nx[1]-weeks:0,from:RANK[i][1],to:nx?nx[1]:RANK[i][1]}}
/* Your own routine. hist is every version of it: [{from:'2026-12-28', on:[0,2,4]}], Monday is 0. Changing it never rewrites the past.
   A planned day counts when you move for 10 minutes or more. Miss one and the streak starts again. Days on a break or on hold for your health are skipped */
const MARKS=[[10,20],[25,30],[50,50],[100,100],[200,100],[365,200]],PLAN=10;
function routine(S,hist,today,off=[]){const H=(Array.isArray(hist)?hist:[]).filter(h=>/^\d{4}-\d\d-\d\d$/.test(h?.from)&&Array.isArray(h.on)).sort((a,b)=>a.from<b.from?-1:1),wd=d=>(noon(d).getDay()+6)%7,at=d=>{let r=null;for(const h of H)if(h.from<=d)r=h;return r},plan=d=>!!at(d)?.on.includes(wd(d)),out=d=>off.some(b=>d>=b.from&&d<=b.to),hit=d=>(S[d]?.moved||0)>=10;
 const r={set:H.length>0&&!!H.at(-1).on.length,on:H.at(-1)?.on||[],from:H.at(-1)?.from||null,now:0,best:0,total:0,lost:null,due:false,done:false,off:out(today),plan:plan(today)};if(!H.length)return{...r,week:[]};
 /* never look back further than two years */let d=H[0].from;if(gap(d,today)>800)d=add(today,-800);for(;d<=today;d=add(d,1)){if(!plan(d))continue;if(hit(d)){r.now++;r.total++;r.best=Math.max(r.best,r.now);continue}if(d===today||out(d))continue;if(r.now)r.lost={d,n:r.now};r.now=0}
 r.done=r.plan&&hit(today);r.due=r.plan&&!r.done&&!r.off;const m=add(today,-wd(today));r.week=[0,1,2,3,4,5,6].map(i=>{const x=add(m,i);return{d:x,s:!plan(x)?hit(x)?'extra':'free':hit(x)?'done':out(x)?'off':x<today?'miss':x===today?'today':'next'}});return r}
/* how much slimmer your character's waist is, 0 to 5, from weigh-ins you chose to log. It stops at a healthy weight, never counts faster than 1% a week, and never goes back */
function shape(S,cm,today){const L=Object.keys(S).filter(d=>d<=today&&S[d].kg).sort().map(d=>[d,S[d].kg]);if(L.length<2||!cm)return 0;const[d0,w0]=L[0],low=21*(cm/100)**2;if(w0<=low)return 0;const goal=Math.max(w0*.9,low);let b=0;for(const[d,w]of L)b=Math.max(b,Math.min(w0-Math.max(w,low),w0*.01*gap(d0,d)/7));return Math.max(0,Math.min(5,Math.floor(b/(w0-goal)*5+.001)))}
/* the friends' board: at most 20 a day. A rest day counts as much as a workout, so nobody wins by overdoing it */
function points(S,today){const mon=add(today,-((noon(today).getDay()+6)%7));let n=0;for(let i=0;i<7;i++){const o=S[add(mon,i)];if(o)n+=(o.moved>=10||o.rest?10:0)+(o.cups>=4?5:0)+(o.meals.length>=2?5:0)}return{wk:mon,n}}
/* average of the days that have numbers, so an empty day never looks like eating nothing */
function range(S,today,n){const L=[];for(let i=n-1;i>=0;i--){const d=add(today,-i);L.push({d,...(S[d]||day({d,items:{}}))})}const f=L.filter(x=>x.nut.known);return{days:L,fed:f.length,avg:Object.fromEntries(NUT.map(k=>[k,f.length?f.reduce((s,x)=>s+x.nut[k],0)/f.length:null])),moved:L.reduce((s,x)=>s+x.moved,0),active:L.filter(x=>x.active).length}}
/* two copies of the same record: the newer version of each item wins, and nothing is lost */
const newer=(a,b)=>!a?b:!b?a:(b.u||0)>(a.u||0)?b:a;
function merge(a,b){if(!a)return b;if(!b)return a;const items={...a.items};for(const id in b.items||{})items[id]=newer(items[id],b.items[id]);return{...a,...b,items}}
return{BOOST,GYMS,gyms,MARKS,PLAN,routine,shape,RANK,rank,points,PERK,PERKMAX,perks,sleepScore,pad,iso,noon,add,gap,day,fold,range,streaks,total,mealSum,sum,merge,newer,needs,cost,lvNeed,extras,mealXp,live,CAP,COIN,XPS,GROUPS,FOOD,TWN,LAND,NUT}})();
if(typeof module!=='undefined')module.exports=CORE;
