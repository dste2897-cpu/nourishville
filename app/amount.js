/* ---------- Recipe amounts: resize "1 1/2 cups (100 g)" for more or fewer servings, and add amounts up for a shopping list ---------- */
const AMT=(()=>{
const NUM='(?:\\d+ \\d+\\/\\d+|\\d+\\/\\d+|\\d+(?:\\.\\d+)?)',val=s=>s.trim().split(' ').reduce((t,x)=>{const[a,b]=x.split('/');return t+(b?a/b:+a)},0);
const FR=[[0,''],[.125,'1/8'],[.25,'1/4'],[1/3,'1/3'],[.5,'1/2'],[2/3,'2/3'],[.75,'3/4'],[1,'']];
/* kitchen numbers people can really measure: whole grams, and the fractions printed on cups and spoons */
const show=(v,metric)=>{if(metric)return String(v>=20?Math.round(v/5)*5:Math.max(1,Math.round(v)));if(v>=10)return String(Math.round(v));let w=Math.floor(v+1e-9),f=v-w,b=FR.reduce((a,x)=>Math.abs(x[0]-f)<Math.abs(a[0]-f)?x:a);if(b[0]===1){w++;b=FR[0]}if(!w&&!b[1])b=FR[1];return[w||'',b[1]].filter(Boolean).join(' ')};
const ONE=['cup','slice','can','block','bunch','clove','piece','serving','bowl','pack'],plural=(s,v)=>s.replace(new RegExp(`^( (?:small |large |medium )?)(${ONE.join('|')})(?:e?s)?\\b`),(m,a,u)=>a+u+(v>1?(u==='bunch'?'es':'s'):''));
const HEAD=new RegExp(`^(${NUM})(\\s?)(g|kg|ml|l)?\\b(.*)$`,'s');
const one=(s,k)=>{const m=s.match(HEAD);if(!m)return s;const v=val(m[1])*k;return show(v,/^(g|ml)$/.test(m[3]))+(m[3]?m[2]+m[3]+m[4]:plural(m[2]+m[4],v))};
/* "each" inside the brackets is the size of one, so it stays */
const scale=(s,k)=>{s=String(s??'');if(!(k>0)||Math.abs(k-1)<1e-9)return s;const i=s.indexOf('(');if(i<0)return one(s,k);const j=s.indexOf(')',i),inn=s.slice(i+1,j<0?undefined:j);return one(s.slice(0,i).trimEnd(),k)+' ('+(/\beach\b/.test(inn)?inn:one(inn,k))+')'+(j<0?'':s.slice(j+1))};
/* add amounts of the same thing: joined up when the units match, listed when they don't */
const unit=s=>{const m=s.match(HEAD);return m?[val(m[1]),(m[3]||'')+plural(m[2]+m[4],1)]:null};
const add=L=>{const out=[];for(const s of L){if(!s)continue;const b=s.replace(/\s*\([^)]*\)/,'').trim(),u=unit(b),q=u&&out.find(o=>o.u===u[1]);if(q){q.v+=u[0];q.n++}else out.push({s,u:u?.[1],v:u?.[0],b,n:1})}return out.map(o=>o.n===1?o.s:one(o.b,o.v/unit(o.b)[0])).join(' + ')};
return{scale,add,show}})();
