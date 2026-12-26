import json
from datetime import date, timedelta
from types import SimpleNamespace as NS
import pytest
from iiy import config as C, engine as E, owner, runtime as R, safety, tools as T
from iiy.db import DB
from iiy.demo import build

MON = date(2026, 9, 7)
SUN = date(2026, 12, 13)


class Block(NS):
    def model_dump(self, **k):
        return dict(self.__dict__)


class Fake:
    """Stands in for the Claude API with scripted answers."""
    def __init__(self, *steps):
        self.steps, self.seen = list(steps), []
        self.beta = NS(messages=NS(create=self.create))

    def create(self, **k):
        self.seen.append(json.loads(json.dumps(k)))
        s = self.steps.pop(0)
        u = NS(input_tokens=1000, output_tokens=100, cache_read_input_tokens=0, cache_creation_input_tokens=0)
        if isinstance(s, str):
            return NS(stop_reason="end_turn", usage=u, content=[Block(type="text", text=s)])
        if isinstance(s, NS):
            return NS(stop_reason=s.stop, usage=u, content=[Block(type="tool_use", id="x", name="pause", input={"days": 3})])
        return NS(stop_reason="tool_use", usage=u, content=[Block(type="tool_use", id=f"t{i}", name=n, input=a) for i, (n, a) in enumerate(s)])


def member(db, per=3, start=MON, sector="LEAN", t="AAA", plan="listed", **kw):
    cid = db.run("INSERT INTO clients(ticker,name,sector,plan,per_week,status,start_date,public) VALUES(?,?,?,?,?,'active',?,?)", t, t, sector, plan, per, str(start), kw.get("public", 0))
    db.run("INSERT INTO payments(client_id,date,amount) VALUES(?,?,?)", cid, str(start), C.PLANS[plan][0])
    return cid


def train(db, cid, *days, minutes=30):
    for d in days:
        db.run("INSERT INTO events(client_id,date,kind,minutes) VALUES(?,?,'workout',?)", cid, str(d), minutes)


week = lambda k, n: [MON + timedelta(days=7 * k + i) for i in range(n)]


@pytest.fixture
def db():
    return DB()


@pytest.fixture
def demo():
    d = DB(); build(d, SUN); return d


# --- market
def test_good_week_rises_and_bad_week_falls(db):
    a, b = member(db), member(db, t="BBB")
    train(db, a, *week(0, 3))
    E.close_through(db, MON + timedelta(days=6))
    pa, pb = (E.statement(db, db.client(i), MON + timedelta(days=6))["price"] for i in (a, b))
    assert pa == pytest.approx(100 * 1.006 ** 3 * 1.006, abs=.01) and pb == pytest.approx(98.2, abs=.01)


def test_overtraining_and_token_workouts_pay_nothing(db):
    a = member(db, per=2); b = member(db, per=2, t="BBB"); s = member(db, per=2, t="CCC")
    train(db, a, *week(0, 3)); train(db, b, *week(0, 7)); train(db, s, *week(0, 7), minutes=5)
    E.close_through(db, MON + timedelta(days=6))
    p = [E.statement(db, db.client(i), MON + timedelta(days=6))["price"] for i in (a, b, s)]
    assert p[0] == p[1] and p[2] < 100


def test_close_is_idempotent_and_catches_up(db):
    a = member(db); train(db, a, *week(0, 3))
    E.close_through(db, MON + timedelta(days=20)); n = db.all("SELECT * FROM prices")
    E.close_through(db, MON + timedelta(days=20))
    assert len(n) == 21 and db.all("SELECT * FROM prices") == n


def test_pause_freezes_price_and_extends_term(db):
    a = member(db); db.run("INSERT INTO pauses(client_id,start,days) VALUES(?,?,7)", a, str(MON))
    E.close_through(db, MON + timedelta(days=6))
    assert E.statement(db, db.client(a), MON + timedelta(days=6))["price"] == 100
    assert E.term(db, db.client(a), MON)[1] == MON + timedelta(days=91)


