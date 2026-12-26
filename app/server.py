"""The town, sign-in, payments and the agents behind one small server. Members use / and the owner uses /owner.

Settings (environment variables):
  IIY_URL                 public address, such as https://app.example.com. Must be https unless it is this computer.
  IIY_DB                  database file
  STRIPE_SECRET_KEY       from Stripe. Test keys start with sk_test_
  STRIPE_WEBHOOK_SECRET   from Stripe's webhook page
  IIY_KEY                 encryption key for what members write. Make one with: python -m iiy new-key
  SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, MAIL_FROM   any email provider
  NTFY_URL, NTFY_TOKEN    your private ntfy topic, for alerts on your phone
  ANTHROPIC_API_KEY       lets the agents answer. Without it, every message waits for a person
  IIY_TZ                  your time zone, such as America/Los_Angeles. Days start and the 4am nightly work runs by it
  IIY_INVITE              if set, nobody can sign up without this code
  OWNER_EMAIL             until the owner has a password, each start prints a one-time setup link for this address
  IIY_DEMO=1              fill an empty database with made-up members and print two sign-ins (this computer only). A minute passes every second
"""
import contextlib, os, secrets, sys, threading
from pathlib import Path
from urllib.parse import urlsplit
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "agents"))
import anyio
from starlette.applications import Starlette
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.responses import FileResponse, HTMLResponse, JSONResponse, Response
from starlette.routing import Route
from iiy import config as C, accounts, demo, keeper, notify, owner, vault, payments, runtime, safety, state, tools, town
from iiy.db import DB

ON_RENDER = bool(os.environ.get("RENDER"))
if not os.environ.get("IIY_URL"):
    os.environ["IIY_URL"] = os.environ.get("RENDER_EXTERNAL_URL") or "http://localhost:8000"
PATH = os.environ.get("IIY_DB", "app.db")
INVITE = os.environ.get("IIY_INVITE", "").strip()
URL = os.environ["IIY_URL"].rstrip("/")
LOCAL, HTTPS = urlsplit(URL).hostname in ("localhost", "127.0.0.1"), URL.startswith("https://")
if not (HTTPS or LOCAL):
    raise SystemExit("IIY_URL must start with https:// so passwords and health answers are encrypted on the way.")
if HTTPS and not vault.on():
    raise SystemExit("Set IIY_KEY first, so health answers are encrypted on disk. Make one with: python -m iiy new-key")
COOKIE = "__Host-iiy" if HTTPS else "iiy"
DEVICE = COOKIE + "-device"  # remembers that this browser has signed in before, see accounts.login
MAX_BODY = 200_000
NIGHT_CHECK = 300  # seconds
today = keeper.today
keeper.zone()  # a mistyped time zone stops the start here, with a plain message

if ON_RENDER and not os.path.ismount(Path(PATH).resolve().parent):
    print("WARNING: the database is not on a disk of its own. Everything is lost at the next restart.", file=sys.stderr, flush=True)
_db = DB(PATH)
if os.environ.get("OWNER_EMAIL"):
    try:
        link = accounts.first_owner(_db, os.environ["OWNER_EMAIL"])
    except accounts.Denied as e:
        link = print("WARNING: OWNER_EMAIL can't be used.", e, file=sys.stderr, flush=True)
    if link:
        print(f"Set up the owner's sign-in. This link works once, for one hour (restart for a new one):\n{URL}/#reset-{link}", flush=True)
_db.run("UPDATE approvals SET status='waiting' WHERE status='working'")  # a decision cut off by a restart. Pressing it again finishes it, and can't pay twice
if HTTPS and not (notify.push_on() or notify.mail_on()):
    print("WARNING: no phone or email alerts are set up, so nobody will hear about an emergency. Payments stay closed until an alert has arrived.", file=sys.stderr, flush=True)
