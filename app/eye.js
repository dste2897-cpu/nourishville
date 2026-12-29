/* ---------- Names the dish in a photo, on the phone itself. Nothing is sent anywhere and it costs nothing.
   The model is Food-101 TinyNet-C by Baptiste Avert (Apache-2.0, eye/LICENSE.txt and eye/NOTICE.txt). It knows 101 dishes and is trained to say "I don't know".
   eye/convert.py made food.bin from the original file. This is the small part that runs it. ---------- */
const EYE=(()=>{let H,D,ready;const nap=()=>new Promise(r=>setTimeout(r));
const load=()=>ready??=(async()=>{const b=Uint8Array.from(atob(window.EYEB),c=>c.charCodeAt(0)).buffer,v=new DataView(b);if(v.getUint32(0)!==0x464f4f44)throw Error('not the model');const n=v.getUint32(4,true);H=JSON.parse(new TextDecoder().decode(new Uint8Array(b,8,n)));D=b.slice(8+n)})().catch(e=>{ready=null;throw e});
const f32=(o,n)=>new Float32Array(D,o,n);
/* a picture in memory: {c channels, h height, w width, d numbers} */
function conv(x,[,,,oc,k,st,p,dw,wo,so,bo,ic]){const h=Math.floor((x.h+2*p-k)/st)+1,w=Math.floor((x.w+2*p-k)/st)+1,n=h*w,d=new Float32Array(oc*n),W=new Int8Array(D,wo,oc*ic*k*k),S=f32(so,oc),B=f32(bo,oc),X=x.d,m=x.h*x.w;
 for(let o=0;o<oc;o++){const s=S[o],out=d.subarray(o*n,o*n+n);
  if(k===1&&st===1)for(let i=0;i<ic;i++){const q=W[o*ic+i]*s;if(!q)continue;const src=X.subarray(i*m,i*m+m);for(let j=0;j<n;j++)out[j]+=q*src[j]}
  else for(let i=0;i<ic;i++){const src=X.subarray((dw?o:i)*m,(dw?o:i)*m+m),wb=(o*ic+i)*k*k;for(let a=0;a<k;a++)for(let b=0;b<k;b++){const q=W[wb+a*k+b]*s;if(!q)continue;const x0=Math.max(0,Math.ceil((p-b)/st)),x1=Math.min(w,Math.floor((x.w-1+p-b)/st)+1);for(let y=0;y<h;y++){const yy=y*st+a-p;if(yy<0||yy>=x.h)continue;let t=yy*x.w+x0*st+b-p;for(let u=y*w+x0,e=y*w+x1;u<e;u++,t+=st)out[u]+=q*src[t]}}}
  const b=B[o];for(let j=0;j<n;j++)out[j]+=b}
 return{c:oc,h,w,d}}
const each=(x,f)=>{const d=new Float32Array(x.d.length);for(let i=0;i<d.length;i++)d[i]=f(x.d[i]);return{...x,d}},sig=v=>1/(1+Math.exp(-v));
const pair=(a,b,f)=>{if(a.d.length<b.d.length)[a,b]=[b,a];const d=new Float32Array(a.d.length),n=a.h*a.w,one=b.h*b.w===1&&n>1;for(let i=0;i<d.length;i++)d[i]=f(a.d[i],b.d[one?(i/n)|0:i]);return{...a,d}};
const mean=x=>{const n=x.h*x.w,d=new Float32Array(x.c);for(let c=0;c<x.c;c++){let s=0;for(let i=c*n;i<c*n+n;i++)s+=x.d[i];d[c]=s/n}return{c:x.c,h:1,w:1,d}};
/* rgb: 224 by 224 pixels, 4 numbers each. Gives {ok, margin, top:[[index, chance]]} */
async function run(px){const N=224*224,d=new Float32Array(3*N),MU=[.485,.456,.406],SD=[.229,.224,.225];let flat=true;for(let c=0;c<3;c++){let s=0,q=0;for(let i=0;i<N;i++){const v=px[i*4+c];s+=v;q+=v*v;d[c*N+i]=(v/255-MU[c])/SD[c]}if(q/N-(s/N)**2>=16)flat=false}
 const R=[{c:3,h:224,w:224,d}];let t=performance.now();for(let i=0;i<H.ops.length;i++){const o=H.ops[i],x=R[o[1]];if(o[0]==='c')R[o[2]]=conv(x,o);else if(o[0]==='w')R[o[2]]=each(x,v=>v*sig(v));else if(o[0]==='s')R[o[2]]=each(x,sig);else if(o[0]==='g')R[o[2]]=mean(x);else R[o[3]]=pair(x,R[o[2]],o[0]==='m'?(a,b)=>a*b:(a,b)=>a+b);
  for(const k of o[0]==='m'||o[0]==='a'?[o[1],o[2]]:[o[1]])if(H.last[k]===i)R[k]=null;/* let the page breathe, so nothing freezes */if(performance.now()-t>24){await nap();t=performance.now()}}
 const h=H.head,F=R[h.x].d,W=new Int8Array(D,h.w,h.n*h.i),S=f32(h.s,h.n),B=f32(h.b,h.n),z=[...B].map((b,o)=>{let s=0;for(let i=0;i<h.i;i++)s+=W[o*h.i+i]*F[i];return b+s*S[o]});
 const mx=Math.max(...z),e=z.map(v=>Math.exp(v-mx)),tot=e.reduce((a,b)=>a+b,0),p=e.map(v=>v/tot),r=z.map((v,i)=>i).sort((a,b)=>z[b]-z[a]),avg=z.reduce((a,b)=>a+b,0)/z.length,G=f32(H.gate.w,H.gate.n),ft=[p[r[0]],z[r[0]],z[r[0]]-z[r[1]],-p.reduce((a,v)=>a+(v>0?v*Math.log(v):0),0),Math.sqrt(z.reduce((a,v)=>a+(v-avg)**2,0)/z.length),z[r[0]]-z[r[4]],...F];
 const rate=ft.reduce((a,v,i)=>a+v*G[i],0)*H.gate.alpha+H.gate.b,margin=Math.min(rate,p[r[0]]-H.gate.floor);return{ok:!flat&&Number.isFinite(margin)&&margin>=0,margin,flat,top:r.slice(0,5).map(i=>[i,p[i]]),z}}
/* shrinks in halves, so fine detail blends instead of flickering */
const small=bm=>{let c=bm,w=bm.width,h=bm.height;const mk=(a,b)=>{const q=document.createElement('canvas');q.width=a;q.height=b;const x=q.getContext('2d',{willReadFrequently:true});x.imageSmoothingQuality='high';x.drawImage(c,0,0,a,b);return q};while(w>=448&&h>=448){w=w>>1;h=h>>1;c=mk(w,h)}return mk(224,224).getContext('2d').getImageData(0,0,224,224).data};
return{load,run,small,async see(bm){await load();return run(small(bm))}}})();
