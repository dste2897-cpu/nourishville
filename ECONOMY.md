# NourishVille points, levels and rewards

**Shelved, December 2026.** The owner tried a first version (Energy, Bricks, crew, friend raids) and asked for it to be removed. Don't build from this page. The direction now: levels that unlock from real milestones, such as a new best lift or workouts done.

The owner's progression system (December 2026), mapped to this app. Numbers come from `concept/economy/sim.py`; run it again after changing any of them.

## The pieces
| Piece | In the app | Grows huge? |
|---|---|---|
| Stage | A gym. Every 10th is followed by the Golden Vault bonus stage | |
| Pillar | 5 things to build in each gym, 6 tiers each: 30 upgrades | |
| Gym Rank | +1 per upgrade, +3 when a row of five matches (6 rows): 48 per gym. Never resets | Slowly |
| Bricks | Pays for upgrades. Separate from shop coins, whose prices stay as they are | Yes |
| Energy | Earned by healthy habits, spent to send Brocci's crew to work, which pays Bricks | Never |

## Earning Energy
- **Your routine:** 200 for a full week, split across however many workouts are in your own plan. Extra workouts, heavier weights and longer sessions earn no more.
- **Each day, at most:** 12 for logging meals, 5 for water, 10 for quests. The same whatever was eaten; calories and weight never count.
- **Resting:** refills by itself while you are away, up to the cap.
- **Never sold.**

| From rank | Cap | Refill an hour |
|---|---|---|
| 1 | 30 | 1.0 |
| 25 | 35 | 1.0 |
| 50 | 40 | 1.2 |
| 150 | 45 | 1.4 |
| 300 | 50 | 1.6 |
| 500 | 60 | 2.0 |

The cap limits only the free refill. Energy earned from habits is always kept.

## Costs and payouts
- Average upgrade = 2,000 x 1.62^(gym - 1). Tiers 1 to 6 cost 0.5, 0.7, 0.9, 1.1, 1.3 and 1.5 times that.
- Bricks per Energy = the gym's base rate x (1 + rank / 500, plus 1 more from rank 100: the permanent 2x step).
- Pace on a kept routine: gym 1 in about 1 week, gym 3 by about week 4, gym 10 by about week 28. At half a routine: about 2, 9 and 54 weeks.

## What Gym Rank opens
| Rank | Opens |
|---|---|
| 5 | Hold to repeat |
| 10 | Daily treat |
| 15 | Collection book |
| 25, 50, 150, 300, 500 | Bigger Energy cap, faster refill |
| 50 | 2x and 5x crew multiplier |
| 100 | Permanent 2x payout, 10x multiplier |
| 200 | Fourth shield |
| 300 | 20x multiplier |
| 350 | Fifth shield |
| 500 and every 100 after | Large Energy gift, better mystery boxes |

Multipliers spend stored Energy faster for the same return each. They never multiply exercise.

## Events
Three days, 35 steps, 230 points in all; 1 Energy spent = 1 point. Small steps cost 3 to 6 points and every fifth costs 10 to 17 with a big prize. Three normal days give about 290, so the last prize is reachable at around 80% of a routine. Events and chests together return about 15% of Energy spent.

## Shields and rivals: owner to decide
- **As written:** without a shield, inactivity or a rival damages a pillar and takes 1 rank until repaired; rivals can take unspent Bricks.
- **Recommended:** a neglected pillar gets dusty and the next healthy habit cleans it, with no rank lost. Raids and heists run only between friends who both switch them on. Rest, sick and hurt days always protect everyone.

## Always true
- No exercise, video, food log or safety feature is ever locked behind rank, Energy or Bricks.
- "I don't feel right" stops a workout with no penalty.
- Random prizes are free and show their odds.
- Simple view and calm mode can hide all of this.
