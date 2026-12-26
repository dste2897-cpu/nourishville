"""Stripe. Card details are typed on Stripe's own page and never reach this app.
Money moves in three ways only: a member pays at checkout, a member cancels, or the owner approves something."""
import os
from . import config as C, owner

_client = None


class PaymentProblem(ValueError):
    pass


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
        raise PaymentProblem(f"Stripe said no: {e.user_message or type(e).__name__}") from e


def billing(db, cid):
    return db.one("SELECT * FROM billing WHERE client_id=?", cid) or {"client_id": cid, "customer": None, "subscription": None, "checkout": None, "state": ""}


def save(db, cid, **new):
    db.run("INSERT OR IGNORE INTO billing(client_id) VALUES(?)", cid)
    for k in new:  # names come from this file only
        db.run(f"UPDATE billing SET {k}=? WHERE client_id=?", new[k], cid)


def checkout(db, cid, email, url):
    """Link to Stripe's payment page. An unfinished page is reused, so nobody can end up paying twice."""
    c, v1 = db.client(cid), api().v1
    if c["status"] != "awaiting_payment":
        raise PaymentProblem("There is nothing to pay right now.")
    old = billing(db, cid)["checkout"]
    if old:
        s = _call(v1.checkout.sessions.retrieve, old)
        if s.status == "complete":
            raise PaymentProblem("Your payment went through. Your stock opens in a moment.")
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
    left = _refundable(db, cid)
    if not left:
        raise PaymentProblem("There is no payment left to refund.")
    pi, cents, _ = left[0]
    _call(api().v1.refunds.create, params={"payment_intent": pi, "amount": cents}, options={"idempotency_key": f"iiy-approval-{approval}"})
    db.run("INSERT OR IGNORE INTO payments(client_id,date,amount,ref) VALUES(?,?,?,?)", cid, str(today), -cents / 100, f"refund-{approval}")
    note = ""
    if end_now:
        sub = billing(db, cid)["subscription"]
        db.run("UPDATE clients SET status='cancelled', ends_on=? WHERE id=?", str(today), cid)
        try:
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
    key = {"idempotency_key": f"iiy-approval-{approval}-{how}"}
    if how == "credit":
        _call(api().v1.customers.balance_transactions.create, b["customer"], params={"amount": -cents, "currency": "usd", "description": "Attendance dividend"}, options=key)
        text = f"Dividend paid: ${cents / 100:.2f} credit, taken off your next payment."
    else:
        pick = next((x for x in _refundable(db, cid) if x[1] >= cents), None)
        if not pick:
            raise PaymentProblem("No single payment is large enough to return this amount. Pay it as credit instead.")
        _call(api().v1.refunds.create, params={"payment_intent": pick[0], "amount": cents, "metadata": {"reason": "Attendance dividend"}}, options=key)
        text = f"Dividend paid: ${cents / 100:.2f} back to your card. Banks usually take 5 to 10 days to show it."
    owner.tell(db, cid, today, text + " You earned it by showing up.")
    return f"${cents / 100:.2f} {how} sent."


# ---------- news from Stripe
def _get(o, *path):
    for k in path:
        o = o.get(k) if isinstance(o, dict) else None
    return o


def webhook(db, body, signature, today):
    """Only messages signed by Stripe are believed. Each is handled once, and a failure makes Stripe send it again."""
    import json, stripe
    try:
        stripe.WebhookSignature.verify_header(body.decode(), signature or "", os.environ["STRIPE_WEBHOOK_SECRET"], 300)
        ev = json.loads(body)
    except (stripe.SignatureVerificationError, ValueError) as e:
        raise PaymentProblem("Not signed by Stripe") from e
    if db.one("SELECT 1 FROM stripe_events WHERE id=?", ev["id"]):
        return
    handle(db, ev["type"], ev["data"]["object"], today)
    db.run("INSERT OR IGNORE INTO stripe_events VALUES(?)", ev["id"])


def handle(db, kind, o, today):
    d = str(today)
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
        save(db, cid, customer=o["customer"], subscription=details.get("subscription") or o.get("subscription"))
        if billing(db, cid)["state"] == "past_due":
            save(db, cid, state="")
        if db.one("SELECT 1 FROM payments WHERE ref=?", o["id"]):
            return
        if c["status"] == "awaiting_payment":
            owner.activate(db, cid, today, o["amount_paid"] / 100, o["id"])
            owner.tell(db, cid, today, f"Payment received. {c['ticker']} is listed at ${C.START_PRICE:.2f}. Your first close is tonight.")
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
