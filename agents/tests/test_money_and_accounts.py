"""Sign-in and payments, through the real server and the real Stripe library talking to a stand-in Stripe."""
import hashlib, hmac, importlib, json, sys, threading, time
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs
import pytest
from iiy import accounts as A, engine as E, owner, payments as P, tools as T
from iiy.db import DB

D0 = date(2026, 9, 7)
PW = "correct horse 9"


class FakeStripe(BaseHTTPRequestHandler):
    log, sessions, refunded, broken, made, keys, lose = [], {}, {}, False, [], {}, ""
    protocol_version = "HTTP/1.1"

    def log_message(self, *a): pass

    def answer(self, body, code=200):
        raw = json.dumps(body).encode()
        self.send_response(code); self.send_header("content-type", "application/json"); self.send_header("content-length", str(len(raw))); self.end_headers(); self.wfile.write(raw)

    def go(self):
        F, path = FakeStripe, self.path.split("?")[0]
        q = {k: v[0] for k, v in parse_qs(self.rfile.read(int(self.headers.get("content-length") or 0)).decode()).items()}
        key = self.headers.get("idempotency-key")
        F.log.append((self.command, path, q, key))
        if F.broken:
            return self.answer({"error": {"type": "invalid_request_error", "message": "nope"}}, 400)
        if path == "/v1/checkout/sessions":
            s = {"id": f"cs_{len(F.sessions) + 1}", "object": "checkout.session", "status": "open", "metadata": {"plan": q["metadata[plan]"]}}
            s["url"] = "https://checkout.stripe.com/" + s["id"]; F.sessions[s["id"]] = s
            return self.answer(s)
        if path.startswith("/v1/checkout/sessions/"):
            s = F.sessions[path.split("/")[4]]
            if path.endswith("/expire"): s["status"] = "expired"
            return self.answer(s)
        if path.startswith("/v1/invoices/"):
            i = path.split("/")[3]
            return self.answer({"id": i, "object": "invoice", "payments": {"object": "list", "data": [{"object": "invoice_payment", "payment": {"type": "payment_intent", "payment_intent": {
                "id": "pi_" + i, "object": "payment_intent", "latest_charge": {"id": "ch", "object": "charge", "amount": 3900, "amount_refunded": F.refunded.get("pi_" + i, 0)}}}}]}})
        if self.command == "GET" and path in ("/v1/refunds", "/v1/customers/cus_1/balance_transactions"):
            pi = (parse_qs(self.path.partition("?")[2]).get("payment_intent") or [None])[0]
            return self.answer({"object": "list", "data": [m for m in F.made if m["on"] == (pi or path)], "has_more": False})
        if path.startswith("/v1/charges/"):
            return self.answer({"id": "ch", "object": "charge", "customer": "cus_1"})
        if self.command == "POST" and key and path in ("/v1/refunds", "/v1/customers/cus_1/balance_transactions"):
            if key in F.keys:
                same = F.keys[key] == q
                return self.answer({"id": "x", "object": "refund"} if same else {"error": {"type": "idempotency_error", "message": "different"}}, 200 if same else 400)
            F.keys[key] = q
            F.made.append({"id": f"re_{len(F.made) + 1}", "object": "refund", "on": q.get("payment_intent") or path, "amount": int(q["amount"]), "status": "succeeded", "metadata": {"approval": q["metadata[approval]"]}})
        if path == "/v1/refunds":
            F.refunded[q["payment_intent"]] = F.refunded.get(q["payment_intent"], 0) + int(q["amount"])
        if F.lose == path:  # the money moved, and then the line went dead
            return self.answer({"error": {"type": "api_error", "message": "gone"}}, 500)
        self.answer({"id": "x", "object": "thing", "url": "https://billing.stripe.com/p"})

    do_GET = do_POST = do_DELETE = go


@pytest.fixture
def stripe_on(monkeypatch):
    import stripe
    FakeStripe.log, FakeStripe.sessions, FakeStripe.refunded, FakeStripe.broken = [], {}, {}, False
    FakeStripe.made, FakeStripe.keys, FakeStripe.lose = [], {}, ""
    srv = ThreadingHTTPServer(("127.0.0.1", 0), FakeStripe); threading.Thread(target=srv.serve_forever, args=(0.02,), daemon=True).start()
    monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test_x"); monkeypatch.setenv("STRIPE_WEBHOOK_SECRET", "whsec_x"); monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setattr(P, "_client", stripe.StripeClient("sk_test_x", base_addresses={"api": f"http://127.0.0.1:{srv.server_port}"}))
    yield FakeStripe
    srv.shutdown(); srv.socket.close()  # don't wait for connections the library keeps open


