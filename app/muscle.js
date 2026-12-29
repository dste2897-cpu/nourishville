/* ---------- The muscle map: which muscles a workout used, how much, and how long they have rested.
   A set counts as 1 for the muscle an exercise is for, and as a half for each helper. That way of counting had the strongest support
   in a review of 67 studies (Pelland and others, Sports Medicine 2026, doi 10.1007/s40279-025-02344-w).
   Rest is an estimate by the clock. Strength was still down 48 hours after sets taken to the limit (Moran-Navarro and others, 2017, doi 10.1007/s00421-017-3725-7). ---------- */
const MUSC=(()=>{
const M={chest:'Chest',shoulder:'Shoulders',biceps:'Biceps',triceps:'Triceps',forearm:'Forearms',abs:'Abs',side:'Side abs',back:'Upper back',lats:'Lats',lower:'Lower back',glutes:'Glutes',quads:'Quads',hams:'Hamstrings',inner:'Inner thighs',calves:'Calves'};
const SAY={chest:'the front of your chest',shoulder:'the caps of your shoulders',biceps:'the front of your upper arms',triceps:'the back of your upper arms',forearm:'your lower arms and grip',abs:'the front of your middle',side:'the sides of your middle',back:'between and above your shoulder blades',lats:'the wide muscles down the sides of your back',lower:'the muscles beside your lower spine',glutes:'your backside',quads:'the front of your thighs',hams:'the back of your thighs',inner:'the inside of your thighs',calves:'the back of your lower legs'};
/* movement: main muscles | helpers */
const BY={hp:'chest|triceps shoulder',ip:'chest shoulder|triceps',vp:'shoulder|triceps',fl:'chest|shoulder',la:'shoulder|',tr:'triceps|',vl:'lats|biceps back forearm',ro:'back lats|biceps forearm',rd:'back shoulder|',bi:'biceps|forearm',be:'lower|glutes hams',sq:'quads glutes|inner lower',lp:'quads|glutes inner',le:'quads|',hi:'hams glutes|lower back forearm',gl:'glutes|hams',lc:'hams|',lu:'quads glutes|hams inner',ca:'calves|',co:'abs|side'};
/* exercises that differ from the others of their kind, and ones the plan engine doesn't use */
const ONE={'Rack pull':'back glutes lower|hams forearm','Farmer carry':'forearm|back abs','Close-grip bench press':'triceps|chest shoulder','Dip':'triceps chest|shoulder','Assisted dip':'triceps chest|shoulder','Chin-up':'lats biceps|back forearm','Hip abduction':'glutes|','Band walk':'glutes|','Hip adduction':'inner|','Kettlebell swing':'glutes hams|lower forearm','Trap bar deadlift':'quads glutes hams|lower back forearm','Deadlift':'hams glutes lower|back quads forearm','Bird dog':'lower|abs glutes','Pallof press':'side abs|','Russian twist':'side|abs','Hanging knee raise':'abs|side forearm','Knee raise':'abs|side','Smith lunge':'quads glutes|hams inner','Turkish get-up':'shoulder abs|glutes quads side','Ball slam':'abs lats|shoulder triceps','Incline dumbbell press':'chest|shoulder triceps','Incline press':'chest|shoulder triceps'};
/* words people type themselves, most exact first */
const WORD=[[/adduct|inner thigh/,'inner|'],[/abduct|clamshell/,'glutes|'],[/leg curl|hamstring/,'hams|'],[/leg ext/,'quads|'],[/calf|calves/,'calves|'],[/leg press|hack squat/,BY.lp],[/lunge|step.?up|split squat|bulgarian/,BY.lu],[/squat/,BY.sq],[/romanian|\brdl\b|good morning/,BY.hi],[/rack pull/,ONE['Rack pull']],[/deadlift/,ONE.Deadlift],[/swing/,ONE['Kettlebell swing']],[/thrust|glute|bridge/,BY.gl],[/push.?down|skull|tricep|kick.?back/,BY.tr],[/\bdips?\b/,ONE.Dip],[/reverse fly|rear delt|face pull|pull.?apart/,BY.rd],[/\bfly|flye|flies|pec dec/,BY.fl],[/lateral raise|side raise|front raise/,BY.la],[/shoulder press|overhead press|military|arnold press|\bohp\b/,BY.vp],[/incline.*(press|bench)/,BY.hp],[/push.?up|press.?up|bench|chest press/,BY.hp],[/chin.?up/,ONE['Chin-up']],[/pull.?up|pull.?down/,BY.vl],[/shrug/,'back|forearm'],[/wrist|farmer/,'forearm|'],[/\brows?\b(?!ing)/,BY.ro],[/curl/,BY.bi],[/back ext|hyperext|superman/,BY.be],[/twist|oblique|side plank|woodchop/,'side|abs'],[/plank|crunch|sit.?up|dead bug|knee raise|leg raise|hollow|\babs?\b/,BY.co]];
const cut=s=>s.split('|').map(x=>x.split(' ').filter(Boolean)),hit=(typeof BRAIN!=='undefined'?BRAIN.X:[]).reduce((o,x)=>(BY[x.p]&&(o[x.n.toLowerCase()]=BY[x.p]),o),{});for(const k in ONE)hit[k.toLowerCase()]=ONE[k];
/* exercises with a video use the researched table, so the map and the videos always agree. Cardio isn't counted in sets */const seen=n=>typeof WORKS==='undefined'||(WORKS.TIMED.has(n)&&n!=='Farmer carry')?null:WORKS.groups(n);if(typeof WORKS!=='undefined')for(const n in WORKS.T){const g=seen(n);if(g)hit[n.toLowerCase()]=g.map(x=>x.join(' ')).join('|')}
/* [main, helpers] for an exercise, or null when we can't tell */
const of=n=>{const k=String(n||'').toLowerCase().trim();if(!k)return null;const h=hit[k]||WORD.find(w=>w[0].test(k))?.[1];return h?cut(h):null};
const sets=x=>x.t?0:Math.min(20,Array.isArray(x.sets)&&x.sets.length||+x.s||0);
/* moves: [{d:'2026-01-02',at:'10:00',ex:[...]}]. now: a Date. days: how far back to count */
const read=(moves,now,days=7)=>{const m={},un=new Set;for(const k in M)m[k]={n:0,ex:{},last:null,big:0};let last=null,N=0,other=0;
 for(const w of moves){const at=new Date(`${w.d}T${/^\d\d:\d\d$/.test(w.at)?w.at:'12:00'}`),h=(now-at)/36e5;if(!(h>-24))continue;const inn=Math.round((new Date(now.getFullYear(),now.getMonth(),now.getDate(),12)-new Date(w.d+'T12:00'))/864e5)<days,here={};let any=0;
  for(const x of w.ex||[]){const s=sets(x);if(!s)continue;any=1;const g=of(x.n);if(!g){if(inn)un.add(x.n);continue}if(inn)N+=s;g.forEach((L,i)=>L.forEach(k=>{const v=i?s/2:s;here[k]=(here[k]||0)+v;if(inn){m[k].n+=v;m[k].ex[x.n]=(m[k].ex[x.n]||0)+v}}))}
  if(any){if(!last||at>last)last=at}else if(inn&&w.m)other++;
  /* a single helper set is too little to need a rest */for(const k in here)if(here[k]>=2){const need=here[k]>=6?72:48,left=need-Math.max(0,h),q=m[k];if(!q.last||at>q.last)q.last=at;if(left>0&&left>(q.left||0)){q.left=left;q.need=need}}}
 for(const k in m){const q=m[k];q.n=Math.round(q.n*2)/2;q.lv=q.n<.5?0:q.n<5?1:q.n<10?2:q.n<20?3:4;q.left=q.left||0;q.rest=q.left<=0?0:q.left>24?2:1}
 return{m,last,sets:N,other,un:[...un],rested:Object.values(m).filter(q=>!q.rest).length,order:Object.keys(M).sort((a,b)=>m[b].n-m[a].n)}};
/* a plan or one workout: which muscles it is for */
const plan=ex=>{const r=read([{d:'2026-01-02',at:'10:00',ex:ex.map(x=>x.t?{t:x.t}:{n:x.n,s:+x.s||(x.sets?.length??0)})}],new Date('2026-01-02T11:00'),1),t=Math.max(1,...Object.values(r.m).map(q=>q.n));for(const k in r.m){const q=r.m[k];q.lv=q.n<.5?0:q.n>=t*.75?3:q.n>=t*.4?2:1}return r};
/* ---- the figure. Our own drawing: one half is drawn, and the other is its mirror image */
const SK='M100 6C114 6 122 16 122 29C122 41 115 51 109 54L109 60C111 65 118 67 126 69C140 71 150 79 152 92C154 103 154 114 157 128C162 142 166 158 168 174C172 181 176 189 174 197C172 204 165 205 161 199C158 192 157 184 154 174C148 158 143 146 139 130C137 122 136 116 135 111C134 124 131 135 130 148C130 160 134 170 136 184C140 205 138 226 133 246C131 256 131 264 133 276C135 294 131 316 126 336C125 344 126 349 131 355C135 361 131 366 123 366L111 366C107 365 107 358 108 350C109 336 107 320 105 304C104 290 106 276 105 262C104 242 102 222 100 204Z';
const F={
shoulder:['M121 72C137 71 149 79 150 93C151 101 150 106 148 110C142 107 137 99 133 90C130 82 126 77 121 72Z'],
chest:['M101.500 77C108 71 118 72 125 79C130 86 134 95 134 103C129 111 117 114 108 111C104 110 101.500 107 101.500 103Z'],
biceps:['M137 104C142 109 147 113 150 115C153 125 154 133 152 140C147 142 143 137 141 129C138 119 136 111 137 104Z'],
forearm:['M144 141C148 145 153 145 156 141C161 151 164 162 165 173C162 176 159 175 157 172C151 161 147 151 144 141Z'],
abs:['M101.500 115L110 115C113 115 114 117 114 120L114 125C114 127 112 128 110 128L101.500 128Z','M101.500 131L110 131C113 131 114 133 114 135L114 141C114 143 112 144 110 144L101.500 144Z','M101.500 147L110 147C113 147 114 149 114 151L114 157C114 159 112 160 110 160L101.500 160Z','M101.500 163L113 163C114 174 109 186 101.500 194Z'],
side:['M117.500 116C123 115 129 112 133 109C133 122 129 135 127 148C127 156 129 163 131 170C126 175 120 174 117.500 169Z'],
quads:['M124 181C131 179 134 186 135 197C137 214 135 230 130 244C127 246 124 242 123 234C120 216 119 197 124 181Z','M119 184C117 202 119 220 120 236C119 247 112 250 109 243C107 233 107 224 109 214C112 203 116 194 119 184Z'],
inner:['M102.500 200C107 196 112 191 115 187C113 197 107 206 105.500 222C103.500 215 102.500 207 102.500 200Z'],
calves:['M129 266C132 278 131 296 126 312C122 302 123 281 129 266Z','M109 268C106 282 106 296 110 310C114 299 114 282 109 268Z']};
const B={
back:['M100 57L108 57C109 65 115 69 123 72C124 82 118 94 112 106C108 114 104 121 100 126Z'],
shoulder:['M126 72C139 72 149 80 150 93C151 101 150 106 148 110C141 107 134 100 129 91C126 84 125 77 126 72Z'],
lats:['M126 91C130 99 134 105 134 112C132 125 129 137 126 147C117 144 108 137 104 128C111 117 120 104 126 91Z'],
triceps:['M136 104C142 109 147 112 151 113C154 124 155 133 152 141C147 142 142 137 140 129C137 119 135 111 136 104Z'],
forearm:F.forearm,
lower:['M101.500 132C106 141 115 148 125 151C125 159 127 164 129 169C121 166 110 167 101.500 173Z'],
glutes:['M101.500 178C109 171 123 170 131 175C137 185 138 198 134 208C124 215 109 214 101.500 206Z'],
hams:['M120 217C126 217 131 215 134 212C136 226 134 240 130 253C127 257 123 251 122 244C120 235 119 226 120 217Z','M105 212C109 215 113 217 117 217C117 227 118 237 117 246C115 254 110 256 108 250C105 238 104 225 105 212Z'],
calves:['M121 264C129 263 133 276 131 291C130 303 126 311 122 311C120 296 119 280 121 264Z','M117 264C109 263 105 276 106 291C107 303 112 312 116 312C118 296 118 280 117 264Z']};
let id=0;
/* o: {m, by:'lv'|'rest', tap:attribute to put on each muscle, sel, face} */
const body=(P,o,name)=>{const half=(k,d)=>d.map(x=>`<path d="${x}"/><path d="${x}" transform="matrix(-1 0 0 1 200 0)"/>`).join('');return`<svg viewBox="22 0 156 372" class="mb9 ${o.by==='rest'?'rs':''}" ${o.tap?'role="group"':'role="img"'} aria-label="${name}${o.tap?'':': '+(o.say||'')}"><g class="sk"><path d="${SK}"/><path d="${SK}" transform="matrix(-1 0 0 1 200 0)"/></g>${o.face?'<g class="fc" aria-hidden="true"><circle cx="92" cy="31" r="2.300"/><circle cx="108" cy="31" r="2.300"/><path d="M95 39Q100 43 105 39"/></g>':''}${Object.entries(P).map(([k,d])=>{const q=o.m[k],v=o.by==='rest'?'r'+q.rest:'l'+q.lv;return`<g class="mu ${v} ${o.sel===k?'sel':''}" ${o.tap?`${o.tap}:${k}" role="button" tabindex="0" aria-label="${M[k]}, ${o.words(k)}"`:''}>${half(k,d)}</g>`}).join('')}</svg>`};
const map=o=>`<div class="mm9 ${o.small?'sm':''}">${[[F,'Front',1],[B,'Back',0]].map(([P,n,f])=>`<figure>${body(P,{...o,face:f},n)}<figcaption>${n}</figcaption></figure>`).join('')}</div>`;
/* the muscles a workout is mostly for, in words */
const top=ex=>{const r=plan(ex);return r.order.filter(k=>r.m[k].lv>1).slice(0,5).map(k=>M[k].toLowerCase()).join(', ')};
return{M,SAY,top,of,sets,read,plan,map,BY,ONE}})();
