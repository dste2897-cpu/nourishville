"""Encryption on disk, email, and alerts to the owner's phone."""
import json, re, socketserver, threading
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import pytest
from iiy import accounts as A, demo, engine, notify as N, owner, runtime as R, state, tools as T, vault
from iiy.db import DB
from test_all import NS
from test_money_and_accounts import PW, FakeStripe, signed, invoice, stripe_on, web  # noqa: F401

D0, SECRET = date(2026, 9, 7), "zebrafish"


class Phone(BaseHTTPRequestHandler):
    got, down = [], False

    def log_message(self, *a): pass

    def do_POST(self):
        body = self.rfile.read(int(self.headers["content-length"])).decode()
        if not Phone.down:
            Phone.got.append((body, dict(self.headers)))
        self.send_response(500 if Phone.down else 200); self.send_header("content-length", "0"); self.end_headers()


class Mailbox(socketserver.StreamRequestHandler):
    got, down = [], False

    def handle(self):
        say = lambda t: self.wfile.write((t + "\r\n").encode())
        say("421 down" if Mailbox.down else "220 hi")
        while line := self.rfile.readline().decode().strip():
            if line.upper() == "DATA":
                say("354 go"); m = b""
                while (x := self.rfile.readline()) != b".\r\n":
                    m += x
                Mailbox.got.append(m.decode()); say("250 ok")
            elif line.upper() == "QUIT":
                return say("221 bye")
            else:
                say("250 ok")


@pytest.fixture
def post(monkeypatch):
    Phone.got, Phone.down, Mailbox.got, Mailbox.down = [], False, [], False
    socketserver.ThreadingTCPServer.daemon_threads = True
    h, m = ThreadingHTTPServer(("127.0.0.1", 0), Phone), socketserver.ThreadingTCPServer(("127.0.0.1", 0), Mailbox)
    for s in (h, m):
        threading.Thread(target=s.serve_forever, args=(0.02,), daemon=True).start()
    for k, v in {"NO_PROXY": "127.0.0.1", "NTFY_URL": f"http://127.0.0.1:{h.server_port}/topic", "SMTP_HOST": "127.0.0.1", "SMTP_PORT": str(m.server_address[1]), "MAIL_FROM": "hi@example.com"}.items():
        monkeypatch.setenv(k, v)
    yield
    for s in (h, m):
        s.shutdown(); s.socket.close()


def person(db, status="active"):
    return db.run("INSERT INTO clients(ticker,name,sector,plan,per_week,status,start_date) VALUES('MOE','Moses','LEAN','listed',2,?,'2026-09-07')", status)


def fill(db):
    """Put the secret word everywhere a member or agent can write."""
    lead = db.run("INSERT INTO clients(status) VALUES('lead')")
    out, bad = T.call(T.Ctx(db, "broker", D0, lead), "create_listing", dict(name="Zed", ticker="ZED", sector="IRON", goal=SECRET, plan="listed", workouts_per_week=2, equipment="none", is_adult=True,
                      heart_or_dizziness=True, injury_or_surgery=False, other_medical=False, health_details=SECRET))
    assert not bad, out
    a = person(db)
    R.handle_message(db, a, f"{SECRET} chest pain", D0); R.handle_message(db, a, f"{SECRET} hi", D0, NS())
    owner.clear_hold(db, a, D0)
    for name, args in (("log_activity", dict(kind="workout", days_ago=0, minutes=30, detail=SECRET)), ("set_training_plan", dict(summary=SECRET, days=[dict(title=SECRET, minutes=30, exercises=[SECRET])] * 2)),
                       ("escalate", dict(severity="normal", reason=SECRET)), ("cancel_or_refund", dict(what="refund", reason=SECRET))):
        out, bad = T.call(T.Ctx(db, "coach", D0, a), name, args)
        assert not bad, out
    owner.reply(db, a, SECRET, D0); owner.tell(db, a, D0, SECRET)
    return a


