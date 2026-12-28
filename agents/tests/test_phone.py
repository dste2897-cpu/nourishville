"""Reminders on a member's own phone: private, encrypted, on time, and only when a planned day is still waiting."""
import json, struct, time
from datetime import datetime
from zoneinfo import ZoneInfo
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from test_nourish import APP, Person, n  # noqa: F401
from iiy import phone

NY = ZoneInfo("America/New_York")
at = lambda h, m=0, d=28: datetime(2026, 12, d, h, m, tzinfo=NY).timestamp()  # the 28th is a Monday


class Phone:
    def __init__(self, name="p1", host="fcm.googleapis.com"):
        self.k, self.auth = ec.generate_private_key(ec.SECP256R1()), b"0123456789abcdef"
        self.pub = self.k.public_key().public_bytes(phone.RAW, phone.POINT)
        self.sub = {"endpoint": f"https://{host}/send/{name}", "keys": {"p256dh": phone.b64(self.pub), "auth": phone.b64(self.auth)}}

    def read(self, data):
        salt, size, n = data[:16], *struct.unpack("!IB", data[16:21])
        pub, body = data[21:21 + n], data[21 + n:]
        ikm = phone._mac(phone._mac(self.auth, self.k.exchange(ec.ECDH(), ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), pub))), b"WebPush: info\0" + self.pub + pub + b"\1")
        prk = phone._mac(salt, ikm)
        out = AESGCM(phone._mac(prk, b"Content-Encoding: aes128gcm\0\1")[:16]).decrypt(phone._mac(prk, b"Content-Encoding: nonce\0\1")[:12], body, None)
        assert out[-1:] == b"\2"
        return json.loads(out[:-1])


@pytest.fixture
def post(monkeypatch):
    got = []; answer = {"code": 201}
    monkeypatch.setattr(phone, "post", lambda e, d, h: got.append((e, d, h)) or answer["code"])
    got_answer = answer
    return got, got_answer


def test_the_standards_own_example():
    """RFC 8291, appendix A: our encryption gives exactly the published bytes."""
    mine = ec.derive_private_key(int.from_bytes(phone.unb("yfWPiYE-n46HLnH0KqZOF1fJJU3MYrct3AELtAQ-oRw"), "big"), ec.SECP256R1())
    out = phone.lock(b"When I grow up, I want to be a watermelon", "BCVxsr7N_eNgVRqvHtD0zTZsEc6-VV-JvLexhqUzORcxaOzi6-AYWXvTBHm4bjyPjs7Vd8pZGH6SRpkNtoIAiw4", "BTBZMqHH6r4Tts7J_aSIgg", mine, phone.unb("DGv6ra1nlYgDCS1FRnbzlw"))
    assert phone.b64(out) == "DGv6ra1nlYgDCS1FRnbzlwAAEABBBP4z9KsN6nGRTbVYI_c7VJSPQTBtkgcy27mlmlMoZIIgDll6e3vCYLocInmYWAmS6TlzAC8wEqKK6PBru3jl7A_yl95bQpu6cVPTpK4Mqgkf1CXztLVBSt2Ks3oZwbuwXPXLWyouBWLVWGNWQexSgSxsj_Qulcy4a-fN"


def test_only_a_planned_day_that_is_still_waiting(n, post):
    got, answer = post; a, p = Person(n, "a@example.com"), Phone(); db = n.DB(n.PATH)
    go = lambda t: (got.clear(), phone.tick(db, "https://x.example", t))[1]
    put = lambda doc, **i: a.do("save", doc=doc, items={k.replace("_", "-"): {**v, "u": int(time.time() * 1000)} for k, v in i.items()}).status_code == 200
    assert a.do("push", op="on", sub=p.sub, tz="America/New_York").status_code == 200
    assert go(at(22)) == 0, "no routine, no message"
    assert put("profile", rou={"v": [{"from": "2026-12-01", "on": [0, 1, 2, 3, 4, 5]}]})
    assert go(at(20, 30)) == 0 and go(at(21, 5)) == 1 and go(at(21, 30)) == 0, "once when 3 hours are left"
    first = got; assert go(at(23, 10)) == 1; m = p.read(got[0][1])
    assert m["title"] == "50 minutes left today" and m["face"] == "sad" and got[0][2]["Topic"] == "routine" and "weight" not in json.dumps(m).lower()
    assert go(at(23, 30)) == 0 and go(at(23, 55)) == 0 and go(at(21, 5, 27)) == 0, "never twice, never too late to do anything, never on a rest day"
    # the clock is theirs, not the server's
    a.do("push", op="on", sub=p.sub, tz="America/Los_Angeles"); assert go(at(22, 0, 29)) == 0 and go(at(0, 30, 30)) == 1
    a.do("push", op="on", sub=p.sub, tz="America/New_York")
    put("2026-12-30", w1={"t": "move", "m": 6}); assert go(at(21, 30, 30)) == 1, "six minutes is not ten"
    put("2026-12-30", w2={"t": "move", "m": 5}); assert go(at(23, 15, 30)) == 0, "done, so it stops"
    put("2026-12-30", w2={"t": "move", "m": 5, "del": True}); assert go(at(23, 15, 30)) == 1
    put("profile", brk_a={"from": "2026-12-31", "to": "2027-01-01"}); assert go(at(21, 30, 31)) == 0
    put("profile", brk_a={"from": "2026-12-31", "to": "2027-01-01", "del": True}, hold={"on": True}); assert go(at(21, 30, 31)) == 0
    put("profile", hold={"on": False}); assert go(at(21, 30, 31)) == 1