def test_dividend_needs_22_of_24(db):
    a, b = member(db, per=2), member(db, per=2, t="BBB")
    for k in range(12):
        train(db, a, *week(k, 2 if k < 10 else 1)); train(db, b, *week(k, 2 if k < 9 else 1))
    for c in (a, b):
        for k in (28, 56):
            db.run("INSERT INTO payments(client_id,date,amount) VALUES(?,?,39)", c, str(MON + timedelta(days=k)))
    due = E.due_dividends(db, MON + timedelta(days=84))
    assert [d["ticker"] for d in due] == ["AAA"] and due[0]["cash_if_earned"] == 11.7


def test_dividend_queued_once_and_owner_pays(demo):
    ctx = T.Ctx(demo, "treasurer", SUN + timedelta(days=1)); due = E.due_dividends(demo, ctx.today)
    assert due
    t = due[0]["ticker"]
    assert T.call(ctx, "queue_dividend", {"ticker": t})[1] is False
    assert T.call(ctx, "queue_dividend", {"ticker": t})[1] is True
    assert "yourself" in owner.decide(demo, demo.one("SELECT id FROM approvals")["id"], True)


def test_profit_adds_up(demo):
    r = E.pnl(demo, SUN); t = r["totals"]
    assert t["left_before_fixed_costs"] == pytest.approx(t["paid"] - t["card_fees"] - t["coach_time"] - t["ai_cost"] - t["dividend_reserve"], abs=.02)
    assert r["profit_after_everything"] == pytest.approx(t["left_before_fixed_costs"] - r["fixed_costs"] - r["shared_ai_cost"], abs=.02)


# --- privacy
def test_small_sectors_hidden_and_names_never_public(demo):
    b = {r["sector"]: r for r in E.board(demo, SUN)}
    assert "index" in b["LEAN"] and "index" not in b["FLOW"] and b["FLOW"]["investors"].startswith("Fewer")
    s = E.shareholders(demo, "LEAN", SUN)
    assert {x["ticker"] for x in s} == {"ANA", "BOLD", "DEVN"} and all(set(x) == {"ticker", "price", "week_change_percent"} for x in s)


def test_agents_only_reach_their_own_tools(demo):
    for agent, tool in [("coach", "profit_report"), ("coach", "queue_dividend"), ("broker", "my_statement"), ("host", "send_nudge"), ("coach", "nonsense")]:
        assert T.call(T.Ctx(demo, agent, SUN, 1), tool, {})[1]
    client_facing = [t for t in T.TOOLS.values() if {"coach", "broker"} & set(t["agents"])]
    assert not any({"ticker", "client_id"} & set(t["spec"]["input_schema"]["properties"]) for t in client_facing if t["fn"].__name__ != "create_listing")


# --- joining
GOOD = dict(name="Mo", ticker="moe", sector="IRON", goal="Get strong", plan="listed", workouts_per_week=3, equipment="none", is_adult=True, heart_or_dizziness=False, injury_or_surgery=False, other_medical=False, health_details="none")


@pytest.mark.parametrize("change,ok,status", [({}, True, "awaiting_payment"), ({"is_adult": False}, False, "lead"), ({"injury_or_surgery": True}, True, "needs_review"),
                                              ({"ticker": "ana"}, False, "lead"), ({"workouts_per_week": 7}, False, "lead"), ({"plan": "free"}, False, "lead")])
def test_listing_rules(demo, change, ok, status):
    lead = demo.one("SELECT id FROM clients WHERE status='lead'")["id"]
    assert T.call(T.Ctx(demo, "broker", SUN, lead), "create_listing", {**GOOD, **change})[1] is not ok
    assert demo.client(lead)["status"] == status
    if status != "awaiting_payment":
        with pytest.raises(ValueError):
            owner.activate(demo, lead, SUN)


