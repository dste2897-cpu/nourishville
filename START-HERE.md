# NourishVille: start here

**Open the app:** https://claude.ai/artifact/LuwtDSMukwcU75GwSVF4xH
It is private to the owner until they share it from the page's Share menu.

## What it is
A meal and workout log that plays like a small town game. Log a meal, water, a workout or a rest day, and your 3D village grows from one small hut. The running track around it is the day's movement ring. The village and track are in `app/village.js`. It works in a phone or Mac browser.

## A normal day
1. Press the big green button to log a meal. Search for foods, tap a "usual" meal, or let AI estimate a photo.
2. Tap **Water +** when you drink a cup.
3. Press **Move** to log a workout, or start one with a timer.
4. Open **Town** when a number shows on it. Something is ready to upgrade.

Made a mistake? Tap **Undo**, or tap the meal to change or delete it. Missed a day? Open **Progress**, then **Calendar**, and tap the day.

## Getting started
New people answer about five minutes of quick questions. Their answers make a weekly plan, and only the places they chose appear on their map. Change it later in **Settings**, under **My plan and my town**.

## Finding your way around
Five tabs: **Town**, **Train**, **Log meal**, **Progress** and **Menu**. Everything that isn't on a tab is in the **Menu**, sorted into groups, with a search box. The Lunchbox is gone, and the Shop and Profile moved into the Menu.

## Training in the gym
1. People who choose the gym at sign-up build their week there. It becomes **My routine**.
2. Tap **Gym**, then **Start workout**. Today's workout is already chosen.
3. Say how you feel. Sore areas are worked around, for that day only.
4. Press **Start**, and the timer begins after 3, 2, 1. Tap once after each set.

From week 2 to week 6 the app asks before it changes the routine, because the plan works by being kept. After that it can be refreshed. **Train just for today** is there for anyone without a routine.

## Exercise videos
**Train**, then **Exercise videos**. Every exercise in the gym has one, and there is a play button beside each exercise in the routine and the gym. They are our own 3D trainer, drawn live by the app (`app/trainer.js` holds the movements, `app/anatomy.js` the anatomy model, `app/howto.js` the equipment and written steps), so there is nothing to license and no outside site. The trainer is an anatomy model: whole muscles light up in three shades, dark red for the ones that work most. `MUSCLES.md` lists the studies behind the colors, and `app/works.js` is the table to change if a trainer disagrees. The muscle map uses the same table. A qualified trainer should check the movements and wording before clients rely on them.

`ALGORITHM.md` explains how the plan is chosen. The other people in the rooms, and how full the rooms are, are made up by the computer for now.

## Levels and friends
- **Fitness level:** Newbie, Rookie, Regular, Solid, Athlete, Legend. A steady week is moving 10 minutes on any 2 days, and steady weeks raise the level. Doing more in a week adds nothing, and the level never goes down. The character's arms and shoulders fill out as it rises.
- **Cards:** tap anyone's name in a workout room to see what they are training, for how long, and their numbers beside yours. Tap **You** to see your own card.
- **Friends:** open the **Menu**, then **Friends**. It is off until someone turns it on, and both people must say yes. Each person chooses what friends see. What they ate, calories, weight, sleep and health answers are never sent.
- **Messages** are ready-made, so nobody can type at anyone. Friends can be removed, blocked or reported.
- On the demo page, friends are practice characters. Real friends need the online version.