def disk(path):
    return b"".join(f.read_bytes() for f in path.parent.glob(path.name + "*"))


def test_nothing_private_reaches_the_disk_readable(tmp_path, monkeypatch):
    monkeypatch.setenv("IIY_KEY", vault.new_key()); p = tmp_path / "a.db"; db = DB(str(p)); a = fill(db)
    assert SECRET.encode() not in disk(p) and b"chest pain" not in disk(p) and b"ZED" in disk(p)
    s = json.dumps([state.member(db, a, D0), state.owner(db, D0)])
    assert s.count(SECRET) > 8 and "could not be read" not in s and vault.MARK not in s


def test_plain_database_is_encrypted_when_a_key_is_added(tmp_path, monkeypatch):
    p = tmp_path / "a.db"; db = DB(str(p)); a = fill(db); before = state.owner(db, D0); db.con.close()
    assert SECRET.encode() in disk(p)
    monkeypatch.setenv("IIY_KEY", vault.new_key()); db = DB(str(p))
    assert SECRET.encode() not in disk(p) and state.owner(db, D0) == before


def test_wrong_or_missing_key_is_refused_and_keys_can_change(tmp_path, monkeypatch):
    p, old = str(tmp_path / "a.db"), vault.new_key(); monkeypatch.setenv("IIY_KEY", old); a = fill(DB(p))
    new = vault.new_key()
    for bad in (new, ""):
        monkeypatch.setenv("IIY_KEY", bad)
        with pytest.raises(vault.KeyProblem):
            DB(p)
    monkeypatch.setenv("IIY_KEY", f"{new},{old}")
    assert SECRET in json.dumps(state.member(DB(p), a, D0))


def test_dividend_still_queued_once_when_encrypted(monkeypatch):
    monkeypatch.setenv("IIY_KEY", vault.new_key()); db = DB(); demo.build(db, date(2026, 12, 14))
    due = [c for c in db.all("SELECT * FROM clients WHERE status='active'")]
    count = lambda: db.one("SELECT COUNT(*) n FROM approvals WHERE kind='dividend'")["n"]
    ctx = T.Ctx(db, "treasurer", date(2026, 12, 14))
    for _ in range(2):
        for c in due:
            T.call(ctx, "queue_dividend", {"ticker": c["ticker"]})
    kinds = [json.loads(a["payload"])["term_end"] + str(a["client_id"]) for a in db.all("SELECT * FROM approvals WHERE kind='dividend'")]
    assert count() and len(kinds) == len(set(kinds))


def test_urgent_alert_reaches_the_phone_without_private_details(post):
    db = DB(); a = person(db); db.run("INSERT INTO users(email,role) VALUES('own@example.com','owner')")
    R.handle_message(db, a, "I have chest pain", D0); N.tick(db, 1e10)
    (body, head), = Phone.got
    assert "1 urgent thing needs you" in body and head["Priority"] == "5" and head["Click"].startswith("http")
    assert not re.search("chest|Moses|MOE|pain", str(Phone.got) + "".join(Mailbox.got)) and len(Mailbox.got) == 1
    N.tick(db, 1e10 + 300); assert len(Phone.got) == 1
    N.tick(db, 1e10 + 901); assert len(Phone.got) == 2 and len(Mailbox.got) == 1  # reminder, phone only
    owner.resolve(db, db.one("SELECT id FROM escalations WHERE severity='urgent'")["id"]); N.tick(db, 1e10 + 9999); assert len(Phone.got) == 2


def test_alert_survives_failures_and_uses_email(post):
    db = DB(); a = person(db); db.run("INSERT INTO users(email,role) VALUES('own@example.com','owner')")
    db.escalate(a, "2026-09-07", "normal", "x"); N.tick(db, 1e10); assert not Phone.got
    db.escalate(a, "2026-09-07", "urgent", "x"); Phone.down = Mailbox.down = True; N.tick(db, 1e10)
    assert N.status(db)["push_error"] and N.status(db)["mail_error"]
    Mailbox.down = False; N.tick(db, 1e10 + 61); assert len(Mailbox.got) == 1 and not Phone.got
    Phone.down = False; N.tick(db, 1e10 + 61 + 901); assert len(Phone.got) == 1 and not N.status(db)["push_error"]


