"""Runs an agent: message in, tool calls through tools.py, reply out."""
import hashlib, json, re, time
from datetime import date, timedelta
from . import config as C, notify, safety
from .agents import AGENTS, system
from .db import turn
from .tools import Ctx, call, specs, send

DISCLOSURE = "Hi, I'm the {role} at Invest In You, an AI agent. A real person on our team can step in whenever you need one.\n\n"
CLOSED = re.compile(r"\d{4}-\d\d-\d\d")


class Capped(Exception):
    pass


def person(db, told, otherwise):
    """What to say about a person: the first only when an alert can really go out."""
    return told if notify.reachable(db) else otherwise


def keeper_today():
    from . import keeper
    return keeper.today()


def make_client():
    import anthropic
    return anthropic.Anthropic(max_retries=1)


def record_cost(ctx, u):
    i, o, r, w = C.MODEL_PRICE
    g = lambda k: getattr(u, k, 0) or 0
    cost = (g("input_tokens") * i + g("output_tokens") * o + g("cache_read_input_tokens") * r + g("cache_creation_input_tokens") * w) / 1e6
    ctx.db.run("INSERT INTO usage(client_id,date,agent,cost) VALUES(?,?,?,?)", ctx.client_id, str(ctx.today), ctx.agent, cost)


def spent(db, ctx):
    return db.one("SELECT COALESCE(SUM(cost),0) s FROM usage WHERE client_id IS ? AND date=?", ctx.client_id, str(ctx.today))["s"]


def jobs_spent(db, d):
    return db.one("SELECT COALESCE(SUM(cost),0) s FROM usage WHERE date=? AND agent NOT IN ('coach','broker')", d)["s"]


def over(ctx):
    if ctx.agent in ("coach", "broker"):
        return spent(ctx.db, ctx) >= C.MAX_AI_COST_PER_CLIENT_PER_DAY
    return jobs_spent(ctx.db, str(ctx.today)) >= C.MAX_AI_COST_JOBS_PER_DAY


def version(agent):
    """Claude refuses a conversation whose instructions or tools have changed since it began, so an update starts a new one."""
    return hashlib.sha256((system(agent) + json.dumps(specs(agent))).encode()).hexdigest()[:8]


def think(ctx, text, key, api, note=None):
    """One agent turn. History is only ever added to, never edited. Returns None if the agent could not finish."""
    db, chat = ctx.db, ctx.agent in ("coach", "broker")
    end = time.monotonic() + (C.REPLY_SECONDS if chat else C.JOB_SECONDS)
    history = [{"role": r["role"], "content": json.loads(r["content"])} for r in db.all("SELECT * FROM threads WHERE key=? ORDER BY seq", key)]
    new = [{"role": "user", "content": text}] + ([{"role": "system", "content": note}] if note else [])
    for i in range(C.MAX_TOOL_TURNS):
        if i and over(ctx):
            raise Capped
        left = end - time.monotonic()
        if left < 5:
            raise TimeoutError
        res = api.beta.messages.create(
            model=C.MODEL, max_tokens=16000, system=system(ctx.agent), tools=specs(ctx.agent), messages=history + new,
            thinking={"type": "adaptive"}, output_config={"effort": AGENTS[ctx.agent][1]}, cache_control={"type": "ephemeral"},
            betas=["server-side-fallback-2026-07-01"], fallbacks="default", timeout=min(left / 2, 40 if chat else 240))  # half, because one retry is allowed
        record_cost(ctx, res.usage)
        new.append({"role": "assistant", "content": [b.model_dump(mode="json", exclude_none=True) for b in res.content]})
        if res.stop_reason == "end_turn":
            reply = "\n".join(b.text for b in res.content if b.type == "text").strip()
            if not reply:
                return None
            with db.all_or_nothing():
                for i, m in enumerate(new, len(history)):
                    db.run("INSERT INTO threads VALUES(?,?,?,seal(?))", key, i, m["role"], json.dumps(m["content"]))
            return reply
        if res.stop_reason != "tool_use":  # refusal, truncated or malformed output: never run its tools
            return None
        results = []
        for b in res.content:
            if b.type == "tool_use":
                out, bad = call(ctx, b.name, b.input)
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": json.dumps(out), "is_error": bad})
        new.append({"role": "user", "content": results})
    return None