## My routine, reminders and the celebration
- **My routine:** open **Train**, then **My routine**, or pick just your workout days under **Quests**, like Monday to Saturday. A planned day counts after 10 minutes of movement. Miss one and this streak starts again. At least one day a week stays for rest, and breaks or "I don't feel right" pause it safely. The older daily-log streak still forgives one missed day a week.
- **Countdown:** on a planned day, a timer appears when 6 hours are left. Brocci panics at 3 hours and is sad in the last hour.
- **On the phone:** when the app is online, **Phone reminders** sends one message at 3 hours left and one at 1 hour left. An iPhone needs the app added to its Home Screen first. A timer that ticks on the lock screen needs a real iPhone or Android app.
- **The transformation:** at 10, 25, 50, 100, 200 and 365 days, the character powers up, turns gold and floats. It plays once for each, with bonus coins, and can be watched again under **My routine**. With reduced motion on, it is a still picture.
- **Streak shows:** every streak day plays a short show (`app/streakfx.js`). Everyday ones last a few seconds and close by themselves: a simple flame, Brocci, the character, or both. Every 5th day is bigger, and the days above keep the transformation. From day 6, Brocci sometimes tries to put the flame out and gets blown off the screen. When a streak ends, he puts it out kindly, once. Watch them all, or switch them off, under **Quests**, then **Streak shows**. They wait while someone is working out or a message is open.
- **Coins:** 10 extra for keeping a planned day, and 20 to 100 for each streak celebration.
- **Waist:** a character started as Clementine gets a more defined waist with steady weeks, or with private weigh-ins on the **Progress** page. It stops at a healthy weight, ignores losing faster than 1% a week, and never goes back.
- **Brocci's tips:** `app/tips.js` holds 32 tips. Each names its study and links to it on PubMed. They are picked for the person's goal and places, and left out where a health answer rules them out. Add a tip only after reading the study.

## Good to know
- **Numbers are estimates.** Foods without numbers are left out of totals, and the app says so. Photo estimates can be well off.
- **It isn't medical advice.** Never use it for insulin doses or to decide a food is safe for an allergy. The "May contain" warnings can miss things.
- **Rewards never depend on calories.** Workout coins stop at 60 minutes a day, and a rest day earns coins too.
- **Where the log is kept:** in the person's own private space on their Claude account, with a copy on the device. Profile > Settings shows which one is in use.
- **Backups:** Profile > Settings > Download a backup. Do this now and then. A backup also brings back settings and foods to avoid. On a new device, tap **I have a backup file** on the welcome screen.
- **AI features** (photo estimates and the Coach) use the person's own Claude allowance, and Claude asks permission first.

## Where the code lives
Everything is in the folder `invest-in-you`. This workspace is temporary, so the folder needs a permanent home.

| Folder | What's inside |
|---|---|
| `app/` | The app. `core.js` rules, `data.js` foods and recipes, `store.js` saving, `own.js` coach and workouts, `gym.js` rooms, equipment and set tracker, `habits.js` daily quests, lessons and the daily moment, `food.js` and `food.css` screens, `art/` pictures |
| `app/preview/` | The finished page that is at the link. Made by `python3 make_preview.py` |
| `app/tests/` | Automatic checks: `node --test tests/core.test.js` and `node tests/play.js` |
| `agents/` | The separate member version: AI agents, sign-in, payments and alerts. Not online yet |
| `concept/` | The original concept pictures |
| `RENDER.md` | How to put the member version online |

## Two versions
- **The personal app** is the one at the link.
- **The member version** adds sign-in, payments and the AI team for running a business. It doesn't have the food screens yet, and needs the steps in `RENDER.md` first.


## Your house, sleep and the alarm
- Tap **House** in the town to go in. The kitchen is for meals, recipes, pantry and planner. The bedroom has the alarm, sleep and Good night.
- The first time you open the app in the morning (4am to noon, after at least 3 hours away), your character wakes up and asks how you slept. The score uses only the hours and the answer given; nothing measures sleep.
- The alarm rings only while the app is open on screen. A closed web page cannot ring a phone. "Add to my calendar" gives a phone alert at the same time.
- Code: `app/house.js`. Rooms and spots: `app/gym.js`.
- What each upgrade gives (all but the Recipe Café so far): `app/upgrades.js` and `app/round2.js`, which also holds the weekly new food and the weekend market. The ducks, rowboat, hot spring, pet games, market visit and parade: `app/fun.js`. They pay no coins. The extra rooms: `app/rooms.js`. The planting beds: `app/grow.js`. Tracking is never locked behind a level.

## Rooms and daylight
- Rooms fill in order. Whoever walks in is placed in the first one with space; there is nothing to choose (`free` in `app/gym.js`).
- Daylight in the town, at the lake and through every window follows the clock and time zone of the device (`SUNS` in `app/index.html`). Sunrise and sunset times are fixed, not seasonal.

