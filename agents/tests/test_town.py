"""The town: coins can't be faked, timers belong to the server, and neighbours see only what they should."""
import json, sys
from datetime import date, timedelta
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).parents[1]))
from iiy import config as C, engine as E, owner, state, tools as T, town
from iiy.db import DB
from test_money_and_accounts import web  # noqa: F401

DAY = date(2026, 12, 21)  # a Monday


@pytest.fixture
def db(monkeypatch):
    monkeypatch.setattr(town, "SPEED", 1)  # the web tests speed the clock up
    d = DB()
    for i, (t, pub) in enumerate((("MAPLE", 1), ("ROWAN", 1), ("HUSH", 0)), 1):
        d.run("INSERT INTO clients(ticker,name,sector,plan,per_week,goal,status,start_date,public) VALUES(?,?,'IRON','listed',3,'secret goal','active',?,?)", t, f"Real{i}", str(DAY), pub)
    return d


def do(db, cid, minutes, at=0, day=DAY, took=None):
    town.sit(db, cid, "gym", 0, "squats", minutes, day, now=at + 1)
    return town.finish(db, cid, day, now=at + 1 + (minutes if took is None else took) * 60)


def test_minutes_come_from_the_servers_clock(db):
    assert do(db, 1, 45, took=0) == {"m": 0, "c": 0, "full": False}
    assert do(db, 1, 20, at=100, took=7)["m"] == 7
    assert do(db, 1, 20, at=9000, took=500) == {"m": 20, "c": 20, "full": True}  # never more than was asked for
    with pytest.raises(ValueError):
        town.finish(db, 1, DAY)


def test_paused_time_does_not_count(db):
    town.sit(db, 1, "yoga", 1, "", 30, DAY, now=1)
    town.hold_timer(db, 1, True, DAY, now=301); town.hold_timer(db, 1, True, DAY, now=400); town.hold_timer(db, 1, False, DAY, now=901)
    assert town.finish(db, 1, DAY, now=1201)["m"] == 10


def test_coins_stop_at_the_daily_cap_but_the_pool_does_not(db):
    got = [do(db, 1, 45, at=i * 9000)["c"] for i in range(3)]
    assert got == [45, 15, 0] and town.coins(db, 1) == C.COIN_MINUTES_PER_DAY and town.pool(db)["built"] == 135
    assert do(db, 1, 10, at=99999, day=DAY + timedelta(days=1))["c"] == 10


def test_two_sessions_in_a_day_are_one_workout(db):
    do(db, 1, 10); do(db, 1, 20, at=9000)
    assert [r["m"] for r in db.all("SELECT minutes m FROM events WHERE client_id=1")] == [30]
    assert E.progress(db, db.client(1), DAY)["this_week"]["workouts_done"] == 1


def test_a_very_short_session_is_not_a_workout(db):
    do(db, 1, 20, took=4)
    assert E.progress(db, db.client(1), DAY)["this_week"]["workouts_done"] == 0 and town.coins(db, 1) == 4


def test_telling_the_coach_as_well_does_not_pay_twice(db):
    do(db, 1, 30)
    out = T.call(T.Ctx(db, "coach", DAY, 1), "log_activity", {"kind": "workout", "minutes": 60, "detail": "", "days_ago": 0})
    assert "already" in json.dumps(out)
    assert town.coins(db, 1) == 30


def test_bad_choices_are_refused(db):
    for room, spot, m in (("moon", 0, 20), ("gym", 7, 20), ("gym", 0, 600), ("gym", 0, -5)):
        with pytest.raises(ValueError):
            town.sit(db, 1, room, spot, "", m, DAY)
    town.sit(db, 1, "gym", 0, "", 20, DAY)
    with pytest.raises(ValueError, match="already"):
        town.sit(db, 1, "lake", 0, "", 20, DAY)


def test_shop_takes_coins_once(db):
    with pytest.raises(ValueError, match="Not enough"):
        town.buy(db, 1, "tee", DAY)
    do(db, 1, 45)
    town.buy(db, 1, "tee", DAY)
    assert town.coins(db, 1) == 25 and town.look(db, 1)["shirt"] == "tee"
    with pytest.raises(ValueError, match="already"):
        town.buy(db, 1, "tee", DAY)
    for change in ({"shirt": "berry"}, {"hat": "tee"}, {"hc": "url(evil)"}, {"look": "x"}):
        with pytest.raises(ValueError):
            town.wear(db, 1, change)
    town.wear(db, 1, {"shirt": None, "hair": "puff"})
    assert town.look(db, 1)["shirt"] is None and town.owned(db, 1) == ["tee"]


