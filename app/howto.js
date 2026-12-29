/* ---------- Showing the trainer: body, equipment, the player, and the written steps ---------- */
HOW=(()=>{const T=window.THREE,PI=Math.PI;/* the food screens use T for today */
/* [get ready, watch out for]. The movement itself is worded in trainer.js, so the words and the picture always agree */
const TIP={
'Bench press':['Lie with your eyes under the bar, feet flat. Grip a little wider than your shoulders.','Don\'t bounce the bar off your chest. Use the safety bars or a spotter.'],
'Close-grip bench press':['Same as a bench press, with your hands about shoulder width apart.','Going much narrower strains your wrists.'],
'Dumbbell bench press':['Sit with the weights on your thighs, then lie back and bring them up with you.','Don\'t drop your elbows far below the bench.'],
'Incline press':['Set the bench to about 30 degrees. Grip a little wider than your shoulders.','Keep your back on the bench. Use the safety bars or a spotter.'],
'Incline dumbbell press':['Set the bench to about 30 degrees. Start with the weights over your shoulders.','Don\'t let the weights drift toward your face.'],
'Chest-supported row':['Lie face down on an incline bench and let your arms hang.','Keep your chest on the bench and your neck relaxed.'],
'Back squat':['Rest the bar on your upper back, not your neck. Feet about shoulder width.','Keep your heels down and your knees in line with your toes. Set the safety bars.'],
'Front squat':['Rest the bar on the front of your shoulders with your elbows high.','If your elbows drop, the bar rolls. Go lighter.'],
'Overhead press':['Hold the bar at your collarbone. Squeeze your backside and brace your middle.','Don\'t lean back to finish the lift.'],
'Rack pull':['Set the bar on the pins just above your knees. Stand close to it.','Keep your back flat. Don\'t lean back at the top.'],
'Deadlift':['Stand with the bar over the middle of your feet. Hips back, back flat, arms straight.','If your back rounds, stop and use less weight.'],
'Romanian deadlift':['Stand tall holding the bar. Bend your knees a little and keep them there.','Stop when you feel the back of your thighs stretch. Keep the bar close.'],
'Barbell row':['Bend forward with a flat back and soft knees. Let the bar hang.','Don\'t jerk your body up to move the bar.'],
'Hip thrust':['Rest your upper back on a bench, with a padded bar across your hips.','Stop when your body is flat. Don\'t arch your back.'],
'Trap bar deadlift':['Stand in the middle of the bar. Hips back, chest up, hold the handles.','Keep your back flat all the way.'],
'Farmer carry':['Pick up two weights with a flat back, then stand tall.','Don\'t lean or let your shoulders creep up. Clear your path first.'],
'Bar curl':['Stand tall with your elbows by your sides.','If you have to swing, the bar is too heavy.'],
'Skull crusher':['Lie down and hold the bar over your shoulders.','Move slowly, and keep your elbows pointing up.'],
'Shoulder press':['Sit tall with the weights beside your ears.','Don\'t arch your lower back off the seat.'],
'Lateral raise':['Stand tall with light weights and a small bend in your elbows.','Stop at shoulder height. No swinging.'],
'Dumbbell curl':['Stand tall, palms facing forward, elbows by your sides.','Keep your elbows still.'],
'Dumbbell row':['Put one hand on a bench. Keep your back flat.','Don\'t twist your body to lift the weight. Do both sides.'],
'Goblet squat':['Hold one weight against your chest. Feet a little wider than your hips.','Keep your heels down and your chest up.'],
'Lunge':['Take a long step so both feet point forward.','Keep your front knee over your foot. Hold something steady if you wobble. Do both sides.'],
'Kettlebell swing':['Stand with your feet wide. Fold at your hips and hold the bell.','It\'s a hip movement, not a squat or an arm lift. Keep your back flat.'],
'Turkish get-up':['Learn it with no weight first. Keep your eyes on your raised hand.','Take your time, and stop if your arm wobbles. Do both sides.'],
'Smith squat':['Rest the bar on your upper back. Put your feet slightly in front of you.','Turn the bar to unlock it, and set the safety stops first.'],
'Smith press':['Set the bench so the bar comes down to the middle of your chest.','Set the safety stops just above your chest.'],
'Smith lunge':['Bar on your upper back, one foot forward and one back.','Set the safety stops first. Do both sides.'],
'Machine chest press':['Set the seat so the handles line up with the middle of your chest.','Don\'t let your shoulders roll forward.'],
'Machine shoulder press':['Set the seat so the handles start beside your ears.','Keep your back against the pad.'],
'Chest fly':['Set the seat so your hands are at chest height. Bend your elbows slightly.','Don\'t let the arms pull you back too far.'],
'Rear delt fly':['Sit facing the pad with your arms out in front.','Go light, and keep your shoulders down.'],
'Lat pulldown':['Set the pad snug on your thighs. Hold the bar wider than your shoulders.','Pull to your chest, never behind your neck.'],
'Close-grip pulldown':['Use the narrow handle and set the pad snug on your thighs.','Don\'t swing your body to pull.'],
'Seated row':['Set the chest pad so you can just reach the handles.','Keep your chest on the pad and your shoulders down.'],
'Assisted pull-up':['Choose a weight that helps you. More weight makes it easier. Kneel on the pad.','Step on and off carefully, because the pad moves.'],
'Assisted dip':['Choose a weight that helps you. More weight makes it easier. Kneel on the pad.','Don\'t sink deeper than feels comfortable in your shoulders.'],
'Leg press':['Sit with your back and hips flat on the pad, feet shoulder width.','Don\'t lock your knees or let your hips lift off the seat.'],
'Calf press':['On the leg press, put the balls of your feet on the lower edge.','Keep a tiny bend in your knees. Leave the safety catch on.'],
'Leg extension':['Line your knees up with the hinge. The pad sits just above your feet.','Don\'t kick. Slow down if your knees feel it.'],
'Leg curl':['Line your knees up with the hinge. The pad sits behind your ankles.','Don\'t let the weight snap back.'],
'Hip abduction':['Sit back with the pads on the outside of your knees.','Move slowly both ways.'],
'Hip adduction':['Sit back with the pads on the inside of your knees.','Start with your legs only as wide as feels easy.'],
'Calf raise':['Stand with the balls of your feet on the step and your shoulders under the pads.','Pause at the top. Don\'t bounce.'],
'Back extension':['Set the pad just below your hips so you can fold forward.','Stop when you are straight. Don\'t lean back past that.'],
'Triceps pushdown':['Stand close to the cable with your elbows by your sides.','Only your forearms move.'],
'Face pull':['Set the rope at face height and step back.','Go light, and lead with your hands, not your lower back.'],
'Cable curl':['Set the cable at the bottom. Stand tall with your elbows by your sides.','Don\'t lean back.'],
'Cable row':['Sit with your knees soft and your back tall.','Don\'t rock back and forth.'],
'Pallof press':['Stand side-on to the cable and hold the handle at your chest.','The cable tries to turn you. Stay facing forward. Do both sides.'],
'Cable fly':['Stand between the cables with one foot forward and your elbows slightly bent.','Keep the same bend in your elbows all the way.'],
'Cable lateral raise':['Stand side-on to a low cable and hold it in your far hand.','Go light. Stop at shoulder height. Do both sides.'],
'Treadmill walk':['Clip on the safety key. Stand on the sides and start slow.','Hold the rails only if you need them. Slow right down before you step off.'],
'Treadmill run':['Clip on the safety key and walk for a few minutes first.','Stay near the middle of the belt. Slow right down before you step off.'],
'Incline walk':['Start flat, then raise the slope a little at a time.','Don\'t hang on the rails. Lower the slope if you need to.'],
'Bike':['Set the seat at hip height, so your knee is slightly bent at the bottom.','Don\'t lock your knees or bounce on the seat.'],
'Rowing':['Strap in your feet. Start with straight arms and a tall back.','Your legs do most of the work. Don\'t round your back.'],
'Elliptical':['Hold the handles and step on one foot at a time.','Stand tall. Don\'t lean on the handles.'],
'Stair climb':['Start slow, with your hands resting lightly on the rails.','Don\'t lean your weight on the rails.'],
'Battle ropes':['Hold one rope in each hand. Sit into a small squat.','Keep your back flat and keep breathing.'],
'Push-up':['Hands a little wider than your shoulders, body in one line.','Don\'t let your hips sag. Easier: hands on a bench, or knees down.'],
'Glute bridge':['Lie on your back with your feet flat, close to your hips.','Lift with your backside, not your lower back.'],
'Crunch':['Lie on your back with your knees bent, fingertips by your ears.','Don\'t pull on your neck. It\'s a small movement.'],
'Dead bug':['Lie on your back, arms up, knees over your hips.','If your back lifts off the floor, reach less far.'],
'Bodyweight squat':['Stand with your feet about shoulder width, arms out in front.','Keep your heels down. Go only as low as feels comfortable.'],
'Bird dog':['Hands under your shoulders, knees under your hips.','Keep your hips level. Reach long, not high.'],
'Pull-up':['Hang from the bar with your hands wider than your shoulders.','No kicking. Use the assisted machine until you can do a few.'],
'Chin-up':['Hang from the bar with your palms facing you.','Lower all the way with control.'],
'Hanging knee raise':['Hang from the bar with your legs still.','Don\'t swing. If your grip goes first, use the knee raise chair.'],
'Dip':['Hold yourself up on straight arms.','Don\'t sink deeper than feels comfortable in your shoulders.'],
'Knee raise':['Rest your forearms on the pads with your back against the chair.','Don\'t swing your legs.'],
'Step-up':['Put your whole foot on a sturdy box.','Don\'t push off hard with the back foot. Do both sides.'],
'Box squat':['Stand just in front of a sturdy box.','Touch it lightly. Don\'t drop onto it.'],
'Strap row':['Hold the straps and lean back in one straight line. Closer feet make it harder.','Don\'t let your hips sag.'],
'Strap push-up':['Hold the straps and lean forward in one straight line.','Stand more upright to make it easier.'],
'Band row':['Fix the band to something that can\'t move. Check it for tears first.','Keep your shoulders down.'],
'Band pull-apart':['Hold the band at shoulder height, arms nearly straight.','Don\'t shrug. Use a lighter band if you do.'],
'Band press':['Fix the band behind you at chest height. Check it for tears first.','Don\'t let the band snap your arms back.'],
'Band walk':['Put a small band around your legs, just above your knees.','Keep your knees apart and your steps small.'],
'Ball crunch':['Sit on the ball, then walk your feet out until it supports your lower back.','Keep your feet wide so the ball doesn\'t roll.'],
'Ball leg curl':['Lie down with your heels on the ball, then lift your hips.','If your hips drop, take a break.'],
'Ball wall squat':['Put the ball between your lower back and a wall. Feet out in front.','Keep your knees in line with your toes.'],
'Ball slam':['Use a ball made for slamming. Feet about shoulder width.','A bouncy ball can hit your face. Bend your hips and knees to pick it up.'],
'Russian twist':['Sit with your knees bent and lean back a little.','Turn from your ribs, not just your arms. Skip it if your back hurts.'],
'Foam rolling':['Sit with the roller under your calves and your hands behind you.','Roll muscles only, never joints or your lower back. Ease off if it hurts.']};
const COL={skin:'#b87a50',top:'#7a48cf',pants:'#33304a',shoe:'#fff7ea',sole:'#62c94c',hair:'#2a1a14',steel:'#c3c9d2',dark:'#3f4552',pad:'#e4573f',wood:'#d9a566',main:'#ff3d2e',help:'#ffa07f'};
let run9=null;const V9=a=>new T.Vector3(a[0],a[1],a[2]),mat9=(c,r=.62,o)=>new T.MeshStandardMaterial({color:c,roughness:r,metalness:0,...o});
/* a smooth limb: radius at each height from 0 to 1 */
const limb=(rs,l)=>new T.LatheGeometry(rs.map(([y,r])=>new T.Vector2(r,y*l)),22);
function body(g,hot){const m={};for(const k in COL)m[k]=mat9(COL[k],k==='steel'?.32:.62,k==='steel'?{metalness:.55}:0);m.main.emissive=new T.Color('#7a0f06');const mk=(geo,mm,pa=g)=>{const q=new T.Mesh(geo,mm);q.castShadow=true;pa.add(q);return q},ball=(r,mm,pa,sx=1,sy=1,sz=1,x=0,y=0,z=0)=>{const q=mk(new T.SphereGeometry(r,24,18),mm,pa);q.scale.set(sx,sy,sz);q.position.set(x,y,z);return q},grp=()=>{const q=new T.Group();g.add(q);return q};
 const mus=(k,pa,r,sx,sy,sz,x,y,z)=>{const h=hot(k);if(h)ball(r,h===2?m.main:m.help,pa,sx,sy,sz,x,y,z)};
 const hips=grp(),waist=grp(),chest=grp(),neck=grp(),head=grp();
 ball(.13,m.pants,hips,1.08,.82,.86,0,.01,0);mk(limb([[0,.115],[.35,.112],[.7,.118],[1,.13]],.24),m.top,waist).scale.set(1.04,1,.8);mk(limb([[0,.13],[.25,.142],[.55,.155],[.8,.148],[.95,.1],[1.06,.05]],.26),m.top,chest).scale.set(1.12,1,.8);ball(.131,m.top,chest,1.115,.6,.81,0,.012,0);mk(limb([[0,.052],[1,.046]],.13),m.skin,neck);
 for(const s of[1,-1]){mus('chest',chest,.075,1,.72,.5,.066*s,.165,.092);mus('lats',chest,.08,.55,1.25,.75,.118*s,.075,-.045);mus('back',chest,.075,.85,1.1,.45,.058*s,.17,-.1);mus('glutes',hips,.088,.95,.95,.85,.062*s,-.02,-.066);mus('lower',waist,.045,.75,1.7,.5,.038*s,.1,-.086);mus('side',waist,.06,.5,1.5,.95,.1*s,.13,.02);for(let i=0;i<3;i++)mus('abs',waist,.034,.95,.8,.55,.033*s,.045+i*.066,.086)}
 ball(.118,m.skin,head,.94,1.06,.98);const hr=ball(.126,m.hair,head,.98,1,1,0,.03,-.018);ball(.055,m.hair,head,1,1,1,0,.1,-.115);/* a soft face */const eye=mat9('#1f1512',.3);for(const s of[1,-1]){ball(.0135,eye,head,1,1.25,.6,.04*s,.005,.108);ball(.012,m.hair,head,1.7,.35,.5,.041*s,.037,.108);ball(.024,m.skin,head,.5,.9,.8,.11*s,0,0)}ball(.014,m.skin,head,1,1,1.1,0,-.018,.12);const sm=mk(new T.TorusGeometry(.024,.0042,8,16,PI*.8),mat9('#6b2a20'),head);sm.position.set(0,-.04,.108);sm.rotation.set(.15,0,PI*1.1);
 /* hair stays off the face */hr.geometry=new T.SphereGeometry(.126,24,18,0,PI*2,0,PI*.52);hr.rotation.x=-.42;hr.position.set(0,.02,-.008);
 const L=[1,-1].map(s=>{const ua=grp(),fa=grp(),th=grp(),sn=grp(),hd=grp(),ft=grp();mk(limb([[0,.058],[.25,.054],[.6,.046],[1,.039]],.3),m.skin,ua);ball(.064,m.top,ua,1,1,1,0,.005,0);ball(.04,m.skin,ua,1,1,1,0,.3,0);mk(limb([[0,.04],[.25,.043],[.7,.032],[1,.026]],.27),m.skin,fa);ball(.04,m.skin,hd,.85,1.15,.7);
  mk(limb([[0,.09],[.3,.085],[.7,.066],[1,.055]],.42),m.pants,th);ball(.055,m.pants,th,1,1,1,0,.42,0);mk(limb([[0,.054],[.2,.058],[.5,.05],[.85,.034],[1,.032]],.42),m.skin,sn);mk(limb([[0,.056],[.16,.062],[.3,.058]],.42),m.pants,sn);
  ball(.05,m.shoe,ft,.86,.75,1.1,0,-.025,-.005);ball(.052,m.shoe,ft,.86,.62,1.5,0,-.038,.09);const so=mk(new T.BoxGeometry(.084,.02,.235),m.sole,ft);so.position.set(0,-.069,.055);
  /* z is the side the joint bends toward */mus('shoulder',ua,.068,1.03,1.05,1.06,.004*s,.01,0);mus('triceps',ua,.047,.95,1.9,.7,0,.15,.02);mus('biceps',ua,.047,.95,1.75,.7,0,.17,-.02);mus('forearm',fa,.045,.98,1.6,.98,0,.08,0);mus('quads',th,.072,1.05,2.25,.72,0,.2,.03);mus('hams',th,.07,1.02,2.2,.7,0,.21,-.03);mus('inner',th,.06,.7,2,.9,-.035*s,.16,0);mus('calves',sn,.054,.98,1.9,.75,0,.12,-.022);return{s,ua,fa,th,sn,hd,ft}});
 const X=new T.Vector3,Y=new T.Vector3,Z=new T.Vector3,MM=new T.Matrix4,put=(o,p,y,z)=>{Y.set(...y).normalize();Z.set(...z);Z.addScaledVector(Y,-Z.dot(Y));if(Z.lengthSq()<1e-6)Z.set(0,0,1).addScaledVector(Y,-Y.z);Z.normalize();X.crossVectors(Y,Z);MM.makeBasis(X,Y,Z);o.quaternion.setFromRotationMatrix(MM);o.position.set(...p)},d=(a,b)=>[b[0]-a[0],b[1]-a[1],b[2]-a[2]];
 return{m,mk,ball,put,set(J){put(hips,J.P,J.u1,J.fw1);put(waist,J.P,J.u1,J.fw1);put(chest,J.W,J.u2,J.fw);put(neck,J.S,d(J.S,J.HD),J.fw);put(head,J.HD,J.u3,J.fh.map((x,i)=>x+J.sx[i]*0+(i===0?J.fw[0]:0)));J.s.forEach((q,i)=>{const o=L[i];put(o.ua,q.sh,d(q.sh,q.el),q.eq);put(o.fa,q.el,d(q.el,q.hd),q.eq);put(o.hd,q.hd,d(q.el,q.hd),q.eq);put(o.th,q.hp,d(q.hp,q.kn),q.kq);put(o.sn,q.kn,d(q.kn,q.an),q.kq);const a=q.f*Math.PI/180;put(o.ft,q.an,[0,Math.cos(a),Math.sin(a)],[0,-Math.sin(a),Math.cos(a)])})}}}
/* equipment: made once, then moved with the hands and feet */
function gear(g,B,d,J0){const{m,mk,ball}=B,up=[],box=(w,h,l,x,y,z,mm=m.dark,pa=g)=>{const q=mk(new T.BoxGeometry(w,h,l),mm,pa);q.position.set(x,y,z);return q},rod=(r,mm,l=1)=>mk(new T.CylinderGeometry(r,r,l,18),mm),grp=()=>{const q=new T.Group();g.add(q);return q},UP=new T.Vector3(0,1,0),dv=new T.Vector3,line=(q,a,b)=>{dv.set(b[0]-a[0],b[1]-a[1],b[2]-a[2]);const l=dv.length()||.001;q.scale.y=l;q.position.set((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2);q.quaternion.setFromUnitVectors(UP,dv.divideScalar(l))},stick=(r,mm,a,b)=>{const q=rod(r,mm);line(q,a,b);return q},mid=J=>[0,1,2].map(i=>(J.s[0].hd[i]+J.s[1].hd[i])/2),purp=mat9('#8a5bdc'),rub=mat9('#2f3440',.8),mint=mat9('#4fb59a');
 const disc=(pa,r,w,x,mm)=>{const q=mk(new T.CylinderGeometry(r,r,w,32),mm,pa);q.rotation.z=PI/2;q.position.x=x;return q},along=(f)=>up.push(f);
 for(const s of d.q){const[k,a='']=s.split(':'),n=a.split(',').map(Number);
 if(k==='mat')box(1.1,.02,2.4,0,.005,-.1,purp);
 if(k==='rest'||k==='restf'){const f=k==='rest'?-1:1,o=.142,c=[0,1,2].map(i=>J0.P[i]+J0.u1[i]*.3+J0.fw1[i]*f*o),q=box(.32,.72,.06,...c,m.pad);const flat=J0.u1[1]<.15;q.scale.y=flat?1.75:1;if(flat)q.position.z+=.12;q.rotation.x=Math.atan2(J0.u1[2],J0.u1[1]);if(f<0&&!flat)box(.36,.07,.42,0,J0.P[1]-.145,J0.P[2]+.1,m.pad);const y=flat?J0.P[1]-.17:Math.max(.12,c[1]-.12);stick(.03,m.dark,[0,.03,c[2]],[0,y,c[2]]);if(flat)stick(.03,m.dark,[0,.03,c[2]+.45],[0,y,c[2]+.45]);else if(f<0)stick(.03,m.dark,[0,.03,J0.P[2]+.15],[0,J0.P[1]-.17,J0.P[2]+.15]);box(.4,.04,.08,0,.02,c[2])}
 if(k==='seat'){box(.36,.07,.4,0,J0.P[1]-.145,J0.P[2]+.02,m.pad);stick(.035,m.dark,[0,.02,J0.P[2]],[0,J0.P[1]-.17,J0.P[2]])}
 if(k==='block')box(n[3]||.6,n[0],n[2]||.4,0,n[0]/2,n[1],m.wood);
 if(k==='rack')for(const s2 of[1,-1]){box(.05,n[0]+.1,.05,.62*s2,(n[0]+.1)/2,n[1]);box(.05,.04,.4,.62*s2,.02,n[1])}
 if(k==='pins')for(const s2 of[1,-1]){box(.05,1.6,.05,.62*s2,.8,n[1]-.12);box(.05,.04,.4,.62*s2,n[0]-.03,n[1]+.02)}
 if(k==='smith')for(const s2 of[1,-1]){stick(.02,m.steel,[.7*s2,0,J0.s[0].hd[2]],[.7*s2,2,J0.s[0].hd[2]]);box(.08,.04,.9,.7*s2,.02,J0.s[0].hd[2]);box(.08,.04,.08,.7*s2,2,J0.s[0].hd[2])}
 if(k==='bb'||k==='ez'||k==='bar'||k==='trap'){const q=grp(),w=k==='bb'?1.9:k==='ez'?1.05:k==='bar'?.95:1.3;if(k==='trap'){for(const z of[.24,-.24])disc(q,.014,.5,0,m.steel).position.z=z;for(const s2 of[1,-1]){const h=mk(new T.CylinderGeometry(.016,.016,.5,12),m.steel,q);h.rotation.x=PI/2;h.position.x=.3*s2;disc(q,.016,.4,.62*s2,m.steel);disc(q,.2,.05,.58*s2,rub);disc(q,.2,.05,.64*s2,m.pad)}}else{disc(q,k==='bar'?.016:.014,w,0,m.steel);if(k!=='bar')for(const s2 of[1,-1]){const e=k==='bb'?.68:.36;disc(q,k==='bb'?.21:.11,.045,e*s2,rub);disc(q,k==='bb'?.16:.085,.045,(e+.05)*s2,m.pad)}}along(J=>{const c=mid(J);q.position.set(...c)})}
 if(k==='fixbar'){const q=disc(g,.02,1.2,0,m.steel);q.position.set(0,J0.s[0].hd[1],J0.s[0].hd[2])}
 if(k==='vbar'){const q=grp();disc(q,.014,.2,0,m.steel);for(const s2 of[1,-1]){const h=rod(.014,m.steel,.12);q.add(h);h.rotation.x=PI/2;h.position.set(.09*s2,0,-.03)}along(J=>q.position.set(...mid(J)))}
 if(k==='rope'){const L=[0,1].map(()=>rod(.013,m.wood)),E=[0,1].map(()=>ball(.024,rub,g)),kn=ball(.02,m.steel,g);up.unshift(J=>{const c=mid(J),to=d.at0||[c[0],c[1]+.2,c[2]+.1],u=[to[0]-c[0],to[1]-c[1],to[2]-c[2]],l=Math.hypot(...u)||1,k2=[c[0]+u[0]/l*.14,c[1]+u[1]/l*.14,c[2]+u[2]/l*.14];kn.position.set(...k2);J.s.forEach((h,i)=>{line(L[i],k2,h.hd);const v=[h.hd[0]-k2[0],h.hd[1]-k2[1],h.hd[2]-k2[2]],z=Math.hypot(...v)||1;E[i].position.set(h.hd[0]+v[0]/z*.05,h.hd[1]+v[1]/z*.05,h.hd[2]+v[2]/z*.05)});d.rk=k2})}
 if(k[0]==='d'&&k[1]==='b'){for(const i of k.endsWith('1')?[0]:[0,1]){const q=grp();disc(q,.014,.16,0,m.steel);for(const s2 of[1,-1])disc(q,.055,.07,.095*s2,rub);if(k[2]==='z')q.rotation.y=PI/2;along(J=>q.position.set(...J.s[i].hd))}}
 if(k==='gob'){const q=grp();disc(q,.016,.2,0,m.steel);for(const s2 of[1,-1])disc(q,.075,.08,.11*s2,rub);q.rotation.z=PI/2;along(J=>{const c=mid(J);q.position.set(c[0],c[1]-.06,c[2]+.02)})}
 if(k==='kb'||k==='kbh'){const q=grp();ball(.09,mint,q,1,1,1,0,-.15,0);const h=mk(new T.TorusGeometry(.05,.014,10,20),m.steel,q);h.position.y=-.05;along(J=>{const h9=k==='kb'?mid(J):J.s[0].hd;q.position.set(...h9);if(k==='kb'){const e=[0,1,2].map(i=>(J.s[0].sh[i]+J.s[1].sh[i])/2-h9[i]);dv.set(0,e[1],e[2]).normalize();q.quaternion.setFromUnitVectors(UP,dv)}else q.position.y+=.05,q.position.z-=.04,q.rotation.z=.0})}
 if(k==='med'){const q=ball(.11,mint,g);along(J=>q.position.set(...mid(J)))}
 if(k==='cab'||k==='cab1'||k==='cab2'){const src=n;d.at0=src;const c=[rod(.006,m.dark)];if(k==='cab2')c.push(rod(.006,m.dark));const cx=src[0],bz=d.q.includes('kpad')?.82:Math.abs(cx)>.3?src[2]:src[2]+.14;if(d.q.includes('kpad'))box(.1,.08,.8,0,2.2,.46);for(const s2 of k==='cab2'?[1,-1]:[1]){box(.12,2.2,.1,cx*s2+(cx?.1*Math.sign(cx)*s2:0),1.1,bz+(cx?0:.05));box(.4,.04,.4,cx*s2,.02,bz);const w=disc(g,.05,.03,cx*s2,m.steel);w.position.set(cx*s2,src[1],src[2])}along(J=>{if(k==='cab2')J.s.forEach((h,i)=>line(c[i],[cx*h.s,src[1],src[2]],h.hd));else line(c[0],src,k==='cab1'?J.s[0].hd:d.q.includes('rope')&&d.rk?d.rk:mid(J))});if(k!=='cab'||!d.q.some(x=>['rope','bar','vbar'].includes(x)))for(const i of k==='cab'?[0]:k==='cab1'?[0]:[0,1]){const q=ball(.03,rub,g,1.3,.8,.8);along(J=>q.position.set(...(k==='cab'?mid(J):J.s[i].hd)))}}
 if(k==='post'){box(.08,2,.08,n[0],1,n[2]+.05*Math.sign(n[2]));box(.4,.04,.4,n[0],.02,n[2])}
 if(k==='band'){const L=[0,1].map(()=>rod(.009,mint));along(J=>J.s.forEach((h,i)=>line(L[i],n,h.hd)))}
 if(k==='bandh'){const q=rod(.01,mint);along(J=>line(q,J.s[0].hd,J.s[1].hd))}
 if(k==='bandk'){const L=[.055,-.055].map(()=>rod(.02,mint));along(J=>L.forEach((q,i)=>{const z=i?-.055:.055,p=J.s.map(h=>h.hp.map((v,j)=>v+(h.kn[j]-v)*.86+(j===2?z:0)));line(q,p[0],p[1])}))}
 if(k==='strap'){box(1,.06,.06,0,n[1],n[2]);const L=[0,1].map(()=>rod(.01,mat9('#ffcf4a'))),H=[0,1].map(()=>disc(g,.015,.13,0,rub));along(J=>J.s.forEach((h,i)=>{line(L[i],[n[0]*h.s,n[1],n[2]],h.hd);H[i].position.set(...h.hd)}))}
 if(k==='lev'){for(const s2 of[1,-1]){box(.07,Math.max(.1,n[0]),.07,.52*s2,n[0]/2,n[1]);const i=s2>0?0:1,a1=rod(.02,m.steel),h=rod(.017,rub,.13);along(J=>{const p=J.s[i].hd;line(a1,[.52*s2,n[0],n[1]],[p[0]+.05*s2,p[1]+.02,p[2]]);h.position.set(...p)})}box(1.1,.05,.07,0,.03,n[1])}
 if(k==='kpad'){for(const s2 of[1,-1]){const q=disc(g,.055,.2,0,m.pad);q.position.set(.12*s2,J0.s[0].kn[1]+.115,J0.s[0].kn[2]-.12)}stick(.022,m.dark,[0,.02,J0.s[0].kn[2]+.05],[0,J0.s[0].kn[1]+.115,J0.s[0].kn[2]-.12])}
 if(k==='tower'){for(const s2 of[1,-1]){box(.07,2.2,.07,.6*s2,1.1,-.02);box(.08,.05,.9,.6*s2,.025,-.02)}}
 if(k==='kneep'){const q=box(.42,.07,.34,0,0,0,m.pad),a2=rod(.022,m.steel);along(J=>{const y=J.s[0].kn[1]-.095;q.position.set(0,y,J.s[0].kn[2]-.14);line(a2,[0,.03,-.5],[0,y,J.s[0].kn[2]-.25])})}
 if(k==='rails')for(const s2 of[1,-1]){stick(.02,m.steel,[.28*s2,n[0],-.35],[.28*s2,n[0],.3]);for(const z of[-.33,.28])stick(.022,m.dark,[.3*s2,0,z],[.28*s2,n[0],z])}
 if(k==='chair'){box(.36,.75,.07,0,1.28,-.17,m.pad);for(const s2 of[1,-1]){box(.11,.06,.42,.26*s2,1.08,.1,m.pad);stick(.016,rub,[.26*s2,1.1,.3],[.26*s2,1.24,.3]);box(.06,1.7,.06,.3*s2,.85,-.2);box(.07,.04,.8,.3*s2,.02,.05)}}
 if(k==='sled'){const q=grp(),pl=box(.62,.05,.5,0,0,0,m.steel,q);for(const s2 of[1,-1])stick(.02,m.dark,[.36*s2,.1,.15],[.36*s2,1.15,1.1]);along(J=>{const e=J.s[0],calf=J.s[0].f>-60||J.s[0].f<-62;q.position.set(0,.88,.76);if(d.sl==null)d.sl=calf;const p=e.an;q.rotation.x=-.66-PI/2+PI;if(d.B.f===d.A.f)q.position.set(0,p[1]+.075,p[2]+.05)})}
 if(k==='rolf'||k==='rolb'){const q=disc(g,.05,.4,0,m.pad),a3=rod(.018,m.steel),f=k==='rolf'?1:-1;stick(.03,m.dark,[.24,.05,.1],[.24,J0.P[1],.4]);along(J=>{const e=J.s[0],p=e.an,z=e.kq,c=[0,p[1]+z[1]*.075*f,p[2]+z[2]*.075*f],u=[0,(e.kn[1]-p[1])*.14,(e.kn[2]-p[2])*.14];q.position.set(0,c[1]+u[1],c[2]+u[2]);line(a3,[.22,e.kn[1],e.kn[2]],[.2,c[1]+u[1],c[2]+u[2]])})}
 if(k==='pado'||k==='padi'){const f=k==='pado'?1:-1;for(const i of[0,1]){const q=box(.05,.16,.24,0,0,0,m.pad),a4=rod(.018,m.steel);along(J=>{const e=J.s[i],x=e.kn[0]+f*e.s*.085;q.position.set(x,e.kn[1],e.kn[2]-.06);line(a4,[.1*e.s,.28,.12],[x,e.kn[1]-.06,e.kn[2]-.06])})}}
 if(k==='step')box(.6,.1,.3,0,.05,.12);
 if(k==='spad'){for(const i of[0,1]){const q=box(.13,.07,.3,0,0,0,m.pad);along(J=>{const e=J.s[i];q.position.set(e.sh[0]*.86,e.sh[1]+.095,e.sh[2]+.02)})}for(const s2 of[1,-1])stick(.02,m.dark,[.36*s2,0,-.3],[.36*s2,1.75,-.3])}
 if(k==='hipb'){const q=box(.4,.3,.08,0,.72,.12,m.pad);q.rotation.x=.75;stick(.035,m.dark,[0,.03,.2],[0,.68,.16]);const f=box(.42,.04,.3,0,.2,-.66);f.rotation.x=.78;stick(.03,m.dark,[0,.05,-.75],[0,.05,.3]);const r2=disc(g,.045,.36,0,m.pad);r2.position.set(0,.4,-.6)}
 if(k==='foot'){const q=box(.5,.32,.04,0,.24,.74,m.steel);q.rotation.x=-.5;stick(.03,m.dark,[0,.05,0],[0,.05,1.2])}
 if(k==='tread'){const q=grp();box(.6,.07,1.5,0,-.035,0,rub,q);for(const s2 of[1,-1])box(.07,.09,1.55,.33*s2,-.02,0,m.steel,q);const L=[];for(let i=0;i<7;i++)L.push(box(.56,.004,.02,0,.004,0,m.dark,q));q.position.y=.075;q.rotation.x=-Math.atan(n[0]*1);const dy=.75*n[0];for(const s2 of[1,-1])stick(.022,m.dark,[.34*s2,.05+dy*.8,.62],[.34*s2,1.15+dy,.72]);box(.6,.28,.05,0,1.2+dy,.74,m.dark);for(const s2 of[1,-1])stick(.018,m.steel,[.34*s2,.98+dy,.7],[.34*s2,.9+dy*.3,.2]);d.belt=t=>L.forEach((o,i)=>{o.position.z=.72-((t*(d.T<1?1.6:.85)+i/7*1.44)%1.44)})}
 if(k==='bike'){const c=[0,.36,.08];box(.2,.07,.24,0,.84,-.22,rub);stick(.03,m.pad,[0,.4,-.1],[0,.82,-.2]);stick(.03,m.pad,c,[0,1.05,.42]);stick(.03,m.pad,c,[0,.12,-.45]);stick(.03,m.pad,c,[0,.12,.65]);const w=disc(g,.2,.05,0,m.steel);w.position.set(0,.3,.5);disc(g,.018,.48,0,rub).position.set(0,1.09,.43);for(const z of[-.45,.65])box(.5,.05,.07,0,.03,z);const L=[0,1].map(()=>rod(.014,m.steel)),E=[0,1].map(()=>box(.09,.025,.1,0,0,0,rub));along(J=>J.s.forEach((h,i)=>{const p=[h.an[0],h.an[1]-.09,h.an[2]+.07];line(L[i],[.05*h.s,.28,.15],[.05*h.s,p[1],p[2]]);E[i].position.set(...p)}))}
 if(k==='rower'){stick(.035,m.steel,[0,.17,-.75],[0,.2,.7]);for(const z of[-.72,.6])box(.45,.04,.06,0,.03,z),stick(.025,m.dark,[0,.03,z],[0,.18,z]);const q=box(.26,.05,.24,0,.23,0,rub),w=disc(g,.27,.12,0,m.dark),c=rod(.006,m.dark),h=disc(g,.015,.42,0,rub),f=box(.4,.26,.03,0,.27,.53,m.steel);f.rotation.x=-.7;w.position.set(0,.45,.95);along(J=>{q.position.z=J.P[2];const p=mid(J);h.position.set(...p);line(c,[0,.62,.86],p)})}
 if(k==='ellip'){const w=disc(g,.3,.1,0,m.dark);w.position.set(0,.36,-.75);box(.5,.05,1.9,0,.025,-.1);stick(.03,m.dark,[0,.05,.55],[0,1.35,.5]);box(.26,.18,.04,0,1.42,.5,m.dark);for(const i of[0,1]){const p=box(.14,.03,.34,0,0,0,rub),a5=rod(.02,m.steel),a6=rod(.018,m.steel);along(J=>{const e=J.s[i];p.position.set(e.an[0],e.an[1]-.095,e.an[2]+.05);line(a5,[e.an[0],.36+(e.an[1]-.36)*.6,-.72],[e.an[0],e.an[1]-.11,e.an[2]+.2]);line(a6,[.24*e.s,.35,.56],[e.hd[0],e.hd[1]+.08,e.hd[2]+.01])})}}
 if(k==='stairs'){const S3=[];for(let i=0;i<5;i++)S3.push(box(.56,.05,.24,0,0,0,m.steel));for(const s2 of[1,-1]){box(.05,.1,1.2,.33*s2,.05,.05);stick(.022,m.dark,[.33*s2,.1,.55],[.33*s2,.5,.3]);stick(.02,m.steel,[.33*s2,.5,.3],[.33*s2,1.08,.36]);stick(.02,m.steel,[.33*s2,1.08,.4],[.33*s2,.98,-.2])}box(.5,.22,.05,0,1.2,.5,m.dark);d.belt=t=>{const u=t/d.T/.6*.36;S3.forEach((o,i)=>{const v=((i*.18-u)%.9+.9)%.9;o.position.set(0,.02+v-.12,-.14+v+.02);o.visible=v<.74})}}
 if(k==='ropes'){const n9=26,R9=[0,1].map(()=>{const q=new T.Mesh(new T.BufferGeometry(),m.wood);q.castShadow=true;g.add(q);return q});ball(.07,m.dark,g,1,1,1,0,.07,2.5);const h9=[[],[]];along((J,t)=>R9.forEach((q,i)=>{const p=J.s[i].hd,s2=J.s[i].s,P3=[];for(let j=0;j<=n9;j++){const u=j/n9,y=Math.sin((t/d.T-u*1.7)*6.283+(i?PI:0))*.17*Math.sin(Math.min(1,u*1.3)*PI)*(1-u*.5),b=p[1]*(1-u)**2.2+.03;P3.push(new T.Vector3(p[0]+(s2*.06-p[0])*u,Math.max(.03,b+y*(j?1:0)),p[2]+(2.5-p[2])*u))}q.geometry.dispose();q.geometry=new T.TubeGeometry(new T.CatmullRomCurve3(P3),40,.02,8)}))}
 if(k==='ball')ball(n[2],mint,g,1,1,1,0,n[0],n[1]);
 if(k==='ballf'){const q=ball(.27,mint,g);along(J=>q.position.set(0,.27,J.s[0].an[2]+.05))}
 if(k==='wall')box(2,2.2,.06,0,1.1,n[0]-.03,mat9('#f3e3c2'));
 if(k==='ballb'){const q=ball(.215,mint,g);along(J=>q.position.set(0,J.P[1]+.12,-.335))}
 if(k==='roll'){const q=disc(g,.09,.62,0,m.pad);q.position.set(0,n[0],n[1])}}
 return(J,t)=>{for(const f of up)f(J,t);d.belt?.(t)}}
/* one player on a canvas. Returns its controls */
function stage(cv,name,o={}){const d={...TR9.D[name]};let R3;try{R3=new T.WebGLRenderer({canvas:cv,antialias:true,alpha:true,preserveDrawingBuffer:!!o.still})}catch(e){return null}
 const W=o.w||cv.clientWidth||320,H=o.h||cv.clientHeight||300,sc=new T.Scene();R3.setPixelRatio(o.still?o.pr||2:Math.min(2,devicePixelRatio||1));R3.setSize(W,H,false);R3.shadowMap.enabled=true;R3.shadowMap.type=T.PCFSoftShadowMap;sc.add(new T.HemisphereLight('#ffffff','#c9b48e',1.5));const sun=new T.DirectionalLight('#fff4e0',2.4);sun.position.set(2.2,4.5,2.6);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-2,right:2,top:2.4,bottom:-1.4,near:.5,far:12});sun.shadow.bias=-.0006;sun.shadow.normalBias=.02;sc.add(sun);const rim=new T.DirectionalLight('#dfe8ff',1.1);rim.position.set(-3,2.5,-3);sc.add(rim);
 const fl=new T.Mesh(new T.CircleGeometry(3,48),new T.ShadowMaterial({opacity:.2}));fl.rotation.x=-PI/2;fl.receiveShadow=true;sc.add(fl);const g=new T.Group();sc.add(g);const of=MUSC.of(name)||[[],[]],bg=new T.Group();if(d.q[0]?.startsWith('tread'))bg.position.y=.08;g.add(bg);const B=body(bg,k=>of[0].includes(k)?2:of[1].includes(k)?1:0),L=TR9.len(d),J0=TR9.solve(TR9.at(d,d.S||d.cy?0:L*.999).p),mv=gear(g,B,d,J0);
 /* a camera distance that fits the whole movement from every side */let lo=9,hi=-9,z0=9,z1=-9,wd=.3;for(let i=0;i<24;i++){const J=TR9.solve(TR9.at(d,i/24*L).p);for(const q of[J.HD,...J.s.flatMap(s=>[s.hd,s.el,s.kn,s.an])]){lo=Math.min(lo,q[1]);hi=Math.max(hi,q[1]);z0=Math.min(z0,q[2]);z1=Math.max(z1,q[2]);wd=Math.max(wd,Math.abs(q[0]))}}hi+=.2;if(d.q.includes('bb'))wd=Math.max(wd,.72);const c=[0,(Math.max(0,lo-.1)+hi)/2,(z0+z1)/2],cam9=new T.PerspectiveCamera(26,W/H,.1,40),half=Math.tan(13*PI/180),fit=az=>{const s=Math.abs(Math.sin(az)),k=Math.abs(Math.cos(az)),hw=((z1-z0)/2+.16)*s+(wd+.12)*k,hh=(hi-Math.max(0,lo-.1))/2+.12;return Math.max(hh/half,hw/(half*W/H))+((z1-z0)/2*k+wd*s)*.6};
 let az=(d.v??60)*PI/180,to=az,el=.16,t=0,on=!(o.still||calm),sp=1,last=0,dead=false,dist=fit(az),lw=-1;
 const draw=()=>{const a=TR9.at(d,t),J=TR9.solve(a.p);B.set(J);mv(J,t);const D=fit(az);dist+=(D-dist)*.12;cam9.position.set(c[0]+Math.sin(az)*Math.cos(el)*dist,c[1]+Math.sin(el)*dist,c[2]+Math.cos(az)*Math.cos(el)*dist);cam9.lookAt(...c);VG_BEND0();R3.render(sc,cam9);if(a.w!==lw){lw=a.w;o.word?.(d.w[a.w],a.w)}};
 const end=()=>{if(dead)return;dead=true;sc.traverse(q=>{q.geometry?.dispose?.();q.material?.dispose?.()});sun.shadow.map?.dispose();R3.dispose();if(!o.still)R3.forceContextLoss?.()};
 if(o.still){for(const f of o.at||[.3]){t=f*L;dist=fit(az);draw();o.shot?.(cv)}end();return null}
 const loop=n=>{if(dead)return;if(!cv.isConnected){end();return}const dt=Math.min(.1,(n-last)/1000);last=n;if(!document.hidden){if(on)t+=dt*sp;az+=(to-az)*Math.min(1,dt*7);draw()}requestAnimationFrame(loop)};dist=fit(az);draw();requestAnimationFrame(n=>{last=n;loop(n)});
 let dn=null;cv.addEventListener('pointerdown',e=>{dn=[e.clientX,e.clientY,to,el];cv.setPointerCapture?.(e.pointerId)});cv.addEventListener('pointermove',e=>{if(dn){to=dn[2]-(e.clientX-dn[0])*.011;el=Math.max(-.02,Math.min(1.1,dn[3]+(e.clientY-dn[1])*.006))}});for(const e of['pointerup','pointercancel'])cv.addEventListener(e,()=>dn=null);
 return{end,get on(){return on},play(v){on=v},slow(v){sp=v?.4:1},view(v){const q=v*PI/180,n=Math.round((to-q)/(PI*2));to=q+n*PI*2;el=.16},get t(){return t},get angle(){return to},get dead(){return dead}}}
const PLAY='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4l13 8-13 8z" fill="currentColor"/></svg>',PAUSE='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z" fill="currentColor"/></svg>';
const row=n=>`<button class="fr vr9" data-a="vid:${esc(n)}"><i class="pl8">${PLAY}</i><span class="g"><b>${esc(n)}</b><span class="s">${MUSC.of(n)?cap(MUSC.top([{n,s:3}])):'Cardio and recovery'}</span></span></button>`,
/* a small button beside an exercise. a: which kind of button the page listens for */btn=(n,a='a',c='')=>TR9.D[n]?`<button class="how9 ${c}" data-${a}="vid:${esc(n)}" aria-label="Watch how to do ${esc(n)}">${PLAY}<span>${c==="new8"?"New? Watch":"How to"}</span></button>`:'';
const steps=n=>{const d=TR9.D[n],t=TIP[n];return[t[0],...d.w.map(x=>x+'.'),t[1]]};
return{names:()=>TR9.names,row,btn,stage,TIP,steps,PLAY,PAUSE,has:n=>!!TR9.D[n],stop(){run9?.end();run9=null},get run(){return run9},
 open(n){if(!TR9.D[n])return;open('vid',n);const cv=G.querySelector('#v9');if(!cv||no3d)return;const cap9=G.querySelector('#v9c');run9?.end();run9=stage(cv,n,{word:w=>{if(cap9)cap9.textContent=w}});if(!run9){cv.hidden=true;cap9.hidden=true}else sync9()}}})();
