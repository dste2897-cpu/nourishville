import json, sqlite3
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
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
"""


def _open(row):
    return {k: vault.unseal(row[k]) for k in row.keys()}


class DB:
    def __init__(self, path=":memory:"):
        self.con = sqlite3.connect(path)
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
        self.con.commit()
        return cur.lastrowid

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

    def ask_owner(self, cid, date, kind, **payload):
        return self.run("INSERT INTO approvals(client_id,date,kind,payload) VALUES(?,?,?,seal(?))", cid, date, kind, json.dumps(payload))

    def hold(self, cid, date):
        """Safety hold: training stops, price freezes and the term is extended until a person clears it."""
        if self.client(cid)["status"] == "active":
            self.run("UPDATE clients SET status='held' WHERE id=?", cid)
            self.run("INSERT INTO pauses(client_id,start,days,kind) VALUES(?,?,3650,'hold')", cid, date)

    def setting(self, key, default=None):
        r = self.one("SELECT value FROM settings WHERE key=?", key)
        return r["value"] if r else default

    def set(self, key, value):
        self.run("INSERT INTO settings VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", key, value)
