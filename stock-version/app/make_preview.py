"""Build preview/index.html: the app with a made-up market inside it, so it opens without a server."""
import json, sys
from datetime import date
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "agents"))
from iiy import agents, safety, state, tools
from iiy.db import DB
from iiy.demo import build_app

today = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date.today()
db = DB()
build_app(db, today)
data = {"member": state.member(db, 1, today), "lead": state.member(db, db.one("SELECT id FROM clients WHERE status='lead'")["id"], today), "owner": state.owner(db, today),
        "prompts": {a: agents.system(a) for a in ("broker", "coach", "manager")}, "specs": {a: tools.specs(a) for a in ("broker", "coach")},
        "safety": {"rules": safety.RULES, "watch": safety.WATCH}}
for k in ("member", "lead"):
    data[k]["payments_on"] = True
data["member"]["me"].update(can_manage_card=True, billing="")
data["owner"]["alerting"].update(push=True, mail=True)
data["tour"] = state.tour()
data["from"] = data["member"]["plans"]["plans"]["listed"]["price_every_4_weeks"]
page = (HERE / "index.html").read_text()
tag = '<script id="demo" type="application/json">'
assert page.count(tag + "null") == 1
(HERE / "preview").mkdir(exist_ok=True)
(HERE / "preview" / "index.html").write_text(page.replace(tag + "null", tag + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")))
