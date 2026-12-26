"""Stripe. Card details are typed on Stripe's own page and never reach this app.
Money moves in three ways only: a member pays at checkout, a member cancels, or the owner approves something."""
import json, os
from . import config as C, owner
from .db import turn

_client = None


class PaymentProblem(ValueError):
    pass


class NotStripe(PaymentProblem):
    pass


class Unsure(PaymentProblem):
    """No clear answer, so the money may or may not have moved."""


def connected():
    return bool(os.environ.get("STRIPE_SECRET_KEY") and os.environ.get("STRIPE_WEBHOOK_SECRET"))


def api():
    global _client
    if not connected():
        raise PaymentProblem("Payments aren't switched on yet.")
    if _client is None:
        import stripe
        _client = stripe.StripeClient(os.environ["STRIPE_SECRET_KEY"], max_network_retries=2)
    return _client


def _call(fn, *a, **k):
    import stripe
    try:
        return fn(*a, **k)
    except stripe.StripeError as e:
        if not e.http_status or e.http_status >= 500 or e.http_status == 409:
            raise Unsure("Stripe didn't answer clearly. Press it again in a minute to check and finish. It can't pay twice.") from e
        raise PaymentProblem(f"Stripe said no: {e.user_message or type(e).__name__}") from e


def billing(db, cid):
    return db.one("SELECT * FROM billing WHERE client_id=?", cid) or {"client_id": cid, "customer": None, "subscription": None, "checkout": None, "state": ""}


def save(db, cid, **new):
    db.run("INSERT OR IGNORE INTO billing(client_id) VALUES(?)", cid)
    for k in new:  # names come from this file only
        db.run(f"UPDATE billing SET {k}=? WHERE client_id=?", new[k], cid)


def checkout(db, cid, email, url):
    """Link to Stripe's payment page. An unfinished page is reused, so nobody can end up paying twice."""
    with turn(f"checkout:{cid}"):
        return _checkout(db, cid, email, url)


def close_checkout(db, cid):
    """Shut a payment page that must no longer be used. If it can't be shut, a payment on it is kept and the owner is told."""
    old = billing(db, cid)["checkout"]
    if old and connected():
        try:
            _call(api().v1.checkout.sessions.expire, old)
            save(db, cid, checkout=None)
        except PaymentProblem:
            pass


def _checkout(db, cid, email, url):
    c, v1 = db.client(cid), api().v1
    if c["status"] != "awaiting_payment":
        raise PaymentProblem("There is nothing to pay right now.")
    old = billing(db, cid)["checkout"]
    if old:
        s = _call(v1.checkout.sessions.retrieve, old)
        if s.status == "complete":
            raise PaymentProblem("Your payment went through. The town opens for you in a moment.")
        if s.status == "open":
            if (s.metadata or {})["plan"] == c["plan"]:
                return s.url
            _call(v1.checkout.sessions.expire, old)
    price, _, _ = C.PLANS[c["plan"]]
    meta = {"client_id": str(cid), "plan": c["plan"]}
    s = _call(v1.checkout.sessions.create, params={
        "mode": "subscription", "customer_email": email, "client_reference_id": str(cid), "metadata": meta, "subscription_data": {"metadata": meta},
        "line_items": [{"quantity": 1, "price_data": {"currency": "usd", "unit_amount": round(price * 100), "recurring": {"interval": "week", "interval_count": 4},
                                                      "product_data": {"name": f"Invest In You, {c['plan'].title()} membership"}}}],
        "success_url": url + "/#paid", "cancel_url": url + "/#join"})
    save(db, cid, checkout=s.id)
    return s.url


def portal(db, cid, url):
    """Stripe's page for changing the card and seeing receipts."""
    b = billing(db, cid)
    if not b["customer"]:
        raise PaymentProblem("There is no card on file.")
    return _call(api().v1.billing_portal.sessions.create, params={"customer": b["customer"], "return_url": url + "/#account"}).url


