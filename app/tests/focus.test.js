/* The vitamin and mineral numbers: a few well-known values, and nothing out of range. Checked against USDA release 28 */
const t=require('node:test'),a=require('node:assert'),fs=require('fs'),path=require('path'),rd=f=>fs.readFileSync(path.join(__dirname,'..',f),'utf8');
const{F,R,FOODS,RE}=new Function(rd('data.js')+rd('foods/foodcat.js')+rd('micro.js')+`;const m=t=>Object.fromEntries(t.split('\\n').map(l=>{const i=l.lastIndexOf('|');return[l.slice(0,i),l.slice(i+1).split(',').map(v=>v===''?null:+v)]}));return{F:m(MICF),R:m(MICR),FOODS,RE}`)();
const near=(x,y)=>Math.abs(x-y)<=y*.06+.02;
t.test('known foods',()=>{for(const[n,i,v]of[['Banana',7,422],['Orange',4,70],['Lentils, cooked',0,3.3],['Salmon, cooked',5,14.9],['Milk, 2%',6,293],['Almonds',8,76],['Egg, boiled',2,.56]])a.ok(near(F[n][i],v),`${n} ${i}: ${F[n][i]}, wanted about ${v}`)});
t.test('every row belongs to a food or recipe and has nine places',()=>{const N=new Set(FOODS.map(f=>f.n));for(const[k,v]of Object.entries(F)){a.ok(N.has(k),k);a.equal(v.length,9)}a.deepEqual(Object.keys(R).sort(),RE.map(r=>r.id).sort());for(const v of Object.values(R))a.equal(v.length,9)});
t.test('plants have almost no B12, and tofu calcium is left unknown',()=>{for(const f of FOODS.filter(f=>['fruit','veg'].includes(f.g)&&F[f.n]))a.ok(!(F[f.n][2]>.15),f.n);a.equal(F['Tofu, firm (packs vary)'][6],null)});