# --- conversations
def test_full_turn_logs_workout_and_discloses_ai(db):
    a = member(db); api = Fake([("log_activity", dict(kind="workout", days_ago=0, minutes=30, detail="run"))], "Logged.")
    out = R.handle_message(db, a, "Did a 30 min run", MON, api)
    assert "AI agent" in out and out.endswith("Logged.") and E.workouts(db, a, MON, MON + timedelta(days=1))
    assert "AI agent" not in R.handle_message(db, a, "thanks", MON, Fake("Any time."))
    assert db.one("SELECT SUM(cost) s FROM usage")["s"] > 0


def test_history_is_append_only(db):
    a = member(db); one, two = Fake("Hi"), Fake("Again")
    R.handle_message(db, a, "one", MON, one); R.handle_message(db, a, "two", MON, two)
    assert two.seen[0]["messages"][:len(one.seen[0]["messages"])] == one.seen[0]["messages"]


@pytest.mark.parametrize("text,word", [("I have chest pain when I run", "911"), ("I want to kill myself", "988"), ("I\u2019ve been purging after dinner", "doctor")])
def test_danger_never_reaches_the_ai(db, text, word):
    a = member(db); api = Fake()
    assert word in R.handle_message(db, a, text, MON, api) and not api.seen
    assert db.client(a)["status"] == "held" and db.one("SELECT severity s FROM escalations")["s"] == "urgent"
    E.close_through(db, MON + timedelta(days=30))
    assert E.statement(db, db.client(a), MON + timedelta(days=30))["price"] == 100
    owner.clear_hold(db, a, MON + timedelta(days=30)); c = db.client(a)
    assert c["status"] == "active" and not E.paused_on(db, a, MON + timedelta(days=30))


def test_ordinary_messages_are_not_blocked():
    for t in ("Did 30 minutes today", "I'm 45 and new to this", "legs are sore from squats", "I'm 15 min late", "killed that workout"):
        assert safety.check(t)[0] == "ok", t
    assert safety.check("i'm 16")[0] == "watch" and safety.check("my shoulder popped")[0] == "watch"


@pytest.mark.parametrize("stop", ["refusal", "max_tokens", "schema_enforcement_failed"])
def test_broken_answers_run_nothing_and_get_a_person(db, stop):
    a = member(db)
    assert "person" in R.handle_message(db, a, "hello", MON, Fake(NS(stop=stop)))
    assert not db.all("SELECT * FROM pauses") and not db.all("SELECT * FROM threads") and db.all("SELECT * FROM escalations")


def test_off_switch(db):
    a = member(db); db.set("agents_off", "1"); api = Fake()
    assert "person" in R.handle_message(db, a, "hi", MON, api) and not api.seen


def test_cancel_works_and_ends_on_time(db):
    a = member(db); ctx = T.Ctx(db, "coach", MON + timedelta(days=3), a)
    assert not T.call(ctx, "cancel_or_refund", dict(what="cancel", reason="not given"))[1]
    assert db.client(a)["ends_on"] == str(MON + timedelta(days=28))
    R.nightly(db, MON + timedelta(days=28), Fake("brief", "x", "y", "z")); assert db.client(a)["status"] == "cancelled"


def test_late_log_reprices(db):
    a = member(db); E.close_through(db, MON + timedelta(days=1))
    T.call(T.Ctx(db, "coach", MON + timedelta(days=2), a), "log_activity", dict(kind="workout", days_ago=2, minutes=30, detail="x"))
    assert E.statement(db, db.client(a), MON + timedelta(days=1))["price"] == 100.6


def test_nudge_limits(demo):
    go = lambda d, t="LOUD": T.call(T.Ctx(demo, "watch", SUN + timedelta(days=d)), "send_nudge", dict(ticker=t, text="Fancy ten minutes?"))[1]
    assert [go(0), go(0), go(1), go(2)] == [False, True, False, True] and go(0, "ANA")


