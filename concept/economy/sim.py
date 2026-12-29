"""Simulates the gym journey economy: Bricks (inflate), Energy (never inflates), Gym Rank (never resets)."""
import random, sys
PILLARS, TIERS = 5, 6
SPLIT = [.5, .7, .9, 1.1, 1.3, 1.5]                 # cost of tiers 1-6 against the stage average
COST1, GROW = 2000, 1.62                            # average upgrade in stage 1, growth per stage
WEEKS = lambda s: min(4, 1 + .4 * (s - 1))          # intended weeks per stage, on routine
STEPS = [(1, 30, 1.0), (25, 35, 1.0), (50, 40, 1.2), (150, 45, 1.4), (300, 50, 1.6), (500, 60, 2.0)]  # rank, cap, per hour
PLAN = 200                                          # Energy for a full week of YOUR routine, however many days it is
DAILY = {"meals": 12, "water": 5, "quests": 10}     # most a day can give; same whatever you ate
def perk(rank): return [x for x in STEPS if rank >= x[0]][-1]
def boost(rank): return 1 + rank / 500 + (1 if rank >= 100 else 0)          # climbs with rank, plus the permanent 2x step at 100
def cost(s, t): return round(COST1 * GROW ** (s - 1) * SPLIT[t] / 50) * 50
def week_energy(rank, keep=1.0, visits=2):
    _, cap, rate = perk(rank)
    regen = min(cap * visits, 24 * rate) * 7
    e = keep * (PLAN + 7 * sum(DAILY.values())) + keep * regen
    return e * 1.15                                 # events and chests hand back about 15%
def base(s):                                        # Bricks per Energy before rank boost, tuned to the intended weeks
    r = 48 * (s - 1) + 24
    return 30 * COST1 * GROW ** (s - 1) / (WEEKS(s) * week_energy(r)) / boost(r)
def run(stages=30, keep=1.0, seed=1, noise=.25):
    rnd = random.Random(seed); rank = 1; bank = 0; day = 0; out = []
    for s in range(1, stages + 1):
        start, first = day, None
        todo = [(t, p) for t in range(TIERS) for p in range(PILLARS)]
        while todo:
            day += 1
            bank += week_energy(rank, keep) / 7 * base(s) * boost(rank) * rnd.uniform(1 - noise, 1 + noise)
            while todo and bank >= cost(s, todo[0][0]):
                t, p = todo.pop(0); bank -= cost(s, t); rank += 1; first = first or day - start
                if p == PILLARS - 1: rank += 3      # a full row of five is a set
        out.append((s, day - start, first, cost(s, 0), cost(s, 5), round(base(s) * boost(rank)), rank, day))
    return out
def ladder(n=35, total=230):                        # sawtooth: small, small, small, small, SPIKE
    w = [(1 + i / n) * (2.6 if i % 5 == 4 else 1) for i in range(n)]; k = total / sum(w); return [max(1, round(x * k)) for x in w]
if __name__ == "__main__":
    f = lambda n: f"{n:,.0f}"
    print("stage days first cheapest dearest bricks/energy rank total_days")
    for r in run():
        if r[0] <= 12 or r[0] in (15, 20, 25, 30): print(*map(f, r))
    print("40 random runs each, days to finish stage 1, 3 and 10, by share of routine kept")
    for k in (1, .75, .5):
        R = [run(10, k, i) for i in range(40)]; print(k, [f"{min(x[j][7] for x in R)}-{max(x[j][7] for x in R)}" for j in (0, 2, 9)])
    L = ladder(); print("event ladder", L, "sum", sum(L), "3 normal days of Energy", round(week_energy(100) / 7 * 3), "tier reached at 75%", sum(1 for i in range(35) if sum(L[:i + 1]) <= .75 * week_energy(100) / 7 * 3))
    for k in (0, .5, 1): print("week energy", k, [round(week_energy(r, k)) for r in (1, 100, 500)])
