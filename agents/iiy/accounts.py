"""Sign-in. Passwords are stored only as salted scrypt hashes, and session and reset links only as hashes of themselves."""
import base64, hashlib, hmac, os, re, secrets, threading, time
from . import notify

MEMBER_DAYS, OWNER_DAYS, RESET_MINUTES, CONFIRM_HOURS = 30, 7, 60, 24
N, R_, P = 2 ** 15, 8, 3
DEVICE_DAYS = 180
_GATE = threading.BoundedSemaphore(2)  # one check uses 32 MB, so only two at a time or a small server runs out of memory
WRONG = "That email and password don't match."


class Denied(ValueError):
    pass


def hash_password(pw, salt=None):
    salt = salt or os.urandom(16)
    if not _GATE.acquire(timeout=10):
        raise Denied("Lots of people are signing in right now. Try again in a minute.")
    try:
        h = hashlib.scrypt(pw.encode(), salt=salt, n=N, r=R_, p=P, maxmem=128 * N * R_ * 2)
    finally:
        _GATE.release()
    return base64.b64encode(salt).decode() + "$" + base64.b64encode(h).decode()


_DUMMY = hash_password(secrets.token_hex())
_digest = lambda t: hashlib.sha256(t.encode()).hexdigest()
_clean = lambda e: e.strip().lower()


def _matches(pw, stored):
    return hmac.compare_digest(hash_password(pw, base64.b64decode(stored.split("$")[0])), stored)


def limit(db, key, most, minutes, sorry="Too many tries. Wait a while and try again."):
    """Count one attempt. Refuse when there have been too many. Counting and adding happen together, so a burst can't slip past."""
    now = time.time()
    with db.all_or_nothing():
        db.run("DELETE FROM attempts WHERE at<?", now - 86400)
        full = db.one("SELECT COUNT(*) n FROM attempts WHERE key=? AND at>?", key, now - minutes * 60)["n"] >= most
        if not full:
            db.run("INSERT INTO attempts VALUES(?,?)", key, now)
    if full:
        raise Denied(sorry)


def check_password(pw):
    if not 10 <= len(pw) <= 200:
        raise Denied("Use a password of at least 10 characters.")
    if len(set(pw)) < 5 or pw.lower() in ("1234567890", "password123", "qwertyuiop", "password1234", "investinyou"):
        raise Denied("That password is too easy to guess.")


def _session(db, user):
    token = secrets.token_urlsafe(32)
    db.run("DELETE FROM sessions WHERE expires<?", time.time())
    db.run("INSERT INTO sessions VALUES(?,?,?)", _digest(token), user["id"], time.time() + 86400 * (OWNER_DAYS if user["role"] == "owner" else MEMBER_DAYS))
    return token


def signup(db, email, pw, ip):
    limit(db, f"signup:{ip}", 5, 60)
    email = _clean(email)
    if not re.fullmatch(r"[^@\s]{1,64}@[^@\s]+\.[^@\s]{2,}", email) or len(email) > 200:
        raise Denied("Check your email address.")
    check_password(pw)
    if db.one("SELECT 1 FROM users WHERE email=?", email):
        raise Denied("There is already an account with that email. Sign in instead.")
    hashed = hash_password(pw)
    cid = db.run("INSERT INTO clients(name,status) VALUES('','lead')")
    uid = db.run("INSERT INTO users(email,password,role,client_id) VALUES(?,?,'member',?)", email, hashed, cid)
    send_confirm(db, uid)
    return _session(db, db.one("SELECT * FROM users WHERE id=?", uid))


def login(db, email, pw, ip, device=None):
    """Wrong guesses from strangers lock the account to strangers only. A device that has signed in before keeps its own count,
    so nobody can shut the owner out by guessing at their address."""
    email = _clean(email)
    limit(db, f"ip:{ip}", 30, 15)
    u = db.one("SELECT * FROM users WHERE email=?", email)
    limit(db, f"device:{_digest(device)}" if known(db, u, device) else f"login:{email}", 6, 15)
    # hash either way, so the time taken doesn't reveal who has an account
    if not _matches(pw[:200], (u and u["password"]) or _DUMMY) or not u or not u["password"]:
        raise Denied(WRONG)
    db.run("DELETE FROM attempts WHERE key=?", f"device:{_digest(device)}" if known(db, u, device) else f"login:{email}")
    return _session(db, u)


def known(db, u, device):
    return bool(u and device and db.one("SELECT 1 FROM devices WHERE token=? AND user_id=? AND at>?", _digest(device), u["id"], time.time() - 86400 * DEVICE_DAYS))


def remember(db, u, device=None):
    """Note this device after a sign-in. Returns the token for its cookie."""
    device = device if known(db, u, device) else secrets.token_urlsafe(32)
    db.run("DELETE FROM devices WHERE at<?", time.time() - 86400 * DEVICE_DAYS)
    db.run("INSERT INTO devices VALUES(?,?,?) ON CONFLICT(token) DO UPDATE SET at=excluded.at", _digest(device), u["id"], time.time())
    return device


