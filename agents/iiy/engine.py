"""The market. Plain arithmetic: no AI decides a price, a dividend or a profit."""
import json, math
from datetime import date, timedelta
from . import config as C

D = date.fromisoformat


def monday(d):
    return d - timedelta(days=d.weekday())


def paused_on(db, cid, d):
    return any(D(p["start"]) <= d < D(p["start"]) + timedelta(days=p["days"])
               for p in db.all("SELECT * FROM pauses WHERE client_id=?", cid))


def workouts(db, cid, a, b):
    """Dates with a counted workout, a <= date < b."""
    return [r["date"] for r in db.all("SELECT date FROM events WHERE client_id=? AND kind='workout' AND minutes>=? AND date>=? AND date<? ORDER BY date",
                                      cid, C.MIN_WORKOUT_MINUTES, str(a), str(b))]


def week_target(db, c, mon):
    """Planned workouts for a week, reduced for days before joining or on pause."""
    live = sum(1 for i in range(7) if mon + timedelta(days=i) >= D(c["start_date"]) and not paused_on(db, c["id"], mon + timedelta(days=i)))
    return round(c["per_week"] * live / 7)


def day_moves(db, c, d, final=True):
    """Every price move for one day. final=False leaves out the week's result, which is only known at Sunday's close."""
    moves = []
    ev = {e["kind"]: e for e in db.all("SELECT * FROM events WHERE client_id=? AND date=?", c["id"], str(d))}
    mon, vol = monday(d), 0
    if "workout" in ev and ev["workout"]["minutes"] >= C.MIN_WORKOUT_MINUTES:
        vol = ev["workout"]["minutes"]
        if len(workouts(db, c["id"], mon, d + timedelta(days=1))) <= c["per_week"] + C.EXTRA_WORKOUTS_COUNTED:
            moves.append(("Workout done", C.MOVE_WORKOUT))
        else:
            moves.append(("Extra workout, past the weekly limit", 0.0))
    if "checkin" in ev:
        moves.append(("Check-in", C.MOVE_CHECKIN))
    if "best" in ev:
        moves.append(("Personal best", C.MOVE_BEST))
    if d.weekday() == 6 and final:
        target, done = week_target(db, c, mon), len(workouts(db, c["id"], mon, d + timedelta(days=1)))
        if target and done >= target:
            moves.append(("Hit the week's plan", C.MOVE_WEEK_HIT))
        elif done < target:
            moves.append((f"Missed {target - done} planned", C.MOVE_MISSED * (target - done)))
    if paused_on(db, c["id"], d):
        moves = [m for m in moves if m[1] > 0] or [("Trading paused", 0.0)]
    return moves, vol


def close_client(db, c, d):
    if db.one("SELECT 1 FROM prices WHERE client_id=? AND date=?", c["id"], str(d)):
        return
    prev = db.one("SELECT close FROM prices WHERE client_id=? AND date<? ORDER BY date DESC LIMIT 1", c["id"], str(d))
    price = prev["close"] if prev else C.START_PRICE
    moves, vol = day_moves(db, c, d)
    price = max(1.0, price * (1 + sum(m[1] for m in moves) / 100))
    db.run("INSERT INTO prices VALUES(?,?,?,?,?)", c["id"], str(d), round(price, 4), vol, json.dumps(moves))


def close_market(db, d):
    for c in db.all("SELECT * FROM clients WHERE status IN ('active','held') AND start_date<=?", str(d)):
        close_client(db, c, d)


def close_through(db, d):
    """Close every day not yet closed, so a missed run repairs itself."""
    first = db.one("SELECT MIN(start_date) s FROM clients WHERE start_date IS NOT NULL")["s"]
    if not first:
        return
    last = db.setting("last_close")
    day = D(last) + timedelta(days=1) if last else D(first)
    while day <= d:
        close_market(db, day)
        db.set("last_close", str(day))
        day += timedelta(days=1)


def term(db, c, today):
    """Current 12-week term. Paused days push the end date out."""
    start = D(c["start_date"])
    while True:
        end, day, live = start, start, 0
        while live < C.TERM_DAYS:
            live += not paused_on(db, c["id"], day)
            day += timedelta(days=1)
        end = day
        if today < end:
            return start, end
        start = end


