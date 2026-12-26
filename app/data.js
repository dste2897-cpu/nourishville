/* Food facts. Values are typical ones for the serving shown (USDA FoodData Central style), not measurements of anyone's plate.
   name|serving|kcal|protein|carbs|fat|fibre|group */
const FOODS=`Apple|1 medium (182 g)|95|0.5|25|0.4|4.4|fruit
Banana|1 medium (118 g)|105|1.3|27|0.4|3.1|fruit
Orange|1 medium (131 g)|60|1.2|15|0.1|3.1|fruit
Blueberries|1 cup (148 g)|85|1|21|0.4|3.6|fruit
Strawberries|1 cup, halved (152 g)|49|1.1|12|0.5|3|fruit
Grapes|1 cup (151 g)|105|1.1|27|0.3|1.4|fruit
Mango|1 cup, pieces (165 g)|100|1.3|25|0.7|2.6|fruit
Pineapple|1 cup, chunks (165 g)|80|0.8|22|0.2|2.3|fruit
Watermelon|1 cup, diced (152 g)|46|0.9|12|0.3|0.6|fruit
Pear|1 medium (178 g)|100|0.7|27|0.2|5.5|fruit
Peach|1 medium (150 g)|60|1.4|14|0.5|2.2|fruit
Kiwi|1 fruit (69 g)|42|0.8|10|0.3|2.1|fruit
Papaya|1 cup, pieces (145 g)|60|0.7|16|0.4|2.5|fruit
Dates (medjool)|2 dates (48 g)|135|0.9|36|0.1|3.2|fruit
Raisins|small box (43 g)|130|1.3|34|0.2|1.6|fruit
Broccoli, cooked|1 cup (156 g)|55|3.7|11|0.6|5.1|veg
Carrots, raw|1 medium (61 g)|25|0.5|5.9|0.1|1.7|veg
Spinach, raw|2 cups (60 g)|14|1.7|2.2|0.2|1.3|veg
Spinach, cooked|1/2 cup (90 g)|21|2.7|3.4|0.3|2.2|veg
Tomato|1 medium (123 g)|22|1.1|4.8|0.2|1.5|veg
Cucumber|1/2 cup, sliced (52 g)|8|0.4|1.9|0.1|0.3|veg
Bell pepper|1 medium (119 g)|31|1.2|7.1|0.4|2.5|veg
Green salad, no dressing|2 cups (85 g)|17|1.3|3.1|0.2|1.6|veg
Green beans, cooked|1 cup (125 g)|44|2.4|9.9|0.4|4|veg
Peas, cooked|1/2 cup (80 g)|65|4.3|12|0.2|4.4|veg
Sweetcorn, cooked|1/2 cup (82 g)|80|2.8|17|1.2|2|veg
Cauliflower, cooked|1 cup (124 g)|29|2.2|5.1|0.6|2.9|veg
Cabbage, cooked|1 cup (150 g)|34|1.9|8.2|0.1|2.9|veg
Mushrooms, cooked|1/2 cup (78 g)|22|1.7|4.1|0.4|1.7|veg
Kale, cooked|1 cup (118 g)|42|3.4|6.3|1.4|4.7|veg
Okra, cooked|1/2 cup (80 g)|18|1.5|3.6|0.2|2|veg
Onion, raw|1/2 medium (55 g)|22|0.6|5.1|0.1|0.9|veg
Mixed vegetables, cooked|1 cup (182 g)|120|5.3|24|0.4|8|veg
Coleslaw|1/2 cup (95 g)|145|0.9|13|10|1.8|veg
Potato, boiled|1 medium (136 g)|118|2.5|27|0.1|2.4|veg
Lettuce, romaine|2 cups (94 g)|16|1.2|3.1|0.3|2|veg
Cherries|1 cup (138 g)|87|1.5|22|0.3|2.9|fruit
Lemon|1 medium (58 g)|17|0.6|5.4|0.2|1.6|fruit
Potato, baked with skin|1 medium (173 g)|160|4.3|37|0.2|3.8|veg
Mashed potato, with butter and milk|1 cup (210 g)|235|4|35|8.8|3.1|veg
Sweet potato, baked|1 medium (114 g)|105|2.3|24|0.1|3.8|veg
Yam, boiled|1 cup, cubes (136 g)|160|2|37|0.1|5.3|veg
Cassava, boiled|1 cup (150 g)|240|2.1|57|0.5|2.7|veg
Plantain, boiled|1 cup (154 g)|180|1.2|48|0.3|3.5|veg
Plantain, fried ripe|1 cup (118 g)|280|1.7|48|8.8|3.8|veg
White rice, cooked|1 cup (158 g)|205|4.3|45|0.5|0.6|grain
Brown rice, cooked|1 cup (195 g)|240|5.3|50|1.9|3.1|grain
Jollof rice (varies by cook)|1 cup (200 g)|310|6|52|8.6|2.4|grain
Fried rice, restaurant|1 cup (140 g)|245|6.3|43|4.9|1.5|grain
Quinoa, cooked|1 cup (185 g)|220|8.1|39|3.5|5.2|grain
Couscous, cooked|1 cup (157 g)|175|6|36|0.3|2.2|grain
Pasta, cooked|1 cup (140 g)|220|8.1|43|1.3|2.5|grain
Whole wheat pasta, cooked|1 cup (140 g)|210|8.4|42|2.4|5.5|grain
Egg noodles, cooked|1 cup (160 g)|220|7.2|40|3.4|1.9|grain
Rice noodles, cooked|1 cup (176 g)|190|3.2|42|0.4|1.8|grain
Instant ramen, with seasoning|1 packet, dry weight (81 g)|355|8.1|51|14|2.4|grain
Oatmeal, cooked in water|1 cup (234 g)|165|5.8|28|3.5|4|grain
Bran flakes|1 cup (40 g)|130|4|32|0.8|7|grain
Corn flakes|1 cup (28 g)|100|2.1|24|0.1|0.9|grain
Granola|1/2 cup (55 g)|260|7|31|13|4.5|grain
White bread|1 slice (29 g)|75|2.6|14|1|0.8|grain
Whole wheat bread|1 slice (32 g)|80|4|14|1.1|1.9|grain
Bagel, plain|1 medium (105 g)|275|11|55|1.4|2.3|grain
Naan|1 piece (90 g)|260|8.6|45|5.1|2|grain
Roti or chapati|1 medium (40 g)|120|3.9|18|3|2|grain
Corn tortilla|2 small (52 g)|115|3|23|1.5|3.3|grain
Flour tortilla|1 medium (8 inch) (49 g)|150|3.9|24|3.9|1.5|grain
Pita, white|1 large (60 g)|165|5.5|33|0.7|1.3|grain
Injera (varies)|1 large (120 g)|160|4.8|33|1|3.6|grain
Fufu (cassava, varies)|1 cup (240 g)|335|2.4|80|0.5|4.1|grain
Pancakes, plain|2 medium (76 g)|175|4.9|22|7.4|0.9|grain
Croissant|1 medium (57 g)|230|4.7|26|12|1.5|grain
Crackers, buttery round|5 crackers (16 g)|80|1.1|9.8|4|0.4|grain
Popcorn, air-popped|3 cups (24 g)|95|3.1|19|1.1|3.5|grain
Chicken breast, cooked, no skin|1 small (120 g)|200|37|0|4.3|0|protein
Chicken thigh, cooked, no skin|1 thigh (80 g)|145|20|0|6.6|0|protein
Fried chicken thigh, battered|1 thigh (86 g)|240|19|7.8|14|0.3|protein
Turkey breast, roasted|3 oz (85 g)|125|26|0|1.8|0|protein
Ground beef, 85% lean, cooked|3 oz (85 g)|210|22|0|13|0|protein
Beef steak, sirloin, cooked|4 oz (113 g)|240|33|0|11|0|protein
Pork chop, cooked|1 chop (100 g)|230|26|0|14|0|protein
Lamb or goat curry (varies)|1 cup (236 g)|285|28|9.4|15|1.9|protein
Ham, sliced|2 slices (56 g)|80|11|1.1|3.4|0|protein
Bacon, cooked|2 slices (16 g)|85|5.9|0.2|6.7|0|protein
Sausage, pork, cooked|1 link (75 g)|245|14|1.1|20|0|protein
Salmon, cooked|1 small fillet (113 g)|235|25|0|14|0|protein
Tuna, canned in water|1 can, drained (120 g)|140|31|0|1|0|protein
White fish, baked|1 fillet (120 g)|125|27|0|1.1|0|protein
Shrimp, cooked|3 oz (85 g)|85|20|0.2|0.3|0|protein
Egg, boiled|1 large (50 g)|80|6.3|0.6|5.3|0|protein
Egg, fried|1 large (46 g)|90|6.3|0.4|6.8|0|protein
Omelette, plain|2 eggs (122 g)|190|13|0.8|14.3|0|protein
Eggs, scrambled|2 large (122 g)|180|12|2|13|0|protein
Tofu, firm (packs vary)|1/2 cup (126 g)|150|16|3.3|8.8|1.8|protein
Tempeh|3 oz (85 g)|165|17|6.5|9.2|4.2|protein
Black beans, cooked|1/2 cup (86 g)|115|7.7|20|0.4|7.5|protein
Kidney beans, cooked|1/2 cup (88 g)|110|7.7|20|0.4|5.6|protein
Black-eyed peas, cooked|1/2 cup (86 g)|100|6.6|18|0.4|5.6|protein
Baked beans|1/2 cup (127 g)|120|6.1|27|0.5|5.2|protein
Refried beans|1/2 cup (119 g)|105|6|16|2.4|4.4|protein
Chickpeas, cooked|1/2 cup (82 g)|135|7.3|22|2.1|6.2|protein
Lentils, cooked|1/2 cup (99 g)|115|8.9|20|0.4|7.8|protein
Dal (varies by cook)|1 cup (200 g)|210|12|30|5.2|8|protein
Edamame, shelled|1/2 cup (78 g)|95|9.3|6.9|4.1|4.1|protein
Hummus|2 tbsp (30 g)|70|2.3|4.5|5.3|1.6|protein
Protein powder, whey|1 scoop (30 g)|120|24|2.4|1.4|0.3|protein
Avocado|1/2 medium (70 g)|110|1.4|6|10|4.7|fat
Olive oil|1 tbsp (14 g)|120|0|0|14|0|fat
Butter|1 tbsp (14 g)|100|0.1|0|11|0|fat
Mayonnaise|1 tbsp (14 g)|95|0.1|0.1|10|0|fat
Peanut butter|2 tbsp (32 g)|190|7.1|7.1|16|1.6|fat
Almonds|small handful (28 g)|160|5.9|6|14|3.5|fat
Peanuts, roasted|small handful (28 g)|165|6.8|6|14|2.4|fat
Walnuts|small handful (28 g)|185|4.3|3.8|18|1.9|fat
Chia seeds|1 tbsp (12 g)|60|2|5.1|3.7|4.1|fat
Ranch dressing|2 tbsp (30 g)|130|0.4|1.8|13|0|fat
Milk, whole|1 cup (244 g)|150|7.8|12|8.1|0|dairy
Milk, 2%|1 cup (244 g)|120|8.1|12|4.9|0|dairy
Soy milk, unsweetened|1 cup (243 g)|80|7|4.1|3.9|1.2|other
Almond milk, unsweetened|1 cup (240 g)|36|1.2|1.4|2.9|0.5|other
Yogurt, plain whole milk|3/4 cup (170 g)|105|6|8|5.6|0|dairy
Greek yogurt, plain nonfat|3/4 cup (170 g)|100|17|6.1|0.7|0|dairy
Fruit yogurt, low fat|1 pot (170 g)|170|6.8|32|2|0|dairy
Cheddar cheese|1 slice (28 g)|115|6.4|0.9|9.3|0|dairy
Mozzarella|1 oz (28 g)|85|6.2|0.6|6.3|0|dairy
Cottage cheese, low fat|1/2 cup (113 g)|95|13|4.9|2.6|0|dairy
Paneer (varies)|2 oz (56 g)|175|11|2.2|14|0|dairy
Ice cream, vanilla|1/2 cup (66 g)|135|2.3|16|7.3|0.5|dairy
Water|1 cup (240 g)|0|0|0|0|0|water
Sparkling water, plain|1 can (355 g)|0|0|0|0|0|water
Coffee, black|1 cup (240 g)|2|0.2|0|0|0|other
Tea, unsweetened|1 cup (240 g)|2|0|0.7|0|0|other
Cappuccino, whole milk|12 oz (about 300 g)|110|6|9|6|0|dairy
Latte, whole milk|medium (16 oz) (480 g)|200|12|18|11|0|dairy
Orange juice|1 cup (248 g)|110|1.7|26|0.5|0.5|other
Coconut water|1 cup (240 g)|46|1.7|8.9|0.5|2.6|other
Cola|1 can (368 g)|155|0|39|0|0|other
Diet cola|1 can (355 g)|0|0|0.4|0|0|other
Sports drink|12 oz bottle (355 g)|90|0|23|0|0|other
Beer|1 can (356 g)|155|1.8|13|0|0|other
Wine|1 glass (148 g)|125|0.1|4|0|0|other
Cheese pizza|1 slice (107 g)|285|12|36|10|2.5|other
Pepperoni pizza|1 slice (111 g)|315|13|35|13|2.4|other
Hamburger, plain bun|1 regular (110 g)|280|14|31|11|1.5|other
Cheeseburger, fast food|1 regular (119 g)|305|15|33|13|1.4|other
French fries|medium (117 g)|365|4|48|17|4.4|other
Chicken nuggets|6 pieces (96 g)|285|14|14|19|0.9|other
Ham and cheese sandwich (varies)|1 sandwich (about 146 g)|350|21|33|15|2|other
Turkey sandwich (varies)|1 sandwich (about 150 g)|330|22|32|12|2.5|other
Peanut butter and jelly sandwich (varies)|1 sandwich (about 100 g)|350|12|46|14|4|other
Chicken wrap (varies)|1 wrap (about 220 g)|440|28|42|18|3|other
Hot dog in bun|1 hot dog (98 g)|270|10|22|15|1|other
Burrito, bean and cheese|1 medium (180 g)|370|14|54|10|7.2|other
Beef taco, hard shell|1 taco (78 g)|170|8.6|13|9.2|2.2|other
Macaroni and cheese|1 cup (200 g)|330|14|39|13|2.2|other
Spaghetti with meat sauce|1 cup (248 g)|290|18|36|8.2|4.5|other
Lasagne with meat|1 piece (215 g)|290|17|29|12|2.8|other
Sushi roll, California|8 pieces (200 g)|260|7.6|47|4.6|2.4|other
Pad thai (varies)|1 cup (200 g)|310|14|40|11|2.4|other
Chicken curry with sauce (varies)|1 cup (236 g)|285|27|11|15|2.1|other
Egusi soup (varies)|1 cup (240 g)|370|22|11|28|3.8|other
Vegetable soup|1 cup (245 g)|85|2.9|16|1.7|2.5|other
Chicken noodle soup|1 cup (245 g)|65|3.4|7.8|2.5|0.7|other
Falafel|3 pieces (51 g)|170|6.8|16|9.1|2.5|other
Samosa, vegetable|1 medium (100 g)|270|4.5|32|14|3|other
Potato chips|small bag (28 g)|150|2|15|9.7|1.2|other
Tortilla chips|1 oz (28 g)|135|2|18|6.2|1.4|other
Milk chocolate|1 bar (44 g)|235|3.4|26|13|1.5|other
Dark chocolate, 70%|3 squares (28 g)|165|2.2|13|12|3.1|other
Chocolate chip cookie|2 medium (32 g)|155|1.6|20|7.8|0.6|other
Doughnut, glazed|1 medium (64 g)|265|3.8|30|15|1|other
Muffin, blueberry|1 medium (113 g)|425|5.1|60|18|1.2|other
Chocolate cake, frosted|1 slice (95 g)|370|3.3|52|17|2.4|other
Cereal bar|1 bar (37 g)|150|2.2|27|4.3|1.3|other
Protein bar (varies)|1 bar (60 g)|215|20|23|6.6|4.8|other
Sugar|1 tsp (4 g)|15|0|4|0|0|other
Honey|1 tbsp (21 g)|65|0.1|17|0|0|other
Jam|1 tbsp (20 g)|55|0.1|14|0|0.2|other
Ketchup|1 tbsp (17 g)|17|0.2|4.7|0|0.1|other
Tomato salsa|1/4 cup (65 g)|19|1|4.4|0.1|1.2|other`.split('\n').map(l=>{const[n,s,k,p,c,f,fb,g]=l.split('|');return{n,s,k:+k,p:+p,c:+c,f:+f,fb:+fb,g}});
/* Recipes: numbers are for ONE serving, worked out from the ingredients listed. i = name|amount|picture, s = title|text|tip|picture, tm = minutes to time in each step */
const RE=[
{"id":"scramble","n":"Tofu Scramble","img":"f_scramble","big":"scramble","t":"breakfast","min":15,"d":"Easy","k":330,"p":30,"f":19,"xp":120,"g":["protein","veg"],"has":"Contains soy.","x":"A hearty plant-based breakfast.","i":["Tofu (firm)|1/2 block (200 g)|x_tofu","Olive oil|1 tsp|x_oil","Onion (diced)|1/4 cup|x_onion","Red bell pepper (diced)|1/4 cup|x_pepper","Spinach (chopped)|1 cup|x_spinach","Nutritional yeast|1 tbsp|x_yeast","Turmeric|1/4 tsp|x_turmeric","Salt and pepper|To taste|x_salt"],"s":["Crumble the tofu|Press and crumble the tofu into small pieces.|Press out excess water for a better texture.|s1","Sauté the veggies|Heat the oil over medium heat. Add onion and pepper and cook 3 to 4 minutes until soft.|Cook until soft and colorful.|s2","Add tofu and spices|Add the tofu, turmeric, yeast, salt and pepper. Stir well.|Turmeric gives it the golden color.|s3","Cook and enjoy|Cook 3 to 4 minutes more until hot. Stir in the spinach until it wilts.|Top with avocado or hot sauce.|s4"],"c":14,"fb":6,"serves":1,"al":["soy"],"note":"Tofu brands vary a lot. Check your pack.","tm":[0,4,0,4]},
{"id":"oat","n":"Berry Oatmeal","img":"f_oat","t":"breakfast","min":10,"d":"Easy","k":380,"p":14,"f":8,"xp":80,"g":["grain","fruit","dairy"],"has":"Contains milk if you use dairy. Plant drinks may contain nuts, soy or oats. Oats may contain gluten unless labelled gluten-free. Honey is not safe for babies under 1.","x":"Warm oats with banana and blueberries.","i":["Rolled oats|1/2 cup|g_oats","Milk (2%) or a plant drink|1 cup|water","Banana|1/2, sliced|fruit","Blueberries|1/3 cup|g_blueberries","Honey|1 tsp|star"],"s":["Simmer the oats|Cook oats and milk on medium-low for 5 minutes, stirring.|A pinch of salt lifts the flavor.","Top it|Add the banana, berries and honey.|Frozen berries work just as well."],"c":65,"fb":7,"serves":1,"al":["milk","gluten","nuts","soy"],"tm":[5,0]},
{"id":"toast","n":"Avocado Toast","img":"m_toast","t":"breakfast","min":15,"d":"Easy","k":360,"p":16,"f":17,"xp":70,"g":["grain","fat","protein"],"has":"Contains wheat (gluten) and egg. Bread may also contain milk, soy or sesame.","x":"Crunchy, creamy and quick.","i":["Whole grain bread|2 slices (64 g)|grain","Avocado|1/2 (70 g)|fat","Egg|1|g_eggs","Cherry tomatoes|1/2 cup|g_tomatoes"],"s":["Toast and boil|Toast the bread. Boil the egg for 9 minutes, then peel it.|Cool the egg in cold water so it peels easily.","Mash and build|Mash the avocado with salt and spread it. Add sliced egg and tomatoes.|Lemon juice slows the browning."],"c":37,"fb":9,"serves":1,"al":["gluten","egg","milk","soy","sesame"],"tm":[9,0]},
{"id":"chicken","n":"Grilled Chicken Bowl","img":"f_chicken","t":"lunch","min":30,"d":"Medium","k":530,"p":44,"f":17,"xp":120,"g":["protein","grain","veg"],"has":"We didn't spot any of the major allergens in these ingredients, but we can't check your brands or your kitchen. Read every label.","x":"Chicken, grains and roasted vegetables.","i":["Chicken breast|1 (150 g raw)|g_chicken","Cooked quinoa|1 cup|g_quinoa","Mixed vegetables|1 cup|g_carrots","Olive oil|2 tsp|x_oil","Salt and pepper|To taste|x_salt"],"s":["Season|Rub the chicken with half the oil, salt and pepper.|Pat it dry first so it browns.","Grill|Grill 5 to 7 minutes a side until the middle reaches 165°F (74°C).|Rest it 5 minutes before slicing.","Roast and build|Cook the vegetables in the rest of the oil, then serve everything over quinoa.|Wash your hands and board after raw chicken."],"c":49,"fb":9,"serves":1,"al":[],"tm":[0,12,15]},
{"id":"salad","n":"Tofu Power Salad","img":"f_salad","t":"lunch","min":20,"d":"Easy","k":360,"p":22,"f":27,"xp":110,"g":["protein","veg"],"has":"Contains soy and sesame. Dressings often contain wheat, egg or mustard.","x":"Fresh, crunchy and full of color.","i":["Tofu (firm)|150 g, cubed|g_tofu","Salad leaves|2 cups|g_spinach","Tomatoes|1/2 cup|g_tomatoes","Cucumber|1/2 cup|veg","Sesame dressing|1 tbsp|x_oil","Olive oil|2 tsp|x_oil"],"s":["Crisp the tofu|Fry the cubes in a little oil for 8 minutes, turning.|A dusting of cornstarch makes it crispier.","Toss|Toss everything with the dressing.|Dress it just before eating."],"c":13,"fb":5,"serves":1,"al":["soy","sesame","gluten","egg"],"note":"Tofu brands vary a lot. Check your pack.","tm":[8,0]},
{"id":"lentil","n":"Lentil Soup","img":"f_lentil","t":"dinner","min":35,"d":"Easy","k":510,"p":26,"f":12,"xp":130,"g":["protein","veg"],"has":"Check the stock cube for celery, wheat, milk or soy.","x":"Thick, cozy and filling.","i":["Red lentils|1/2 cup, rinsed|protein","Onion|1/2, diced|x_onion","Carrot|1, diced|g_carrots","Tinned tomatoes|1/2 cup|g_tomatoes","Vegetable stock|2 cups|water","Olive oil|2 tsp|x_oil"],"s":["Soften|Cook onion and carrot in a little oil for 5 minutes.|Low heat brings out the sweetness.","Simmer|Add the rest and simmer 25 minutes until the lentils are soft.|Chill leftovers within 2 hours, eat within 3 to 4 days, and reheat until steaming."],"c":80,"fb":15,"serves":1,"al":["gluten","milk","soy"],"tm":[5,25]},
{"id":"teriyaki","n":"Teriyaki Tofu Stir-Fry","img":"f_teriyaki","t":"dinner","min":25,"d":"Medium","k":610,"p":36,"f":24,"xp":150,"g":["protein","veg","grain"],"has":"Contains soy, wheat and sesame.","x":"Sweet, savory and packed with veggies.","i":["Tofu (firm)|200 g, cubed|g_tofu","Broccoli|1 cup|g_broccoli","Red bell pepper|1/2|x_pepper","Teriyaki sauce|2 tbsp|x_oil","Cooked rice|1 cup|g_rice","Olive oil|2 tsp|x_oil"],"s":["Brown the tofu|Fry the cubes for 8 minutes until golden.|Don't crowd the pan.","Add the veggies|Add broccoli and pepper with a splash of water. Cook 4 minutes.|They should still have a little crunch.","Glaze|Stir in the sauce for a minute and serve over rice.|Chill leftover rice within 1 hour if you can, 2 at most. Reheat until steaming."],"c":65,"fb":7,"serves":1,"al":["soy","gluten","sesame"],"note":"Tofu brands vary a lot. Check your pack.","tm":[8,4,1]},
{"id":"curry","n":"Creamy Tofu Curry","img":"f_curry","t":"dinner","min":30,"d":"Easy","k":680,"p":30,"f":41,"xp":140,"g":["protein","veg","grain"],"has":"Contains soy and coconut. Curry powder may contain mustard or celery.","x":"Comforting and mild.","i":["Tofu (firm)|150 g, cubed|g_tofu","Carrots and peas|1 cup|g_carrots","Coconut milk (full fat)|1/2 cup|water","Curry powder|2 tsp|x_turmeric","Cooked rice|3/4 cup|g_rice","Oil|1 tsp|x_oil"],"s":["Toast the spice|Warm the curry powder in a little oil for 30 seconds.|Stop when it smells good.","Simmer|Add vegetables, tofu and coconut milk. Simmer 15 minutes.|Add a splash of water if it gets thick.","Serve|Spoon over rice.|Chill leftover rice within 1 hour if you can, 2 at most. Reheat until steaming."],"c":58,"fb":9,"serves":1,"al":["soy"],"note":"Tofu brands vary a lot. Check your pack.","tm":[1,15,0]},
{"id":"jollof","n":"Jollof Rice with Chicken","img":"m_jollof","t":"dinner","min":60,"d":"Medium","k":600,"p":27,"f":19,"xp":150,"g":["protein","grain","veg"],"has":"Check the stock cube for celery, wheat, milk or soy.","x":"Smoky tomato rice with plantain.","i":["Chicken thighs, boneless and skinless|2 (200 g raw)|g_chicken","Long-grain rice|3/4 cup|g_rice","Blended tomato and pepper|1 cup|g_tomatoes","Onion|1/2|x_onion","Plantain|1/2, sliced|fruit","Oil|2 tbsp|x_oil","Stock|1 1/2 cups|water"],"s":["Cook the base|Fry the onion, then the tomato blend for 10 minutes until thick.|Thick base, better flavor.","Steam the rice|Stir in rice and 1 1/2 cups of stock. Cover on low for 25 minutes.|Foil under the lid traps the steam.","Chicken and plantain|Roast the chicken at 400°F (200°C) for about 25 minutes, until the thickest part reaches 165°F (74°C). Fry the plantain until golden.|Wash hands, board and knife after raw chicken."],"c":81,"fb":4,"serves":2,"al":["gluten","milk","soy"],"tm":[10,25,25]},
{"id":"bowl","n":"Smoothie Bowl","img":"f_smoothie","t":"snack","min":5,"d":"Easy","k":180,"p":5,"f":4,"xp":60,"g":["fruit","dairy"],"has":"Contains milk if you use dairy yogurt. Plant yogurts may contain soy or nuts.","x":"Thick, cold and bright.","i":["Frozen berries|1 cup|g_blueberries","Banana|1/2|fruit","Plain whole-milk yogurt|1/4 cup|water","Chia seeds|1 tsp|g_chia"],"s":["Blend|Blend berries, banana and yogurt until thick.|Use as little liquid as you can.","Top|Add chia and a few berries.|Eat it before it melts."],"c":36,"fb":8,"serves":1,"al":["milk","soy","nuts"],"tm":[0,0]},
/* these open when a building grows. lk: which building, which level. Numbers add up the USDA values of the listed amounts */
{"id":"eggwrap","n":"Egg & Spinach Wrap","t":"breakfast","min":10,"d":"Easy","xp":80,"g":["protein","grain","veg"],"al":["egg","gluten","milk"],"lk":["kitchen",4],"has":"Contains egg, wheat (gluten) and milk. Some wraps also contain soy.","x":"Warm eggs and greens you can hold.","i":["Whole wheat tortilla|1 (50 g)|grain","Eggs|2 large|g_eggs","Spinach|1 cup|g_spinach","Cheddar cheese|2 tbsp (15 g)|protein","Olive oil|1 tsp|x_oil"],"s":["Wilt the spinach|Warm the oil in a pan over medium heat. Stir the spinach for 1 minute until it wilts.|It shrinks a lot, so a big handful is fine.","Scramble the eggs|Add the beaten eggs and stir gently for 2 to 3 minutes until set.|They are ready when no liquid egg is left.","Wrap it up|Warm the tortilla for 20 seconds. Add the eggs and cheese and roll it up.|Fold the ends in first so nothing falls out."],"tm":[1,3,0],"img":"f_eggwrap","k":410,"p":22,"c":25,"f":24,"fb":6,"serves":1},
{"id":"quesa","n":"Black Bean Quesadilla","t":"lunch","min":10,"d":"Easy","xp":90,"g":["protein","grain","veg"],"al":["gluten","milk"],"lk":["kitchen",4],"has":"Contains wheat (gluten) and milk. Some tortillas also contain soy.","x":"Crisp outside, melty inside.","i":["Flour tortillas|2 small (49 g each)|grain","Black beans (canned, drained)|1/2 cup|g_beans","Cheddar cheese|1/3 cup (38 g)|protein","Red bell pepper (diced)|1/4 cup|x_pepper","Olive oil|1 tsp|x_oil"],"s":["Fill it|Mash the beans lightly on one tortilla. Add the pepper and cheese, then put the other tortilla on top.|Leave a small edge clear so it seals.","Crisp it|Warm the oil over medium heat. Cook 2 to 3 minutes a side until golden and melted.|Press it gently with the spatula.","Slice|Rest it for a minute, then cut it into wedges.|Good with salsa or plain yogurt."],"tm":[0,6,1],"img":"f_quesa","k":580,"p":22,"c":66,"f":25,"fb":10,"serves":1},
{"id":"tunabean","n":"Tuna & White Bean Salad","t":"lunch","min":10,"d":"Easy","xp":90,"g":["protein","veg"],"al":["fish"],"lk":["kitchen",5],"has":"Contains fish.","x":"No cooking, and it keeps you full.","i":["Canned tuna (in water, drained)|1 small can (113 g)|protein","White beans (canned, drained)|1/2 cup|g_beans","Cherry tomatoes|1/2 cup|g_tomatoes","Salad leaves|1 cup|g_spinach","Olive oil|1 tbsp|x_oil","Lemon juice|1 tbsp|fruit"],"s":["Rinse and drain|Rinse the beans and drain the tuna.|Rinsing washes away some of the salt.","Toss|Mix everything with the oil and lemon. Add pepper to taste.|Chill leftovers within 2 hours and eat them within 3 days."],"tm":[0,0],"img":"f_tunabean","k":380,"p":33,"c":32,"f":15,"fb":8,"serves":1},
{"id":"pnoodle","n":"Peanut Noodles","t":"dinner","min":10,"d":"Easy","xp":100,"g":["grain","protein","veg"],"al":["peanut","nuts","gluten","soy"],"lk":["kitchen",5],"has":"Contains peanuts, wheat (gluten) and soy. Peanut butter may contain tree nuts.","x":"Creamy, savory and faster than takeout.","i":["Thin spaghetti (dry)|75 g|g_pasta","Frozen peas|1/2 cup|veg","Peanut butter|2 tbsp|fat","Soy sauce|1 tbsp|x_oil","Honey|1 tsp|star"],"s":["Boil|Cook the pasta for about 7 minutes. Add the peas for the last 2 minutes.|Save a splash of the cooking water.","Make the sauce|Stir the peanut butter, soy sauce and honey with 3 tablespoons of the hot cooking water until smooth.|Add more water a little at a time if it is thick.","Toss|Drain the pasta and toss it in the sauce.|Lime or chili flakes are good on top."],"tm":[7,0,0],"img":"f_pnoodle","k":550,"p":22,"c":79,"f":18,"fb":7,"serves":1},
{"id":"tray","n":"Roasted Veggie & Chickpea Tray","t":"dinner","min":35,"d":"Easy","xp":130,"g":["veg","protein"],"al":[],"lk":["garden",4],"has":"We didn't spot any of the major allergens in these ingredients, but we can't check your brands or your kitchen. Read every label.","x":"One tray, lots of color, little washing up.","i":["Chickpeas (canned, drained)|3/4 cup|g_beans","Broccoli|1 cup|g_broccoli","Carrot|1, sliced|g_carrots","Red bell pepper|1/2|x_pepper","Olive oil|1 tbsp|x_oil","Smoked paprika|1/2 tsp|x_turmeric"],"s":["Get it ready|Heat the oven to 425°F (220°C). Pat the chickpeas dry and cut the vegetables to a similar size.|Dry chickpeas get crispier.","Season|Toss everything on a tray with the oil, paprika and a pinch of salt.|Spread it in one layer so it roasts.","Roast|Roast for 25 minutes, stirring halfway.|The edges should be brown."],"tm":[0,0,25],"img":"f_tray","k":360,"p":12,"c":44,"f":17,"fb":13,"serves":1},
{"id":"stuffed","n":"Stuffed Peppers","t":"dinner","min":50,"d":"Medium","xp":150,"g":["veg","grain","protein"],"al":["milk"],"lk":["garden",5],"has":"Contains milk.","x":"Rice, beans and melted cheese in a pepper.","i":["Red bell peppers|2 medium|x_pepper","Cooked brown rice|1/2 cup|g_rice","Black beans (canned, drained)|1/2 cup|g_beans","Tinned tomatoes|1/3 cup|g_tomatoes","Cheddar cheese|1/4 cup (28 g)|protein"],"s":["Prep the peppers|Heat the oven to 400°F (200°C). Halve the peppers and take out the seeds.|Halves cook faster than whole ones.","Fill|Mix the rice, beans and tomatoes. Spoon it into the peppers.|A pinch of cumin works well here.","Bake|Cover and bake for 30 minutes. Uncover, add the cheese and bake 5 minutes more.|They are ready when a knife slides in easily."],"tm":[0,0,35],"img":"f_stuffed","k":400,"p":17,"c":57,"f":11,"fb":14,"serves":1},
{"id":"minestrone","n":"Garden Minestrone","t":"lunch","min":35,"d":"Easy","xp":130,"g":["veg","protein","grain"],"al":["gluten"],"lk":["garden",5],"has":"Contains wheat (gluten). Check the stock cube for celery, milk or soy.","x":"A bowl of soup full of vegetables.","i":["Carrot|1, diced|g_carrots","Zucchini|1/2 cup, diced|veg","Tinned tomatoes|1 cup|g_tomatoes","Kidney beans (canned, drained)|1/2 cup|g_beans","Small pasta (dry)|30 g|g_pasta","Vegetable stock|2 cups|water","Olive oil|2 tsp|x_oil"],"s":["Soften|Cook the carrot and zucchini in the oil for 6 minutes.|A lid keeps the moisture in.","Simmer|Add the tomatoes, beans and stock. Simmer for 12 minutes.|A bay leaf adds flavor. Take it out before you eat.","Add the pasta|Add the pasta and cook about 9 minutes until tender.|Chill leftovers within 2 hours, eat within 3 to 4 days, and reheat until steaming."],"tm":[6,12,9],"img":"f_minestrone","k":370,"p":14,"c":57,"f":11,"fb":13,"serves":1},
{"id":"hummusplate","n":"Crunchy Veg & Hummus","t":"snack","min":10,"d":"Easy","xp":60,"g":["veg","protein"],"al":["sesame"],"lk":["garden",4],"has":"Contains sesame. Some hummus may contain soy.","x":"Color, crunch and something to dip.","i":["Hummus|1/4 cup|g_beans","Carrot|1, in sticks|g_carrots","Cucumber|1/2 cup|veg","Red bell pepper|1/2, in strips|x_pepper","Cherry tomatoes|1/2 cup|g_tomatoes"],"s":["Chop|Rinse the vegetables and cut them into sticks.|Cut extra and keep it in the fridge for tomorrow.","Dip|Put the hummus in the middle and dig in.|Keep hummus chilled and finish it within a week of opening, or as the tub says."],"tm":[0,0],"img":"f_hummusplate","k":170,"p":7,"c":23,"f":6,"fb":8,"serves":1},
{"id":"shak","n":"Shakshuka","t":"breakfast","min":25,"d":"Easy","xp":120,"g":["protein","veg","grain"],"al":["egg","milk","gluten"],"lk":["cafe",4],"has":"Contains egg, milk (feta) and wheat (gluten) in the bread.","x":"Eggs cooked in a warm tomato and pepper sauce, loved across North Africa and the Middle East.","i":["Eggs|4 large|g_eggs","Canned tomatoes|1 can (400 g)|g_tomatoes","Red bell pepper|1 (150 g)|x_pepper","Onion|1 (100 g)|x_onion","Olive oil|1 tbsp|x_oil","Cumin and paprika|1 tsp each|x_salt","Feta cheese|1/4 cup (30 g)|protein","Whole wheat bread|2 slices|grain"],"s":["Soften the vegetables|Warm the oil over medium heat. Cook the sliced onion and pepper for 8 minutes, stirring now and then.|Lower the heat if they start to brown quickly.","Make the sauce|Stir in the spices for 30 seconds, then add the tomatoes. Simmer for 8 minutes until thick.|The sauce is ready when a spoon leaves a trail.","Cook the eggs|Make 4 small wells and crack an egg into each. Cover and cook for 7 minutes, until the whites and yolks are firm.|Covering the pan cooks the tops too.","Finish|Crumble the feta over the top and serve with the bread.|Fresh herbs are lovely here if you have some."],"tm":[8,8,7,0],"img":"f_shak","k":400,"p":22,"c":31,"f":21,"fb":8,"serves":2},
{"id":"tacos","n":"Black Bean Tacos","t":"dinner","min":15,"d":"Easy","xp":120,"g":["protein","veg","grain"],"al":["milk"],"lk":["cafe",4],"has":"Contains milk (cheese). Some corn tortillas are made where wheat is handled, so check the label.","x":"Mexican-style tacos with warm beans, crunchy cabbage and avocado.","i":["Corn tortillas|6 small|grain","Black beans, cooked|1 can, drained (240 g)|g_beans","Red cabbage|1 cup, shredded|veg","Avocado|1/2|avocado","Cheddar cheese|1/4 cup (30 g)|protein","Salsa|4 tbsp|g_tomatoes","Lime|1|fruit"],"s":["Warm the beans|Rinse the beans. Heat them with half the salsa for 5 minutes, stirring, until hot all the way through.|Mash a few of them to make it creamy.","Warm the tortillas|Heat each tortilla in a dry pan for about 30 seconds on each side.|Wrap them in a clean towel so they stay soft.","Fill and serve|Add beans, cabbage, avocado, cheese and the rest of the salsa. Squeeze lime over the top.|Let everyone fill their own."],"tm":[5,3,0],"img":"f_tacos","k":475,"p":20,"c":71,"f":15,"fb":19,"serves":2},
{"id":"ricebowl","n":"Veggie Bibimbap","t":"dinner","min":30,"d":"Medium","xp":150,"g":["protein","veg","grain"],"al":["egg","soy","sesame","gluten"],"lk":["cafe",5],"has":"Contains egg, soy, sesame and wheat (in most soy sauce).","x":"A Korean rice bowl with rows of bright vegetables, tofu and an egg on top.","i":["Brown rice, cooked|2 cups (390 g)|g_rice","Firm tofu|200 g|g_tofu","Eggs|2 large|g_eggs","Spinach|4 cups (120 g)|g_spinach","Carrots|1 medium|g_carrots","Mushrooms|1 1/2 cups (100 g)|veg","Bean sprouts|1 cup|veg","Sesame oil|1 tbsp|x_oil","Soy sauce|1 tbsp|x_salt","Sesame seeds|1 tsp|fat"],"s":["Brown the tofu|Warm a third of the oil over medium-high heat. Cook the tofu cubes for 7 minutes, turning them, until golden.|Pat the tofu dry first so it crisps.","Cook the vegetables|Cook the carrots, mushrooms and bean sprouts one after another, about 3 minutes each, until hot and soft. Wilt the spinach last.|Cook the sprouts all the way through. Raw ones can make people ill.","Fry the eggs|Cook the eggs for 4 to 5 minutes, until the whites and yolks are firm.|A lid helps the top set.","Build the bowls|Heat the rice until steaming. Add the toppings in rows, put an egg on each, then add the soy sauce and sesame seeds.|Mix it all up before you eat. That is what the name means."],"tm":[7,10,5,0],"img":"f_ricebowl","k":555,"p":30,"c":63,"f":22,"fb":8,"serves":2},
{"id":"tagine","n":"Moroccan Chickpea Stew","t":"dinner","min":35,"d":"Easy","xp":150,"g":["protein","veg","grain"],"al":["gluten","nuts"],"lk":["cafe",5],"has":"Contains wheat (couscous) and almonds. Dried apricots often contain sulfites.","x":"A gently spiced stew with a little sweetness, served with couscous.","i":["Chickpeas, cooked|1 can, drained (250 g)|g_beans","Canned tomatoes|1 can (400 g)|g_tomatoes","Carrots|2 medium|g_carrots","Zucchini|1 medium|veg","Onion|1 (100 g)|x_onion","Dried apricots|1/4 cup (40 g)|fruit","Olive oil|1 tbsp|x_oil","Cumin and cinnamon|1 tsp each|x_salt","Couscous, dry|100 g|grain","Almonds|2 tbsp (20 g)|fat"],"s":["Start the base|Warm the oil over medium heat. Cook the chopped onion and carrots for 7 minutes, stirring.|Cut the carrots small so they soften in time.","Simmer|Stir in the spices, then add the tomatoes, chickpeas, apricots and half a can of water. Simmer for 12 minutes.|Add a splash more water if it gets too thick.","Add the zucchini|Stir in the zucchini and cook for 8 minutes, until everything is tender.|Taste it and add a small pinch of salt only if it needs it.","Make the couscous|Pour hot water over the couscous, cover for 5 minutes and fluff it with a fork. Serve with the stew and almonds.|Check the packet for how much water to use."],"tm":[7,12,8,5],"img":"f_tagine","k":415,"p":15,"c":68,"f":11,"fb":14,"serves":3},
{"id":"bites","n":"Peanut Butter Banana Bites","t":"snack","min":5,"d":"Easy","xp":60,"g":["fruit","protein"],"al":["peanut"],"lk":["market",4],"has":"Contains peanuts. Some peanut butters also contain other nuts, so check the label.","x":"Sweet, creamy and ready in five minutes.","i":["Banana|1 medium (118 g)|fruit","Peanut butter|1 1/2 tbsp (24 g)|protein","Chia seeds|1 tsp (4 g)|fat"],"s":["Slice|Peel the banana and cut it into thick rounds.|Use a banana that is ripe but still firm.","Top|Add a little peanut butter to each round and sprinkle with chia seeds.|Chill them for ten minutes if you like them firmer."],"tm":[0,0],"img":"f_bites","k":270,"p":7,"c":34,"f":14,"fb":6,"serves":1},
{"id":"parfait","n":"Berry Yogurt Parfait","t":"breakfast","min":5,"d":"Easy","xp":70,"g":["fruit","dairy","grain"],"al":["milk","gluten","nuts"],"lk":["market",4],"has":"Contains milk. Granola often contains wheat (gluten), nuts or sesame, so check the label.","x":"Creamy yogurt, berries and a little crunch.","i":["Greek yogurt, plain|3/4 cup (170 g)|dairy","Strawberries|1/2 cup, sliced (75 g)|fruit","Blueberries|1/4 cup (37 g)|fruit","Granola|1/4 cup (30 g)|grain"],"s":["Prepare the fruit|Rinse the berries and slice the strawberries.|Frozen berries work too. Thaw them in the fridge first.","Layer|Spoon the yogurt into a bowl and add the berries and granola.|Add the granola last so it stays crunchy."],"tm":[0,0],"img":"f_parfait","k":320,"p":22,"c":34,"f":11,"fb":5,"serves":1},
{"id":"fruitsalad","n":"Rainbow Fruit Salad","t":"snack","min":10,"d":"Easy","xp":60,"g":["fruit"],"al":[],"lk":["market",5],"has":"None of the common allergens this app checks for. Kiwi and citrus can still bother some people.","x":"Four fruits with a squeeze of lime.","i":["Orange|1 medium (140 g)|fruit","Kiwi|1 (75 g)|fruit","Strawberries|1/2 cup (75 g)|fruit","Grapes|1/2 cup (75 g)|fruit","Lime juice|1 tbsp|fruit"],"s":["Chop|Rinse everything. Peel and slice the orange and kiwi, and halve the strawberries.|Cut the fruit over the bowl to catch the juice.","Toss|Add the grapes and lime juice and mix gently.|It keeps for a day in the fridge."],"tm":[0,0],"img":"f_fruitsalad","k":190,"p":3,"c":48,"f":1,"fb":8,"serves":1},
{"id":"apples","n":"Warm Cinnamon Apples","t":"snack","min":10,"d":"Easy","xp":70,"g":["fruit","dairy"],"al":["milk","nuts"],"lk":["market",5],"has":"Contains milk and walnuts (tree nuts).","x":"Tastes like apple pie, straight from the pan.","i":["Apple|1 medium (180 g)|fruit","Butter|1 tsp (5 g)|fat","Cinnamon|1/2 tsp|x_spice","Walnuts|2 tbsp, chopped (15 g)|fat","Greek yogurt, plain|1/4 cup (60 g)|dairy"],"s":["Soften the apple|Chop the apple. Melt the butter over medium heat, then cook the apple and cinnamon for 5 minutes, stirring often.|Add a splash of water if it starts to stick.","Finish|Tip into a bowl and top with the walnuts and yogurt.|Let it cool for a minute, because the apple gets very hot."],"tm":[5,0],"img":"f_apples","k":280,"p":9,"c":30,"f":15,"fb":6,"serves":1}];