def who(db, token):
    return db.one("SELECT u.* FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token=? AND s.expires>?", _digest(token), time.time()) if token else None


def logout(db, token):
    db.run("DELETE FROM sessions WHERE token=?", _digest(token or ""))


def _set_password(db, uid, pw):
    check_password(pw)
    db.run("UPDATE users SET password=? WHERE id=?", hash_password(pw), uid)
    db.run("DELETE FROM sessions WHERE user_id=?", uid)
    db.run("DELETE FROM devices WHERE user_id=?", uid)
    db.run("DELETE FROM resets WHERE user_id=? AND kind='reset'", uid)
    u = db.one("SELECT * FROM users WHERE id=?", uid)
    notify.mail(db, u["email"], "Your password was changed", f"The password for your {notify.BRAND} account was just changed. If that wasn't you, reply to your team straight away or reset it here:\n\n" + notify.url())
    return _session(db, u)


def change_password(db, user, old, new):
    limit(db, f"change:{user['id']}", 6, 15)
    if not _matches(old[:200], user["password"]):
        raise Denied("Your current password isn't right.")
    return _set_password(db, user["id"], new)


def reset_link(db, uid):
    """A one-time link the owner passes on. Making a new one cancels the last."""
    return _token(db, uid, "reset", RESET_MINUTES * 60)


def _token(db, uid, kind, seconds):
    token = secrets.token_urlsafe(32)
    db.run("DELETE FROM resets WHERE user_id=? AND kind=?", uid, kind)
    db.run("INSERT INTO resets(token,user_id,expires,kind) VALUES(?,?,?,?)", _digest(token), uid, time.time() + seconds, kind)
    return token


def forgot(db, email, ip):
    """Email a reset link. The answer is the same whether or not the account exists."""
    if not notify.mail_on():
        raise Denied("Email isn't set up yet. Ask the team for a new sign-in link.")
    email = _clean(email)
    limit(db, f"forgot:{ip}", 10, 60)
    limit(db, f"forgot:{email}", 3, 60)
    u = db.one("SELECT * FROM users WHERE email=?", email)
    if u:
        notify.mail(db, u["email"], f"Reset your {notify.BRAND} password", f"Choose a new password here. The link works once, for one hour:\n\n{notify.url()}/#reset-{reset_link(db, u['id'])}\n\nIf you didn't ask for this, you can ignore it.", hours=1)
    return "If that email has an account, a link is on its way."


def send_confirm(db, uid):
    u = db.one("SELECT * FROM users WHERE id=?", uid)
    if notify.mail_on() and not u["verified"]:
        notify.mail(db, u["email"], f"Confirm your email for {notify.BRAND}", f"Confirm this is your email address. The link works for 24 hours:\n\n{notify.url()}/#confirm-{_token(db, uid, 'confirm', CONFIRM_HOURS * 3600)}\n\nIf you didn't sign up, you can ignore this.")


def resend(db, user):
    limit(db, f"resend:{user['id']}", 3, 60)
    send_confirm(db, user["id"])
    return "Sent. Check your inbox and spam folder."


def confirm(db, token, ip):
    limit(db, f"confirm:{ip}", 20, 60)
    r = db.one("SELECT * FROM resets WHERE token=? AND kind='confirm' AND expires>?", _digest(token), time.time())
    if not r:
        raise Denied("That link has expired or was already used. Sign in to get a new one.")
    db.run("UPDATE users SET verified=1 WHERE id=?", r["user_id"])
    db.run("DELETE FROM resets WHERE user_id=? AND kind='confirm'", r["user_id"])


def may_pay(user):
    if notify.mail_on() and not user["verified"]:
        raise Denied("Confirm your email first. We sent you a link.")


def use_reset(db, token, pw, ip):
    limit(db, f"reset:{ip}", 10, 60)
    r = db.one("SELECT * FROM resets WHERE token=? AND kind='reset' AND expires>?", _digest(token), time.time())
    if not r:
        raise Denied("That link has expired or was already used. Ask for a new one.")
    return _set_password(db, r["user_id"], pw)


def first_owner(db, email):
    """A setup link while the owner has no password yet, otherwise nothing."""
    if db.one("SELECT 1 FROM users WHERE role='owner' AND password IS NOT NULL AND password!=''"):
        return None
    return make_owner(db, email)


def check_invite(db, given, wanted, ip):
    if wanted:
        limit(db, f"invite:{ip}", 10, 60)
        if not hmac.compare_digest(given.strip().lower().encode(), wanted.strip().lower().encode()):
            raise Denied("That invite code isn't right.")


def make_owner(db, email):
    email = _clean(email)
    u = db.one("SELECT * FROM users WHERE email=?", email)
    if u and u["role"] != "owner":
        raise Denied("That email belongs to a member. Use a different one for the owner.")
    return reset_link(db, u["id"] if u else db.run("INSERT INTO users(email,role) VALUES(?,'owner')", email))
