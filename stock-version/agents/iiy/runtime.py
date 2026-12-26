"""Runs an agent: message in, tool calls through tools.py, reply out."""
import json
from datetime import date, timedelta
from . import config as C, notify, safety
from .agents import AGENTS, system
from .tools import Ctx, call, specs, send

DISCLOSURE = "Hi, I'm the Invest In You {role}, an AI agent. A real person on our team can step in whenever you need one.\n\n"
SORRY = "Something went wrong on my side, so I've passed your message to a person on our team."


def make_client():
    import anthropic
    return anthropic.Anthropic()


def record_cost(ctx, u):
    i, o, r, w = C.MODEL_PRICE
    g = lambda k: getattr(u, k, 0) or 0
    cost = (g("input_tokens") * i + g("output_tokens") * o + g("cache_read_input_tokens") * r + g("cache_creation_input_tokens") * w) / 1e6
    ctx.db.run("INSERT INTO usage(client_id,date,agent,cost) VALUES(?,?,?,?)", ctx.client_id, str(ctx.today), ctx.agent, cost)


def think(ctx, text, key, api, note=None):
    """One agent turn. History is only ever added to, never edited. Returns None if the agent could not finish."""
    db = ctx.db
    history = [{"role": r["role"], "content": json.loads(r["content"])} for r in db.all("SELECT * FROM threads WHERE key=? ORDER BY seq", key)]
    new = [{"role": "user", "content": text}] + ([{"role": "system", "content": note}] if note else [])
    for _ in range(C.MAX_TOOL_TURNS):
        res = api.beta.messages.create(
            model=C.MODEL, max_tokens=16000, system=system(ctx.agent), tools=specs(ctx.agent), messages=history + new,
            thinking={"type": "adaptive"}, output_config={"effort": AGENTS[ctx.agent][1]}, cache_control={"type": "ephemeral"},
            betas=["server-side-fallback-2026-07-01"], fallbacks="default")
        record_cost(ctx, res.usage)
        new.append({"role": "assistant", "content": [b.model_dump(mode="json", exclude_none=True) for b in res.content]})
        if res.stop_reason == "end_turn":
            reply = "\n".join(b.text for b in res.content if b.type == "text").strip()
            if not reply:
                return None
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


def attempt(ctx, text, key, api, note=None):
    try:
        return think(ctx, text, key, api or make_client(), note)
    except Exception as e:  # whatever breaks, the member still gets an answer and a person is told
        ctx.db.escalate(ctx.client_id, str(ctx.today), "urgent", f"[system] {ctx.agent} could not answer. Is the AI account connected? ({type(e).__name__})")
        return None


