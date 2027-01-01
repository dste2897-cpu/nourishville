/* Every still picture of Brocci, made from the owner's own drawing (flat-brocci.html). Run: node flat.js outdir, then python3 flat.py outdir */
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),out=process.argv[2];
const conf=()=>{const C=['#FF6F61','#FFC233','#45B8F5','#4DB036','#FF9433'],P=[[52,90,20],[96,40,70],[40,210,-30],[560,80,40],[520,30,-20],[566,220,15],[30,330,60],[572,340,-50],[120,120,10],[490,110,80],[64,430,35],[548,450,-15]];return P.map(([x,y,r],i)=>`<rect x="-9" y="-6" width="18" height="12" rx="3" fill="${C[i%5]}" transform="translate(${x} ${y}) rotate(${r})"/>`).join('')};
const star=(x,y,s)=>`<path d="M0 -24Q3 -3 24 0Q3 3 0 24Q-3 3 -24 0Q-3 -3 0 -24Z" fill="#FFC233" transform="translate(${x} ${y}) scale(${s})"/>`;
const INJ=`
const FNG='<rect x="-27" y="-9" width="42" height="14" rx="7" fill="#A3D32C"/><rect x="-27" y="7" width="41" height="14" rx="7" fill="#A3D32C"/>';
held.R.trophy=el('<g transform="translate(0 -74) scale(1.15)"><path d="M-38 -34H-62Q-64 6 -30 10M38 -34H62Q64 6 30 10" fill="none" stroke="#E89F18" stroke-width="11" stroke-linecap="round"/><path d="M-42 -48H42Q42 26 0 34Q-42 26 -42 -48Z" fill="#FFC233"/><path d="M-30 -38Q-30 6 -12 20" stroke="#FFF0B0" stroke-width="8" stroke-linecap="round" fill="none"/><path d="M0 -30L6 -16L21 -15L9 -5L13 10L0 2L-13 10L-9 -5L-21 -15L-6 -16Z" fill="#FFF7D6"/><path d="M-9 32H9V54H-9Z" fill="#E89F18"/><rect x="-28" y="50" width="56" height="24" rx="7" fill="#B9781A"/></g>'+FNG,$('Hand_R'));
held.R.horn=el('<path d="M-6 8L60 -14L66 14Z" fill="#FF6F61"/><path d="M16 1L24 9M36 -6L44 12" stroke="#FFF7D6" stroke-width="7"/><ellipse cx="64" cy="0" rx="8" ry="17" fill="#FFC233" transform="rotate(8 64 0)"/>'+FNG,$('Hand_R'));
held.R.fork=el('<path d="M0 34V-50" stroke="#9AA7B5" stroke-width="10" stroke-linecap="round"/><path d="M-15 -78V-58Q-15 -46 0 -46Q15 -46 15 -58V-78M0 -80V-46" fill="none" stroke="#9AA7B5" stroke-width="7" stroke-linecap="round"/><circle cy="-84" r="23" fill="#E5402F"/><circle cx="-7" cy="-92" r="6" fill="#FF9C8F"/>'+FNG,$('Hand_R'));
held.R.spoon=el('<path d="M0 34V-60" stroke="#B9781A" stroke-width="13" stroke-linecap="round"/><ellipse cy="-80" rx="23" ry="30" fill="#D69752"/><ellipse cx="-3" cy="-80" rx="12" ry="18" fill="#B9781A"/>'+FNG,$('Hand_R'));
held.L.cal=el('<g transform="translate(-8 -46)"><rect x="-62" y="-58" width="124" height="112" rx="14" fill="#fff" stroke="#DCE3E8" stroke-width="5"/><path d="M-62 -44Q-62 -58 -48 -58H48Q62 -58 62 -44V-26H-62Z" fill="#FF6F61"/><path d="M-30 -68V-48M30 -68V-48" stroke="#8C97A8" stroke-width="9" stroke-linecap="round"/>'+[0,1,2,3,4,5,6,7].map(i=>'<rect x="'+(-48+i%4*26)+'" y="'+(-12+(i>>2)*28)+'" width="18" height="18" rx="5" fill="'+(i<3?'#4DB036':'#DCE8EF')+'"/>').join('')+'</g><rect x="-14" y="-4" width="42" height="14" rx="7" fill="#A3D32C"/><rect x="-14" y="12" width="40" height="14" rx="7" fill="#A3D32C"/>',$('Hand_L'));
worn.chef=el('<path d="M206 104L196 24C150 10 156 -56 212 -54C226 -96 290 -106 312 -74C350 -104 410 -80 404 -40C450 -28 448 20 404 28L394 104Z" fill="#FFFFFF" stroke="#DDE3DC" stroke-width="5"/><path d="M252 66L246 18M300 68V10M348 66L354 18" stroke="#E4EAE3" stroke-width="7" stroke-linecap="round"/><rect x="196" y="78" width="208" height="40" rx="16" fill="#F4F7F2" stroke="#DDE3DC" stroke-width="5"/>',head);
worn.party=el('<path d="M300 -98L372 84Q300 108 228 84Z" fill="#45B8F5"/><path d="M282 -50L330 -24M264 -4L350 38M244 42L330 92" stroke="#FFE27A" stroke-width="13"/><circle cx="300" cy="-98" r="21" fill="#FF6F61"/>',head);
worn.band=el('<path d="M158 218Q300 172 442 218V254Q300 208 158 254Z" fill="#E5402F"/><path d="M158 231Q300 185 442 231V241Q300 195 158 241Z" fill="#FFF8EC"/>',head);
Object.assign(FROM,{chef:[0,-150,0],party:[0,-150,0],band:[0,-60,0]});held.R.none9=el('',$('Hand_R'));Object.assign(OFF,{none9:[0,0],trophy:[0,0],horn:[0,0],fork:[0,0],spoon:[0,0],cal:[0,0]});
const whis=el('<path d="M236 452Q262 520 300 528Q338 520 364 452" fill="none" stroke="#E5402F" stroke-width="8"/><circle cx="298" cy="546" r="22" fill="#FFC233"/><rect x="298" y="526" width="48" height="19" rx="6" fill="#FFC233"/><circle cx="298" cy="546" r="9" fill="#B9781A"/>',upper);
const over9=el('',$('stage'));
const UP={ra:1.3,la:1.3,ru:118,lu:118,rf:12,lf:12};
Object.assign(ACT,{
 p_happy:()=>({mouth:'Open',low:6,by:-5}),
 p_waving:()=>({mouth:'Open',by:-7,low:5,propL:'palm',cup:1.05,prop:'none9',hand:['Rest','Fist'],la:1.4,lu:106,lf:26,hr:-4}),
 p_cheer:()=>({...UP,mouth:'Open',by:-9,low:10,hand:['Open','Open']}),
 p_excited:()=>({mouth:'Open',by:-12,low:8,ra:1.3,la:1.3,ru:62,lu:62,rf:84,lf:84,hand:['Fist','Fist'],front:1}),
 p_jump:()=>({...UP,mouth:'Open',low:10,by:-9,y:-46,sq:1.05,hand:['Fist','Fist'],happy:1}),
 p_panic:()=>({...UP,ru:128,lu:128,mouth:'Oh',by:-20,br:-12,hand:['Open','Open']}),
 p_party:()=>({wear:1,wearing:'party',mouth:'Open',low:8,happy:1,prop:'horn',cup:1.15,hand:['Fist','Open'],ra:1.3,ru:100,rf:18,tilt:-150,la:1.3,lu:112,lf:14,lean:-3}),
 p_sad:()=>({mouth:'Sad',wilt:.3,hy:13,hr:5,lid:44,by:3,br:-18,py:12,px:-3,ru:9,rf:-5,lu:9,lf:-5,sq:.955}),
 p_sleepy:()=>({mouth:'Smile',lid:127,by:2,hr:9,hy:12,lean:4,wilt:.15,ru:14,lu:14}),
 p_trophy:()=>({mouth:'Open',low:8,by:-9,wink:1,prop:'trophy',cup:1.1,front:1,hand:['Fist','Fist'],ra:1.45,ru:82,rf:34,la:1.3,lu:62,lf:84,hr:5,hx:6}),
 p_eating:()=>({mouth:'Open',low:8,happy:1,prop:'fork',cup:1.1,tilt:24,hand:['Fist','Rest'],front:1,ra:1.15,ru:74,rf:70}),
 p_keeper:()=>({mouth:'Open',by:-8,low:5,prop:'palm',cup:1.05,hand:['Fist','Rest'],ra:1.4,ru:106,rf:26,la:1.1,lu:40,lf:-40,hr:3}),
 p_planner:()=>({mouth:'Open',by:-6,low:5,propL:'cal',cup:1.05,prop:'pencil',hand:['Fist','Fist'],ra:1.25,ru:60,rf:60,la:1.3,lu:74,lf:30}),
 p_chef:()=>({wear:1,wearing:'chef',mouth:'Open',by:-6,low:6,prop:'spoon',cup:1.1,tilt:-14,hand:['Fist','Rest'],ra:1.3,ru:94,rf:42}),
 p_sprout:()=>({...UP,wear:1,wearing:'chef',mouth:'Open',low:10,by:-8,happy:1,hand:['Open','Open']}),
 p_coach:()=>({wear:1,wearing:'band',mouth:'Open',by:-6,low:6,wink:1,hand:['Rest','Thumb'],la:1.15,lu:62,lf:92,lh:-154}),
 p_wink:()=>({mouth:'Open',low:8,by:-8,wink:1,prop:'palm',cup:1.05,hand:['Fist','Rest'],ra:1.4,ru:106,rf:26,hr:4}),
 p_wink2:()=>({mouth:'Open',low:8,by:-8,prop:'palm',cup:1.05,hand:['Fist','Rest'],ra:1.4,ru:106,rf:26,hr:-4}),
 p_pet:()=>({mouth:'Smile',by:-5,happy:1,ru:40,lu:40})});
for(const k in ACT)if(k.startsWith('p_'))STATES[k]={len:999};
window.__still=(k,x)=>{window.__hold=true;whis.style.display=k==='p_coach'?'':'none';over9.style.display='';over9.innerHTML=x||'';go(k);clock=0;for(let i=0;i<480;i++){clock=.05;step(1/120)}};
`;
const OV={cheer:conf(),sprout:conf(),party:conf(),jump:conf(),trophy:conf(),excited:star(60,110,1.3)+star(548,120,1.1)+star(40,300,.8)+star(566,290,1),
 panic:[[52,170],[30,240],[548,170],[570,240]].map(([x,y],i)=>`<path d="M0 -20Q14 2 12 12A12 12 0 0 1 -12 12Q-14 2 0 -20Z" fill="#45B8F5" transform="translate(${x} ${y}) rotate(${i<2?-25:25}) scale(1.2)"/>`).join(''),
 sleepy:[[548,150,.9],[578,92,1.3],[610,20,1.8]].map(([x,y,s])=>`<path d="M0 0H26L0 30H26" fill="none" stroke="#4A90D9" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" transform="translate(${x-20} ${y}) scale(${s})"/>`).join(''),
 waving:'<path d="M566 196Q586 214 584 242M548 172Q600 196 606 246" fill="none" stroke="#FFC233" stroke-width="9" stroke-linecap="round" transform="translate(-8 -40)"/>'};
