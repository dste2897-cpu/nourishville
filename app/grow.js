/* ---------- The planting beds in Harmony Garden. A plant grows one step on each day you log a vegetable, once a day at most.
   Nothing ever wilts, there is no way to pay to go faster, and what you pick is a free decoration for your house ---------- */
const GDN=DEMO&&(()=>{
/* id, name in the ground, name of the decoration, garden level, days with a vegetable, colour, second colour, how it grows */
const PL=[['tulip','Tulips','Tulip pot',2,3,'#ff6f8f','#ffd25a','tulip'],['daisy','Daisies','Daisy pot',2,3,'#ffffff','#ffc93a','daisy'],['lav','Lavender','Lavender pot',2,3,'#a98be8','#8f6fd6','spike'],['sun','Sunflowers','Sunflower pot',2,4,'#ffc02e','#7a4a24','sun'],
['tom','Tomatoes','Tomato plant',3,4,'#e8452f','#5cb85c','fruit'],['chili','Chili peppers','Chili plant',3,4,'#ff5a2e','#ffb52e','fruit'],['orch','Orchids','Orchid',4,5,'#f3a6dc','#d9559f','orchid'],['lemon','Lemon tree','Little lemon tree',5,6,'#ffe04a','#4f9a4a','tree'],
['moon','Moon lilies','Moon lily',6,6,'#dfe6ff','#fff3b0','lily'],['rain','Rainbow roses','Rainbow rose',7,7,'#ff7a8a','#7ab8ff','rose'],['gold','Golden sunflowers','Golden sunflower',8,7,'#ffd75a','#fff0a8','sun']].map(a=>({k:a[0],n:a[1],one:a[2],lv:a[3],days:a[4],c:a[5],c2:a[6],how:a[7],rare:a[3]>=6})),pl=k=>PL.find(p=>p.k===k);
const lv=()=>own.F.b.garden.lv,count=(l=lv())=>l<2?0:l<3?2:l<4?3:l<6?4:6;
const grown=b=>{const t=own.TD,S=own.F.S;let n=0;for(const d in S)if(d>=b.d&&d<=t&&S[d].groups?.has?.('veg'))n++;return n};
/* what is saved may come from a backup file, so every part is checked */
const beds=()=>Array.from({length:count()},(_,i)=>{const b=own.P.beds[i],p=b&&pl(b.k);if(!p||!/^\d{4}-\d\d-\d\d$/.test(b.d))return{i};const g=Math.min(p.days,grown(b));return{i,p,g,left:p.days-g,done:g>=p.days,s:g>=p.days?3:g/p.days>=.5?2:g?1:0}});
const ripe=()=>beds().filter(b=>b.done),fed=()=>!!own.F.today.groups.has('veg');
/* one drawing, used in the ground, in pots and on the map. s is the stage, 0 seed to 3 in full bloom. put.b is a ball, put.c a stem */
const draw3=(p,s,o,seed=0)=>{const L='#58b053',D='#3f9246',b=(r,c,x,y,z,k=1)=>o.b(r,c,x,y,z,k),c=(r,h,q,x,y,z,t=0)=>o.c(r,h,q,x,y,z,t);
 if(s===0){b(.05,'#6b4526',0,.03,0,.6);b(.045,L,.03,.1,0,1.4);return}if(s===1){c(.025,.24,L,0,0,0);b(.09,L,-.09,.24,0,.5);b(.09,'#7ac966',.09,.26,0,.5);return}
 const f=s===3,H=f?1:.68,ring=(n,R,r,q,x,y,z,k=.55)=>{for(let i=0;i<n;i++){const a=i/n*6.283;b(r,q,x+Math.cos(a)*R,y+Math.sin(a)*R,z,k===.55?1:k)}};
 const st=[[-.2,.05,.9],[.18,.1,1],[0,-.14,1.12],[-.04,.22,.78]];
 if(p.how==='tulip')st.forEach(([x,z,h],i)=>{c(.03,.62*h*H,L,x,0,z);b(.1,D,x+.07,.2,z,1.8);b(f?.13:.08,f?(i%2?p.c2:p.c):'#9fd48a',x,.68*h*H,z,1.35)});
 else if(p.how==='daisy')st.forEach(([x,z,h])=>{const y=.6*h*H;c(.022,y,L,x,0,z);b(.1,D,x-.06,.14,z,.7);if(f){ring(6,.11,.075,p.c,x,y+.04,z+.02);b(.075,p.c2,x,y+.04,z+.06)}else b(.07,'#cfe8b8',x,y,z)});
 else if(p.how==='spike')[...st,[.26,-.1,.85],[-.28,-.08,.95]].forEach(([x,z,h])=>{const y=.42*h*H;c(.02,y,L,x,0,z);b(.11,'#8fb99a',x,.1,z,1.2);for(let i=0;i<(f?5:2);i++)b(.075-.008*i,f?(i%2?p.c:p.c2):'#b9c9a8',x,y+i*.095,z)});
 else if(p.how==='sun')(f?[[-.19,.03,.9],[.19,-.03,1.12]]:[[0,0,1]]).forEach(([x,z,h])=>{const y=1.02*h*H;c(.04,y,L,x,0,z);b(.15,D,x-.13,y*.4,z,.5);b(.15,L,x+.13,y*.58,z,.5);if(f){ring(9,.2,.085,p.c,x,y,z+.03);b(.16,p.c2,x,y,z+.07)}else b(.12,'#a9d46a',x,y,z,.9)});
 else if(p.how==='fruit'){c(.03,1.05*H,'#a8784a',0,0,-.05);for(const[x,y,z,r]of[[0,.3,0,.27],[-.13,.56,.04,.23],[.14,.62,-.02,.23],[0,.86,0,.19]])b(r,y>.5?L:D,x,y*H,z,.95);if(f)[[-.2,.32,.2],[.17,.36,.21],[0,.56,.24],[.24,.66,.16],[-.2,.7,.16],[.03,.88,.18]].forEach(([x,y,z],i)=>b(p.k==='chili'?.06:.095,i%3===2?p.c2:p.c,x,y,z,p.k==='chili'?2.1:.95));else for(const[x,z]of[[-.1,.2],[.13,.18]])b(.05,'#fff3a8',x,.42,z)}
 else if(p.how==='orchid'){for(const x of[-.17,.17])b(.17,D,x,.08,0,.45);for(const[t,h]of f?[[-.24,.95],[.2,1.12]]:[[0,.7]]){c(.025,h,L,t*.35,0,0,-t);for(let i=0;i<(f?4:2);i++){const x=t*.9+(t<0?-1:1)*i*.075,y=h*(.98-i*.1);if(f){ring(5,.07,.058,p.c,x,y,.06);b(.04,p.c2,x,y,.11)}else b(.045,'#cfe0a8',x,y,.03)}}}
 else if(p.how==='tree'){c(.055,.72*H,'#9a6a3e',0,0,0);for(const[x,y,z,r]of[[0,.98,0,.34],[-.2,.84,.08,.24],[.22,.86,.05,.25],[.02,1.2,-.02,.22]])b(r,y>.95?L:D,x,y*H,z,.92);if(f)[[-.26,.82,.25],[.1,.8,.3],[.33,.95,.2],[-.08,1.08,.31],[.15,1.24,.17]].forEach(([x,y,z])=>b(.085,p.c,x,y,z,1.2))}
 else if(p.how==='lily'){for(const x of[-.2,.2])b(.19,D,x,.1,.02,.6);(f?[[-.18,.05,.85],[.17,.02,1.05]]:[[0,0,.8]]).forEach(([x,z,h])=>{const y=.86*h*H;c(.032,y,L,x,0,z);if(f){ring(6,.14,.095,p.c,x,y,z);b(.085,p.c2,x,y,z+.08);b(.035,'#ffffff',x+.24,y+.2,z);b(.028,'#ffffff',x-.23,y+.1,z+.1)}else b(.1,'#c9d4e8',x,y,z,1.5)})}
 else{const Q=['#ff7a8a','#ffb35a','#ffe066','#8fdc7a','#7ab8ff','#b99aff'];c(.04,.4*H,'#8a5f3a',0,0,0);for(const[x,y,z,r]of[[0,.46,0,.3],[-.2,.38,.06,.21],[.2,.4,.04,.21],[0,.72,-.03,.21]])b(r,y>.45?L:D,x,y*H,z,.9);[[-.26,.46,.2],[.02,.44,.29],[.27,.5,.18],[-.13,.68,.22],[.16,.72,.2],[0,.93,.09]].forEach(([x,y,z],i)=>{b(f?.115:.05,f?Q[i]:'#bfe0a8',x,y*H,z,.9);if(f)b(.06,'#ffffff',x,y+.02,z+.075,.8)})}
};
/* adapters: the house and small pictures, or the map */
const inHouse=v=>({b:(r,c,x,y,z,k)=>ball(v,r,c,x,y,z,1,k,1),c:(r,h,q,x,y,z,t)=>{const o=cyl(v,r*.8,r,h,q,x,y+h/2,z,8);if(t){o.rotation.z=t;o.position.x+=-Math.sin(t)*h/2}}});
const pot3=(v,p,c)=>{cyl(v,.3,.23,.42,c,0,.21,0,26);cyl(v,.33,.33,.09,c,0,.42,0,26);cyl(v,.28,.28,.03,'#6b4526',0,.455,0,22);const g=new T.Group();g.position.y=.46;g.scale.setScalar(p.how==='tree'?1.15:1);v.add(g);draw3(p,3,inHouse(g))};
const bed3=(b)=>{const v=new T.Group();soft(v,1.5,.34,1.05,'#b9773f',0,.17,0,.06);soft(v,1.32,.06,.88,'#6b4526',0,.35,0,.02);if(b.p)for(const x of[-.34,.34]){const g=new T.Group();g.position.set(x,.37,0);v.add(g);draw3(b.p,b.s,inHouse(g))}return v};
/* for browsers without 3D */
const flat=b=>`<svg viewBox="0 0 84 66" aria-hidden="true"><rect x="8" y="44" width="68" height="16" rx="5" fill="#b9773f"/><rect x="12" y="42" width="60" height="7" rx="3" fill="#6b4526"/>${b.p?[26,42,58].map(x=>b.s===0?`<circle cx="${x}" cy="41" r="2.4" fill="#58b053"/>`:`<path d="M${x} 43V${43-b.s*9}" stroke="#3f9246" stroke-width="3"/><circle cx="${x}" cy="${43-b.s*9}" r="${b.s===3?8:3.5}" fill="${b.s===3?b.p.c:'#9fd48a'}" stroke="#3f9246" stroke-width="${b.s===3?1:0}"/>`).join(''):''}</svg>`;
const shots={},pic=b=>{if(no3d||!GY.snap)return flat(b);const k=(b.p?.k||'-')+(b.s??'');const u=shots[k]??=GY.snap(bed3(b),252,198,'#cdeeb0');return u?`<img src="${u}" alt="">`:flat(b)},won=p=>{if(no3d)return flat({p,s:3});const u=shots['w'+p.k]??=GY.snap((()=>{const v=new T.Group();pot3(v,p,'#d9825a');return v})(),252,198,'#fbeccb');return u?`<img src="${u}" alt="">`:flat({p,s:3})};
const plant=(i,k)=>{const p=pl(k);if(!p||p.lv>lv()||i<0||i>=count()||beds()[i].p)return false;own.write([['profile','bed-'+i,{k,d:own.TD}]]);return true};
const pick=i=>{const b=beds()[i];if(!b?.done)return null;own.write([['profile','bed-'+i,null],['profile',own.id('hv'),{k:b.p.k,at:own.TD}]]);return b.p};
const have=k=>own.P.hv.filter(h=>h.k===k).length;
return{PL,pl,lv,count,beds,ripe,fed,draw3,pot3,pic,won,plant,pick,have,sig:()=>beds().map(b=>b.p?b.p.k+b.s:'-').join()}})();