def test_lost_dividend_is_mentioned_once(demo):
    dev_listed = lambda d: "DEVN" in [r["ticker"] for r in E.at_risk(demo, SUN + timedelta(days=d))]
    assert dev_listed(0)
    T.call(T.Ctx(demo, "watch", SUN), "send_nudge", dict(ticker="DEVN", text="Hi Dev"))
    assert not dev_listed(1)


def test_flagged_member_is_never_nudged(demo):
    dev = demo.by_ticker("DEVN")["id"]
    post = demo.one("SELECT id FROM posts WHERE client_id=?", dev)["id"]
    T.call(T.Ctx(demo, "host", SUN), "flag_author", dict(post_id=post, severity="urgent", reason="not eating"))
    assert demo.client(dev)["status"] == "held"
    assert T.call(T.Ctx(demo, "watch", SUN), "send_nudge", dict(ticker="DEVN", text="Train?"))[1]
    owner.clear_hold(demo, dev, SUN)
    assert T.call(T.Ctx(demo, "watch", SUN), "send_nudge", dict(ticker="DEVN", text="Train?"))[1]  # still open with a person


def test_daily_spend_cap(db):
    a = member(db); db.run("INSERT INTO usage(client_id,date,agent,cost) VALUES(?,?,'coach',0.6)", a, str(MON)); api = Fake()
    assert "tomorrow" in R.handle_message(db, a, "hi", MON, api) and not api.seen


def test_nightly_runs_everyone_once(demo):
    n = len(demo.all("SELECT id FROM clients WHERE status='active'"))
    api = Fake(*["ok"] * 40); R.nightly(demo, SUN, api); first = len(api.seen)
    assert first == n + 4  # host, watch, treasurer, manager and one report each
    demo.run("UPDATE posts SET status='approved'"); R.nightly(demo, SUN, api)
    assert len(api.seen) == first


def test_refund_promise_matches_the_day(db):
    a = member(db)
    ask = lambda n: T.call(T.Ctx(db, "coach", MON + timedelta(days=n), a), "cancel_or_refund", dict(what="refund", reason="x"))[0]
    assert "in full" in ask(14)["outcome"] and "refused" in ask(14)
    owner.decide(db, 1, False)
    assert "Promise nothing" in ask(15)["outcome"]


def test_owner_can_reply_and_take_over(db):
    a = member(db); R.handle_message(db, a, "hi", MON, Fake("Hello"))
    owner.reply(db, a, "Come see me Tuesday", MON)
    api = Fake("ok"); R.handle_message(db, a, "sure", MON, api)
    assert "Come see me Tuesday" in str(api.seen[0]["messages"][-1])
    owner.take_over(db, a, True); api = Fake()
    assert "person" in R.handle_message(db, a, "hello?", MON, api) and not api.seen
    assert "988" in R.handle_message(db, a, "I want to die", MON, api)


def test_member_view_has_no_owner_data_or_names(demo):
    from iiy import state
    me = state.member(demo, 1, SUN)
    text = json.dumps(me)
    assert "pnl" not in text and all(n not in text for n in ("Cleo", "Finn", "CLEO", "Gus", "KIT"))
    assert me["me"]["hist"][-1][1] == E.statement(demo, demo.client(1), SUN)["price"]


def test_projected_price_matches_the_close(db):
    from iiy import state
    a = member(db); E.close_through(db, MON); train(db, a, MON + timedelta(days=1))
    p = state.member(db, a, MON + timedelta(days=1))["me"]["today"]["projected"]
    E.close_through(db, MON + timedelta(days=1))
    assert p == E.statement(db, db.client(a), MON + timedelta(days=1))["price"]


def test_no_ai_account_still_gets_an_answer(db):
    a = member(db)
    assert "person" in R.handle_message(db, a, "hi", MON, NS()) and db.all("SELECT * FROM escalations WHERE severity='urgent'")
