# What we studied before building the scanner, calm mode and simple view

December 2026. Read this with care: store reviews are opinions, and a page shows only eight of them.

## The apps
We read the App Store pages of 16 apps: BitePal, Cal AI, Cronometer, Fastic, Fitbod, Fooducate, Foodvisor, Lose It!, MacroFactor, Macros, Noom, See How You Eat, SnapCalorie, WeightWatchers, Yazio and Yuka. That was 128 reviews (27 of them three stars or fewer) and 48 store pictures.

A much larger published study of [72,084 reviews of 15 diet apps](https://pmc.ncbi.nlm.nih.gov/articles/PMC8103297/) gives the firmer numbers:

| Topic in the reviews | Average stars |
|---|---|
| Charges, plans and cancelling | 2.3 |
| Technical problems | 2.8 |
| Adding food and the food database | 3.9 |
| Easy, helpful, scanning | 4.7 |

### What repeats, and what we did
How many of the 27 unhappy reviews touch each one, and in how many apps. One review can count more than once.

| Complaint | Reviews | Apps | What we built |
|---|---|---|---|
| Prices, charges, refunds | 13 | 6 | No ads and no card anywhere. Scanning, photos, search and history are not locked |
| Wrong or missing foods | 13 | 6 | Two databases compared, impossible entries dropped, "Label says different" on every scan |
| Barcode trouble | 9 | 6 | Same code read more than once, serving sizes checked, typed number and photo as backups |
| Worse after an update | 7 | 6 | Game and simple views are both kept, and people choose |
| Too many steps, cluttered | 6 | 5 | Scan, photo and search on the first screen, usual meals and past meals in one tap |
| Bugs, lost data | 5 | 5 | Undo, backup, spreadsheet download (already there) |
| Ads and pop-ups | 5 | 3 | None in the simple view |

One Fooducate reviewer had to retype a whole food because one number was wrong. Our "These numbers are wrong" button opens the form already filled in, and remembers the fix.
Reviewers of Yuka and Foodvisor said grades and targets made them anxious. We never grade a food.

### What the best ones share
One big number for the day, a strip for the week, and search, scan and photo side by side. The layouts here are our own.

## Barcode accuracy
- Shared food databases contain mistakes. In a [Dutch study](https://pubmed.ncbi.nlm.nih.gov/29962361/), the scanned energy value was within 5% of the pack for 79% of products on average. So the label always wins.
- We ask [Open Food Facts](https://world.openfoodfacts.org) (food only) and [USDA FoodData Central](https://fdc.nal.usda.gov).
- An entry is used only when its calories fit its own protein, carbs and fat.
- Test: 240 made-up barcode pictures, clean, small, tilted, blurred, dim, curved, shiny, far, shaken and upside down, plus 24 with no barcode. As photos: 142 read correctly, 0 read wrongly, the rest "couldn't read it". Real phones have not been tested.

## Calm mode
A [study of hypersensitivity](https://pubmed.ncbi.nlm.nih.gov/40393341/) found four kinds of trigger. Each has its own switch.

| Trigger | What calm mode does |
|---|---|
| Brightness | Softer or dim screen |
| Repeating patterns | Plain grass, no dotted backgrounds |
| Flashing and movement | Everything holds still |
| Busy places | No crowds or cars, fewer buttons in town |

- [Notification sounds slow people down](https://pubmed.ncbi.nlm.nih.gov/36395335/), so sound, buzzing and pop-ups are off.
- [Strong color contrast makes flicker less comfortable](https://pubmed.ncbi.nlm.nih.gov/39571407/), so colors are muted.
- Emergency messages always show.

This is comfort, not treatment. Nobody with sensory sensitivity has tested it yet.

## Muscle map
Checked: [how Fitbod explains its recovery map](https://help.fitbod.me/hc/en-us/articles/360006269014-Muscle-Recovery). It shows a front and back body, a percentage for each muscle, days since the last workout and a count of fresh muscles. Our figure, colors, rules and words are our own.

- **What counts:** 1 for the main muscle, a half for each helper. This way of counting had the strongest support in [a review of 67 studies](https://pubmed.ncbi.nlm.nih.gov/41343037/), which also found that each extra set helps less.
- **Rest:** 2 days, or 3 after 6 sets or more in a day. This is our simple rule, not a measurement. In [one study of ten trained men](https://pubmed.ncbi.nlm.nih.gov/28965198/), sets taken to the limit slowed recovery up to 24 to 48 hours. [Beginners recovered more slowly](https://pubmed.ncbi.nlm.nih.gov/30722654/).
- **Colors:** one color that gets darker, so it can be read without telling red from green. The list below the figure gives the same facts in words.
- **Not counted:** walks, runs, yoga and anything without sets. The page says so. Which muscles each exercise uses is general gym knowledge; a trainer should check `app/muscle.js`.

## Free meal logging
- **Typed meals** are matched to the app's own food list on the device (`app/words.js`). Anything unsure is marked, and nothing is added until the person agrees.
- **Photos** are read on the device by [Food-101 TinyNet-C](https://github.com/ep0urtou/food101-tinynet) (Apache-2.0). It knows 101 dishes. It can't judge amounts, so the person picks one.
- **Our test:** of 100 photos of pizza, steak and sushi, it answered 89 and got 83 right. Of [1,000 everyday pictures](https://github.com/EliSchwartz/imagenet-sample-images), nearly all not food, it wrongly put a dish name on about 20 non-foods. The dish photos come from the same collection the model learned from, so real plates will be harder. So the app only suggests, and always asks.

## Intent - Meal Planner (studied December 2026)
From its public store pictures and customer reviews, as shown on https://mwm.ai/apps/intent-meal-planner/1488552222. The app itself was not opened.

| What it does well | What we built, in our own design |
|---|---|
| Recipes in rows by kind of cooking | Rows such as Easy breakfasts, plus "Nearly ready in your kitchen" |
| Amount first in the ingredient list, and servings you can change | The same order, with a − and + that resize every amount |
| Grocery list sorted by aisle, with a circle to tick | Shopping list by aisle. Ticked food goes into the pantry |
| Stars and a count on each recipe | Stars, a count and ready-made comments. Only for recipes you cooked, and never with a name |

| What its customers complain about | What ours does |
|---|---|
| Recipe amounts that make no sense | Every resized amount of every recipe is checked by a test |
| Numbers that change between identical days | The same recipe always has the same numbers per serving |
| Surprise yearly charges | Nothing asks for a card |
