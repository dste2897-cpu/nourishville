"""What each screen of the app is allowed to see. The member view never contains the owner's data or another member's name."""
import json, math
from datetime import timedelta
from . import config as C, engine as E, tools
from .tools import Ctx


def market(db, today):
    board = E.board(db, today)
    for row in board:
        row["hist"], row["people"] = [], []
        if "index" in row:
            row["hist"] = [round(r["i"] * 10, 1) for r in db.all(
                "SELECT AVG(p.close) i FROM prices p JOIN clients c ON c.id=p.client_id WHERE c.sector=? AND c.status IN ('active','held') AND p.date<=? AND p.date>=? GROUP BY p.date ORDER BY p.date",
                row["sector"], str(today), str(today - timedelta(days=28)))]
            row["people"] = E.shareholders(db, row["sector"], today)
    return board


def tour():
    """The numbers the How it works tour uses, straight from the rules."""
    price = C.PLANS["listed"][0]
    return {"start": C.START_PRICE, "workout": C.MOVE_WORKOUT, "week_hit": C.MOVE_WEEK_HIT, "missed": C.MOVE_MISSED, "extra": C.EXTRA_WORKOUTS_COUNTED, "price": price, "cash": C.DIVIDEND_CASH, "credit": C.DIVIDEND_CREDIT,
            "planned": 36, "needed": math.ceil(C.ATTENDANCE_NEEDED * 36 - 1e-9), "pause_days": C.MAX_PAUSE_DAYS, "card_fee": round(price * C.CARD_PERCENT + C.CARD_FIXED, 2), "min_sector": C.MIN_SECTOR_FOR_PUBLIC_DATA}

def base(db, today):
    from . import notify, payments
    return {"payments_on": payments.connected(), "today": str(today), "rules": {"workout": C.MOVE_WORKOUT, "checkin": C.MOVE_CHECKIN, "best": C.MOVE_BEST, "week_hit": C.MOVE_WEEK_HIT, "missed": C.MOVE_MISSED,
                                           "extra": C.EXTRA_WORKOUTS_COUNTED, "min_minutes": C.MIN_WORKOUT_MINUTES, "min_sector": C.MIN_SECTOR_FOR_PUBLIC_DATA},
            "plans": tools.plans(Ctx(db, "coach", today)), "board": market(db, today), "mail_on": notify.mail_on(), "tour": tour()}