const sync9=()=>{const r=HOW.run,b=G.querySelector('[data-a="vp"]');if(!r||!b)return;b.innerHTML=(r.on?HOW.PAUSE:HOW.PLAY)+`<span>${r.on?'Pause':'Play'}</span>`};
DL.vid=n=>{const t=HOW.TIP[n],d=TR9.D[n],o=MUSC.of(n);return`<h2>${esc(n)}</h2>${no3d?'<p class="s">The video needs 3D graphics, which are off in this browser. Here are the steps.</p>':`<div class="vb8"><canvas id="v9" role="img" aria-label="Our trainer showing ${esc(n)}. ${esc(d.w.join('. '))}."></canvas><p id="v9c" aria-hidden="true">${d.w[0]}</p></div><div class="gd g4 vc8"><button data-a="vp"></button><button data-a="vs" aria-pressed="false"><span>Slow</span></button><button data-a="vv:90"><span>Side</span></button><button data-a="vv:0"><span>Front</span></button></div>`}
<ol class="st8"><li><b>Get ready.</b> ${t[0]}</li>${d.w.map(w=>`<li>${w}.</li>`).join('')}</ol><p class="wa8"><b>Watch out:</b> ${t[1]}</p>${o?`<p class="s"><i class="dot8"></i> Works mostly: ${o[0].map(k=>MUSC.M[k].toLowerCase()).join(', ')}.${o[1].length?` <i class="dot8 h"></i> Also: ${o[1].map(k=>MUSC.M[k].toLowerCase()).join(', ')}.`:''}</p>`:''}<p class="s">Breathe out on the hard part. Stop if anything feels sharp or wrong, and ask gym staff to check your form the first time.</p><button class="cta" data-a="close">Got it</button>`};
Object.assign(AC,{vid(n){HOW.open(n)},vp(){const r=HOW.run;if(r){r.play(!r.on);sync9()}},vs(){const b=G.querySelector('[data-a="vs"]'),v=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',v);HOW.run?.slow(v)},vv(a){HOW.run?.view(+a)}});
/* all the videos on one page */
let vdq='';const VG8=[['Chest',['chest']],['Back',['back','lats','lower']],['Shoulders',['shoulder']],['Arms',['biceps','triceps','forearm']],['Legs',['quads','glutes','hams','inner','calves']],['Middle',['abs','side']],['Cardio and recovery',[]]],vgOf=n=>{const m=MUSC.of(n)?.[0][0];return VG8.find(g=>g[1].includes(m))||VG8.at(-1)};
const vBody=()=>{const q=vdq.toLowerCase().trim(),N=HOW.names().filter(n=>!q||(n+' '+vgOf(n)[0]+' '+(MUSC.of(n)||[[]])[0].map(k=>MUSC.M[k]).join(' ')).toLowerCase().includes(q)),mine=q||plain9()?[]:[...new Set((PROG.get()?.week||[]).flatMap(d=>d?.ex.map(x=>x.n)||[]))].filter(HOW.has);return(mine.length?`<div class="pn"><h3>In my routine</h3><div class="vg2">${mine.map(HOW.row).join('')}</div></div>`:'')+(VG8.map(g=>{const L=N.filter(n=>vgOf(n)===g);return L.length?`<details class="pn" ${q||(!mine.length&&g===VG8[0])?'open':''}><summary><b>${g[0]}</b> <span class="s">${L.length} videos</span></summary><div class="vg2">${L.map(HOW.row).join('')}</div></details>`:''}).join('')||`<p class="pn ct">No video called "${esc(vdq)}". Try "squat" or "back".</p>`)};
SC.videos=()=>hd('Exercise videos','Watch the move, then do it at your own pace.','move')+`<input type="search" id="vdq" maxlength="30" value="${esc(vdq)}" placeholder="Search: squat, chest, band…" aria-label="Search exercise videos"><div id="vdb" class="gd">${vBody()}</div>`;
A.addEventListener('input',e=>{if(e.target.id==='vdq'){vdq=e.target.value;$('#vdb').innerHTML=vBody()}});
