"""What each screen is allowed to see. The member view never contains the owner's data, another member's real name or what they wrote."""
import json
from datetime import timedelta
from . import config as C, engine as E, tools, town
from .tools import Ctx


def base(db, today):
    from . import notify, payments
    return {"payments_on": payments.connected(), "today": str(today), "plans": tools.plans(Ctx(db, "coach", today)), "mail_on": notify.mail_on(), "rules": town.shop()}


def talk(db, cid):
    return [{"id": m["id"], "from": m["sender"], "text": m["text"], "date": m["date"]} for m in db.all("SELECT * FROM (SELECT * FROM messages WHERE client_id=? ORDER BY id DESC LIMIT 60) ORDER BY id", cid)]


def member(db, cid, today):
    c, common = db.client(cid), {**base(db, today), "pool": town.pool(db), "rooms": town.rooms(db, cid)}
    if not c["start_date"]:
        for r in common["rooms"].values():
            r["people"] = []  # only members see other members
        return {**common, "lead": {"status": c["status"], "plan": c["plan"], "town_name": (c["ticker"] or "").title(), "msgs": talk(db, cid)}}
    bill = db.one("SELECT state,customer FROM billing WHERE client_id=?", cid) or {"state": "", "customer": None}
    due = db.one("SELECT payload,status FROM approvals WHERE client_id=? AND kind='dividend' ORDER BY id DESC LIMIT 1", cid)
    plan = db.one("SELECT plan FROM training_plans WHERE client_id=? ORDER BY id DESC LIMIT 1", cid)
    pause = next((str(E.D(p["start"]) + timedelta(days=p["days"])) for p in db.all("SELECT * FROM pauses WHERE client_id=? AND kind='member' ORDER BY id DESC", cid)
                  if E.D(p["start"]) <= today < E.D(p["start"]) + timedelta(days=p["days"])), None)
    here = town.mine(db, cid, today)  # first, because it may close a session that ran out
    common["pool"] = town.pool(db)
    p = E.progress(db, c, today)
    return {**common, "me": {**here, "name": c["name"], "town_name": p["town_name"], "week": {"done": p["this_week"]["workouts_done"], "planned": p["this_week"]["planned"]}, "reward": p["show_up_reward"],
                             "last_reward": {**json.loads(due["payload"]), "status": due["status"]} if due else None, "plan": c["plan"], "plan_name": C.PLAN_NAMES[c["plan"]], "price_4w": C.PLANS[c["plan"]][0],
                             "status": c["status"], "start": c["start_date"], "ends_on": c["ends_on"], "paused_until": pause, "days_in": (today - E.D(c["start_date"])).days, "per_week": c["per_week"],
                             "billing": bill["state"], "can_manage_card": bool(bill["customer"]),
                             "payments": [{"date": x["date"], "amount": x["amount"]} for x in db.all("SELECT date,amount FROM payments WHERE client_id=? ORDER BY date DESC, id DESC LIMIT 24", cid)],
                             "training": json.loads(plan["plan"]) if plan else None, "msgs": talk(db, cid)}}


def owner(db, today):
    from . import notify
    dues = {b['client_id'] for b in db.all("SELECT client_id FROM billing WHERE state='past_due'")}
    esc = db.all("SELECT e.id,e.date,e.severity,e.reason,c.ticker,c.name,c.id cid FROM escalations e LEFT JOIN clients c ON c.id=e.client_id WHERE e.status='open' ORDER BY e.severity='urgent' DESC, e.id")
    app = db.all("SELECT a.id,a.date,a.kind,a.payload,c.ticker,c.name,c.id cid FROM approvals a LEFT JOIN clients c ON c.id=a.client_id WHERE a.status='waiting' ORDER BY a.id")
    people = []
    # members, and anyone not yet a member who has written lately or is waiting on a person
    for c in db.all("""SELECT * FROM clients WHERE start_date IS NOT NULL OR id IN (SELECT client_id FROM messages WHERE date>=?) OR id IN (SELECT client_id FROM escalations WHERE status='open')
                       OR id IN (SELECT client_id FROM approvals WHERE status='waiting') ORDER BY start_date IS NULL, ticker""", str(today - timedelta(days=14))):
        w = E.progress(db, c, today)["this_week"] if c["start_date"] else None
        people.append({"id": c["id"], "ticker": c["ticker"], "name": c["name"] or "New person", "joined": bool(w), "sector": c["sector"], "plan": c["plan"], "status": c["status"], "week": f"{w['workouts_done']} of {w['planned']}" if w else "", "past_due": c["id"] in dues, "human": db.setting(f"human:{c['id']}") == "1",
                       "msgs": [{"from": m["sender"], "text": m["text"], "date": m["date"]} for m in db.all("SELECT * FROM messages WHERE client_id=? ORDER BY id DESC LIMIT 60", c["id"])][::-1]})
    brief = db.one("SELECT date,text FROM reports WHERE agent='manager' ORDER BY id DESC LIMIT 1")
    return {"goal_areas": C.SECTORS, "alerts": esc, "approvals": [{**a, "payload": json.loads(a["payload"])} for a in app], "at_risk": E.at_risk(db, today), "members": people,
            "pnl": E.pnl(db, today), "brief": brief, "alerting": notify.status(db), "agents_off": db.setting("agents_off") == "1",
            "costs": {"card_percent": C.CARD_PERCENT, "card_fixed": C.CARD_FIXED, "coach_hourly": C.COACH_HOURLY, "fixed": C.FIXED_COSTS_PER_4_WEEKS, "cash": C.DIVIDEND_CASH,
                      "plans": {k: {"price": p, "hours": h} for k, (p, h, _) in C.PLANS.items()}}}
