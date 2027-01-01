"""Encrypts what members tell us before it is written to disk. Set IIY_KEY (make one with `python -m iiy new-key`).
Lose the key and the text is gone for good, so keep a copy somewhere safe, away from the database and its backups."""
import json, os
from functools import lru_cache

MARK = "enc1:"
# every column that can hold a member's own words, health details, or an agent's notes about them
SEALED = {"clients": ["sector", "equipment", "goal", "health_flags", "notes"], "events": ["detail"], "sits": ["goal"], "training_plans": ["plan"], "messages": ["text"], "threads": ["content"], "escalations": ["reason"],
          "approvals": ["payload"], "posts": ["sector", "text", "note"], "reports": ["text"], "audit": ["input"], "outbox": ["body"], "logs": ["data"], "cards": ["data"], "feed": ["data"], "phones": ["data"], "feedback": ["text"]}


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
    s = dict(db.con.execute("SELECT key,value FROM settings WHERE key IN ('key_check','sealed')").fetchall())
    r, now = "key_check" in s, json.dumps(SEALED)
    if r and (not on() or unseal(s["key_check"]) != "ok"):
        raise KeyProblem("This database is encrypted and IIY_KEY is " + ("the wrong key." if on() else "not set."))
    if not on() or (r and s.get("sealed") == now):
        return
    db.con.execute("PRAGMA secure_delete=ON")
    for t, cols in SEALED.items():
        for c in cols:
            db.con.execute(f"UPDATE {t} SET {c}=seal({c}) WHERE {c} IS NOT NULL AND {c}!='' AND {c} NOT LIKE '{MARK}%'")
    db.con.execute("INSERT OR IGNORE INTO settings VALUES('key_check',seal('ok'))")
    db.con.execute("INSERT OR REPLACE INTO settings VALUES('sealed',?)", (now,))
    db.con.commit()
    db.con.execute("VACUUM")  # also clears old plain copies from the file
    db.con.execute("PRAGMA wal_checkpoint(TRUNCATE)")


def rekey(db):
    """Lock everything again with the first key in IIY_KEY, so the old one can be thrown away. All or nothing."""
    box = _box(os.environ["IIY_KEY"])
    db.con.create_function("rekey", 1, lambda v: MARK + box.rotate(v[len(MARK):].encode()).decode())
    db.con.execute("PRAGMA secure_delete=ON")
    n = 0
    with db.all_or_nothing():
        for t, cols in {**SEALED, "settings": ["value"]}.items():
            for c in cols:
                n += db.con.execute(f"UPDATE {t} SET {c}=rekey({c}) WHERE {c} LIKE '{MARK}%'").rowcount
    db.con.execute("VACUUM")
    db.con.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    return n
