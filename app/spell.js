/* ---------- Spelling help for food words: "beaf" finds beef, and while you type it offers words to tap. Runs on the device. Nothing is sent ---------- */
const SPELL=(()=>{
/* said-it-how-it-sounds spellings that are too far off for letter counting */
const SAY={keenwa:'quinoa',kinwa:'quinoa',kenwa:'quinoa',quinwa:'quinoa',sammich:'sandwich',samwich:'sandwich',sammitch:'sandwich',sandwhich:'sandwich',bolony:'bologna',expresso:'espresso',siracha:'sriracha',geeros:'gyro',pinapple:'pineapple',guac:'guacamole',sherbert:'sherbet',fettucini:'fettuccine',zuchinni:'zucchini',krab:'crab',sossage:'sausage',sosage:'sausage',broc:'broccoli',vegtable:'vegetable',vegtables:'vegetables',samin:'salmon',sammon:'salmon',wallnut:'walnut',tunna:'tuna',ramin:'ramen',rahmen:'ramen',oatmeel:'oatmeal',ceriel:'cereal',seareal:'cereal'};
const SKIP=new Set('the and with for had ate some my of on in to cup cups slice slices piece pieces bowl plate glass small medium large big two three four five six seven eight nine ten half low fat free raw cooked'.split(' ')),VOW=/[aeiouy]/;
/* letters that sound alike cost less than a real change */
const near=(a,b)=>a===b?0:VOW.test(a)&&VOW.test(b)?.55:/^(ck|kc|cs|sc|sz|zs|fv|vf|gj|jg|mn|nm|kq|qk)$/.test(a+b)?.6:1;
/* how far apart two words are: a changed, missing, extra or swapped letter. A doubled letter barely counts */
const dist=(a,b,max)=>{const n=a.length,m=b.length;if(Math.abs(n-m)>max+1)return 99;let p2=null,p=Array.from({length:m+1},(_,j)=>j*.9),c;for(let i=1;i<=n;i++){c=[i*.9];let lo=c[0];for(let j=1;j<=m;j++){const x=a[i-1],y=b[j-1],del=p[j]+(x===a[i-2]||x===b[j-1]?.35:x==='h'||x==='e'&&i===n?.5:.9),ins=c[j-1]+(y===b[j-2]?.35:y==='h'||y==='e'&&j===m?.5:.9);let v=Math.min(del,ins,p[j-1]+near(x,y));if(i>1&&j>1&&x===b[j-2]&&a[i-2]===y)v=Math.min(v,p2[j-2]+.6);c[j]=v;if(v<lo)lo=v}if(lo>max)return 99;p2=p;p=c}return p[m]};
const words=s=>String(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').match(/[a-z]{3,}/g)||[];
/* a list of food words, each with how common it is in the list */
const make=names=>{const V=new Map;names.forEach(n=>words(n).forEach((w,i)=>{if(!SKIP.has(w))V.set(w,(V.get(w)||0)+(i?.5:1))}));const L=[...V.keys()],memo=new Map;
 const known=w=>V.has(w)||SKIP.has(w)||w.endsWith('s')&&V.has(w.slice(0,-1))||V.has(w+'s')||w.endsWith('es')&&V.has(w.slice(0,-2));
 const rank=(a,b)=>a[0]-b[0]||V.get(b[1])-V.get(a[1])||a[1].length-b[1].length;
 /* the nearest real words. whole: also match the start of a longer word, for someone still typing */
 const close=(w,part)=>{const k=w+(part?'*':'');if(memo.has(k))return memo.get(k);const max=w.length<4?.7:w.length<5?1:w.length<7?1.5:2.1,o=[];if(SAY[w])o.push([0,SAY[w]]);for(const v of L){if(v===SAY[w])continue;let d=dist(w,v,max);if(part&&w.length>3&&v.length>w.length)for(const e of[0,1])d=Math.min(d,dist(w,v.slice(0,w.length+e),max)+.25);if(d<=max)o.push([d+(v[0]===w[0]?0:.5)+(v.length<4&&w.length>4?.6:0),v])}const r=o.filter(x=>x[0]<=max+.15).sort(rank).map(x=>x[1]);if(memo.size>400)memo.clear();memo.set(k,r);return r};
 const begins=w=>L.filter(v=>v.startsWith(w)&&v!==w).sort((a,b)=>V.get(b)-V.get(a)||a.length-b.length);
 /* each word that isn't a food word, or the start of one, becomes the nearest one. Anything too far off stays as it was typed */
 const fix=s=>String(s).replace(/[A-Za-z\u00c0-\u024f]{3,}/g,x=>{const w=words(x)[0];if(!w||known(w)||L.some(v=>v.includes(w)))return x;return close(w,false)[0]||close(w,true)[0]||x});
 /* up to three words for the one being typed */
 const suggest=s=>{const w=/([A-Za-z\u00c0-\u024f]{2,})$/.exec(s)?.[1],k=w&&(words(w)[0]||w.toLowerCase());if(!k||SKIP.has(k))return[];const b=begins(k);if(known(k)&&!b.length)return[];return[...new Set([...b.slice(0,3),...(b.length>1||k.length<3||known(k)?[]:close(k,true))])].slice(0,3)};
 return{fix,suggest,known}};
return{make,dist}})();
