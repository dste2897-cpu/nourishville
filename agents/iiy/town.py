"""The town: rooms, timers, coins, clothes and the shared pool. Plain rules, no AI. The server keeps the clock, so the page can't invent minutes."""
import json, time
from datetime import timedelta
from . import config as C, engine as E, safety

SPEED = 1  # the demo server raises this so a minute passes in a second


def coins(db, cid):
    return db.one("SELECT COALESCE(SUM(amount),0) s FROM coins WHERE client_id=?", cid)["s"]


def give(db, cid, day, kind, amount, ref):
    """Each ref pays once, however often it is asked for. Returns True the first time."""
    return db.change("INSERT OR IGNORE INTO coins(client_id,date,kind,amount,ref) VALUES(?,?,?,?,?)", cid, str(day), kind, amount, ref) == 1


def credit(db, cid, day, minutes, ref):
    """Coins for minutes moved, up to the daily cap, and the same minutes towards the pool."""
    had = db.one("SELECT COALESCE(SUM(amount),0) s FROM coins WHERE client_id=? AND date=? AND kind='move'", cid, str(day))["s"]
    n = max(0, min(C.COIN_MINUTES_PER_DAY - had, minutes))
    if not give(db, cid, day, "move", n, ref):
        return 0
    db.run("INSERT INTO settings VALUES('pool',?) ON CONFLICT(key) DO UPDATE SET value=CAST(value AS INTEGER)+excluded.value", minutes)
    return n


# ---------- timers
def elapsed(s, now):
    return max(0, min(s["minutes"] * 60, ((s["paused"] or now) - s["started"] - s["away"]) * SPEED))


def sitting(db, cid):
    return db.one("SELECT * FROM sits WHERE client_id=? AND ended IS NULL", cid)


def over(s, now):
    return elapsed(s, now) >= s["minutes"] * 60 or bool(s["paused"] and now - s["paused"] > C.LONGEST_BREAK_MINUTES * 60)