def dividend(db, c, a, b, today):
    need = math.ceil(C.ATTENDANCE_NEEDED * c["per_week"] * 12 - 1e-9)
    done, day = 0, monday(a)
    while day < b:
        done += min(len(workouts(db, c["id"], max(a, day), min(b, day + timedelta(days=7)))), c["per_week"] + C.EXTRA_WORKOUTS_COUNTED)
        day += timedelta(days=7)
    paid = db.one("SELECT COALESCE(SUM(amount),0) s FROM payments WHERE client_id=? AND date>=? AND date<?", c["id"], str(a), str(b))["s"]
    full = 3 * C.PLANS[c["plan"]][0]
    left = (max(0, (b - max(today, a)).days)) / 7 * c["per_week"]
    return {"term_start": str(a), "term_end": str(b), "sessions_counted": done, "sessions_needed_in_total": need, "sessions_remaining": max(0, need - done),
            "next_term_starts": str(b),
            "earned": done >= need, "still_reachable": done + left + 1 >= need,
            "cash_if_earned": round((paid if today >= b else full) * C.DIVIDEND_CASH, 2),
            "credit_if_earned": round((paid if today >= b else full) * C.DIVIDEND_CREDIT, 2)}


def statement(db, c, today):
    hist = db.all("SELECT * FROM prices WHERE client_id=? AND date<=? ORDER BY date DESC LIMIT 8", c["id"], str(today))
    if not hist:
        return {"ticker": c["ticker"], "price": C.START_PRICE, "note": "Listed. The first close is tonight."}
    now, week_ago = hist[0]["close"], hist[-1]["close"] if len(hist) == 8 else C.START_PRICE
    hi = db.one("SELECT MAX(close) h, MIN(close) l FROM prices WHERE client_id=?", c["id"])
    mon = monday(today)
    return {"ticker": c["ticker"], "sector": f'{c["sector"]} ({C.SECTORS[c["sector"]]})', "price": round(now, 2),
            "week_change_percent": round((now / week_ago - 1) * 100, 1), "since_listing_percent": round(now - C.START_PRICE, 1),
            "high": round(hi["h"], 2), "low": round(hi["l"], 2),
            "this_week": {"done": len(workouts(db, c["id"], mon, today + timedelta(days=1))), "planned": week_target(db, c, mon)},
            "minutes_last_7_days": sum(h["volume"] for h in hist[:7]),
            "last_7_days": [{"date": h["date"], "price": round(h["close"], 2), "why": [m[0] for m in json.loads(h["reasons"])]} for h in hist[:7]],
            "dividend": dividend(db, c, *term(db, c, today), today)}


def progress(db, c, today):
    """What a member has done, for the member and the agents. No price."""
    mon, week = monday(today), workouts(db, c["id"], today - timedelta(days=6), today + timedelta(days=1))
    mins = {r["date"]: r["minutes"] for r in db.all("SELECT date,minutes FROM events WHERE client_id=? AND kind='workout'", c["id"])}
    return {"town_name": c["ticker"].title(), "goal_area": C.SECTORS[c["sector"]], "this_week": {"workouts_done": len(workouts(db, c["id"], mon, today + timedelta(days=1))), "planned": week_target(db, c, mon)},
            "last_7_days": [{"date": d, "minutes": mins[d]} for d in week], "minutes_last_7_days": sum(mins[d] for d in week), "show_up_reward": dividend(db, c, *term(db, c, today), today)}


def board(db, today):
    """Public market board. Small sectors stay hidden so nobody can be picked out."""
    out, everyone = [], db.all("SELECT * FROM clients WHERE status IN ('active','held')")
    for code, name in C.SECTORS.items():
        cs = [c for c in everyone if c["sector"] == code]  # the goal area is encrypted, so it can't be looked up in SQL
        row = {"sector": code, "name": name}
        if len(cs) < C.MIN_SECTOR_FOR_PUBLIC_DATA:
            out.append({**row, "investors": f"Fewer than {C.MIN_SECTOR_FOR_PUBLIC_DATA}"})
            continue
        now = [statement(db, c, today) for c in cs]
        out.append({**row, "investors": len(cs), "index": round(sum(s["price"] for s in now) / len(cs) * 10, 1),
                    "week_change_percent": round(sum(s.get("week_change_percent", 0) for s in now) / len(cs), 1),
                    "workouts_last_7_days": sum(len(workouts(db, c["id"], today - timedelta(days=6), today + timedelta(days=1))) for c in cs)})
    return out


def shareholders(db, sector, today):
    """Other people in a sector: only those who opted in, and never body or health data."""
    return [{"ticker": c["ticker"], "price": s["price"], "week_change_percent": s.get("week_change_percent", 0)}
            for c in db.all("SELECT * FROM clients WHERE public=1 AND status='active' ORDER BY ticker") if c["sector"] == sector
            for s in [statement(db, c, today)]]