if os.environ.get("IIY_DEMO") == "1":
    if not LOCAL:
        raise SystemExit("Demo data is only for this computer.")
    town.SPEED = 60
    if not _db.one("SELECT 1 FROM clients"):
        demo.build_app(_db, today())
        for email, role, cid in (("owner@example.com", "owner", None), ("ana@example.com", "member", 1)):
            pw = secrets.token_urlsafe(9)
            _db.run("INSERT INTO users(email,password,role,client_id,verified) VALUES(?,?,?,?,1)", email, accounts.hash_password(pw), role, cid)
            print(f"Demo sign-in: {email}  {pw}", flush=True)


SIGNED_OUT = {"role": None, "from": C.PLANS["listed"][0], "mail_on": notify.mail_on(), "invite": bool(INVITE)}


def view(db, u):
    if not u:
        return SIGNED_OUT
    if u["role"] == "owner":
        return {"role": "owner", "member": state.base(db, today()), "owner": state.owner(db, today())}
    s = state.member(db, u["client_id"], today())
    return {"role": "member" if "me" in s else "lead", "email": u["email"], "verified": bool(u["verified"]), "member": s, "lead": s if "lead" in s else None}


def public_action(db, name, b, ip, device=None):
    """Before sign-in. Each returns a new session token."""
    if name == "signup":
        accounts.check_invite(db, str(b.get("invite") or ""), INVITE, ip)
        return accounts.signup(db, str(b["email"]), str(b["password"]), ip)
    if name == "login": return accounts.login(db, str(b["email"]), str(b["password"]), ip, device)
    if name == "reset": return accounts.use_reset(db, str(b["token"]), str(b["password"]), ip)


def coach_tool(db, cid, name, args):
    out, bad = tools.call(tools.Ctx(db, "coach", today(), cid), name, args)
    if bad:
        raise ValueError(out["refused"])
    return out


def member_action(db, u, name, b):
    """Always acts on the signed-in person. Nothing in the request can name someone else."""
    cid, t = u["client_id"], today()
    c = db.client(cid)
    if name == "message":
        text = str(b["text"]).strip()[:4000]
        if text and safety.check(text)[0] != "stop":  # someone in danger is always answered
            if not c["start_date"]:
                accounts.may_pay(u)  # confirm the email first: each answer costs money
            slow = "That's a lot of messages at once. Give it a minute."
            accounts.limit(db, f"msg:{cid}", C.MESSAGES_PER_MINUTE, 1, slow)
            accounts.limit(db, f"msgs:{cid}", C.MESSAGES_KEPT_PER_DAY, 1440, "That's all we can take today. If you need help now, call your doctor, or 911 in an emergency.")
        if text:
            runtime.handle_message(db, cid, text, t)
        return {}
    if name == "resend": return {"message": accounts.resend(db, u)}
    if name == "pay":
        accounts.may_pay(u)
        if HTTPS and not db.setting("alert_ok"):
            raise ValueError("The town isn't taking payments just yet. Please check back soon.")
        return {"url": payments.checkout(db, cid, u["email"], URL)}
    if name == "card": return {"url": payments.portal(db, cid, URL)}
    if not c["start_date"]:
        raise ValueError("Join the town first.")
    if name in ("cancel", "refund"): return {"message": coach_tool(db, cid, "cancel_or_refund", {"what": name, "reason": str(b.get("reason") or "not given")[:500]})["done"].replace("they keep", "you keep").replace("They keep", "You keep")}
    if c["status"] == "cancelled":
        raise ValueError("Your membership has ended.")
    if name == "sit": town.sit(db, cid, b["room"], b["spot"], str(b.get("goal") or ""), b["minutes"], t)
    elif name == "pause": town.hold_timer(db, cid, b["on"] is True, t)
    elif name == "finish":
        if town.sitting(db, cid):
            town.finish(db, cid, t)
    elif name == "unwell": town.unwell(db, cid, b["kind"], t)
    elif name == "wave": town.wave(db, cid)
    elif name == "rest": town.rest(db, cid, t)
    elif name == "habit": town.habit(db, cid, b["kind"], t)
    elif name == "buy": town.buy(db, cid, b["item"], t)
    elif name == "wear": town.wear(db, cid, dict(b["change"]))
    elif name == "visible": coach_tool(db, cid, "set_public", {"public": bool(b["on"])})
    else:
        raise ValueError("Unknown action")
    return {}