def signed(kind, obj, eid, secret="whsec_x", t=None):
    body, t = json.dumps({"id": eid, "object": "event", "type": kind, "data": {"object": obj}}), int(t or time.time())
    return body.encode(), f"t={t},v1=" + hmac.new(secret.encode(), f"{t}.{body}".encode(), hashlib.sha256).hexdigest()


def invoice(cid, n=1, cents=3900):
    return {"id": f"in_{n}", "object": "invoice", "customer": "cus_1", "amount_paid": cents, "parent": {"subscription_details": {"subscription": "sub_1", "metadata": {"client_id": str(cid)}}}}


def paid(db, cid, n=1, day=D0):
    P.webhook(db, *signed("invoice.paid", invoice(cid, n), f"evt_{n}"), day)


@pytest.fixture
def db():
    d = DB()
    d.run("INSERT INTO clients(ticker,name,sector,plan,per_week,status) VALUES('MOE','Mo','LEAN','listed',2,'awaiting_payment')")
    return d


# --- payments
def test_checkout_charges_the_right_plan_and_is_reused(db, stripe_on):
    url = P.checkout(db, 1, "a@b.co", "http://x")
    q = stripe_on.log[0][2]
    assert q["line_items[0][price_data][unit_amount]"] == "3900" and q["line_items[0][price_data][recurring][interval_count]"] == "4" and q["subscription_data[metadata][client_id]"] == "1"
    assert P.checkout(db, 1, "a@b.co", "http://x") == url and len(stripe_on.sessions) == 1
    db.run("UPDATE clients SET plan='coached'")
    assert P.checkout(db, 1, "a@b.co", "http://x") != url and stripe_on.sessions["cs_1"]["status"] == "expired"
    stripe_on.sessions["cs_2"]["status"] = "complete"
    with pytest.raises(P.PaymentProblem):
        P.checkout(db, 1, "a@b.co", "http://x")


@pytest.mark.parametrize("status", ["lead", "needs_review", "active", "cancelled"])
def test_only_cleared_people_can_pay(db, stripe_on, status):
    db.run("UPDATE clients SET status=?", status)
    with pytest.raises(P.PaymentProblem):
        P.checkout(db, 1, "a@b.co", "http://x")


def test_payment_opens_the_stock_exactly_once(db, stripe_on):
    paid(db, 1); paid(db, 1)
    P.webhook(db, *signed("invoice.paid", invoice(1), "evt_other"), D0)  # same invoice, new event
    assert db.client(1)["status"] == "active" and len(db.all("SELECT * FROM payments")) == 1
    paid(db, 1, 2, D0 + timedelta(days=28))
    assert db.one("SELECT SUM(amount) s FROM payments")["s"] == 78 and db.client(1)["start_date"] == str(D0)


def test_fake_or_old_webhooks_are_refused(db, stripe_on):
    for body, sig in (signed("invoice.paid", invoice(1), "e", "whsec_wrong"), signed("invoice.paid", invoice(1), "e", t=time.time() - 900), (signed("invoice.paid", invoice(1), "e")[0], None)):
        with pytest.raises(P.PaymentProblem):
            P.webhook(db, body, sig, D0)
    assert db.client(1)["status"] == "awaiting_payment"


def test_paying_without_clearance_does_not_open_a_stock(db, stripe_on):
    db.run("UPDATE clients SET status='needs_review'"); paid(db, 1)
    assert db.client(1)["status"] == "needs_review" and db.one("SELECT severity s FROM escalations")["s"] == "urgent"


def test_cancel_stops_billing_or_tells_the_owner(db, stripe_on):
    paid(db, 1); ask = lambda: T.call(T.Ctx(db, "coach", D0 + timedelta(days=3), 1), "cancel_or_refund", {"what": "cancel", "reason": "x"})[0]
    assert "No more payments" in ask()["done"] and stripe_on.log[-1][2] == {"cancel_at_period_end": "true"} and not db.all("SELECT * FROM approvals")
    db.run("UPDATE clients SET ends_on=NULL"); stripe_on.broken = True
    assert "team has been told" in ask()["done"] and db.one("SELECT kind k FROM approvals")["k"] == "cancel"