def attempt(ctx, text, key, api, note=None, severity="normal"):
    try:
        return think(ctx, text, key, api or make_client(), note)
    except Capped:
        raise
    except Exception as e:  # whatever breaks, the member still gets an answer and a person is told
        ctx.db.raise_once(f"broken:{ctx.agent}", ctx.client_id, str(ctx.today), severity, f"[system] {ctx.agent} could not answer. Is the AI account connected? ({type(e).__name__})")
        return None


def handle_message(db, client_id, text, today=None, api=None):
    """The one function the website or app calls when a member or lead sends a message."""
    today = today or keeper_today()
    c, d = db.client(client_id), str(today)
    count = db.one("SELECT COUNT(*) n FROM messages WHERE client_id=? AND sender='client' AND date=?", client_id, d)["n"]
    recent = db.all("SELECT sender,text FROM messages WHERE client_id=? ORDER BY id DESC LIMIT 6", client_id)[::-1]
    agent = "broker" if c["status"] in ("lead", "awaiting_payment", "needs_review") else "coach"
    ctx = Ctx(db, agent, today, client_id)
    send(ctx, client_id, "client", text)

    def reply(t, sender=agent):
        first = not db.one("SELECT 1 FROM messages WHERE client_id=? AND sender!='client'", client_id)
        t = (DISCLOSURE.format(role={"broker": "Greeter"}.get(agent, agent.title())) if first else "") + t
        send(ctx, client_id, sender, t)
        return t

    level, kind, fixed = safety.check(text)
    if level == "stop":
        db.escalate(client_id, d, "urgent", f"[safety] {kind}: {text[:300]}")
        db.hold(client_id, d)
        return reply(safety.answer(db, kind), "safety")
    note = None
    if level == "watch":  # before every limit below, so none of them can swallow it
        db.raise_once(f"watch:{kind}", client_id, d, "normal", f"[safety] mentioned '{kind}': {text[:300]}")
        note = f"The last message mentions '{kind}'. It is on our team's list{person(db, '', ', but nobody has been alerted, so do not say they have')}. Reply with care and don't coach around it. For anything medical, point them to a doctor."
    asks = safety.wants_person(text)
    waiting = person(db, "I've asked a person on our team to reply.", "Your message is on our team's list, and a person will reply when they next look. If you might be hurt or unwell, don't wait for us: call your doctor, or 911 in an emergency.")

    def pass_on():
        db.raise_once("reply", client_id, d, "urgent" if asks else "normal", f"[system] {'Asked for a person' if asks else 'Needs a personal reply'}: {text[:300]}")
    total = db.one("SELECT COALESCE(SUM(cost),0) s FROM usage WHERE date=? AND agent=?", d, agent)["s"]
    if db.setting("agents_off") == "1" or c["status"] == "cancelled" or db.setting(f"human:{client_id}") == "1" or total >= (C.MAX_AI_COST_PER_DAY if agent == "coach" else C.MAX_AI_COST_LEADS_PER_DAY):
        pass_on()
        return reply(waiting if asks else "Thanks for your message. A person on our team will reply.", "system")
    full = "We've covered a lot today. Let's pick this up tomorrow. If you need a person, say so and it goes to our team."

    def enough():
        if asks:
            pass_on()
        elif level == "watch":
            return reply(f"I can't chat more today, but I've noted what you said about '{kind}'. {waiting}", "system")
        return reply(waiting if asks else full, "system")
    if count >= C.MAX_MESSAGES_PER_DAY or over(ctx):
        return enough()
    mine = turn(f"chat:{client_id}")
    if not mine.acquire(timeout=C.REPLY_SECONDS):
        return reply("I'm still working on your last message. Give me a minute.", "system")
    try:
        out = _answer(db, ctx, text, recent, api, note)
    except Capped:
        return enough()
    finally:
        mine.release()
    if not out:
        db.raise_once("reply", client_id, d, "urgent", f"[system] {agent} had no answer for: {text[:300]}")
        return reply("Something went wrong on my side. " + waiting, "system")
    return reply(out)


