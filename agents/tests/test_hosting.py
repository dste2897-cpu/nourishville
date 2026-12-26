"""Running unattended: the nightly work, backups, the invite code and the settings Render uses."""
import base64, importlib, os, sqlite3, subprocess, sys
from datetime import date, datetime
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).parents[1]))
from iiy import accounts as A, keeper as K, runtime, vault
from iiy.db import DB
APP = Path(__file__).parents[2] / "app"
at = lambda *a: datetime(*a, tzinfo=K.zone())


@pytest.fixture
def filed(tmp_path, monkeypatch):
    for k in ("ANTHROPIC_API_KEY", "IIY_KEY", "SMTP_HOST", "NTFY_URL", "IIY_TODAY"):
        monkeypatch.delenv(k, raising=False)
    p = tmp_path / "t.db"; d = DB(str(p))
    d.run("INSERT INTO clients(ticker,name,sector,plan,per_week,status,start_date) VALUES('MAPLE','M','IRON','listed',3,'active','2026-12-01')")
    return d, p


def test_a_night_runs_once_after_4am(filed):
    d, p = filed
    assert K.tick(d, p, at(2026, 12, 22, 3, 59)) == [date(2026, 12, 20)]
    assert K.tick(d, p, at(2026, 12, 22, 4, 1)) == [date(2026, 12, 21)] and K.tick(d, p, at(2026, 12, 22, 23)) == []


def test_missed_nights_are_made_up_but_not_forever(filed):
    d, p = filed; d.set("last_night", "2026-12-18")
    assert len(K.tick(d, p, at(2026, 12, 22, 5))) == 3
    d.set("last_night", "2026-10-01")
    assert len(K.tick(d, p, at(2026, 12, 23, 5))) == K.CATCH_UP


def test_without_ai_the_night_is_quiet(filed):
    d, p = filed
    K.tick(d, p, at(2026, 12, 21, 5))  # Sunday's work, when every agent would run
    assert not d.all("SELECT * FROM reports") and not d.all("SELECT * FROM alerts") and not d.all("SELECT * FROM escalations")


def test_a_failed_night_job_is_not_urgent(filed):
    d, _ = filed
    runtime.run_job(d, "manager", "x", date(2026, 12, 21), api=object())
    assert [r["severity"] for r in d.all("SELECT severity FROM escalations")] == ["normal"] and not d.all("SELECT * FROM alerts")


def test_agents_run_only_when_there_are_members(filed, monkeypatch):
    d, p = filed; ran = []
    monkeypatch.setattr(runtime, "run_job", lambda db, agent, *a, **k: ran.append(agent))
    K.tick(d, p, at(2026, 12, 22, 5), api=object()); assert "manager" in ran
    ran.clear(); d.run("DELETE FROM clients"); K.tick(d, p, at(2026, 12, 23, 5), api=object()); assert not ran


def test_backups_open_again_and_old_ones_go(filed):
    d, p = filed
    for i in range(1, 19):
        K.backup(d, p, date(2026, 12, i))
    kept = sorted((p.parent / "backups").iterdir())
    assert len(kept) == K.KEEP and kept[-1].name == "2026-12-18.db"
    assert sqlite3.connect(kept[-1]).execute("SELECT ticker FROM clients").fetchone()[0] == "MAPLE"
    assert d.setting("last_backup") == "2026-12-18"


def test_a_failed_backup_tells_the_owner(filed):
    d, p = filed; (p.parent / "backups").write_text("in the way")
    K.backup(d, p, date(2026, 12, 1))
    assert "backup failed" in d.one("SELECT reason r FROM escalations")["r"]


def test_the_day_follows_the_owners_time_zone(monkeypatch):
    monkeypatch.delenv("IIY_TODAY", raising=False)
    monkeypatch.setenv("IIY_TZ", "Pacific/Kiritimati"); a = K.today()
    monkeypatch.setenv("IIY_TZ", "Pacific/Pago_Pago"); assert (a - K.today()).days == 1


def test_a_key_made_by_render_works(monkeypatch):
    for _ in range(20):  # ordinary base64, which can hold + and /
        monkeypatch.setenv("IIY_KEY", base64.b64encode(os.urandom(32)).decode())
        assert vault.unseal(vault.seal("knee")) == "knee"


def test_invite_code(filed):
    d, _ = filed
    A.check_invite(d, "", "", "1"); A.check_invite(d, " Maple-Pool ", "maple-pool", "1")
    with pytest.raises(A.Denied, match="invite"):
        A.check_invite(d, "guess", "maple-pool", "1")
    with pytest.raises(A.Denied, match="Too many"):
        for _ in range(20):
            try: A.check_invite(d, "guess", "maple-pool", "1")
            except A.Denied as e:
                if "Too many" in str(e): raise


def test_owner_setup_link_stops_once_used(filed):
    d, _ = filed
    t = A.first_owner(d, "boss@example.com"); assert t and A.first_owner(d, "boss@example.com") != t
    A.use_reset(d, A.first_owner(d, "boss@example.com"), "a long enough 1", "1")
    assert A.first_owner(d, "boss@example.com") is None and A.first_owner(d, "other@example.com") is None


def test_the_server_as_render_starts_it(tmp_path, monkeypatch):
    from starlette.testclient import TestClient
    for k in ("IIY_URL", "IIY_DEMO", "IIY_TODAY", "SMTP_HOST"):
        monkeypatch.delenv(k, raising=False)
    for k, v in {"RENDER": "true", "RENDER_EXTERNAL_URL": "https://town.onrender.com", "IIY_DB": str(tmp_path / "t.db"), "IIY_KEY": vault.new_key(), "IIY_INVITE": "maple", "SMTP_PORT": ""}.items():
        monkeypatch.setenv(k, v)
    monkeypatch.syspath_prepend(str(APP)); sys.modules.pop("server", None); server = importlib.import_module("server")
    c = TestClient(server.app, base_url="https://town.onrender.com")
    try:
        assert c.get("/healthz", headers={"host": "10.0.0.1"}).text == "ok" and c.get("/", headers={"host": "evil.example"}).status_code == 400
        assert c.get("/api/state").json()["invite"] is True
        new = {"email": "a@example.com", "password": "long enough 12"}
        assert c.post("/api/signup", json=new).status_code == 400
        r = c.post("/api/signup", json={**new, "invite": "Maple"}, headers={"cf-connecting-ip": "203.0.113.9", "x-forwarded-for": "6.6.6.6"})
        assert r.status_code == 200 and "secure" in r.headers["set-cookie"].lower()
        assert DB(str(tmp_path / "t.db")).one("SELECT 1 x FROM attempts WHERE key='signup:203.0.113.9'")
    finally:
        os.environ.pop("IIY_URL", None); sys.modules.pop("server", None)
