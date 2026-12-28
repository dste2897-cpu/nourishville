"""Reminders to a member's own phone, through the phone maker's push service (Web Push: RFC 8291, 8188 and 8292).
Only for people who turned them on. The message is encrypted for that one phone, and says how long is left and nothing about anyone's health."""
import base64, json, os, struct, sys, time, urllib.error, urllib.request
from datetime import datetime, timedelta
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo
from cryptography.hazmat.primitives import hashes, hmac, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# the push services of Chrome, Firefox, Safari and Edge. Nothing else is ever contacted
HOSTS = ("fcm.googleapis.com", "updates.push.services.mozilla.com", ".push.apple.com", ".notify.windows.com")
MOST, POINT, RAW = 5, serialization.PublicFormat.UncompressedPoint, serialization.Encoding.X962
b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=").decode()
unb = lambda s: base64.urlsafe_b64decode(str(s) + "=" * (-len(str(s)) % 4))


def _mac(key, data):
    h = hmac.HMAC(key, hashes.SHA256())
    h.update(data)
    return h.finalize()


def key(db):
    """This town's own signing key, made once and kept encrypted."""
    from . import vault
    pem = vault.unseal(db.setting("push_key") or "")
    if not pem:
        pem = ec.generate_private_key(ec.SECP256R1()).private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()
        db.set("push_key", vault.seal(pem))
    return serialization.load_pem_private_key(pem.encode(), None)


def public(db):
    return b64(key(db).public_key().public_bytes(RAW, POINT))


def lock(text, p256dh, auth, mine=None, salt=None):
    """Encrypt for one phone (aes128gcm)."""
    theirs, mine, salt = unb(p256dh), mine or ec.generate_private_key(ec.SECP256R1()), salt or os.urandom(16)
    pub = mine.public_key().public_bytes(RAW, POINT)
    shared = mine.exchange(ec.ECDH(), ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), theirs))
    ikm = _mac(_mac(unb(auth), shared), b"WebPush: info\0" + theirs + pub + b"\1")
    prk = _mac(salt, ikm)
    cek, nonce = _mac(prk, b"Content-Encoding: aes128gcm\0\1")[:16], _mac(prk, b"Content-Encoding: nonce\0\1")[:12]
    return salt + struct.pack("!IB", 4096, len(pub)) + pub + AESGCM(cek).encrypt(nonce, text + b"\2", None)


def ticket(db, endpoint, site):
    """Proves to the push service that the message comes from this town."""
    u, k, j = urlsplit(endpoint), key(db), lambda o: b64(json.dumps(o, separators=(",", ":")).encode())
    t = j({"typ": "JWT", "alg": "ES256"}) + "." + j({"aud": f"{u.scheme}://{u.netloc}", "exp": int(time.time()) + 12 * 3600, "sub": site})
    r, s = decode_dss_signature(k.sign(t.encode(), ec.ECDSA(hashes.SHA256())))
    return f"vapid t={t}.{b64(r.to_bytes(32, 'big') + s.to_bytes(32, 'big'))}, k={public(db)}"


def fine(sub):
    """Only a real push address and real keys are kept."""
    try:
        u, k = urlsplit(sub["endpoint"]), sub["keys"]
        ok = u.scheme == "https" and not u.username and u.port in (None, 443) and any(u.hostname == h or h[0] == "." and u.hostname.endswith(h) for h in HOSTS)
        ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), unb(k["p256dh"]))
        return {"endpoint": sub["endpoint"], "p256dh": k["p256dh"], "auth": k["auth"]} if ok and len(sub["endpoint"]) < 1000 and len(unb(k["auth"])) == 16 else None
    except (KeyError, TypeError, ValueError, AttributeError):
        return None


