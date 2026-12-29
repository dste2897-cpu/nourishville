/* Typed meals, read without AI. node --test tests/words.test.js */
const test=require('node:test'),A=require('node:assert'),fs=require('fs'),P=require('path').join(__dirname,'..');const rd=f=>fs.readFileSync(P+'/'+f,'utf8');
const[F,W]=new Function(rd('data.js')+rd('foods/foodcat.js')+rd('words.js')+';for(const l of MOREFOODS.split("\\n")){const a=l.split("|");if(!FOODS.some(f=>f.n===a[0]))FOODS.push({n:a[0],s:a[1],k:+a[2],p:+a[3],c:+a[4],f:+a[5],fb:+a[6],g:a[7]})}return[FOODS,WORDS]')();
const say=t=>W.read(t,F).map(r=>r.no?`?${r.q}`:`${r.L[0].n} x${r.x}${r.sure?'':'~'}`);
const T={
'two eggs, toast, coffee':['Egg, boiled x2','White bread x1','Coffee, black x1'],
'2 scrambled eggs and 2 slices of whole wheat toast with butter':['Eggs, scrambled x1','Whole wheat bread x2','Butter x1'],
'200g grilled chicken, a cup of rice and broccoli':['Chicken breast, cooked, no skin x1.67','White rice, cooked x1','Broccoli, cooked x1'],
'1 1/2 cups of oatmeal with blueberries':['Oatmeal, cooked in water x1.5','Blueberries x1'],
'half an avocado':['Avocado x1'],'mac and cheese':['Macaroni and cheese x1~'],'pb&j':['Peanut butter and jelly sandwich (varies) x1'],
'coffee with milk and sugar':['Coffee, black x1','Milk, 2% x0.13~','Sugar x1'],'black coffee with no sugar':['Coffee, black x1'],
'I had a turkey sandwich and an apple':['Turkey sandwich (varies) x1','Apple x1'],'3 slices of pepperoni pizza':['Pepperoni pizza x3'],
'a cup and a half of brown rice':['Brown rice, cooked x1.5'],'1 tbsp peanut butter':['Peanut butter x0.5'],'a glass of whole milk':['Milk, whole x1~'],
'2 tacos + a can of coke':['Beef taco, hard shell x2','Cola x1'],'4 oz steak; baked potato':['Beef steak, sirloin, cooked x1','Potato, baked with skin x1'],
'chicken noodle soup':['Chicken noodle soup x1'],'jollof rice and plantain':['Jollof rice (varies by cook) x1','Plantain, boiled x1'],'6 almonds':['Almonds x0.26~'],
'zorblat and an orange':['?zorblat','Orange x1'],'10 grapes':['Grapes x0.33~'],'8 mushrooms':['Mushrooms, cooked x1~'],'smoothie':['?smoothie'],'greek yogurt with honey':['Greek yogurt, plain nonfat x1','Honey x1'],'beef stew':['?beef stew'],'12oz latte':['Latte, whole milk x0.71'],'a handful of almonds':['Almonds x1'],'2 bananas':['Banana x2'],'ice cream':['Ice cream, vanilla x1'],'':[] };
for(const k in T)test(k||'nothing typed',()=>A.deepEqual(say(k),T[k]));
test('every usual word leads to a real food',()=>{const n=new Set(F.map(f=>f.n)),m=[...rd('words.js').match(/const AL=\{([\s\S]*?)\};/)[1].matchAll(/:'([^']*)'/g)].flatMap(x=>x[1].split('|')).filter(x=>x&&!n.has(x));A.deepEqual(m,[])});
test('one typed word per food finds that food first or offers it',()=>{const miss=F.filter(f=>{const r=W.read(f.n.replace(/\(.*?\)/g,'').replace(/,/g,' ').replace(/\b(and|with|or|no)\b/g,' '),F)[0];return!r||r.no||!r.L.includes(f)}).map(f=>f.n);A.ok(miss.length<=6,miss.join('; '))});