def member(db, cid, today):
    c, common = db.client(cid), base(db, today)
    bill = db.one("SELECT state,customer FROM billing WHERE client_id=?", cid) or {"state": "", "customer": None}
    msgs = [{"from": m["sender"], "text": m["text"], "date": m["date"]} for m in db.all("SELECT * FROM messages WHERE client_id=? ORDER BY id", cid)][-60:]
    if not c["start_date"]:
        for row in common["board"]:
            row["people"] = []  # only members see other members
        return {**common, "lead": {"status": c["status"], "plan": c["plan"], "ticker": c["ticker"], "name": c["name"], "msgs": msgs}}
    hist = db.all("SELECT * FROM prices WHERE client_id=? AND date<=? ORDER BY date", cid, str(today))
    price = hist[-1]["close"] if hist else C.START_PRICE
    closed = bool(hist and hist[-1]["date"] == str(today))
    moves, _ = ([], 0) if closed else E.day_moves(db, c, today, final=False)
    mon = E.monday(today)
    did = E.workouts(db, cid, mon, today + timedelta(days=1))
    due = db.one("SELECT payload,status FROM approvals WHERE client_id=? AND kind='dividend' ORDER BY id DESC LIMIT 1", cid)
    plan = db.one("SELECT plan FROM training_plans WHERE client_id=? ORDER BY id DESC LIMIT 1", cid)
    pause = next((str(E.D(p["start"]) + timedelta(days=p["days"])) for p in db.all("SELECT * FROM pauses WHERE client_id=? ORDER BY id DESC", cid)
                  if E.D(p["start"]) <= today < E.D(p["start"]) + timedelta(days=p["days"])), None)
    posts = db.all("SELECT p.sector,p.text,p.status,p.client_id,c.ticker,c.public FROM posts p JOIN clients c ON c.id=p.client_id WHERE p.status='approved' OR p.client_id=? ORDER BY p.id DESC LIMIT 40", cid)
    return {**common,
            "posts": [{"sector": p["sector"], "text": p["text"], "status": p["status"], "ticker": p["ticker"] if p["public"] or p["client_id"] == cid else "Member"} for p in posts],
            "me": {"ticker": c["ticker"], "name": c["name"], "sector": c["sector"], "sector_name": C.SECTORS[c["sector"]], "plan": c["plan"], "price_4w": C.PLANS[c["plan"]][0],
                   "per_week": c["per_week"], "equipment": c["equipment"], "goal": c["goal"], "billing": bill["state"], "can_manage_card": bool(bill["customer"]),
                   "payments": [{"date": p["date"], "amount": p["amount"]} for p in db.all("SELECT date,amount FROM payments WHERE client_id=? ORDER BY date DESC, id DESC LIMIT 24", cid)], "public": bool(c["public"]), "status": c["status"], "start": c["start_date"], "ends_on": c["ends_on"],
                   "paused_until": pause, "days_in": (today - E.D(c["start_date"])).days,
                   "hist": [[h["date"], round(h["close"], 2), h["volume"], json.loads(h["reasons"])] for h in hist] or [[c["start_date"], C.START_PRICE, 0, [["Listed", 0]]]],
                   "today": {"closed": closed, "moves": moves, "projected": round(price * (1 + sum(m[1] for m in moves) / 100), 2),
                             "logged": [e["kind"] for e in db.all("SELECT kind FROM events WHERE client_id=? AND date=?", cid, str(today))]},
                   "week": {"planned": E.week_target(db, c, mon), "days": [str(mon + timedelta(days=i)) in did for i in range(7)]},
                   "dividend": E.dividend(db, c, *E.term(db, c, today), today),
                   "last_dividend": {**json.loads(due["payload"]), "status": due["status"]} if due else None,
                   "training": json.loads(plan["plan"]) if plan else None, "msgs": msgs}}


def owner(db, today):
    from . import notify
    dues = {b['client_id'] for b in db.all("SELECT client_id FROM billing WHERE state='past_due'")}
    esc = db.all("SELECT e.id,e.date,e.severity,e.reason,c.ticker,c.name,c.id cid FROM escalations e LEFT JOIN clients c ON c.id=e.client_id WHERE e.status='open' ORDER BY e.severity='urgent' DESC, e.id")
    app = db.all("SELECT a.id,a.date,a.kind,a.payload,c.ticker,c.name,c.id cid FROM approvals a LEFT JOIN clients c ON c.id=a.client_id WHERE a.status='waiting' ORDER BY a.id")
    people = []
    for c in db.all("SELECT * FROM clients WHERE start_date IS NOT NULL ORDER BY ticker"):
        s = E.statement(db, c, today)
        people.append({"id": c["id"], "ticker": c["ticker"], "name": c["name"], "sector": c["sector"], "plan": c["plan"], "status": c["status"], "price": s["price"],
                       "week": s.get("week_change_percent", 0), "past_due": c["id"] in dues, "human": db.setting(f"human:{c['id']}") == "1",
                       "msgs": [{"from": m["sender"], "text": m["text"], "date": m["date"]} for m in db.all("SELECT * FROM messages WHERE client_id=? ORDER BY id", c["id"])][-60:]})
    brief = db.one("SELECT date,text FROM reports WHERE agent='manager' ORDER BY id DESC LIMIT 1")
    return {"alerts": esc, "approvals": [{**a, "payload": json.loads(a["payload"])} for a in app], "at_risk": E.at_risk(db, today), "members": people,
            "pnl": E.pnl(db, today), "brief": brief, "alerting": notify.status(db), "agents_off": db.setting("agents_off") == "1",
            "costs": {"card_percent": C.CARD_PERCENT, "card_fixed": C.CARD_FIXED, "coach_hourly": C.COACH_HOURLY, "fixed": C.FIXED_COSTS_PER_4_WEEKS, "cash": C.DIVIDEND_CASH,
                      "plans": {k: {"price": p, "hours": h} for k, (p, h, _) in C.PLANS.items()}}}