def test_a_failed_message_is_tried_again_and_a_gone_phone_is_forgotten(n, post):
    got, answer = post; a, p = Person(n, "a@example.com"), Phone(); db = n.DB(n.PATH)
    a.do("save", doc="profile", items={"rou": {"v": [{"from": "2026-12-01", "on": [0]}], "u": 1}}); a.do("push", op="on", sub=p.sub, tz="America/New_York")
    answer["code"] = 503; assert phone.tick(db, "https://x.example", at(21, 5)) == 0 and phone.tick(db, "https://x.example", at(21, 7)) == 0 and len(got) == 1
    answer["code"] = 201; assert phone.tick(db, "https://x.example", at(21, 20)) == 1
    answer["code"] = 410; phone.tick(db, "https://x.example", at(23, 5)); assert not db.one("SELECT 1 FROM phones")


def test_setup_is_private_and_safe(n, post, monkeypatch):
    got, _ = post; a, b, p = Person(n, "a@example.com"), Person(n, "b@example.com"), Phone(); db = n.DB(n.PATH)
    k = a.do("push", op="key").json()["key"]; assert len(phone.unb(k)) == 65 and b.do("push", op="key").json()["key"] == k
    for bad in ("http://fcm.googleapis.com/x", "https://127.0.0.1/x", "https://fcm.googleapis.com.evil.example/x", "https://evilpush.apple.com.example/x", "https://fcm.googleapis.com:8443/x", "https://a@fcm.googleapis.com/x"):
        assert a.do("push", op="on", sub={**p.sub, "endpoint": bad}, tz="x").status_code == 400, bad
    assert a.do("push", op="on", sub={"endpoint": p.sub["endpoint"], "keys": {"p256dh": "AAAA", "auth": "AAAA"}}).status_code == 400
    assert a.do("push", op="test", sub=p.sub).status_code == 400, "not before it is on"
    a.do("push", op="on", sub=p.sub, tz="Not/AZone"); raw = db.con.execute("SELECT data FROM phones").fetchone()[0]; assert "googleapis" not in str(raw)
    assert "seconds" in a.do("push", op="test", sub=p.sub).json()["message"] and p.read(got[0][1])["title"] == "Hi, it's Brocci!"
    # the signature is ours, for that push service only
    t = got[0][2]["Authorization"].split("t=")[1].split(",")[0]; h, c, s = t.split("."); s = phone.unb(s)
    ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), phone.unb(k)).verify(encode_dss_signature(int.from_bytes(s[:32], "big"), int.from_bytes(s[32:], "big")), f"{h}.{c}".encode(), ec.ECDSA(hashes.SHA256()))
    assert json.loads(phone.unb(c))["aud"] == "https://fcm.googleapis.com"
    # someone else signs in on the same phone: it moves to them
    b.do("push", op="on", sub=p.sub, tz="America/New_York"); assert [r["user_id"] for r in db.all("SELECT user_id FROM phones")] == [int(b.id)]
    a.do("push", op="off", sub=p.sub); assert db.one("SELECT 1 FROM phones"); b.do("delete_account", password="correct horse battery"); assert not db.one("SELECT 1 FROM phones")
    for i in range(7): a.do("push", op="on", sub=Phone(f"q{i}").sub, tz="America/New_York")
    assert db.one("SELECT COUNT(*) n FROM phones")["n"] == phone.MOST


def test_the_app_can_be_added_to_a_home_screen(n):
    a = Person(n, "a@example.com"); m = a.c.get("/app.webmanifest"); assert m.json()["display"] == "standalone" and m.headers["content-type"].startswith("application/manifest+json")
    assert a.c.get("/icon.png").content[:4] == b"\x89PNG" and a.c.get("/icon.png?panic").content != a.c.get("/icon.png").content
    w = a.c.get("/sw.js"); assert "push" in w.text and "javascript" in w.headers["content-type"]
    page = a.c.get("/"); assert "app.webmanifest" in page.text and "worker-src 'self'" in page.headers["content-security-policy"]
