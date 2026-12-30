import contextlib, json, sqlite3, threading
from . import vault

SCHEMA = """
CREATE TABLE IF NOT EXISTS clients(id INTEGER PRIMARY KEY, ticker TEXT UNIQUE, name TEXT, sector TEXT, goal TEXT,
  plan TEXT, per_week INTEGER, equipment TEXT DEFAULT '', status TEXT DEFAULT 'lead', public INTEGER DEFAULT 0,
  start_date TEXT, health_flags TEXT DEFAULT '', ends_on TEXT, notes TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, client_id INTEGER, date TEXT, kind TEXT, minutes INTEGER DEFAULT 0,
  detail TEXT DEFAULT '', UNIQUE(client_id, date, kind));
CREATE TABLE IF NOT EXISTS prices(client_id INTEGER, date TEXT, close REAL, volume INTEGER, reasons TEXT, PRIMARY KEY(client_id, date));
CREATE TABLE IF NOT EXISTS pauses(id INTEGER PRIMARY KEY, client_id INTEGER, start TEXT, days INTEGER, kind TEXT DEFAULT 'member');
CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY, client_id INTEGER, date TEXT, amount REAL, ref TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS training_plans(id INTEGER PRIMARY KEY, client_id INTEGER, date TEXT, plan TEXT);
CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, client_id INTEGER, date TEXT, sender TEXT, text TEXT);
CREATE TABLE IF NOT EXISTS threads(key TEXT, seq INTEGER, role TEXT, content TEXT, PRIMARY KEY(key, seq));
CREATE TABLE IF NOT EXISTS escalations(id INTEGER PRIMARY KEY, client_id INTEGER, date TEXT, severity TEXT, reason TEXT, status TEXT DEFAULT 'open');
CREATE TABLE IF NOT EXISTS approvals(id INTEGER PRIMARY KEY, client_id INTEGER, date TEXT, kind TEXT, payload TEXT, status TEXT DEFAULT 'waiting');
CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY, client_id INTEGER, date TEXT, sector TEXT, text TEXT, status TEXT DEFAULT 'pending', note TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY, client_id INTEGER, date TEXT, agent TEXT, text TEXT);
CREATE TABLE IF NOT EXISTS usage(id INTEGER PRIMARY KEY, client_id INTEGER, date TEXT, agent TEXT, cost REAL);
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, date TEXT, agent TEXT, client_id INTEGER, tool TEXT, input TEXT, ok INTEGER);
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, email TEXT UNIQUE, password TEXT, role TEXT, client_id INTEGER, verified INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INTEGER, expires REAL);
CREATE TABLE IF NOT EXISTS resets(token TEXT PRIMARY KEY, user_id INTEGER, expires REAL, kind TEXT DEFAULT 'reset');
CREATE TABLE IF NOT EXISTS outbox(id INTEGER PRIMARY KEY, address TEXT, subject TEXT, body TEXT, tries INTEGER DEFAULT 0, next_at REAL, expires REAL);
CREATE TABLE IF NOT EXISTS alerts(escalation_id INTEGER PRIMARY KEY, tries INTEGER DEFAULT 0, next_at REAL);
CREATE TABLE IF NOT EXISTS attempts(key TEXT, at REAL);
CREATE TABLE IF NOT EXISTS billing(client_id INTEGER PRIMARY KEY, customer TEXT, subscription TEXT, checkout TEXT, state TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS stripe_events(id TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS coins(id INTEGER PRIMARY KEY, client_id INTEGER, date TEXT, kind TEXT, amount INTEGER, ref TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS looks(client_id INTEGER PRIMARY KEY, look TEXT);
CREATE TABLE IF NOT EXISTS sits(id INTEGER PRIMARY KEY, client_id INTEGER, date TEXT, room TEXT, spot INTEGER, goal TEXT DEFAULT '', minutes INTEGER,
  started REAL, paused REAL, away REAL DEFAULT 0, ended REAL, done INTEGER DEFAULT 0, waved REAL);
CREATE UNIQUE INDEX IF NOT EXISTS one_sit ON sits(client_id) WHERE ended IS NULL;
CREATE TABLE IF NOT EXISTS phones(id INTEGER PRIMARY KEY, user_id INTEGER, mark TEXT UNIQUE, tz TEXT, data TEXT, sent TEXT DEFAULT '', next_at REAL DEFAULT 0, at REAL);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS logs(user_id INTEGER, doc TEXT, item TEXT, u INTEGER, rev INTEGER, data TEXT, PRIMARY KEY(user_id, doc, item)) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS by_rev ON logs(user_id, rev);
CREATE TABLE IF NOT EXISTS learned(user_id INTEGER, grp TEXT, ex TEXT, offered INTEGER, done INTEGER, PRIMARY KEY(user_id, grp, ex));
CREATE TABLE IF NOT EXISTS ratings(user_id INTEGER, rec TEXT, n INTEGER, tags TEXT DEFAULT '', at REAL, PRIMARY KEY(user_id, rec));
CREATE INDEX IF NOT EXISTS by_recipe ON ratings(rec);
CREATE TABLE IF NOT EXISTS friends(user_id INTEGER, other_id INTEGER, state TEXT, at REAL, PRIMARY KEY(user_id, other_id));
CREATE INDEX IF NOT EXISTS by_other ON friends(other_id);
CREATE TABLE IF NOT EXISTS cards(user_id INTEGER PRIMARY KEY, code TEXT UNIQUE, shown INTEGER DEFAULT 0, data TEXT, at REAL);
CREATE TABLE IF NOT EXISTS feed(id INTEGER PRIMARY KEY, user_id INTEGER, from_id INTEGER, kind TEXT, data TEXT, at REAL);
CREATE INDEX IF NOT EXISTS by_feed ON feed(user_id, id);
CREATE TABLE IF NOT EXISTS gyms(user_id INTEGER PRIMARY KEY, playing INTEGER DEFAULT 0, shields INTEGER DEFAULT 0, safe INTEGER DEFAULT 0, data TEXT, at REAL);
CREATE TABLE IF NOT EXISTS raids(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, from_id INTEGER, kind TEXT, blocked INTEGER DEFAULT 0, at REAL);
CREATE INDEX IF NOT EXISTS by_raid ON raids(user_id, id);
CREATE TABLE IF NOT EXISTS name_reports(user_id INTEGER, by_id INTEGER, name TEXT, at REAL, PRIMARY KEY(user_id, by_id));
CREATE TABLE IF NOT EXISTS barcodes(code TEXT PRIMARY KEY, data TEXT, at REAL);
CREATE TABLE IF NOT EXISTS devices(token TEXT PRIMARY KEY, user_id INTEGER, at REAL);
CREATE INDEX IF NOT EXISTS by_talk ON messages(client_id, id);
CREATE INDEX IF NOT EXISTS by_coins ON coins(client_id, date);
CREATE INDEX IF NOT EXISTS by_payer ON payments(client_id, date);
CREATE INDEX IF NOT EXISTS by_cost ON usage(date);
CREATE INDEX IF NOT EXISTS by_try ON attempts(key, at);
"""
_locks = {}