def refund_request(db, day):
    T.call(T.Ctx(db, "coach", D0 + timedelta(days=day), 1), "cancel_or_refund", {"what": "refund", "reason": "x"})
    return db.one("SELECT MAX(id) i FROM approvals")["i"]


def test_guarantee_refund_ends_membership_and_cannot_repeat(db, stripe_on):
    paid(db, 1); n = refund_request(db, 5)
    assert "$39.00 refunded" in owner.decide(db, n, True, D0 + timedelta(days=5))
    r = next(x for x in stripe_on.log if x[1] == "/v1/refunds")
    assert r[2]["amount"] == "3900" and r[3] == f"iiy-approval-{n}" and stripe_on.log[-1][:2] == ("DELETE", "/v1/subscriptions/sub_1")
    assert db.client(1)["status"] == "cancelled" and db.one("SELECT SUM(amount) s FROM payments")["s"] == 0
    with pytest.raises(ValueError):
        owner.decide(db, n, True)


def test_late_refund_keeps_membership_and_failure_can_be_retried(db, stripe_on):
    paid(db, 1); n = refund_request(db, 20); stripe_on.broken = True
    with pytest.raises(P.PaymentProblem):
        owner.decide(db, n, True, D0)
    assert db.one("SELECT status s FROM approvals")["s"] == "waiting" and len(db.all("SELECT * FROM payments")) == 1
    stripe_on.broken = False; owner.decide(db, n, True, D0 + timedelta(days=20))
    assert db.client(1)["status"] == "active"


@pytest.mark.parametrize("how,path,amount", [("cash", "/v1/refunds", "1170"), ("credit", "/v1/customers/cus_1/balance_transactions", "-1755")])
def test_dividend_payout(db, stripe_on, how, path, amount):
    paid(db, 1); n = db.ask_owner(1, str(D0), "dividend", cash=11.7, credit=17.55)
    owner.decide(db, n, True, D0, how)
    assert stripe_on.log[-1][1] == path and stripe_on.log[-1][2]["amount"] == amount
    assert db.one("SELECT SUM(amount) s FROM payments")["s"] == 39  # a dividend isn't lost income twice over


def test_declined_card_and_ended_subscription(db, stripe_on):
    paid(db, 1)
    P.webhook(db, *signed("invoice.payment_failed", invoice(1, 2), "f"), D0)
    assert P.billing(db, 1)["state"] == "past_due"
    paid(db, 1, 2); assert P.billing(db, 1)["state"] == ""
    P.webhook(db, *signed("customer.subscription.deleted", {"id": "sub_1", "metadata": {"client_id": "1"}}, "d"), D0)
    assert db.client(1)["status"] == "cancelled"


# --- accounts
def test_passwords_sessions_and_resets(db):
    t = A.signup(db, " Mo@Example.com ", PW, "1"); u = A.who(db, t)
    raw = json.dumps(db.all("SELECT * FROM users") + db.all("SELECT * FROM sessions"))
    assert u["role"] == "member" and PW not in raw and t not in raw
    for bad in (("mo@example.com", "wrong password"), ("nobody@example.com", PW)):
        with pytest.raises(A.Denied, match="don't match"):
            A.login(db, *bad, "1")
    t2 = A.change_password(db, u, PW, "another good 1")
    assert not A.who(db, t) and A.who(db, t2)
    link = A.reset_link(db, u["id"]); A.use_reset(db, link, PW, "1")
    assert not A.who(db, t2)
    with pytest.raises(A.Denied):
        A.use_reset(db, link, PW, "1")
    db.run("UPDATE sessions SET expires=0"); assert not A.who(db, A.login(db, "mo@example.com", PW, "1")[:-1] + "x")


def test_guessing_is_slowed(db):
    A.signup(db, "mo@example.com", PW, "1")
    for _ in range(6):
        with pytest.raises(A.Denied, match="don't match"):
            A.login(db, "mo@example.com", "wrong password", "1")
    with pytest.raises(A.Denied, match="Too many"):
        A.login(db, "mo@example.com", PW, "2")


