"""The owner's decisions. No agent can call these."""
import json
from datetime import date
from . import config as C


def activate(db, cid, today, amount=None, ref=None):
    """First payment received: open the listing."""
    c = db.client(cid)
    if c["status"] != "awaiting_payment":
        raise ValueError(f"Client is '{c['status']}', not awaiting payment")
    with db.all_or_nothing():
        db.run("INSERT INTO payments(client_id,date,amount,ref) VALUES(?,?,?,?)", cid, str(today), C.PLANS[c["plan"]][0] if amount is None else amount, ref)
        open_up(db, cid, today)


def open_up(db, cid, today):
    db.run("UPDATE clients SET status='active', start_date=? WHERE id=?", str(today), cid)


def has_paid(db, cid):
    return db.one("SELECT COALESCE(SUM(amount),0) s FROM payments WHERE client_id=?", cid)["s"] > 0


def queue_reward(db, d, today):
    """Put one earned show-up reward in front of the owner. It pays nothing by itself."""
    db.ask_owner(db.by_ticker(d["ticker"])["id"], str(today), "dividend", term_end=d["term_end"], sessions=f'{d["sessions_counted"]} done, {d["sessions_needed_in_total"]} needed', cash=d["cash_if_earned"], credit=d["credit_if_earned"])


def tell(db, cid, today, text):
    db.run("INSERT INTO messages(client_id,date,sender,text) VALUES(?,?,'system',seal(?))", cid, str(today), text)


def decide(db, approval_id, yes, today=None, how="cash"):
    """Carry out one decision. Approving a refund or dividend moves real money when Stripe is connected."""
    from . import keeper, payments
    today = today or keeper.today()
    # claim it first, so a double click can never pay twice
    if not db.change("UPDATE approvals SET status='working' WHERE id=? AND status='waiting'", approval_id):
        raise ValueError("Nothing waiting with that number")
    a = db.one("SELECT * FROM approvals WHERE id=?", approval_id)
    cid, kind, p = a["client_id"], a["kind"], json.loads(a["payload"])
    msg = "Approved." if yes else "Declined."
    try:
        if not yes and p.get("sent"):
            raise ValueError("This one may already have been paid. Approve it again to check with Stripe and finish it. It can't pay twice.")
        if yes and kind == "refund":
            msg = payments.refund_last(db, cid, approval_id, today, end_now=p["days_since_joining"] <= 14)
        elif yes and kind == "dividend":
            msg = payments.pay_dividend(db, cid, approval_id, p, how, today)
        elif yes and kind == "cancel":
            if payments.connected() and payments.billing(db, cid)["subscription"]:
                if not payments.stop_billing(db, cid):
                    raise ValueError("Stripe didn't confirm that billing has stopped. Try again in a few minutes, or cancel it in Stripe.")
                msg = "Billing is stopped in Stripe."
            else:
                msg = "Noted. Stop the recurring payment in your payment account: this one is not connected here."
        elif kind == "health_review":
            msg = health(db, cid, yes, today)
        elif kind == "refund" and not payments.before_restore(db, approval_id):
            tell(db, cid, today, "A person has looked at your refund request and couldn't approve it. Reply here if you'd like to talk it through.")
    except Exception:
        db.run("UPDATE approvals SET status='waiting' WHERE id=?", approval_id)  # safe to press again: see payments.send
        raise
    db.run("UPDATE approvals SET status=? WHERE id=?", "approved" if yes else "declined", approval_id)
    return msg


def health(db, cid, yes, today):
    """The answer to a health review. Someone can have paid already, on a payment page that was still open."""
    paid, c = has_paid(db, cid), db.client(cid)
    if c["start_date"]:
        raise ValueError("They have already joined. Clear or keep their hold on the Members page instead.")
    if yes and paid:
        open_up(db, cid, today)
        tell(db, cid, today, "A person has reviewed your health answers and you're cleared to start. Your payment is in, so the town is open for you.")
        return "Approved. They had already paid, so they can start now."
    db.run("UPDATE clients SET status=? WHERE id=?", "awaiting_payment" if yes else "cancelled", cid)
    if yes:
        tell(db, cid, today, "A person has reviewed your health answers and you're cleared to start. Payment is the last step.")
        return "Approved."
    if paid:
        db.ask_owner(cid, str(today), "refund", reason="Health review declined after they had paid", days_since_joining=0)
    tell(db, cid, today, "A person has reviewed your health answers and we can't take you on right now. " + ("Your payment will be returned in full. " if paid else "Nothing was charged. ") + "Please check with your doctor about exercise that suits you.")
    return "Declined." + (" They had paid, so a refund is now waiting for you." if paid else "")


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