def _answer(db, ctx, text, recent, api, note):
    client_id, d, agent = ctx.client_id, str(ctx.today), ctx.agent
    key = f"{agent}:{client_id}:{d}:{version(agent)}"
    others = db.all("SELECT sender,text FROM messages WHERE client_id=? AND date=? AND sender NOT IN ('client',?) AND id>(SELECT COALESCE(MAX(id),0) FROM messages WHERE client_id=? AND sender=?) ORDER BY id",
                    client_id, d, agent, client_id, agent)
    if others:
        note = "\n".join(filter(None, [note, "Sent to this member by the team since your last reply:"] + [f"{m['sender']}: {m['text'][:400]}" for m in others]))
    if not db.one("SELECT 1 FROM threads WHERE key=?", key) and recent:
        text = "Earlier conversation, for context:\n" + "\n".join(f"{m['sender']}: {m['text'][:400]}" for m in recent) + "\n\nNew message:\n" + text
    return attempt(ctx, text, key, api, note)


def run_job(db, agent, task, today, client_id=None, api=None):
    if db.setting("agents_off") == "1":
        return None
    ctx = Ctx(db, agent, today, client_id)
    if over(ctx):
        db.raise_once("budget", None, str(today), "normal", f"[system] The agents' daily budget of ${C.MAX_AI_COST_JOBS_PER_DAY:.0f} is used up, so {agent} did not run.")
        return None
    n = db.one("SELECT COUNT(*) n FROM reports WHERE agent=? AND date=?", agent, str(today))["n"]
    try:
        out = attempt(ctx, task, f"job:{agent}:{client_id}:{today}:{n}", api)
    except Capped:
        out = None
    if out:
        db.run("INSERT INTO reports(client_id,date,agent,text) VALUES(?,?,?,seal(?))", client_id, str(today), agent, out)
        if agent == "analyst":
            send(ctx, client_id, "analyst", out)
    return out


def nightly(db, today, api=None, agents=True):
    """Run once a day after midnight for the day that just ended. Safe to run twice."""
    from . import engine
    done = lambda agent, cid=None: db.one("SELECT 1 FROM reports WHERE agent=? AND date=? AND client_id IS ?", agent, str(today), cid)
    from . import owner, payments
    for r in engine.due_dividends(db, today):  # before anyone's membership ends below, and without needing an agent
        owner.queue_reward(db, r, today)
    for a in db.all("SELECT id,client_id FROM approvals WHERE kind='cancel' AND status='waiting'"):
        if payments.stop_billing(db, a["client_id"]):  # Stripe was away when they cancelled
            db.run("UPDATE approvals SET status='approved' WHERE id=?", a["id"])
    db.run("UPDATE clients SET status='cancelled' WHERE ends_on IS NOT NULL AND ends_on<=?", str(today))
    engine.close_through(db, today)
    tidy(db, today)
    if agents:
        _jobs(db, today, api, done)
    if db.setting("daily_mail") != str(today):
        db.set("daily_mail", str(today))
        notify.daily(db)


def tidy(db, today):
    """An agent's working notes are used for one day only. They are the bulk of the database, and full of private text."""
    old = str(today - timedelta(days=2))
    for r in db.all("SELECT DISTINCT key FROM threads"):
        m = CLOSED.search(r["key"])
        if m and m.group(0) < old:
            db.run("DELETE FROM threads WHERE key=?", r["key"])


def _jobs(db, today, api, done):
    from . import engine
    if db.one("SELECT 1 FROM posts WHERE status='pending'"):
        run_job(db, "host", "Review the pending posts.", today, api=api)
    if engine.at_risk(db, today) and not done("watch"):
        run_job(db, "watch", "Go through today's at-risk list.", today, api=api)
    if today.weekday() == 6:
        for c in db.all("SELECT id FROM clients WHERE status='active' AND start_date<=?", str(today - timedelta(days=3))):
            if not done("analyst", c["id"]):
                run_job(db, "analyst", "Write this member's weekly report for the week that just closed.", today, c["id"], api)
        if not done("treasurer"):
            run_job(db, "treasurer", "Queue due dividends and write this week's owner report.", today, api=api)
    if not done("manager"):
        run_job(db, "manager", "Write today's brief for the owner.", today, api=api)
