"""Encrypts what members tell us before it is written to disk. Set IIY_KEY (make one with `python -m iiy new-key`).
Lose the key and the text is gone for good, so keep a copy somewhere safe, away from the database and its backups."""
import os
from functools import lru_cache

MARK = "enc1:"
# every column that can hold a member's own words, health details, or an agent's notes about them
SEALED = {"clients": ["goal", "health_flags", "notes"], "events": ["detail"], "training_plans": ["plan"], "messages": ["text"], "threads": ["content"], "escalations": ["reason"],
          "approvals": ["payload"], "posts": ["text", "note"], "reports": ["text"], "audit": ["input"], "outbox": ["body"]}


class KeyProblem(SystemExit):
    pass


def on():
    return bool(os.environ.get("IIY_KEY"))


@lru_cache(4)
def _box(keys):
    from cryptography.fernet import Fernet, MultiFernet
    try:
        return MultiFernet([Fernet(k.strip()) for k in keys.split(",")])  # the first locks, any can open
    except ValueError:
        raise KeyProblem("IIY_KEY isn't a valid key. Make one with: python -m iiy new-key") from None


def new_key():
    from cryptography.fernet import Fernet
    return Fernet.generate_key().decode()


def seal(v):
    return MARK + _box(os.environ["IIY_KEY"]).encrypt(str(v).encode()).decode() if on() and v not in (None, "") else v


def unseal(v):
    if not (isinstance(v, str) and v.startswith(MARK) and on()):
        return v
    from cryptography.fernet import InvalidToken
    try:
        return _box(os.environ["IIY_KEY"]).decrypt(v[len(MARK):].encode()).decode()
    except InvalidToken:
        return "[could not be read]"


def check(db):
    """Refuse to run with a missing or wrong key. Turning a key on encrypts what is already there."""
    r = db.con.execute("SELECT value FROM settings WHERE key='key_check'").fetchone()
    if r and (not on() or unseal(r[0]) != "ok"):
        raise KeyProblem("This database is encrypted and IIY_KEY is " + ("the wrong key." if on() else "not set."))
    if r or not on():
        return
    db.con.execute("PRAGMA secure_delete=ON")
    for t, cols in SEALED.items():
        for c in cols:
            db.con.execute(f"UPDATE {t} SET {c}=seal({c}) WHERE {c} IS NOT NULL AND {c}!='' AND {c} NOT LIKE '{MARK}%'")
    db.con.execute("INSERT INTO settings VALUES('key_check',seal('ok'))")
    db.con.commit()
    db.con.execute("VACUUM")  # also clears old plain copies from the file
    db.con.execute("PRAGMA wal_checkpoint(TRUNCATE)")