def test_alerts_slow_down_but_never_stop_until_handled(post):
    db = DB(); n = db.escalate(person(db), "2026-09-07", "urgent", "x")
    for i in range(12):
        N.tick(db, 1e10 + i * 901)
    assert len(Phone.got) == N.OFTEN == 12
    t = 1e10 + 11 * 901
    N.tick(db, t + 1800); assert len(Phone.got) == 12
    for h in range(1, 25):
        N.tick(db, t + h * 3601)
    assert len(Phone.got) == 36
    owner.resolve(db, n); N.tick(db, t + 1e6); assert len(Phone.got) == 36


def link(kind):
    clean = [m.replace("=\r\n", "") for m in Mailbox.got]
    return re.findall(f"#{kind}-([\\w-]+)", "".join(clean))[-1]  # the newest one


def test_confirm_reset_and_retry_by_email(post):
    db = DB(); t = A.signup(db, "mo@example.com", PW, "1"); Mailbox.down = True; N.tick(db); assert not Mailbox.got
    Mailbox.down = False; N.tick(db, __import__("time").time() + 40); u = A.who(db, t)
    assert not db.all("SELECT * FROM outbox")
    with pytest.raises(A.Denied, match="Confirm"):
        A.may_pay(u)
    k = link("confirm")
    with pytest.raises(A.Denied):
        A.use_reset(db, k, "another good 1", "1")  # a confirm link can't change a password
    A.confirm(db, k, "1"); A.may_pay(A.who(db, t))
    n = len(Mailbox.got); assert A.forgot(db, "nobody@example.com", "1") == A.forgot(db, "mo@example.com", "1")
    N.tick(db); assert len(Mailbox.got) == n + 1
    A.use_reset(db, link("reset"), "another good 1", "1"); assert not A.who(db, t)
    N.tick(db); assert "was just changed" in Mailbox.got[-1]
    for _ in range(2):
        A.forgot(db, "mo@example.com", "9")
    with pytest.raises(A.Denied, match="Too many"):
        A.forgot(db, "mo@example.com", "9")


def test_payment_waits_for_a_confirmed_email_over_http(web, stripe_on, post):
    make, d = web; c = make(); c.do("signup", email="new@example.com", password=PW)
    d.run("UPDATE clients SET ticker='NEWT',name='Nel',sector='IRON',plan='listed',per_week=3,status='awaiting_payment' WHERE id=(SELECT client_id FROM users WHERE email='new@example.com')")
    r = c.do("pay"); assert r.status_code == 400 and "Confirm your email" in r.json()["error"]
    N.tick(d); r = make().do("confirm", token=link("confirm")); assert r.json()["role"] is None  # opening it elsewhere doesn't sign you in
    assert c.do("pay").json()["url"].startswith("https://checkout")
    assert "on its way" in make().do("forgot", email="x@example.com").json()["message"]
    own = make("owner@example.com"); assert "Sent" in own.do("test_alert").json()["message"] and Phone.got
    assert make("ana@example.com").do("test_alert").status_code == 400


def test_public_server_refuses_to_start_without_a_key(tmp_path):
    import os, subprocess, sys
    app = os.path.join(os.path.dirname(__file__), "../../app")
    r = subprocess.run([sys.executable, "-c", "import server"], cwd=app, env={**os.environ, "IIY_URL": "https://a.example", "IIY_DB": str(tmp_path / "x.db"), "IIY_KEY": ""}, capture_output=True, text=True, timeout=30)
    assert r.returncode and "IIY_KEY" in r.stderr