# --- the whole thing over HTTP
@pytest.fixture
def web(tmp_path, monkeypatch):
    from starlette.testclient import TestClient
    monkeypatch.setenv("IIY_DB", str(tmp_path / "t.db")); monkeypatch.setenv("IIY_DEMO", "1"); monkeypatch.setenv("IIY_TODAY", "2026-12-25"); monkeypatch.setenv("IIY_URL", "http://localhost:8000")
    sys.path.insert(0, str(Path(__file__).parents[2] / "app")); sys.modules.pop("server", None)
    server = importlib.import_module("server"); d = DB(str(tmp_path / "t.db"))
    d.run("UPDATE users SET password=?", A.hash_password(PW))

    def person(email=None):
        c = TestClient(server.app, base_url="http://localhost:8000")
        c.do = lambda name, **b: c.post("/api/" + name, json=b)
        if email:
            assert c.do("login", email=email, password=PW).status_code == 200
        return c
    return person, d


def test_strangers_and_members_are_kept_out(web):
    person, d = web; s, ana, own = person(), person("ana@example.com"), person("owner@example.com")
    assert set(s.get("/api/state").json()) == {"role", "from", "mail_on", "invite"} and s.do("habit", kind="water").status_code == 401
    text = ana.get("/api/state").text
    assert '"owner":' not in text and "pnl" not in text and "Quinn" not in text
    for name, b in (("decide", {"id": 1, "yes": True}), ("reply", {"cid": 2, "text": "x"}), ("reset_link", {"cid": 2}), ("agents", {"off": True}), ("clear", {"cid": 1}), ("brief", {})):
        assert ana.do(name, **b).status_code == 400, name
    assert d.one("SELECT status s FROM approvals WHERE id=1")["s"] == "waiting" and "pnl" in own.get("/api/state").json()["owner"]
    ana.do("habit", kind="water", cid=2, client_id=2, **{"as": "owner"})
    assert [r["client_id"] for r in d.all("SELECT client_id FROM coins WHERE kind='habit:water'")] == [1]


def test_cookie_origin_and_headers(web):
    person, _ = web; c = person()
    r = c.do("signup", email="new@example.com", password=PW)
    k = r.headers["set-cookie"].lower()
    assert "httponly" in k and "samesite=lax" in k and "frame-ancestors 'none'" in r.headers["content-security-policy"]
    assert c.post("/api/logout", json={}, headers={"origin": "https://evil.example"}).status_code == 400
    assert c.post("/api/logout", data={"a": 1}).status_code == 400
    assert c.get("/api/state").json()["role"] == "lead"
    m = c.get("/api/state").json()["member"]
    assert m["rooms"]["gym"]["n"] and not any(r["people"] for r in m["rooms"].values())  # a count, but no names before joining
    assert "'self'" in r.headers["content-security-policy"] and c.get("/three.min.js").status_code == 200 and "data-live=\"1\"" in c.get("/").text and c.get("/owner").status_code == 200
    c.do("logout"); assert c.get("/api/state").json()["role"] is None


def test_join_pay_and_become_a_member(web, stripe_on):
    person, d = web; c = person(); c.do("signup", email="new@example.com", password=PW)
    cid = d.one("SELECT client_id c FROM users WHERE email='new@example.com'")["c"]
    assert c.do("pay").status_code == 400  # nothing chosen yet
    d.run("UPDATE clients SET ticker='NEWT',name='Nel',sector='IRON',plan='listed',per_week=3,status='awaiting_payment' WHERE id=?", cid)
    assert c.do("pay").json()["url"].startswith("https://checkout.stripe.com/")
    body, sig = signed("invoice.paid", invoice(cid), "evt_web")
    assert c.post("/stripe/webhook", content=body, headers={"stripe-signature": "t=1,v1=bad"}).status_code == 400
    assert c.post("/stripe/webhook", content=body, headers={"stripe-signature": sig}).status_code == 200
    s = c.get("/api/state").json(); assert s["role"] == "member" and s["member"]["me"]["town_name"] == "Newt" and s["member"]["me"]["coins"] == 0
    assert c.do("card").json()["url"].startswith("https://billing") and "No more payments" in c.do("cancel").json()["message"]