def at_risk(db, today):
    out = []
    for c in db.all("SELECT * FROM clients WHERE status='active'"):
        if paused_on(db, c["id"], today):
            continue
        last = db.one("SELECT MAX(date) d FROM events WHERE client_id=? AND kind='workout'", c["id"])["d"] or c["start_date"]
        if db.one("SELECT 1 FROM escalations WHERE client_id=? AND status='open'", c["id"]):
            continue  # a person is already on it, so no automatic nudges
        start, end = term(db, c, today)
        gap, dv = (today - D(last)).days, dividend(db, c, start, end, today)
        why = [f"{gap} days since last workout"] if gap >= 7 else []
        # a lost dividend alone is worth one message per term, not a weekly reminder
        told = db.one("SELECT 1 FROM messages WHERE client_id=? AND sender='watch' AND date>=?", c["id"], str(start))
        if not dv["still_reachable"] and (why or (not told and (end - today).days > 7)):
            why.append("This term's reward is out of reach")
        if why:
            n = db.one("SELECT COUNT(*) n FROM messages WHERE client_id=? AND sender='watch' AND date>?", c["id"], str(today - timedelta(days=7)))["n"]
            out.append({"ticker": c["ticker"], "name": c["name"], "why": why, "days_since_last_workout": gap, "next_term_starts": str(end), "nudges_left_this_week": max(0, C.MAX_NUDGES_PER_WEEK - n)})
    return out


def pnl(db, today, days=28):
    """Owner's view: what the business keeps and what clients get back."""
    a, b = str(today - timedelta(days=days - 1)), str(today)
    per = []
    for c in db.all("SELECT * FROM clients WHERE start_date IS NOT NULL"):
        amounts = [p["amount"] for p in db.all("SELECT amount FROM payments WHERE client_id=? AND date BETWEEN ? AND ?", c["id"], a, b)]
        pays, rev = [x for x in amounts if x > 0], sum(amounts)  # refunds are negative
        ai = db.one("SELECT COALESCE(SUM(cost),0) s FROM usage WHERE client_id=? AND date BETWEEN ? AND ?", c["id"], a, b)["s"]
        fees = sum(p * C.CARD_PERCENT + C.CARD_FIXED for p in pays)
        human = C.PLANS[c["plan"]][1] * C.COACH_HOURLY * len(pays)
        div = max(0, rev) * C.DIVIDEND_CASH
        per.append({"ticker": c["ticker"], "sector": c["sector"], "paid": rev, "card_fees": fees, "coach_time": human, "ai_cost": ai,
                    "dividend_reserve": div, "left_before_fixed_costs": rev - fees - human - ai - div})
    keys = ("paid", "card_fees", "coach_time", "ai_cost", "dividend_reserve", "left_before_fixed_costs")
    tot = {k: sum(p[k] for p in per) for k in keys}
    other_ai = db.one("SELECT COALESCE(SUM(cost),0) s FROM usage WHERE client_id IS NULL AND date BETWEEN ? AND ?", a, b)["s"]
    fixed = C.FIXED_COSTS_PER_4_WEEKS * days / 28
    sectors = {}
    for p in per:
        sectors[p["sector"]] = sectors.get(p["sector"], 0) + p["left_before_fixed_costs"]
    r = lambda d: {k: round(v, 2) if isinstance(v, float) else v for k, v in d.items()}
    return {"period": f"4 weeks, {a} to {b}", "currency": "US dollars", "totals": r(tot), "shared_ai_cost": round(other_ai, 2), "fixed_costs": fixed,
            "profit_after_everything": round(tot["left_before_fixed_costs"] - other_ai - fixed, 2),
            "clients_receive_at_most_in_cash": round(tot["dividend_reserve"], 2), "or_at_most_in_credit": round(tot["paid"] * C.DIVIDEND_CREDIT, 2),
            "left_by_sector_before_fixed_costs": r(sectors), "by_client": [r(p) for p in per],
            "note": "Coach time and fixed costs are estimates from config.py. AI cost is measured. The dividend reserve assumes everyone earns it. Taxes and marketing are not included."}


def due_dividends(db, today):
    """Terms finished and earned but not yet with the owner. Someone who has left still gets what they earned while they were here."""
    out, now = [], today
    for c in db.all("SELECT * FROM clients WHERE status IN ('active','held') OR (status='cancelled' AND start_date IS NOT NULL AND ends_on IS NOT NULL)"):
        today = min(now, D(c["ends_on"])) if c["status"] == "cancelled" else now
        start, _ = term(db, c, today)
        if start == D(c["start_date"]):
            continue
        # walk back to the term that just finished
        probe = start - timedelta(days=1)
        a, b = term(db, c, probe)
        dv = dividend(db, c, a, b, today)
        if dv["earned"] and dv["cash_if_earned"] and not any(dv["term_end"] in a["payload"] for a in db.all("SELECT payload FROM approvals WHERE client_id=? AND kind='dividend'", c["id"])):
            out.append({"ticker": c["ticker"], **dv})
    return out