class _Stay(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None


def post(endpoint, data, headers):
    """Returns the push service's answer as a number."""
    try:
        with urllib.request.build_opener(_Stay).open(urllib.request.Request(endpoint, data, headers, method="POST"), timeout=10) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def send(db, row, message, seconds, site):
    """True when it was accepted. A phone that has turned reminders off is forgotten."""
    s = json.loads(row["data"])
    code = post(s["endpoint"], lock(json.dumps(message).encode(), s["p256dh"], s["auth"]),
                {"Authorization": ticket(db, s["endpoint"], site), "Content-Encoding": "aes128gcm", "Content-Type": "application/octet-stream", "TTL": str(max(60, int(seconds))), "Urgency": "high", "Topic": "routine"})
    if code in (404, 410):
        db.run("DELETE FROM phones WHERE id=?", row["id"])
    return 200 <= code < 300


# ---------------------------------------------------------------- who still has a workout planned today
def _items(db, uid, doc):
    out = {}
    for r in db.all("SELECT item,data FROM logs WHERE user_id=? AND doc=?" + (" AND (item IN ('rou','hold') OR item LIKE 'brk-%')" if doc == "profile" else ""), uid, doc):
        try:
            x = json.loads(r["data"])
        except ValueError:
            continue
        if isinstance(x, dict) and not x.get("del"):
            out[r["item"]] = x
    return out


def waiting(db, uid, day):
    """The same rule as routine() in the app: today is planned, less than 10 minutes moved, and not on a break or on hold."""
    p, d = _items(db, uid, "profile"), str(day)
    hist = [h for h in ((p.get("rou") or {}).get("v") or []) if isinstance(h, dict) and isinstance(h.get("on"), list) and str(h.get("from")) <= d]
    if not hist or day.weekday() not in max(hist, key=lambda h: h["from"])["on"] or (p.get("hold") or {}).get("on"):
        return False
    if any(k.startswith("brk-") and str(b.get("from")) <= d <= str(b.get("to")) for k, b in p.items()):
        return False
    m = lambda x: x.get("m") if type(x.get("m")) in (int, float) else 0
    return sum(m(x) for x in _items(db, uid, d).values() if x.get("t") == "move") < 10


def words(left):
    h = f"{left // 60} hours" if left >= 120 else "1 hour" if left >= 60 else f"{left} minutes"
    if left <= 60:
        return {"title": f"{h} left today", "body": "Brocci is hoping to see you. A 10-minute walk still counts. If you need rest, rest.", "face": "sad"}
    return {"title": f"Eek! About {round(left / 60)} hours left today", "body": "Today is one of your days. Even 10 minutes keeps your routine going.", "face": "panic"}


def tick(db, site, now=None):
    """One message when 3 hours are left and one when 1 hour is left, by that person's own clock. The second replaces the first."""
    now, sent, seen = now or time.time(), 0, {}
    for row in db.all("SELECT * FROM phones ORDER BY id"):
        try:
            here = datetime.fromtimestamp(now, ZoneInfo(row["tz"]))
            midnight = datetime(here.year, here.month, here.day, tzinfo=here.tzinfo) + timedelta(days=1)
            left = int((midnight.timestamp() - now) // 60)
            stage = "" if left > 180 or left < 12 else "3" if left > 60 else "1"
            mark = f"{here.date()}:{stage}"
            if not stage or row["sent"] == mark or row["next_at"] and row["next_at"] > now:
                continue
            who = row["user_id"], str(here.date())
            if who not in seen:
                seen[who] = waiting(db, row["user_id"], here.date())
            if not seen[who]:
                continue
            ok = send(db, row, words(left), left * 60, site)
            db.run("UPDATE phones SET sent=?, next_at=? WHERE id=?", mark if ok else row["sent"], 0 if ok else now + 600, row["id"])
            sent += ok
        except Exception as e:  # one phone's trouble must not stop the others
            print("Phone reminder problem:", type(e).__name__, file=sys.stderr, flush=True)
            db.run("UPDATE phones SET next_at=? WHERE id=?", now + 600, row["id"])
    return sent