def turn(key):
    """One lock per key, so two requests from the same person take turns. The server runs as one process."""
    return _locks.setdefault(key, threading.Lock())



def _open(row):
    return {k: vault.unseal(row[k]) for k in row.keys()}


class DB:
    def __init__(self, path=":memory:"):
        self.con, self.busy = sqlite3.connect(path, timeout=15), False
        self.con.row_factory = sqlite3.Row
        if path != ":memory:":
            self.con.execute("PRAGMA journal_mode=WAL")
        self.con.create_function("seal", 1, vault.seal)
        self.con.executescript(SCHEMA)
        vault.check(self)

    def all(self, sql, *a):
        return [_open(r) for r in self.con.execute(sql, a)]

    def one(self, sql, *a):
        r = self.con.execute(sql, a).fetchone()
        return _open(r) if r else None

    def run(self, sql, *a):
        cur = self.con.execute(sql, a)
        self.commit()
        return cur.lastrowid

    def change(self, sql, *a):
        """Like run, but returns how many rows changed."""
        n = self.con.execute(sql, a).rowcount
        self.commit()
        return n

    def commit(self):
        if not self.busy:
            self.con.commit()

    @contextlib.contextmanager
    def all_or_nothing(self):
        """Everything inside is saved together or not at all. Never call another service from in here."""
        if self.busy:
            yield
            return
        self.con.execute("BEGIN IMMEDIATE")
        self.busy = True
        try:
            yield
        except BaseException:
            self.busy = False
            self.con.rollback()
            raise
        self.busy = False
        self.con.commit()

    def client(self, cid):
        return self.one("SELECT * FROM clients WHERE id=?", cid)

    def by_ticker(self, t):
        return self.one("SELECT * FROM clients WHERE ticker=?", t.upper().lstrip("$"))

    def escalate(self, cid, date, severity, reason):
        n = self.run("INSERT INTO escalations(client_id,date,severity,reason) VALUES(?,?,?,seal(?))", cid, date, severity, reason)
        if severity == "urgent":
            from . import notify
            notify.urgent(self, n)
        return n

    def raise_once(self, key, cid, date, severity, reason):
        """Escalate, unless the last one for the same thing is still open. An urgent one still goes out over a normal one."""
        old = self.setting(f"open:{key}:{cid}")
        if old and self.one("SELECT 1 FROM escalations WHERE id=? AND status='open' AND (severity='urgent' OR ?!='urgent')", int(old), severity):
            return
        self.set(f"open:{key}:{cid}", str(self.escalate(cid, date, severity, reason)))

    def ask_owner(self, cid, date, kind, **payload):
        return self.run("INSERT INTO approvals(client_id,date,kind,payload) VALUES(?,?,?,seal(?))", cid, date, kind, json.dumps(payload))

    def hold(self, cid, date):
        """Safety hold: training stops, price freezes and the term is extended until a person clears it.
        Someone who hasn't paid yet goes to a health review instead, so they can't pay or train until a person says so."""
        now = self.client(cid)["status"]
        if now == "awaiting_payment":
            from . import payments
            self.run("UPDATE clients SET status='needs_review' WHERE id=?", cid)
            self.ask_owner(cid, date, "health_review", flags=["told us about a warning sign"], details="See the alert and their chat.")
            payments.close_checkout(self, cid)
        elif now == "active":
            self.run("UPDATE clients SET status='held' WHERE id=?", cid)
            self.run("INSERT INTO pauses(client_id,start,days,kind) VALUES(?,?,3650,'hold')", cid, date)

    def setting(self, key, default=None):
        r = self.one("SELECT value FROM settings WHERE key=?", key)
        return r["value"] if r else default

    def set(self, key, value):
        self.run("INSERT INTO settings VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", key, value)