(async()=>{fs.mkdirSync(out,{recursive:true});let h=fs.readFileSync(path.join(__dirname,'flat-brocci.html'),'utf8');const a="go(calm?'look':'intro');step(1/240);";if(h.split(a).length!==2)throw Error('hook');h=h.replace(a,()=>INJ+a).replace('</style>','html,body,header{background:none!important;color-scheme:light!important}h1,main,nav,#Shadow{display:none!important}body{max-width:none!important;width:900px;height:1000px!important;padding:0!important}header{max-height:none!important}#stage{position:fixed!important;left:160px;top:200px;width:580px!important;height:656px!important;margin:0!important}</style>');
 const t=path.join(out,'_p.html');fs.writeFileSync(t,h);const b=await chromium.launch(),p=await b.newPage({viewport:{width:900,height:1000},colorScheme:'light'});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+path.resolve(t));
 for(const k of'happy waving cheer excited jump panic party sad sleepy trophy eating keeper planner chef sprout coach wink wink2 pet'.split(' ')){await p.evaluate(([k,x])=>__still('p_'+k,x),[k,OV[k]]);await p.screenshot({path:path.join(out,k+'.png'),omitBackground:true})}await b.close();fs.unlinkSync(t)})().catch(e=>{console.log(e.message.slice(0,500));process.exit(1)});