def test_rest_and_habits_pay_once(db):
    town.rest(db, 1, DAY); town.habit(db, 1, "water", DAY)
    for again in (lambda: town.rest(db, 1, DAY), lambda: town.habit(db, 1, "water", DAY), lambda: town.habit(db, 1, "gold", DAY)):
        with pytest.raises(ValueError):
            again()
    town.rest(db, 1, DAY + timedelta(days=1))
    with pytest.raises(ValueError, match="this week"):
        town.rest(db, 1, DAY + timedelta(days=2))
    assert town.coins(db, 1) == 45
    do(db, 2, 20)
    with pytest.raises(ValueError, match="tomorrow"):
        town.rest(db, 2, DAY)


def test_neighbours_see_a_town_name_and_nothing_private(db):
    for cid in (1, 2, 3):
        town.sit(db, cid, "gym", 0, "bad knee rehab", 45, DAY)
    r = town.rooms(db, 1)["gym"]
    assert r["n"] == 2 and [p["name"] for p in r["people"]] == ["Rowan"]
    assert set(r["people"][0]) == {"name", "look", "left", "paused", "waving"}
    text = json.dumps(state.member(db, 1, DAY)["rooms"])
    assert not any(x in text for x in ("Real", "Hush", "knee", "secret"))
    town.wave(db, 2)
    assert town.rooms(db, 1)["gym"]["people"][0]["waving"]


def test_chest_pain_button_stops_training_and_alerts(db):
    town.sit(db, 1, "gym", 0, "", 45, DAY)
    town.unwell(db, 1, "urgent", DAY)
    assert db.client(1)["status"] == "held" and not town.sitting(db, 1)
    assert db.one("SELECT severity s FROM escalations")["s"] == "urgent" and "911" in state.talk(db, 1)[-1]["text"]
    with pytest.raises(ValueError, match="hold"):
        town.sit(db, 1, "gym", 0, "", 10, DAY)
    owner.clear_hold(db, 1, DAY)
    town.sit(db, 1, "gym", 0, "", 10, DAY)


def test_a_hold_ends_a_running_session(db):
    town.sit(db, 1, "gym", 0, "", 45, DAY); db.hold(1, str(DAY))
    assert town.rooms(db, 2)["gym"]["n"] == 0 and town.mine(db, 1, DAY)["sit"] is None


def test_forgotten_sessions_close_by_themselves(db):
    town.sit(db, 1, "lake", 0, "", 10, DAY, now=1)
    assert town.rooms(db, 2, now=9999)["lake"]["n"] == 0
    m = town.mine(db, 1, DAY, now=9999)
    assert m["sit"] is None and m["last"]["m"] == 10 and m["coins"] == 10
    town.sit(db, 1, "lake", 0, "", 45, DAY, now=10000); town.hold_timer(db, 1, True, DAY, now=10300)
    assert town.mine(db, 1, DAY, now=20000)["last"]["m"] == 5  # left on pause


def test_over_the_web(web):  # noqa: F811
    person, d = web; ana = person("ana@example.com")
    ok = lambda n, **b: ana.do(n, **b)
    start = ok("sit", room="gym", spot=0, goal="legs", minutes=20)
    assert start.status_code == 200 and start.json()["member"]["me"]["sit"]["room"] == "gym"
    assert ok("finish", minutes=999, m=999, coins=999).json()["member"]["me"]["last"]["m"] <= 3
    for n, b in (("sit", {}), ("sit", {"room": [], "spot": {}, "minutes": "x"}), ("buy", {"item": ["tee"]}), ("wear", {"change": 5}), ("wear", {"change": {"hair": {}}}), ("habit", {"kind": None}), ("unwell", {"kind": "x"})):
        assert ok(n, **b).status_code == 400, (n, b)
    assert "price" not in json.dumps(ana.get("/api/state").json()["member"]["me"]["reward"])