def _pin(db, approval, **sent):
    """Write down exactly what is about to be paid, before paying it. None clears it, once Stripe has clearly said no."""
    p = json.loads(db.one("SELECT payload FROM approvals WHERE id=?", approval)["payload"])
    p.pop("sent", None)
    db.run("UPDATE approvals SET payload=seal(?) WHERE id=?", json.dumps({**p, **({"sent": sent} if sent else {})}), approval)


def before_restore(db, approval):
    """Was this waiting when the town was put back from a backup? Then nobody here knows whether it was paid since."""
    return approval <= int((db.setting("restored") or "0.").split(".")[0])


def _tag(db, approval):
    """Numbers can come round again after a restore, so the time of the restore goes in as well."""
    when = (db.setting("restored") or ".").split(".")[1]
    return f"{when}-{approval}" if when else str(approval)


def _paid_before(b, s, approval):
    """Look in Stripe for the payment this approval already made."""
    v1, mine = api().v1, lambda x: ((x.metadata or {})["approval"] if "approval" in (x.metadata or {}) else None) == str(approval)
    if s["how"] == "credit":
        return any(mine(x) for x in _call(v1.customers.balance_transactions.list, b["customer"], params={"limit": 100}).data)
    return any(mine(x) for x in _call(v1.refunds.list, params={"payment_intent": s["pi"], "limit": 100}).data)


def send(db, cid, approval, how, cents, pick):
    """Pay one approval, once. A repeat after a crash or a lost answer finds the first payment instead of choosing another one.
    pick() chooses the card payment to return the money to. Returns the amount sent."""
    b, a = billing(db, cid), db.one("SELECT payload FROM approvals WHERE id=?", approval)
    s = json.loads(a["payload"] if a else "{}").get("sent")
    if s and s["how"] != how:
        raise PaymentProblem(f"You already chose {s['how']} for this one and Stripe hasn't confirmed it. Choose {s['how']} again to check and finish.")
    if s and _paid_before(b, s, _tag(db, approval)):
        return s["cents"]
    if not s:
        if before_restore(db, approval):
            raise PaymentProblem("This town was put back from a backup, so this may have been paid already. Check in Stripe, pay it there if it wasn't, then decline it here.")
        pi, cents = (None, cents) if how == "credit" else pick()
        s = {"how": how, "pi": pi, "cents": cents}
        _pin(db, approval, **s)
    tag = _tag(db, approval)
    key, meta = {"idempotency_key": f"iiy-approval-{tag}" + ("" if how == "refund" else f"-{how}")}, {"approval": tag}
    try:
        if how == "credit":
            _call(api().v1.customers.balance_transactions.create, b["customer"], params={"amount": -s["cents"], "currency": "usd", "description": "Show-up reward", "metadata": meta}, options=key)
        else:
            _call(api().v1.refunds.create, params={"payment_intent": s["pi"], "amount": s["cents"], "metadata": meta}, options=key)
    except Unsure:
        raise
    except PaymentProblem:
        _pin(db, approval)
        raise
    return s["cents"]


def stop_billing(db, cid):
    """True when Stripe has confirmed no further payment will be taken. False hands the job to the owner."""
    sub = billing(db, cid)["subscription"]
    if not sub or not connected():
        return False
    try:
        _call(api().v1.subscriptions.update, sub, params={"cancel_at_period_end": True})
    except PaymentProblem:
        return False
    save(db, cid, state="cancelling")
    return True


def _refundable(db, cid):
    """Newest payment first, with what is left to refund on it."""
    out = []
    for p in db.all("SELECT * FROM payments WHERE client_id=? AND amount>0 AND ref IS NOT NULL ORDER BY date DESC, id DESC", cid):
        inv = _call(api().v1.invoices.retrieve, p["ref"], params={"expand": ["payments.data.payment.payment_intent.latest_charge"]})
        for x in inv.payments.data:
            pi = x.payment.payment_intent if x.payment.type == "payment_intent" else None
            if pi and pi.latest_charge:
                left = pi.latest_charge.amount - pi.latest_charge.amount_refunded
                if left > 0:
                    out.append((pi.id, left, p))
    return out