def handle_message(db, client_id, text, today=None, api=None):
    """The one function the website or app calls when a member or lead sends a message."""
    today = today or date.today()
    c, d = db.client(client_id), str(today)
    count = db.one("SELECT COUNT(*) n FROM messages WHERE client_id=? AND sender='client' AND date=?", client_id, d)["n"]
    recent = db.all("SELECT sender,text FROM messages WHERE client_id=? AND date<? ORDER BY id DESC LIMIT 6", client_id, d)[::-1]
    first = not db.one("SELECT 1 FROM messages WHERE client_id=? AND sender!='client'", client_id)
    agent = "broker" if c["status"] in ("lead", "awaiting_payment", "needs_review") else "coach"
    ctx = Ctx(db, agent, today, client_id)
    send(ctx, client_id, "client", text)

    def reply(t, sender=agent):
        t = (DISCLOSURE.format(role=agent.title()) if first else "") + t
        send(ctx, client_id, sender, t)
        return t

    total = db.one("SELECT COALESCE(SUM(cost),0) s FROM usage WHERE date=?", d)["s"]
    level, kind, fixed = safety.check(text)
    if level == "stop":
        db.escalate(client_id, d, "urgent", f"[safety] {kind}: {text[:300]}")
        db.hold(client_id, d)
        return reply(fixed, "safety")
    if db.setting("agents_off") == "1" or c["status"] == "cancelled" or db.setting(f"human:{client_id}") == "1" or total >= C.MAX_AI_COST_PER_DAY:
        db.escalate(client_id, d, "normal", f"[system] Needs a personal reply: {text[:300]}")
        return reply("Thanks for your message. A person on our team will reply.", "system")
    spent = db.one("SELECT COALESCE(SUM(cost),0) s FROM usage WHERE client_id=? AND date=?", client_id, d)["s"]
    if count >= C.MAX_MESSAGES_PER_DAY or spent >= C.MAX_AI_COST_PER_CLIENT_PER_DAY:
        return reply("We've covered a lot today. Let's pick this up tomorrow. If it's urgent, say so and I'll get a person.", "system")
    note = None
    if level == "watch":
        db.escalate(client_id, d, "normal", f"[safety] mentioned '{kind}': {text[:300]}")
        note = f"The last message mentions '{kind}'. A person has been told already. Reply with care and don't coach around it."
    key = f"{agent}:{client_id}:{d}"
    others = db.all("SELECT sender,text FROM messages WHERE client_id=? AND date=? AND sender NOT IN ('client',?) AND id>(SELECT COALESCE(MAX(id),0) FROM messages WHERE client_id=? AND sender=?) ORDER BY id",
                    client_id, d, agent, client_id, agent)
    if others:
        note = "\n".join(filter(None, [note, "Sent to this member by the team since your last reply:"] + [f"{m['sender']}: {m['text'][:400]}" for m in others]))
    if not db.one("SELECT 1 FROM threads WHERE key=?", key) and recent:
        text = "Earlier conversation, for context:\n" + "\n".join(f"{m['sender']}: {m['text'][:400]}" for m in recent) + "\n\nNew message:\n" + text
    out = attempt(ctx, text, key, api, note)
    if not out:
        db.escalate(client_id, d, "urgent", f"[system] {agent} had no answer for: {text[:300]}")
        return reply(SORRY, "system")
    return reply(out)


def run_job(db, agent, task, today, client_id=None, api=None):
    if db.setting("agents_off") == "1":
        return None
    ctx = Ctx(db, agent, today, client_id)
    n = db.one("SELECT COUNT(*) n FROM reports WHERE agent=? AND date=?", agent, str(today))["n"]
    out = attempt(ctx, task, f"job:{agent}:{client_id}:{today}:{n}", api)
    if out:
        db.run("INSERT INTO reports(client_id,date,agent,text) VALUES(?,?,?,seal(?))", client_id, str(today), agent, out)
        if agent == "analyst":
            send(ctx, client_id, "analyst", out)
    return out


def nightly(db, today, api=None):
    """Run once a day after midnight for the day that just ended. Safe to run twice."""
    from . import engine
    done = lambda agent, cid=None: db.one("SELECT 1 FROM reports WHERE agent=? AND date=? AND client_id IS ?", agent, str(today), cid)
    db.run("UPDATE clients SET status='cancelled' WHERE ends_on IS NOT NULL AND ends_on<=?", str(today))
    engine.close_through(db, today)
    if db.one("SELECT 1 FROM posts WHERE status='pending'"):
        run_job(db, "host", "Review the pending posts.", today, api=api)
    if engine.at_risk(db, today) and not done("watch"):
        run_job(db, "watch", "Go through today's at-risk list.", today, api=api)
    if today.weekday() == 6:
        for c in db.all("SELECT id FROM clients WHERE status='active' AND start_date<=?", str(today - timedelta(days=3))):
            if not done("analyst", c["id"]):
                run_job(db, "analyst", "Write this member's market report for the week that just closed.", today, c["id"], api)
        if not done("treasurer"):
            run_job(db, "treasurer", "Queue due dividends and write this week's owner report.", today, api=api)
    if not done("manager"):
        run_job(db, "manager", "Write today's brief for the owner.", today, api=api)
    if db.setting("daily_mail") != str(today):
        db.set("daily_mail", str(today))
        notify.daily(db)
