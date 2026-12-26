"""The owner's decisions. No agent can call these."""
import json
from datetime import date
from . import config as C


def activate(db, cid, today, amount=None, ref=None):
    """First payment received: open the listing."""
    c = db.client(cid)
    if c["status"] != "awaiting_payment":
        raise ValueError(f"Client is '{c['status']}', not awaiting payment")
    db.run("INSERT INTO payments(client_id,date,amount,ref) VALUES(?,?,?,?)", cid, str(today), C.PLANS[c["plan"]][0] if amount is None else amount, ref)
    db.run("UPDATE clients SET status='active', start_date=? WHERE id=?", str(today), cid)


def tell(db, cid, today, text):
    db.run("INSERT INTO messages(client_id,date,sender,text) VALUES(?,?,'system',seal(?))", cid, str(today), text)


def decide(db, approval_id, yes, today=None, how="cash"):
    """Carry out one decision. Approving a refund or dividend moves real money when Stripe is connected."""
    from . import payments
    today = today or date.today()
    # claim it first, so a double click can never pay twice
    if db.con.execute("UPDATE approvals SET status='working' WHERE id=? AND status='waiting'", (approval_id,)).rowcount != 1:
        db.con.rollback()
        raise ValueError("Nothing waiting with that number")
    db.con.commit()
    a = db.one("SELECT * FROM approvals WHERE id=?", approval_id)
    cid, kind, p = a["client_id"], a["kind"], json.loads(a["payload"])
    msg = "Approved." if yes else "Declined."
    try:
        if yes and kind == "refund":
            msg = payments.refund_last(db, cid, approval_id, today, end_now=p["days_since_joining"] <= 14)
        elif yes and kind == "dividend":
            msg = payments.pay_dividend(db, cid, approval_id, p, how, today)
        elif yes and kind == "cancel":
            msg = "Noted. Stop the recurring payment in your payment account: this one is not connected here."
        elif kind == "health_review":
            db.run("UPDATE clients SET status=? WHERE id=?", "awaiting_payment" if yes else "cancelled", cid)
            tell(db, cid, today, "A person has reviewed your health answers and you're cleared to start. Payment is the last step." if yes else
                 "A person has reviewed your health answers and we can't take you on right now. Nothing was charged. Please check with your doctor about exercise that suits you.")
        elif kind == "refund":
            tell(db, cid, today, "A person has looked at your refund request and couldn't approve it. Reply here if you'd like to talk it through.")
    except Exception:
        db.run("UPDATE approvals SET status='waiting' WHERE id=?", approval_id)
        raise
    db.run("UPDATE approvals SET status=? WHERE id=?", "approved" if yes else "declined", approval_id)
    return msg


def reply(db, cid, text, today):
    """Write to a member yourself. The agent is told what you said before it next replies."""
    db.run("INSERT INTO messages(client_id,date,sender,text) VALUES(?,?,'owner',seal(?))", cid, str(today), text)


def take_over(db, cid, on):
    """While on, this member's messages wait for you and no agent answers. Safety replies still go out."""
    db.set(f"human:{cid}", "1" if on else "0")


def clear_hold(db, cid, today):
    for p in db.all("SELECT * FROM pauses WHERE client_id=? AND kind='hold' AND days=3650", cid):
        db.run("UPDATE pauses SET days=? WHERE id=?", (today - date.fromisoformat(p["start"])).days, p["id"])
    db.run("UPDATE clients SET status='active' WHERE id=? AND status='held'", cid)


def resolve(db, escalation_id):
    db.run("UPDATE escalations SET status='done' WHERE id=?", escalation_id)