def refund_last(db, cid, approval, today, end_now):
    if not billing(db, cid)["customer"]:
        return "Approved. This member isn't on Stripe, so send the refund yourself."

    def newest():
        left = _refundable(db, cid)
        if not left:
            raise PaymentProblem("There is no payment left to refund.")
        return left[0][:2]
    cents = send(db, cid, approval, "refund", None, newest)
    db.run("INSERT OR IGNORE INTO payments(client_id,date,amount,ref) VALUES(?,?,?,?)", cid, str(today), -cents / 100, f"refund-{approval}")
    note = ""
    if end_now:
        sub = billing(db, cid)["subscription"]
        db.run("UPDATE clients SET status='cancelled', ends_on=? WHERE id=?", str(today), cid)
        try:
            if sub:
                _call(api().v1.subscriptions.cancel, sub)
            note = " The membership has ended."
        except PaymentProblem:
            db.escalate(cid, str(today), "urgent", "[payments] Refunded, but Stripe didn't confirm the subscription ended. Cancel it in Stripe.")
            note = " Check the alert: the subscription still needs cancelling in Stripe."
    owner.tell(db, cid, today, f"Your refund of ${cents / 100:.2f} is on its way. Banks usually take 5 to 10 days to show it." + (" Your membership has ended." if end_now else ""))
    return f"${cents / 100:.2f} refunded." + note


def pay_dividend(db, cid, approval, p, how, today):
    if how not in ("cash", "credit"):
        raise PaymentProblem("Choose cash or credit.")
    cents, b = round(p[how] * 100), billing(db, cid)
    if not b["customer"]:
        return f"Approved. This member isn't on Stripe, so send the ${cents / 100:.2f} {how} yourself."
    if how == "credit" and db.client(cid)["status"] == "cancelled":
        raise PaymentProblem("They have left, so there is no next payment to take credit off. Send cash.")

    def big_enough():
        x = next((x for x in _refundable(db, cid) if x[1] >= cents), None)
        if not x:
            raise PaymentProblem("No single payment is large enough to return this amount. Pay it as credit instead.")
        return x[0], cents
    send(db, cid, approval, how, cents, big_enough)
    text = f"Your show-up reward: ${cents / 100:.2f} " + ("credit, taken off your next payment." if how == "credit" else "back to your card. Banks usually take 5 to 10 days to show it.")
    owner.tell(db, cid, today, text + " You earned it by showing up.")
    return f"${cents / 100:.2f} {how} sent."


# ---------- news from Stripe
def _get(o, *path):
    for k in path:
        o = o.get(k) if isinstance(o, dict) else None
    return o


def webhook(db, body, signature, today):
    """Only messages signed by Stripe are believed. Each is handled once, and a failure makes Stripe send it again."""
    import stripe
    try:
        stripe.WebhookSignature.verify_header(body.decode(), signature or "", os.environ["STRIPE_WEBHOOK_SECRET"], 300)
        ev = json.loads(body)
    except (stripe.SignatureVerificationError, ValueError) as e:
        raise NotStripe("Not signed by Stripe") from e
    if db.one("SELECT 1 FROM stripe_events WHERE id=?", ev["id"]):
        return
    kind, o = ev["type"], ev["data"]["object"]
    found = look_up(kind, o)  # anything needed from Stripe is fetched before the database is locked
    with db.all_or_nothing():  # a crash half way leaves nothing behind, so Stripe's next try starts clean
        if not db.change("INSERT OR IGNORE INTO stripe_events VALUES(?)", ev["id"]):
            return
        extra = handle(db, kind, o, today, found)
    if extra:
        try:
            _call(api().v1.subscriptions.cancel, extra)
        except PaymentProblem:
            pass  # the urgent alert already asks the owner to check it