def finish(db, cid, today, now=None):
    now, s = now or time.time(), sitting(db, cid)
    if not s:
        raise ValueError("There is no session running.")
    m = int((elapsed(s, now) + 2 * SPEED) // 60)  # two seconds of grace for a slow connection
    m = min(m, s["minutes"])
    with db.all_or_nothing():
        return _close(db, cid, s, m, now)


def _close(db, cid, s, m, now):
    if not db.change("UPDATE sits SET ended=?,done=? WHERE id=? AND ended IS NULL", now, m, s["id"]):
        raise ValueError("That session has already ended.")
    if m:
        db.run("INSERT INTO events(client_id,date,kind,minutes,detail) VALUES(?,?,'workout',?,seal(?)) ON CONFLICT(client_id,date,kind) DO UPDATE SET minutes=MIN(240,minutes+excluded.minutes)",
               cid, s["date"], m, C.ROOMS[s["room"]])
    return {"m": m, "c": credit(db, cid, s["date"], m, f"sit:{s['id']}") if m else 0, "full": m >= s["minutes"]}


def settle(db, cid, today, now=None):
    """Close a session that ran out while nobody was looking, or whose member was put on hold."""
    now, s = now or time.time(), sitting(db, cid)
    if s and (over(s, now) or db.client(cid)["status"] != "active"):
        try:
            return finish(db, cid, today, now)
        except ValueError:  # another tab closed it first
            pass


def can_train(db, cid, today):
    c = db.client(cid)
    if c["status"] == "held":
        raise ValueError("Training is on hold until a person clears it.")
    if c["status"] != "active":
        raise ValueError("Your membership has ended.")


def sit(db, cid, room, spot, goal, minutes, today, now=None):
    now = now or time.time()
    settle(db, cid, today, now)
    can_train(db, cid, today)
    if room not in C.ROOMS or spot not in (0, 1) or minutes not in C.SESSION_LENGTHS:
        raise ValueError("Pick a room, a spot and a length from the list.")
    if sitting(db, cid):
        raise ValueError("You already have a session running. Finish that one first.")
    db.run("INSERT INTO sits(client_id,date,room,spot,goal,minutes,started) VALUES(?,?,?,?,seal(?),?,?)", cid, str(today), room, spot, goal.strip()[:40], minutes, now)


def hold_timer(db, cid, on, today, now=None):
    now = now or time.time()
    s = None if settle(db, cid, today, now) else sitting(db, cid)
    if not s:
        raise ValueError("That session has already ended.")
    if on and not s["paused"]:
        db.run("UPDATE sits SET paused=? WHERE id=?", now, s["id"])
    elif not on and s["paused"]:
        db.run("UPDATE sits SET away=away+?,paused=NULL WHERE id=?", now - s["paused"], s["id"])


def unwell(db, cid, kind, today, now=None):
    """'I don't feel right'. The minutes so far count, training stops and a person is told."""
    if kind not in ("urgent", "sore"):
        raise ValueError("Unknown choice")
    # the alert comes first: nothing about the timer or the coins may get in its way
    if kind == "urgent":
        db.escalate(cid, str(today), "urgent", "[town] Pressed 'chest pain, trouble breathing or faint' during a session. Training is on hold.")
        db.hold(cid, str(today))
        text = safety.answer(db, "emergency")
    else:
        db.escalate(cid, str(today), "normal", "[town] Stopped a session because of a pain or twinge.")
        text = "You stopped because something hurt, which was the right call. It's on our team's list and a person will follow up, but don't wait for us. Rest it for now. If it's severe, swollen or getting worse, see a doctor today."
    db.run("INSERT INTO messages(client_id,date,sender,text) VALUES(?,?,'safety',seal(?))", cid, str(today), text)
    try:
        return finish(db, cid, today, now) if sitting(db, cid) else None
    except ValueError:  # it closed by itself a moment ago
        return None


# ---------- rest, habits and shopping
def rest_left(db, cid, today):
    return max(0, C.REST_DAYS_PER_WEEK - db.one("SELECT COUNT(*) n FROM coins WHERE client_id=? AND kind='rest' AND date>=?", cid, str(E.monday(today)))["n"])


def rest(db, cid, today):
    if db.one("SELECT 1 FROM coins WHERE client_id=? AND kind='rest' AND date=?", cid, str(today)):
        raise ValueError("You're already resting today.")
    if E.workouts(db, cid, today, today + timedelta(days=1)):
        raise ValueError("You've worked out today, so take your rest day tomorrow.")
    if not rest_left(db, cid, today):
        raise ValueError("You've had this week's paid rest days. You can still rest, of course.")
    give(db, cid, today, "rest", C.REST_COINS, f"rest:{cid}:{today}")


def habit(db, cid, kind, today):
    if kind not in C.HABITS:
        raise ValueError("Unknown habit")
    if not give(db, cid, today, "habit:" + kind, C.HABIT_COINS, f"habit:{cid}:{today}:{kind}"):
        raise ValueError("That one is done for today.")


def look(db, cid):
    r = db.one("SELECT look FROM looks WHERE client_id=?", cid)
    return {**C.FIRST_LOOK, **(json.loads(r["look"]) if r else {})}


def wear(db, cid, change):
    """Change hair, colours or clothes. Only things on the list, and only clothes they own."""
    now = look(db, cid)
    for k, v in change.items():
        if k in C.LOOKS and v in C.LOOKS[k]:
            now[k] = v
        elif k in ("shirt", "hat", "extra") and (v is None or (C.SHOP.get(v, ("",))[0] == k and v in owned(db, cid))):
            now[k] = v
        else:
            raise ValueError("That isn't in your closet.")
    db.run("INSERT INTO looks VALUES(?,?) ON CONFLICT(client_id) DO UPDATE SET look=excluded.look", cid, json.dumps(now))


def owned(db, cid):
    return [r["kind"][4:] for r in db.all("SELECT kind FROM coins WHERE client_id=? AND kind LIKE 'buy:%' ORDER BY id", cid)]


def buy(db, cid, item, today):
    if item not in C.SHOP:
        raise ValueError("That isn't for sale.")
    slot, price = C.SHOP[item]
    # one statement, so two taps at once can't spend the same coins
    n = db.change("INSERT OR IGNORE INTO coins(client_id,date,kind,amount,ref) SELECT ?,?,?,?,? WHERE (SELECT COALESCE(SUM(amount),0) FROM coins WHERE client_id=?)>=?",
                  cid, str(today), "buy:" + item, -price, f"buy:{cid}:{item}", cid, price)
    if not n:
        raise ValueError("You already have that." if item in owned(db, cid) else "Not enough coins yet.")
    if slot != "home":
        wear(db, cid, {slot: item})


# ---------- what the page sees
def rooms(db, cid, now=None):
    """Who is where. Only people who chose to be seen are named, by town name and look: never goals, real names or health."""
    now, out = now or time.time(), {r: {"n": 0, "people": []} for r in C.ROOMS}
    for s in db.all("SELECT s.*,c.ticker,c.public FROM sits s JOIN clients c ON c.id=s.client_id WHERE s.ended IS NULL AND c.status='active' AND s.client_id IS NOT ? ORDER BY s.id", cid):
        if over(s, now):
            continue
        out[s["room"]]["n"] += 1
        if s["public"]:
            out[s["room"]]["people"].append({"name": s["ticker"].title(), "look": look(db, s["client_id"]), "left": round(s["minutes"] - elapsed(s, now) / 60), "paused": bool(s["paused"]),
                                             "waving": bool(s["waved"] and now - s["waved"] < 9)})
    return out


def wave(db, cid):
    db.run("UPDATE sits SET waved=? WHERE client_id=? AND ended IS NULL", time.time(), cid)


def mine(db, cid, today, now=None):
    now = now or time.time()
    settle(db, cid, today, now)
    s, c = sitting(db, cid), db.client(cid)
    z = db.one("SELECT s.*,COALESCE((SELECT amount FROM coins WHERE ref='sit:'||s.id),0) got FROM sits s WHERE client_id=? AND ended IS NOT NULL ORDER BY id DESC LIMIT 1", cid)
    today_kinds = [r["kind"] for r in db.all("SELECT kind FROM coins WHERE client_id=? AND date=?", cid, str(today))]
    return {"coins": coins(db, cid), "moved_today": db.one("SELECT COALESCE(SUM(amount),0) s FROM coins WHERE client_id=? AND date=? AND kind='move'", cid, str(today))["s"],
            "look": look(db, cid), "owned": owned(db, cid), "rested": "rest" in today_kinds, "rest_left": rest_left(db, cid, today),
            "habits": [k[6:] for k in today_kinds if k.startswith("habit:")], "visible": bool(c["public"]),
            "sit": {"room": s["room"], "spot": s["spot"], "goal": s["goal"], "minutes": s["minutes"], "left": round(s["minutes"] * 60 - elapsed(s, now), 1), "paused": bool(s["paused"]), "speed": SPEED} if s else None,
            "last": {"id": z["id"], "m": z["done"], "c": z["got"], "full": z["done"] >= z["minutes"]} if z else None}


def pool(db):
    return {"built": min(C.POOL_MINUTES, int(db.setting("pool", 0))), "goal": C.POOL_MINUTES}


def shop():
    return {"items": {k: p for k, (_, p) in C.SHOP.items()}, "cap": C.COIN_MINUTES_PER_DAY, "rest": C.REST_COINS, "habit": C.HABIT_COINS, "lengths": list(C.SESSION_LENGTHS)}
