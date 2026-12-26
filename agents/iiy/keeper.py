"""Keeps the town running while nobody is watching: works out which nights are due, runs them, and backs up the database."""
import os, shutil, sqlite3, sys, time
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from . import notify, runtime

HOUR, NIGHTS, SUNDAYS, CATCH_UP = 4, 5, 2, 7  # 4am local time, backups kept (the latest nights, then earlier Sundays), most missed nights to make up
KEEP = NIGHTS + SUNDAYS
LOW_DISK = 0.2  # warn when less than this is free


def zone():
    name = (os.environ.get("IIY_TZ") or "America/New_York").strip()
    try:
        return ZoneInfo(name)
    except (KeyError, ValueError, OSError):
        raise SystemExit(f"IIY_TZ is '{name}', which isn't a time zone. Use one like America/New_York, America/Chicago, America/Denver or America/Los_Angeles.") from None


def today():
    return date.fromisoformat(os.environ["IIY_TODAY"]) if os.environ.get("IIY_TODAY") else datetime.now(zone()).date()


def due(db, now=None):
    """The finished days whose nightly work has not been done yet, oldest first."""
    now = now or datetime.now(zone())
    last = now.date() - timedelta(days=1)
    if now.hour < HOUR:
        last -= timedelta(days=1)
    done = db.setting("last_night")
    first = date.fromisoformat(done) + timedelta(days=1) if done else last
    first = max(first, last - timedelta(days=CATCH_UP - 1))
    return [first + timedelta(days=i) for i in range((last - first).days + 1)]


def tick(db, path, now=None, api=None):
    """Called every few minutes. Does nothing unless a night is due. Returns the days it ran."""
    days = due(db, now)
    if not days:
        return []
    backup(db, path, days[-1])
    ai = bool(api or os.environ.get("ANTHROPIC_API_KEY"))
    for d in days:
        # after an outage, only Sundays and the latest night are worth the agents' time
        runtime.nightly(db, d, api, agents=ai and bool(db.one("SELECT 1 FROM clients WHERE start_date IS NOT NULL")) and (d == days[-1] or d.weekday() == 6))
        db.set("last_night", str(d))
    space(db, path, days[-1])
    return days


def warn(db, day, text):
    """Something wrong with the computer itself. The phone first, because a full disk can stop it being written down."""
    try:
        notify.tell_owner(db, f"{notify.BRAND}: check your town", "The town's computer needs a look. Open the app.", by_email=True)
        db.raise_once("system", None, str(day), "normal", "[system] " + text)
    except sqlite3.Error as e:
        print("Could not save a warning:", type(e).__name__, file=sys.stderr, flush=True)


def space(db, path, day):
    folder = Path(path).resolve().parent
    if str(path) != ":memory:" and os.path.ismount(folder):  # only a disk of the town's own
        d = shutil.disk_usage(folder)
        if d.free < LOW_DISK * d.total:
            warn(db, day, f"The disk is {100 - round(100 * d.free / d.total)}% full. Make it bigger in Render before it fills up.")


def backup(db, path, day):
    """A clean copy next to the database. A plain copy of a live database file, or a disk snapshot, can be broken."""
    if str(path) == ":memory:":
        return
    folder = Path(path).resolve().parent / "backups"
    try:
        folder.mkdir(mode=0o700, exist_ok=True)
        tmp = folder / "unfinished"
        tmp.unlink(missing_ok=True)
        copy = sqlite3.connect(tmp)
        try:
            db.con.backup(copy)
            if copy.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                raise sqlite3.DatabaseError("the copy is damaged")
        finally:
            copy.close()
        os.replace(tmp, folder / f"{day}.db")
        kept = sorted(folder.glob("????-??-??.db"))
        older = [f for f in kept[:-NIGHTS] if date.fromisoformat(f.stem).weekday() == 6][-SUNDAYS:]
        for old in kept[:-NIGHTS]:
            if old not in older:
                old.unlink()
        db.set("last_backup", str(day))
    except (OSError, sqlite3.Error) as e:
        print("Backup problem:", type(e).__name__, file=sys.stderr, flush=True)
        warn(db, day, f"Last night's backup failed ({type(e).__name__}). Check that the disk isn't full.")


def restore(path, file):
    """Put a backup back. What is there now is saved first, and a bad file changes nothing. Works while the town is running."""
    from .db import DB
    file = Path(file)
    if not file.is_file():
        raise SystemExit(f"There is no file called {file}.")
    src = sqlite3.connect(f"{file.resolve().as_uri()}?mode=ro", uri=True)
    try:
        if src.execute("PRAGMA quick_check").fetchone()[0] != "ok" or not src.execute("SELECT 1 FROM sqlite_master WHERE name='clients'").fetchone():
            raise SystemExit("That file isn't a good backup of the town. Nothing was changed.")
        test = DB()
        src.backup(test.con)
        from . import vault
        vault.check(test)  # stops here if the key can't open it
        now = DB(path)
        saved = Path(path).resolve().parent / "backups" / f"before-restore-{int(time.time())}.db"
        saved.parent.mkdir(mode=0o700, exist_ok=True)
        copy = sqlite3.connect(saved)
        now.con.backup(copy)
        copy.close()
        src.backup(now.con)
        now.con.close()
    except sqlite3.Error as e:
        raise SystemExit(f"That file could not be used ({type(e).__name__}). Nothing was changed.") from None
    finally:
        src.close()
    db = DB(path)
    last = db.one("SELECT COALESCE(MAX(id),0) n FROM approvals")["n"]
    db.set("restored", f"{last}.{int(time.time())}")  # see payments.before_restore
    db.run("DELETE FROM sessions")  # everyone signs in again, so an old sign-in can't come back to life
    db.escalate(None, str(today()), "normal", "[system] The town was put back from a backup. In Stripe, check payments, refunds and cancellations made since then.")
    return saved
