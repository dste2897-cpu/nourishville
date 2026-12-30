/* ---------- The camera while you do something. It stays close, near eye level and slightly to one side, and drifts a little.
   You can pick another angle, drag to go round, and pinch or scroll to get nearer. When you finish, it moves in on your face. ---------- */
const CAM=(()=>{
if(!DEMO)return{chips:()=>'',mode:'side'};
const LS=own.LS,MODES=[['side','Side'],['front','Front'],['close','Close-up'],['behind','Behind'],['room','Wide']];
/* turn from the way you face, height of the look, tilt, how much height to fit in the picture */
const SHOT={side:[.72,1.35,.15,3.9],front:[.06,1.35,.12,3.8],close:[.34,1.72,.06,2.2],behind:[Math.PI-.5,1.5,.26,4.3],room:[.3,1.6,.2,6.6]};
const LIE={side:[1.2,1.05,.24,3.5],front:[.05,1,.5,3.9],close:[.42,1.1,.66,2.5],behind:[Math.PI-.7,1.05,.42,3.9],room:[.6,1.4,.3,6.6]};
const c={mode:SHOT[LS.get('cam')]?LS.get('cam'):'side',yaw:0,z:1,open:false,mini:false,since:0,punch:0};
const set=m=>{if(!SHOT[m])return;c.mode=m;c.yaw=0;c.z=1;LS.set('cam',m);document.querySelectorAll('[data-cam]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.cam===m))};
const chips=wide=>`<div class="cmr" role="group" aria-label="Camera angle">${MODES.map(([k,n])=>`<button data-cam="${k}" aria-pressed="${c.mode===k}">${wide&&k==='room'?wide:wide&&k==='close'?'Close':n}</button>`).join('')}</div>`;
/* one camera position, sized so the character fills the free part of the screen */
const at2=(p0,face,name,ph,far=0)=>{/* lying down, the body stretches back or forward from the feet, so look at its middle, or at the face for a close-up */
 const L=you.i?.rotation.x,flat=L<-1.2?-1:L>1.2?1:0,p=flat?{x:p0.x,z:p0.z+flat*(name==='close'?2:1.25)}:p0,s=flat?LIE[name]:SHOT[name],card=$('#card').getBoundingClientRect(),h=innerHeight,fh=ph?Math.max(150,card.top-40):h*.86,f=ph?.44:.4,side=ph?1:1;let d=s[3]*(1+far)*c.z*h/(2*Math.tan(f)*fh);const yw=face+s[0]*side+c.yaw+(calm||name==='room'?0:sin(last*.17)*.07);let pt=s[2];
 /* stay inside the walls */if(SPOTS2()[at]&&!OUTS[at]){const[xa,xb,za,zb]=GY.walls(),ux=sin(yw)*Math.cos(pt),uz=Math.cos(yw)*Math.cos(pt),lim=Math.min(ux>0?(xb-p.x)/ux:ux<0?(xa-p.x)/ux:99,uz>0?(zb-p.z)/uz:uz<0?(za-p.z)/uz:99);if(d>lim){const k=Math.max(1.9,lim);pt=Math.min(.75,pt+(d-k)*.07);d=Math.max(k,Math.min(d,k/Math.cos(pt)*.98))}}
 return[[p.x,s[1],p.z],0,0,pt,f,d,yw]};const SPOTS2=()=>GY.SPOTS;
/* 0 to 1 with a small overshoot, for the move in at the end */
const pop2=x=>{x=Math.max(0,Math.min(1,x));const q=x-1;return 1+2.2*q*q*q+1.2*q*q};
const won=()=>view==='done'&&res&&!res.unwell&&(res.full||res.m>0||S.me?.last?.sets>0)&&S.me?.status==='active';
const here=()=>!ses&&!IN.free&&!!SPOTS2()[at]&&GY.seat>=0&&(view==='room'||view==='session'),oldcam=roomcam,oldpan=roompan,oldroom=roomf;let cheerOn=false,doneAt=0;
roomcam=function(ph){if(!you||!cur)return oldcam(ph);if(IN.free&&GY.SPOTS[at]&&!won())return IN.cam(ph);const p=you.g.position,face=LOOPS[at]?you.g.rotation.y:0;
 if(won()){const e=calm?1:pop2((last-doneAt)/1.5);return at2(p,face,'close',ph,(1-e)*1.1-Math.min(.1,(last-doneAt)*.008))}
 if(at==='home'&&HS.h.step==='score'&&!you.path?.length&&!HS.h.sc)return at2(p,0,'close',ph,.35);
 if(ses&&SPOTS2()[at]){if(you.path?.length&&!LOOPS[at])return at2(p,0,'side',ph,.25);if(c.punch>last)return at2(p,face,'close',ph,.12);return at2(p,face,c.mode,ph)}
 /* at your spot, before you start and after you stop: stay with you, not with the room */if(here())return at2(p,you.path?.length?0:face,c.mode==='room'?'side':c.mode,ph,you.path?.length?.2:-.12);
 return oldcam(ph)};
roompan=function(d){if(ses&&SPOTS2()[at]||here()||won()){c.yaw-=d*.009;return true}return oldpan?.(d)};
/* arms up and a jump. Used when a session or an exercise is finished */
const cheer=(p,t,y=.06)=>{const j=Math.abs(sin(t*6.4));p.al.rotation.set(0,0,-2.5-sin(t*12.8)*.18);p.ar.rotation.set(0,0,2.5+sin(t*12.8)*.18);p.l.rotation.x=p.r.rotation.x=0;p.g.position.y=y+j*.3};
roomf=function(t,dt,busy){const w=you&&cur&&won();/* stay put and face the camera while you celebrate */if(w&&SPOTS2()[at]&&!LOOPS[at]){you.path=[];you.landed=true}const r=oldroom(t,dt,busy);if(!you||!cur)return r;if(w&&!cheerOn){doneAt=t;if(/Tap Finish again/.test($('#toast').textContent))$('#toast').hidden=true;c.yaw=0;c.z=1}cheerOn=w;const y=.06;if(!you.path?.length&&(w&&t-doneAt<3.4||c.punch>t)&&!calm){if(w)you.wave=0;cheer(you,t,y)}else if(w||c.was)you.g.position.y=y;c.was=c.punch>t;clearView();return r};
/* people and machines between the camera and you step out of the picture */
const between=(x,z,r)=>{const q=you.g.position,L0=you.i?.rotation.x||0,p={x:q.x,z:q.z+(L0<-1.2?-1.25:L0>1.2?1.25:0)},dx=cam.position.x-p.x,dz=cam.position.z-p.z,L=dx*dx+dz*dz||1,k=((x-p.x)*dx+(z-p.z)*dz)/L;if(Math.hypot(x-cam.position.x,z-cam.position.z)<r+1.3)return true;return k>.12&&k<1.05&&Math.hypot(x-p.x-dx*k,z-p.z-dz*k)<r};
function clearView(){const S2=SPOTS2()[at];if(!S2)return;const on=(ses||won()||IN.free||here())&&!(c.mode==='room'&&ses&&LOOPS[at]);for(const p of cur.folk){const hide=on&&between(p.g.position.x,p.g.position.z,1.75);p.g.visible=!hide}if(cur.g.st)cur.g.st.forEach((q,i)=>{const s=S2[i];q.v.visible=!on||(i===GY.seat?!won():!between(s.x,s.z,1.5))});for(const o of tags)if(o.p===you)o.far=!!on&&!IN.free;const m=on&&!IN.free&&c.mode!=='room';for(const o of tags)if(o.p!==you&&cur.folk.includes(o.p))o.far=won()||m&&(o.p.g.position.distanceTo(you.g.position)<3.2)}
/* ---- buttons over the scene */
const bar=document.createElement('div');bar.id='cams';bar.hidden=true;document.body.append(bar);let sig='';
const ui=()=>{const on=!!(ses&&view==='session'&&!stopping&&at!=='street'&&!no3d&&!food?.on),k=on+'|'+c.open+'|'+c.mini+'|'+c.mode,cd=$('#card');cd.classList.toggle('mini',on&&c.mini);if(on){const ph=innerWidth<=760,b=cd.getBoundingClientRect();bar.style.bottom=ph?innerHeight-b.top+8+'px':'20px'}if(k===sig)return;sig=k;bar.hidden=!on;if(!on){c.open=false;bar.innerHTML='';return}const f=document.activeElement?.dataset?.cm;bar.innerHTML=`${c.open?chips():''}<div class="cmb"><button data-cm="open" aria-expanded="${c.open}"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M4 7h3l2-2.5h6L17 7h3a1.5 1.5 0 0 1 1.5 1.5v9A1.5 1.5 0 0 1 20 19H4a1.5 1.5 0 0 1-1.5-1.5v-9A1.5 1.5 0 0 1 4 7z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="13" r="3.6" fill="none" stroke="currentColor" stroke-width="2"/></svg>${MODES.find(m=>m[0]===c.mode)[1]}</button><button data-cm="mini" aria-pressed="${c.mini}">${c.mini?'Show workout':'Just watch'}</button></div>`;if(f)bar.querySelector(`[data-cm="${f}"]`)?.focus({preventScroll:true})};
document.addEventListener('click',e=>{const b=e.target.closest('[data-cam],[data-cm]');if(!b)return;if(b.dataset.cam){set(b.dataset.cam);if(bar.contains(b)){c.open=false;ui();bar.querySelector('[data-cm=open]')?.focus({preventScroll:true})}return}if(b.dataset.cm==='open')c.open=!c.open;else c.mini=!c.mini;ui()});
/* pinch and scroll to move nearer */
const near=f=>{c.z=Math.max(.6,Math.min(1.7,c.z*f))},P=new Map;let gap=0;
addEventListener('wheel',e=>{if(ses&&at!=='street'&&e.target.tagName==='CANVAS')near(Math.exp(Math.max(-60,Math.min(60,e.deltaY))*.002))},{passive:true});
addEventListener('pointerdown',e=>{if(e.target.tagName==='CANVAS'){P.set(e.pointerId,[e.clientX,e.clientY]);gap=0}});for(const k of['pointerup','pointercancel'])addEventListener(k,e=>{P.delete(e.pointerId);gap=0});
addEventListener('pointermove',e=>{if(!P.has(e.pointerId)||!ses)return;P.set(e.pointerId,[e.clientX,e.clientY]);if(P.size===2){const[a,b]=[...P.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(gap)near(gap/d);gap=d}});
return Object.assign(c,{set,chips,ui,cheer,SHOT,won,done(){c.punch=last+2.1}})})();