## The island and its outer land
- The island has an outer ring with four more places: Sunny Beach (swim), Pine Trail (hike), Hoop Court (any sport) and Easy Rider (cycling). Each works like the gym: walk in, take a free spot, start the timer. The minutes are saved to the log.
- The beach is open from the start. The others open at town levels 2, 3 and 4. Every two building upgrades raise the town by one level. Nobody can pay to open land.
- Land that is still closed shows as a fenced plot with a padlock sign. Tap it to see what opens it.
- **Whole map** shows the full island. Tap it again to go back.
- The rule is `LAND` in `app/core.js`. The places are in `app/land.js`, and the map is in `app/village.js`.

## Camera
While you work out, run or walk, the camera stays near your character. The camera button changes the angle (Side, Front, Close-up, Behind, Wide), and your choice is remembered. Drag to look around; pinch or scroll to get nearer. "Just watch" shrinks the workout card. When you finish, your character cheers and the camera moves in on their face. Code: `app/camera.js`, and `frame()` in `app/village.js` for the town.

## Characters and pets
- New people start as Basil or Clementine, then change hair, face, skin, facial hair and clothes. Everything works for both. Anyone can change theirs later in **Profile > Change my character**.
- Hair, faces, skin and facial hair are free. Extra clothes and pet accessories cost coins, which are earned and never sold.
- Pets can have their own color, markings and accessories (**My Pets**). Up to three.
- The code is in `app/chibi.js`. Older saved looks still work.

## The sunny look

Soft rounded 3D shapes, a low camera that follows your character, land that curves away, and place labels that float over each spot. Code: `app/village.js` (world, camera, labels), `app/food.css` (menus). The 3D-style menu icons are made by `app/tools/icons.html` and `app/tools/icons.js`. Still to come from the design plan: character and pet designer, home decorating, badge book.

## Upgrades, round 3: Recipe Café and the whole town
- `app/round3.js`: the café's levels, the cookbook and notes, your own recipes, the town rewards page and the evening market shop.
- `app/fest.js`: the 3D side: gym roof deck, lanterns, evening market, golden statue and festival, fireworks.
- Own recipes are saved as `profile/rcp-…` and cookbook notes as `profile/cnote-…`, private to each person.
- Town levels: 5 roof, 7 evening market (5 to 10 PM), 10 festival, 15 fireworks (after dark). All just for fun, no coins.

## Recipes, shopping list and stars
- `app/recipes.js`: recipe rows, servings, the shopping list (Menu, then **Shopping list**) and star ratings. `app/amount.js` resizes and adds up amounts.
- Stars go to the server (`ratings` in `app/nourish.py`). Members see the average, the number of ratings and ready-made comments, never who rated. Only recipes someone cooked can be rated.
- The little body beside each workout is `MUSC.fig` in `app/muscle.js`: dark red is what the workout is for, lighter is what helps, and a heart means cardio.

## Art direction
`STYLE.md` is the look every new screen, asset and picture should follow.

## Points and levels
**Gym levels:** a workout earns 1 star, and lifting more than ever on any lift earns 3 (once a day, and once a week for the same lift). 10, 25 and 50 stars open the Neighborhood, Rooftop and Beach gyms. The names and numbers are `GYMS` and `REC` in `app/core.js`; the scenes are in `app/jgym.js`. The winding map is in `app/gymlevel.js`, with its pictures in `app/art/gym1.webp` to `gym4.webp`.

**Inside the gym:** `app/gymroom.js` holds the four rooms, the lights, Brocci's check-in desk and the daily boosts. Coin boosts are `BOOST` in `app/core.js`: 5, 6, 8 or 10 coins by gym level, only after a workout of 10 minutes or more, up to 5 days a week.

**People:** everyone is a vinyl toy figure (`person` and `dress` in `app/chibi.js`). Brocci keeps his own body, marked `raw`, so changes to people never change him.

`ECONOMY.md` is an earlier points plan, now shelved.