def look_up(kind, o):
    if kind == "charge.dispute.created":
        return _call(api().v1.charges.retrieve, o["charge"]).customer
    if kind == "charge.refunded" and o.get("payment_intent"):
        return [(r.id, r.amount, "approval" in (r.metadata or {})) for r in _call(api().v1.refunds.list, params={"payment_intent": o["payment_intent"], "limit": 100}).data if r.status not in ("failed", "canceled")]


def handle(db, kind, o, today, found=None):
    """Returns a subscription that must be cancelled, if there is one."""
    d = str(today)
    if kind in ("charge.refunded", "charge.dispute.created"):
        who = (db.one("SELECT client_id FROM billing WHERE customer=?", (found if kind.endswith("created") else o.get("customer")) or "") or {}).get("client_id")
        if kind.endswith("created"):
            return db.escalate(who, d, "urgent", f"[payments] A payment of ${o['amount'] / 100:.2f} is being disputed with their bank. Answer it in Stripe before the deadline there.") and None
        for ref, cents, ours in found or []:
            if who and not ours and db.change("INSERT OR IGNORE INTO payments(client_id,date,amount,ref) VALUES(?,?,?,?)", who, d, -cents / 100, ref):
                db.escalate(who, d, "normal", f"[payments] ${cents / 100:.2f} was refunded inside Stripe and is now in the records here. Their membership was not changed.")
        return
    if kind in ("invoice.paid", "invoice.payment_failed"):
        details = _get(o, "parent", "subscription_details") or o.get("subscription_details") or {}
        cid = int(_get(details, "metadata", "client_id") or 0)
        c = cid and db.client(cid)
        if not c:
            return  # not one of ours
        if kind == "invoice.payment_failed":
            if billing(db, cid)["subscription"]:  # a first card that is declined is retried on Stripe's page
                save(db, cid, state="past_due")
                db.escalate(cid, d, "normal", "[payments] Their card was declined. Stripe will try again, and the app is asking them to update it.")
            return
        b, sub = billing(db, cid), details.get("subscription") or o.get("subscription")
        double = bool(b["subscription"] and sub and sub != b["subscription"] and b["state"] != "ended")
        if not double:
            save(db, cid, customer=o["customer"], subscription=sub, **({"state": ""} if b["state"] == "past_due" else {}))
        if db.one("SELECT 1 FROM payments WHERE ref=?", o["id"]):
            return
        if double:
            db.run("INSERT INTO payments(client_id,date,amount,ref) VALUES(?,?,?,?)", cid, d, o["amount_paid"] / 100, o["id"])
            db.escalate(cid, d, "urgent", f"[payments] They paid for a second membership by mistake (${o['amount_paid'] / 100:.2f}). It is being cancelled. Refund it in Stripe, and check there that only one subscription is left.")
            return sub
        if c["status"] == "awaiting_payment":
            owner.activate(db, cid, today, o["amount_paid"] / 100, o["id"])
            owner.tell(db, cid, today, f"Payment received. Welcome to town, {c['ticker'].title()}. Walk into any room and pick a spot when you're ready.")
            return
        db.run("INSERT INTO payments(client_id,date,amount,ref) VALUES(?,?,?,?)", cid, d, o["amount_paid"] / 100, o["id"])
        if c["status"] == "cancelled" or c["ends_on"]:
            db.escalate(cid, d, "urgent", "[payments] They were charged after cancelling. Refund it and check the subscription in Stripe.")
        elif c["status"] not in ("active", "held"):
            db.escalate(cid, d, "urgent", f"[payments] They paid but their listing isn't open ({c['status']}). Finish the review, or refund it in Stripe.")
    elif kind == "customer.subscription.deleted":
        cid = int(_get(o, "metadata", "client_id") or 0)
        if cid and billing(db, cid)["subscription"] in (None, o["id"]):
            db.run("UPDATE clients SET status='cancelled', ends_on=COALESCE(ends_on,?) WHERE id=? AND start_date IS NOT NULL", d, cid)
            save(db, cid, state="ended")