def owner_action(db, u, name, b):
    t = today()
    if name == "decide": return {"message": owner.decide(db, int(b["id"]), b["yes"] is True, t, str(b.get("how", "cash")))}
    if name == "done": owner.resolve(db, int(b["id"]))
    elif name == "clear": owner.clear_hold(db, int(b["cid"]), t)
    elif name == "reply": owner.reply(db, int(b["cid"]), str(b["text"]).strip()[:4000], t)
    elif name == "human": owner.take_over(db, int(b["cid"]), bool(b["on"]))
    elif name == "agents": db.set("agents_off", "1" if b["off"] else "0")
    elif name == "test_alert": return {"message": notify.test(db)}
    elif name == "reset_link":
        m = db.one("SELECT id FROM users WHERE client_id=? AND role='member'", int(b["cid"]))
        if not m:
            raise ValueError("This member has no sign-in yet.")
        return {"link": f"{URL}/#reset-{accounts.reset_link(db, m['id'])}"}
    elif name == "brief":
        if not runtime.run_job(db, "manager", "Write today's brief for the owner.", t):
            raise ValueError("The Manager could not answer. Check that the agents are on, the AI account is connected and today's budget isn't used up.")
    else:
        raise ValueError("Unknown action")
    return {}


def act(name, b, token, ip, device=None):
    """Returns (answer, new session token, sign out?, device token)."""
    db = DB(PATH)
    try:
        new = public_action(db, name, b, ip, device)
        if new:
            u = accounts.who(db, new)
            return view(db, u), new, False, accounts.remember(db, u, device)
        u = accounts.who(db, token)
        if name == "forgot":
            return {"message": accounts.forgot(db, str(b["email"]), ip)}, None, False, None
        if name == "confirm":
            accounts.confirm(db, str(b["token"]), ip)
            return {**view(db, u and accounts.who(db, token)), "message": "Thank you. Your email is confirmed."}, None, False, None
        if not u:
            return {**SIGNED_OUT, "error": "Please sign in again.", "signed_out": True}, None, True, None
        if name == "logout":
            accounts.logout(db, token)
            return SIGNED_OUT, None, True, None
        if name == "password":
            new = accounts.change_password(db, u, str(b["old"]), str(b["new"]))
            return {**view(db, u), "message": "Password changed. Other devices are signed out."}, new, False, accounts.remember(db, u)
        extra = (owner_action if u["role"] == "owner" else member_action)(db, u, name, b)
        return {**view(db, u), **extra}, None, False, None
    finally:
        db.con.close()


def look(token):
    db = DB(PATH)
    try:
        return view(db, accounts.who(db, token))
    finally:
        db.con.close()


def hook(body, sig):
    db = DB(PATH)
    try:
        payments.webhook(db, body, sig, today())
    finally:
        db.con.close()


AGENTS, PULSE = anyio.CapacityLimiter(8), anyio.CapacityLimiter(2)


async def small_body(request):
    data = b""
    async for part in request.stream():
        data += part
        if len(data) > MAX_BODY * (5 if request.url.path.startswith("/stripe") else 1):
            raise ValueError("That is too long.")
    return data


def address(request):
    """The visitor's own address, for sign-in limits. On Render it arrives in a header that Render's front door sets. Others can be faked."""
    return (ON_RENDER and request.headers.get("cf-connecting-ip")) or (request.client.host if request.client else "unknown")


