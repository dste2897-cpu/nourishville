"""Email to members, and alerts to the owner's phone. Everything waits in the database until it is delivered, so a failure or restart loses nothing.
Alerts never say who or why: a lock screen and an outside alert service are no place for health details."""
import os, smtplib, sqlite3, ssl, time, urllib.request
from email.message import EmailMessage

REMIND_MINUTES, OFTEN, LATER_MINUTES, GAP_SECONDS, GIVE_UP_HOURS = 15, 12, 60, 60, 24  # every 15 minutes 12 times, then hourly until handled
env = os.environ.get
BRAND = env("IIY_APP", "Invest In You")
url = lambda: env("IIY_URL", "http://localhost:8000").rstrip("/")
mail_on = lambda: bool(env("SMTP_HOST") and env("MAIL_FROM"))
push_on = lambda: bool(env("NTFY_URL"))


def reachable(db):
    """Would an urgent alert leave this computer right now? Nothing may tell a member that a person was alerted unless this is true."""
    return (push_on() and not db.setting("push_error")) or bool(mail_on() and not db.setting("mail_error") and db.one("SELECT 1 FROM users WHERE role='owner'"))


def mail(db, to, subject, body, hours=GIVE_UP_HOURS):
    """Queue an email. Returns False when email isn't set up."""
    if mail_on():
        db.run("INSERT INTO outbox(address,subject,body,next_at,expires) VALUES(?,?,seal(?),?,?)", to, subject, body, time.time(), time.time() + hours * 3600)
    return mail_on()


def _send_mail(to, subject, body):
    host, port, tls = env("SMTP_HOST"), int(env("SMTP_PORT") or 587), ssl.create_default_context()
    m = EmailMessage()
    m["From"], m["To"], m["Subject"] = env("MAIL_FROM"), to, subject
    m.set_content(body)
    with (smtplib.SMTP_SSL(host, port, timeout=15, context=tls) if port == 465 else smtplib.SMTP(host, port, timeout=15)) as s:
        if port != 465 and host not in ("localhost", "127.0.0.1"):
            s.starttls(context=tls)  # never send a password or a link unencrypted
        if env("SMTP_USER"):
            s.login(env("SMTP_USER"), env("SMTP_PASSWORD", ""))
        s.send_message(m)


def _push(title, body):
    to = env("NTFY_URL")
    if not to.startswith("https://") and not to.startswith("http://127.0.0.1"):
        raise ValueError("NTFY_URL must start with https://")
    h = {"Title": title, "Priority": "5", "Click": url()}
    if env("NTFY_TOKEN"):
        h["Authorization"] = "Bearer " + env("NTFY_TOKEN")
    urllib.request.urlopen(urllib.request.Request(to, body.encode(), h, method="POST"), timeout=15).close()


def _try(db, channel, fn, *a):
    """The owner's screen shows whether the last try on each channel worked."""
    try:
        fn(*a)
        wrong = ""
    except Exception as e:
        wrong = type(e).__name__  # the type only: messages can contain addresses
    try:
        db.set(f"{channel}_error", wrong)
    except sqlite3.Error:  # a full disk must not stop an alert
        pass
    return not wrong


def tell_owner(db, title, body, by_email=False):
    """Phone first. Email as well the first time, or whenever the phone alert fails."""
    ok = push_on() and _try(db, "push", _push, title, body)
    if mail_on() and (by_email or not ok):
        for o in db.all("SELECT email FROM users WHERE role='owner'"):
            ok = _try(db, "mail", _send_mail, o["email"], title, body + "\n\n" + url()) or ok
    if ok and not db.setting("alert_ok"):
        db.set("alert_ok", "1")  # an alert service has accepted one, so the town may take payments
    return ok


def urgent(db, esc_id):
    db.run("INSERT INTO alerts(escalation_id,next_at) VALUES(?,?)", esc_id, time.time())


def test(db):
    if not (push_on() or mail_on()):
        raise ValueError("Phone alerts and email aren't set up yet.")
    if not tell_owner(db, f"{BRAND} test", "Your alerts work.", by_email=True):
        raise ValueError("The test didn't go through. Check the alert settings.")
    return "Sent. Check your phone and email."


def tick(db, now=None):
    """Deliver whatever is due, urgent alerts first so a slow email service can't hold them up. The server calls this every few seconds."""
    now = now or time.time()
    _alerts(db, now)
    db.run("DELETE FROM outbox WHERE expires<?", now)
    for m in db.all("SELECT * FROM outbox WHERE next_at<=? ORDER BY id LIMIT 20", now) if mail_on() else []:
        if _try(db, "mail", _send_mail, m["address"], m["subject"], m["body"]):
            db.run("DELETE FROM outbox WHERE id=?", m["id"])  # sent links don't stay on disk
        else:
            db.run("UPDATE outbox SET tries=tries+1, next_at=? WHERE id=?", now + min(1800, 30 * 2 ** m["tries"]), m["id"])


def _alerts(db, now):
    db.run("DELETE FROM alerts WHERE escalation_id NOT IN (SELECT id FROM escalations WHERE status='open')")
    due = db.all("SELECT * FROM alerts WHERE next_at<=?", now)
    if not due or not (push_on() or mail_on()) or now - float(db.setting("last_alert", 0)) < GAP_SECONDS:
        return
    n = db.one("SELECT COUNT(*) n FROM alerts")["n"]
    ok = tell_owner(db, f"Urgent: {BRAND}", f"{n} urgent {'thing needs' if n == 1 else 'things need'} you now. Open the app.", by_email=any(not a["tries"] for a in due))
    db.set("last_alert", str(now))
    for a in due:
        db.run("UPDATE alerts SET tries=tries+?, next_at=? WHERE escalation_id=?", int(ok), now + ((REMIND_MINUTES if a["tries"] + 1 < OFTEN else LATER_MINUTES) * 60 if ok else GAP_SECONDS), a["escalation_id"])


def daily(db):
    """One plain email a day when something is waiting, so nobody is stuck on a decision you haven't seen."""
    n = db.one("SELECT (SELECT COUNT(*) FROM approvals WHERE status='waiting')+(SELECT COUNT(*) FROM escalations WHERE status='open') n")["n"]
    for o in db.all("SELECT email FROM users WHERE role='owner'") if n else []:
        mail(db, o["email"], f"{BRAND}: {n} waiting for you", f"{n} {'thing is' if n == 1 else 'things are'} waiting for your decision.\n\n{url()}")


def status(db):
    return {"push": push_on(), "mail": mail_on(), "push_error": db.setting("push_error", ""), "mail_error": db.setting("mail_error", ""), "backup": db.setting("last_backup", "")}
