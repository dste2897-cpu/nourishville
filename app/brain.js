/* ---------- The plan engine. It turns someone's answers and their own log into a workout, a week and a town.
   Order of rules: 1 safety, 2 the person's own choices, 3 published guidelines, 4 what they liked and managed before, 5 what similar people stuck with.
   A later rule can only choose between things the earlier rules allow. ALGORITHM.md explains it in plain words. ---------- */
const BRAIN=(()=>{
/* exercise | equipment | movement | level 1 to 3 | joints it loads: k knee, b lower back, s shoulder, w wrist, n neck, h hip */
const X=`Machine chest press|chest|hp|1|
Dumbbell bench press|bench|hp|1|s
Bench press|bench|hp|2|sw
Smith press|smith|hp|2|s
Push-up|mat|hp|1|sw
Band press|band|hp|1|
Strap push-up|trx|hp|2|sw
Incline dumbbell press|incline|ip|1|s
Incline press|incline|ip|2|sw
Machine shoulder press|shoulder|vp|1|s
Shoulder press|db|vp|1|sn
Overhead press|rack|vp|3|sbw
Chest fly|fly|fl|1|s
Cable fly|cross|fl|1|s
Lateral raise|db|la|1|s
Cable lateral raise|cross|la|2|s
Triceps pushdown|cable|tr|1|
Skull crusher|ez|tr|2|w
Close-grip bench press|bench|tr|2|sw
Assisted dip|assist|tr|2|s
Dip|dip|tr|3|sw
Lat pulldown|pulldown|vl|1|
Close-grip pulldown|pulldown|vl|1|
Assisted pull-up|assist|vl|1|s
Pull-up|pullbar|vl|3|s
Chin-up|pullbar|vl|3|s
Seated row|row|ro|1|
Cable row|cable|ro|1|
Chest-supported row|incline|ro|1|
Dumbbell row|db|ro|1|b
Barbell row|barbell|ro|3|b
Band row|band|ro|1|
Strap row|trx|ro|1|
Face pull|cable|rd|1|
Rear delt fly|fly|rd|1|
Band pull-apart|band|rd|1|
Dumbbell curl|db|bi|1|
Cable curl|cable|bi|1|
Bar curl|ez|bi|2|w
Back extension|back|be|2|b
Goblet squat|db|sq|1|k
Back squat|rack|sq|3|kbs
Front squat|rack|sq|3|kbw
Smith squat|smith|sq|2|kb
Box squat|box|sq|1|
Bodyweight squat|mat|sq|1|k
Ball wall squat|ball|sq|1|k
Leg press|legpress|lp|1|k
Leg extension|legext|le|1|k
Trap bar deadlift|trap|hi|2|b
Romanian deadlift|barbell|hi|2|b
Deadlift|barbell|hi|3|b
Kettlebell swing|kb|hi|2|b
Hip thrust|barbell|gl|2|
Glute bridge|mat|gl|1|
Hip abduction|hip|gl|1|h
Band walk|band|gl|1|h
Leg curl|legcurl|lc|1|
Ball leg curl|ball|lc|1|
Lunge|db|lu|2|kh
Smith lunge|smith|lu|2|kh
Step-up|box|lu|1|k
Calf raise|calf|ca|1|
Calf press|legpress|ca|1|
Dead bug|mat|co|1|
Pallof press|cable|co|1|
Bird dog|mat|co|1|w
Crunch|mat|co|1|nb
Ball crunch|ball|co|1|nb
Russian twist|med|co|2|b
Hanging knee raise|pullbar|co|3|s
Treadmill walk|tread|c|1|
Bike|bike|c|1|
Elliptical|ellip|c|1|
Incline walk|tread|c|2|b
Rowing|rower|c|2|b
Stair climb|stairs|c|2|k
Treadmill run|tread|c|3|khb
Battle ropes|ropes|c|3|s`.split('\n').map((l,i)=>{const[n,e,p,v,j]=l.split('|');return{n,e,p,v:+v,j,i}});
const BIG=new Set(['hp','ip','vp','vl','ro','sq','lp','hi']);
/* what each day trains, most important first. "/" means either will do */
const DAY={push:['Push','Chest, shoulders and triceps','hp vp ip/fl la tr fl/tr'],pull:['Pull','Back and biceps','vl ro rd bi ro/vl be/bi'],legs:['Legs','Legs, glutes and calves','sq/lp hi/gl lp/lu lc ca le/gl'],
chestback:['Chest and back','Arnold split, day one','hp ro ip vl fl rd'],shoulderarm:['Shoulders and arms','Arnold split, day two','vp bi tr la rd bi tr'],
upper:['Upper body','Everything above the waist','hp ro vp vl bi tr'],full:['Full body','A little of everything','sq/lp hp ro hi/gl vp vl co'],
chest:['Chest','Presses and flys','hp ip fl hp tr'],back:['Back','Pulldowns and rows','vl ro rd be ro'],shoulder:['Shoulders','Presses and raises','vp la rd vp la'],arms:['Arms','Biceps and triceps','bi tr bi tr'],core:['Core','Middle and lower back','co gl co be co'],cardio:['Cardio','Heart and lungs','']};
const SPLIT={full:['Full body','Every muscle, each time',['full']],ul:['Upper and lower','Top one day, legs the next',['upper','legs']],ppl:['Push, pull, legs','Three days in turn',['push','pull','legs']],arnold:['Arnold split','Chest and back, shoulders and arms, legs',['chestback','shoulderarm','legs']],one:['One area a day','Chest, back, legs, shoulders, arms',['chest','back','legs','shoulder','arms']]};
const KIT={gym:['A full gym','Machines and free weights'],small:['A small gym','A hotel or apartment gym'],home:['Home kit','Dumbbells and bands'],none:['Just me','Bodyweight only']},HAS={small:'bench db kb cable mat box band ball med tread bike ellip',home:'db kb band mat box ball trx',none:'mat box'};
const GOAL={lose:['Lose weight','More steady cardio, with lifting to keep muscle'],muscle:['Build muscle','More sets for each muscle'],strong:['Get stronger','Fewer reps, longer rests'],energy:['More energy','Stamina first, some strength'],calm:['Less stress','Gentle, regular movement'],health:['Stay healthy','A bit of everything']};
const has=(a,x)=>Array.isArray(a)&&a.includes(x),lim=(v,a,b)=>Math.max(a,Math.min(b,v));
/* people type odd things, and saved answers can come from an old backup */
const clean=m=>{m=m&&typeof m==='object'?m:{};const pick=(v,o,d)=>Object.hasOwn(o,v)?v:d,n=(v,a,b)=>{v=+v;return v>=a&&v<=b?v:null},L=v=>Array.isArray(v)?v.filter(x=>typeof x==='string').slice(0,20):[];return{goal:pick(m.goal,GOAL,'health'),move:L(m.move),exp:pick(m.exp,{new:1,some:1,used:1},'new'),days:n(m.days,1,6)??3,on:Array.isArray(m.on)&&m.on.length===(n(m.days,1,6)??3)&&m.on.every(x=>Number.isInteger(x)&&x>=0&&x<7)?[...new Set(m.on)].sort():null,mins:n(m.mins,15,90)??45,split:pick(m.split,SPLIT,'auto'),kit:pick(m.kit,KIT,'gym'),age:n(m.age,18,110),cm:n(m.cm,120,230),kg:n(m.kg,30,350),mus:!!m.mus,health:L(m.health),hurt:L(m.hurt),clear:!!m.clear,food:L(m.food),fun:L(m.fun)}};
/* body mass index is a rough guide. It is never shown as a label, never scored, and ignored for people who carry a lot of muscle */
const bmi=m=>m.cm&&m.kg&&!m.mus?m.kg/(m.cm/100)**2:null;
/* stop: no plan until a doctor says so. light: easy movement only until then. care: a plan, with limits */
const ASK=[['heart','A heart condition, or a past stroke','light'],['chest','Chest pain or pressure, at rest or when active','stop'],['faint','Fainting or losing balance from dizziness in the last year','stop'],['order','A doctor told me to only exercise under supervision','light'],['kidney','Kidney disease','light'],['preg','Pregnant, or gave birth in the last 3 months','light'],['bp','High blood pressure','care'],['sugar','Diabetes','care'],['lungs','Asthma or another lung condition','care'],['other','Another long-term condition, or regular medicine for one','care']];
const JOINT={k:'Knees',b:'Lower back',s:'Shoulders',w:'Wrists or elbows',n:'Neck',h:'Hips'};
const level=m=>{const L=ASK.filter(a=>has(m.health,a[0])).map(a=>a[2]),n=L.filter(x=>x!=='care').length;if(!m.clear){if(L.includes('stop'))return'stop';if(n)return'light';/* more than one condition, or a condition and new to exercise */if(L.length>1)return'light'}return L.length?'care':'ok'};
const lowImpact=m=>(bmi(m)??0)>=30||m.age>=65||['k','h','b'].some(j=>has(m.hurt,j));
/* how much of the time goes to cardio. In adults with a high BMI, about 150 minutes a week of aerobic exercise is where waist and body fat change enough to matter, with more benefit up to about 300 */
const share=m=>{const b=bmi(m);let s={lose:.45,energy:.5,health:.3,calm:.35,muscle:.12,strong:.1}[m.goal];if(b!=null){if(b<18.5)return Math.min(s,.12);if(b>=30)s=Math.max(s+.15,.3);else if(b>=25&&!['muscle','strong'].includes(m.goal))s+=.08}return lim(s,0,.62)};
const autoSplit=(m,n=m.days)=>n<=3?'full':n===4?'ul':'ppl',splitOf=m=>m.split==='auto'?autoSplit(m):m.split;
const next=(m,hist=[])=>{const S=SPLIT[splitOf(m)][2],l=[...hist].reverse().find(h=>S.includes(h.day));return S[l?(S.indexOf(l.day)+1)%S.length:0]};
/* 4: what the person's own log says. hist is oldest first: {day, ago, feel, ex:[names]} */
const own=(hist=[])=>{const f=hist.filter(h=>h.feel).slice(-3).reverse(),t=f.reduce((a,h,i)=>a+({easy:1,hard:-1}[h.feel]||0)*(i?.5:1),0),gap=hist.length?hist.at(-1).ago:0,done={};for(const h of hist.slice(-20))for(const n of h.ex||[])done[n]=(done[n]||0)+1;return{adj:hist.length&&gap>=14?-1:t>=1?1:t<=-1?-1:0,gap,done}};
/* 5: crowd[name] is how often similar people finished it when it was offered, 0 to 1. The server only sends it for groups of 20 people or more */
const group=m=>[m.goal,m.exp,lowImpact(m)?'low':'any'].join('-');
const allowed=(m,x,sore=[])=>{const lv=level(m),top=lv==='care'||m.age>=65?2:3;if(m.kit!=='gym'&&!HAS[m.kit].split(' ').includes(x.e))return false;if([...x.j].some(j=>has(m.hurt,j)||has(sore,j)))return false;if(x.p==='c'&&x.v===3&&(lowImpact(m)||m.exp==='new'))return false;return x.v<=Math.min(top,{new:x.p==='c'?2:1,some:2,used:3}[m.exp])};
const score=(m,x,o,c={},swaps={})=>{let s=0;if(BIG.has(x.p))s+=m.exp==='used'&&['muscle','strong'].includes(m.goal)?x.v*.5:0;if((m.exp==='new'||lowImpact(m))&&/^(chest|shoulder|pulldown|row|legpress|legcurl|cable|bike|ellip)$/.test(x.e))s+=.6;s+=Math.min(1.5,(o.done[x.n]||0)*.4);s-=Math.min(4,(swaps[x.n]||0)*1.1);if(c[x.n]!=null)s+=lim((c[x.n]-.5)*2,-1,1);return s-x.i*.001};
const dose=(m,o)=>{const lv=level(m),b={strong:[3,5,150],muscle:[3,10,90],lose:[3,12,60],energy:[2,12,60],calm:[2,12,60],health:[2,12,60]}[m.goal];let[s,r,rest]=b;if(m.exp==='new'){s=2;r=Math.max(10,r);rest=Math.min(rest,90)}if(lv==='care'||m.age>=65){r=Math.max(10,r);rest=Math.max(rest,75);s=Math.min(3,s)}return{s:lim(s+o.adj,m.exp==='new'?1:2,4),r,rest}};
/* one workout */
const workout=(raw,day,{hist=[],crowd={},swaps={},sore=[],mins}={},opt9)=>{const m=clean(raw),lv=level(m),o=own(hist),T=lim(+mins||m.mins,15,90);day=DAY[day]?day:next(m,hist);
 const pool=X.filter(x=>allowed(m,x,sore)),rank=(L)=>L.sort((a,b)=>score(m,b,o,crowd,swaps)-score(m,a,o,crowd,swaps)),C=rank(pool.filter(x=>x.p==='c')),out=[];
 if(lv==='stop')return{day,name:DAY[day][0],lv,ex:[],mins:0,cardio:0,rest:60,why:[]};
 if(lv==='light'){const E=X.filter(x=>['Treadmill walk','Bike'].includes(x.n)&&(m.kit==='gym'||m.kit==='small')&&![...x.j].some(j=>has(sore,j))),M=X.filter(x=>['Glute bridge','Dead bug'].includes(x.n)&&!has(m.health,'preg'));for(const x of E)out.push({e:x.e,n:x.n,s:1,r:Math.round(Math.min(20,T-5)/2),t:1});if(!E.length)for(const x of M)out.push({e:x.e,n:x.n,s:1,r:8});return{day:'cardio',name:'Easy session',lv,ex:out,mins:E.length?out.reduce((a,x)=>a+x.r,0):6,cardio:0,rest:60,why:['Easy movement only, where you can chat the whole time, until your doctor says more is fine.']}}
 const d=dose(m,o),cm=C.length>0,warm=cm?(T>=30?5:3):0,per=.7+d.rest/60;let car=day==='cardio'?T-warm:day==='core'?0:cm?Math.round((T-warm)*share(m)*(1+o.adj*.12)):0;if(!cm)car=0;if(car<5&&day!=='cardio')car=0;let left=T-warm-car;
 const want=DAY[day][2].split(' ').filter(Boolean),used=new Set();if(day!=='cardio'){let k=lim(Math.round(left/(d.s*per)),2,8),s=d.s;if(left<2*s*per)s=Math.max(1,Math.floor(left/(2*per)));const slots=[...want];if(day==='full'||day==='legs')while(slots.length<k)slots.push('co/ca/gl');
  for(const w of slots){if(out.length>=k||left<s*per-.4)break;let L=[];for(const p of w.split('/')){L=rank(pool.filter(x=>x.p===p&&!used.has(x.n)));if(L.length)break}const x=L[0];if(!x)continue;used.add(x.n);const big=BIG.has(x.p),r=m.goal==='strong'&&!big?Math.max(8,d.r):x.p==='co'?Math.max(10,d.r):d.r;out.push({e:x.e,n:x.n,s,r});left-=s*per}}
 /* cardio after lifting. Longer blocks are split over two machines, which is kinder on the joints and less dull */
 const cars=[];if(car>0){const A=C.filter(x=>!(x.v===3&&car>25)),two=car>=26&&A.length>1;const a=A[0],b=A.find(x=>x.e!==a.e);if(two&&b)cars.push([a,Math.ceil(car/2)],[b,Math.floor(car/2)]);else cars.push([a,car])}
 const wu=warm?(pool.find(x=>x.p==='c'&&x.v===1&&!cars.some(c=>c[0].n===x.n))||pool.find(x=>x.p==='c'&&x.v===1)):null;
 const ex=[...(wu?[{e:wu.e,n:wu.n,s:1,r:warm,t:1,warm:1}]:[]),...out,...cars.map(([x,q])=>({e:x.e,n:x.n,s:1,r:q,t:1}))];
 if(wu&&cars.some(c=>c[0].n===wu.n)){const i=ex.findIndex((x,j)=>j&&x.n===wu.n);ex[i].r+=ex.shift().r}
 if(!out.length&&!['cardio','full','core'].includes(day)&&!opt9){const f=workout(raw,'full',{hist,crowd,swaps,sore,mins},1);if(f.ex.some(x=>!x.t)){f.why.unshift(`${DAY[day][0]} needs equipment you don't have, so this is a full body session.`);return f}}
 const mt=Math.round(out.reduce((a,x)=>a+x.s*per,0)+warm+car);return{day,name:DAY[day][0],lv,ex,mins:mt,cardio:car,rest:d.rest,why:why(m,o,{car,crowd,ex,sore,day})}};
const why=(m,o,{car,crowd,ex,sore,day})=>{const L=[],b=bmi(m);if(day!=='cardio')L.push({lose:'Steady cardio helps most with body fat, and lifting helps you keep muscle.',muscle:'Muscle grows best with enough sets. About 10 a week for each muscle is a good target.',strong:'Heavier weight for a few reps, with long rests, builds strength.',energy:'Half cardio, half strength, so stairs and long days feel easier.',calm:'A steady, unhurried session. Stop before you feel worn out.',health:'Some strength and some cardio covers the basics.'}[m.goal]);
 if(car&&lowImpact(m))L.push('The cardio is easy on your joints.');if([...m.hurt,...sore].length)L.push(`We left out moves that load your ${[...new Set([...m.hurt,...sore])].filter(j=>JOINT[j]).map(j=>JOINT[j].toLowerCase()).join(' and ')}.`);if(level(m)==='care')L.push('Weights stay moderate. Breathe out as you lift, and never hold your breath.');if(has(m.health,'sugar'))L.push('Check your blood sugar first, and keep something sugary close.');if(has(m.health,'lungs'))L.push('Keep your inhaler within reach.');
 if(o.gap>=14)L.push('It has been a while, so today is a little easier.');else if(o.adj>0)L.push('Your last ones felt easy, so there is a bit more today.');else if(o.adj<0)L.push('Your last ones felt hard, so today is a bit lighter.');if(ex.some(x=>crowd[x.n]>.7))L.push('Includes moves that people with a similar goal tend to finish.');return L};
/* the next best exercise for the same job */
const swap=(raw,n,taken=[],opt={})=>{const m=clean(raw),x=X.find(q=>q.n===n);if(!x)return null;const o=own(opt.hist),near={ip:'hp',hp:'ip',fl:'hp',sq:'lp',lp:'sq',le:'lp',lu:'lp',hi:'gl',gl:'hi',lc:'gl',vl:'ro',ro:'vl',be:'gl',rd:'ro',la:'rd'},pool=X.filter(q=>q.n!==n&&!taken.includes(q.n)&&allowed(m,q,opt.sore));if(level(m)==='light')return null;for(const p of[x.p,near[x.p]]){const L=pool.filter(q=>q.p===p).sort((a,b)=>(a.e===x.e)-(b.e===x.e)||score(m,b,o,opt.crowd,opt.swaps)-score(m,a,o,opt.crowd,opt.swaps));if(L[0])return{e:L[0].e,n:L[0].n}}return null};
/* the weight to try next. sets: last time's [{r,w}], goal: the reps asked for */
const weight=(sets,goal,{unit='lb',feel,gap=0,leg=false}={})=>{const L=(sets||[]).filter(s=>+s.w>0);if(!L.length)return null;const w=Math.max(...L.map(s=>+s.w)),st=unit==='kg'?2.5:5,rd=v=>Math.max(st,Math.round(v/st)*st),R=L.map(s=>+s.r||0);if(gap>=14)return rd(Math.min(w,w*.9));if(feel==='hard')return Math.min(w,rd(w*.95));/* a different rep target needs a different weight */const was=Math.min(...R);if(was<goal-2)return Math.min(w,rd(w*(1-.025*(goal-was))));if(was>=goal)return w<st*3&&!leg?w+st/2:w+(leg&&w>=st*10?st*2:st);return w};
/* a week. Rest days sit between hard days, and there is always at least one */
const week=(raw)=>{const m=clean(raw),n=m.days,lv=level(m),A=m.move.filter(x=>x!=='gym'),gym=has(m.move,'gym')||!A.length,strong=['muscle','strong'].includes(m.goal);let g=!gym?0:!A.length?n:strong?Math.max(1,n-1):Math.max(1,Math.ceil(n/2));if(gym&&n===3&&A.length)g=2;if(n===1&&gym)g=1;const S=SPLIT[m.split==='auto'?autoSplit(m,g):m.split][2],on=[[],[0],[0,3],[0,2,4],[0,1,3,4],[0,1,2,3,4],[0,1,2,3,4,5]][n];if(m.on?.length===n)on.splice(0,on.length,...m.on);let gi=0,ai=0;const kinds=[];for(let i=0;i<n;i++){const wantG=Math.round((i+1)*g/n)>gi;if(gym&&(wantG||!A.length)&&gi<g)kinds.push(['gym',S[gi++%S.length]]);else kinds.push([A[ai++%A.length]])}
 const wk=Array(7).fill(null);kinds.forEach(([w,k],i)=>wk[on[i]]={w,k:k||null,m:lv==='light'?Math.min(20,m.mins):m.exp==='new'&&w!=='gym'?Math.min(m.mins,30):m.mins});return wk};
/* the town: only what the answers ask for. Each place says why it is there */
const PLACE={gym:'gym',yoga:'yoga',dance:'dance',walk:'lake',run:null,beach:'beach',hill:'hill',court:'court',bike:'bike'},WHY={gym:'You like lifting weights',yoga:'You like yoga or stretching',dance:'You like dancing',lake:'You like walking',beach:'You like swimming',hill:'You like hiking',court:'You play a sport',bike:'You like cycling',garden:'You want more vegetables',cafe:'You want to cook more',market:'You want better shopping',falls:'You want to drink more water',haven:'You have a pet, or like them',closet:'You like dressing up your character'};
const places=raw=>{const m=clean(raw),L=[];for(const a of m.move)if(PLACE[a])L.push(PLACE[a]);for(const f of['garden','cafe','market','falls'])if(has(m.food,f))L.push(f);for(const f of['haven','closet'])if(has(m.fun,f))L.push(f);return[...new Set(L)]};
return{X,DAY,SPLIT,KIT,GOAL,ASK,JOINT,WHY,clean,bmi,level,lowImpact,share,splitOf,autoSplit,next,workout,swap,weight,week,places,group,own,allowed}})();
if(typeof module!=='undefined')module.exports=BRAIN;