async def api(request):
    import json
    try:
        if request.headers.get("content-type", "").split(";")[0] != "application/json" or request.headers.get("origin", URL) != URL:
            raise ValueError("That request didn't come from the app.")
        b = json.loads(await small_body(request))
        if not isinstance(b, dict):
            raise ValueError("Send an object")
        ip, name = address(request), request.path_params["name"]
        # agents can take a minute, so they get their own few places and can't crowd out everyone else. A message about danger never queues
        slow = name == "brief" or (name == "message" and safety.check(str(b.get("text")))[0] != "stop")
        out, new, bye, device = await anyio.to_thread.run_sync(act, name, b, request.cookies.get(COOKIE), ip, request.cookies.get(DEVICE), limiter=AGENTS if slow else None)
        r = JSONResponse(out, 401 if out.get("signed_out") else 200)
        if new:
            r.set_cookie(COOKIE, new, max_age=86400 * accounts.MEMBER_DAYS, httponly=True, secure=HTTPS, samesite="lax", path="/")
            r.set_cookie(DEVICE, device, max_age=86400 * accounts.DEVICE_DAYS, httponly=True, secure=HTTPS, samesite="lax", path="/")
        elif bye:
            r.delete_cookie(COOKIE, path="/", secure=HTTPS, httponly=True, samesite="lax")
        return r
    except (ValueError, KeyError, TypeError) as e:
        return JSONResponse({"error": str(e) if type(e) is not KeyError and isinstance(e, ValueError) else "Something was missing from that request."}, 400)


async def first(request):
    return JSONResponse(await anyio.to_thread.run_sync(look, request.cookies.get(COOKIE)))


async def stripe_hook(request):
    if not payments.connected():
        return Response("Payments are off", 503)
    try:
        await anyio.to_thread.run_sync(hook, await small_body(request), request.headers.get("stripe-signature"))
    except payments.NotStripe:
        return Response("Bad signature", 400)
    except ValueError:  # Stripe tries again later
        return Response("Not handled", 503)
    return Response("ok")


CSP = ("default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; "
       "connect-src 'self'; img-src data:; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")


class Headers:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        async def out(m):
            if m["type"] == "http.response.start":
                h = [("content-security-policy", CSP), ("x-content-type-options", "nosniff"), ("referrer-policy", "no-referrer"), ("cache-control", "no-store")]
                if HTTPS:
                    h.append(("strict-transport-security", "max-age=31536000"))
                m["headers"] = [*m["headers"], *((k.encode(), v.encode()) for k, v in h)]
            await send(m)
        await self.app(scope, receive, out if scope["type"] == "http" else send)


def deliver(stop):
    while not stop.wait(5):
        try:
            db = DB(PATH)
            try:
                notify.tick(db)
            finally:
                db.con.close()
        except Exception as e:  # keep going: this thread carries the urgent alerts
            print("Delivery problem:", type(e).__name__, file=sys.stderr, flush=True)


def nights(stop):
    """The nightly work, in its own thread so a slow agent never delays an alert."""
    while not stop.wait(NIGHT_CHECK):
        try:
            db = DB(PATH)
            try:
                for d in keeper.tick(db, PATH):
                    print("Nightly work done for", d, flush=True)
            finally:
                db.con.close()
        except Exception as e:
            print("Nightly problem:", type(e).__name__, file=sys.stderr, flush=True)


def alive():
    db = DB(PATH)
    try:
        db.one("SELECT 1")
        today()
    finally:
        db.con.close()


class Health:
    """/healthz, outside the address check, because the hosting company may ask by another name."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope["path"] == "/healthz":
            await anyio.to_thread.run_sync(alive, limiter=PULSE)
            return await Response("ok")(scope, receive, send)
        await self.app(scope, receive, send)


@contextlib.asynccontextmanager
async def lifespan(app):
    stop = threading.Event()
    threading.Thread(target=deliver, args=(stop,), daemon=True).start()
    if os.environ.get("IIY_DEMO") != "1":
        threading.Thread(target=nights, args=(stop,), daemon=True).start()
    yield
    stop.set()


TOWN = (HERE / "index.html").read_text().replace('data-live="0"', 'data-live="1"')
app = Starlette(lifespan=lifespan, routes=[Route("/", lambda r: HTMLResponse(TOWN)), Route("/owner", lambda r: FileResponse(HERE / "owner.html")),
                        Route("/three.min.js", lambda r: FileResponse(HERE / "three.min.js")), Route("/api/state", first),
                        Route("/stripe/webhook", stripe_hook, methods=["POST"]), Route("/api/{name}", api, methods=["POST"])])
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", urlsplit(URL).hostname])
app.add_middleware(Headers)
app.add_middleware(Health)
