"""Owner's console. Run `python -m iiy` for the list of commands."""
import json, os, sys
from datetime import date
from . import engine, owner, runtime, tools
from .agents import AGENTS, system
from .db import DB

HELP = """demo                       build a made-up market in IIY_DB
board | pnl | todo         market board | profit | everything waiting for you
statement TICKER           one member's statement
approve N | decline N      answer a request        done N      close an escalation
new-key                    make an encryption key for IIY_KEY
make-owner EMAIL           create the owner sign-in and print its one-time setup link
clear TICKER               end a safety hold
paid CLIENT_ID             first payment received, open the listing
chat CLIENT_ID MESSAGE     talk to the agent as that person (needs an API key)
nightly                    close the market and run the agents (needs an API key)
off | on                   stop or restart every agent
prompt AGENT               show an agent's instructions
tools AGENT                show an agent's tools
tool AGENT CLIENT_ID NAME JSON   run one tool by hand (CLIENT_ID 0 for none)"""


def main(a):
    if not a:
        return print(HELP)
    if a[0] == "new-key":
        from . import vault
        return print(vault.new_key())
    db, today = DB(os.environ.get("IIY_DB", "market.db")), date.fromisoformat(os.environ.get("IIY_TODAY", str(date.today())))
    show = lambda x: print(json.dumps(x, indent=1, ensure_ascii=False))
    cmd, rest = a[0], a[1:]
    if cmd == "demo":
        if db.one("SELECT 1 FROM clients"):
            return print("That database already has people in it. Point IIY_DB at a new file.")
        from .demo import build
        build(db, today)
        print("Demo market ready.")
    elif cmd == "board": show(engine.board(db, today))
    elif cmd == "pnl": show(engine.pnl(db, today))
    elif cmd == "todo":
        s = tools.floor_status(tools.Ctx(db, "manager", today))
        show({k: s[k] for k in ("open_escalations", "waiting_for_approval", "at_risk")})
    elif cmd == "statement": show(engine.statement(db, db.by_ticker(rest[0]), today))
    elif cmd in ("approve", "decline"): print(owner.decide(db, int(rest[0]), cmd == "approve", today))
    elif cmd == "done": owner.resolve(db, int(rest[0]))
    elif cmd == "clear": owner.clear_hold(db, db.by_ticker(rest[0])["id"], today)
    elif cmd == "paid": owner.activate(db, int(rest[0]), today)
    elif cmd == "make-owner":
        from . import accounts
        print(os.environ.get("IIY_URL", "http://localhost:8000") + "/#reset-" + accounts.make_owner(db, rest[0]), "\nThis link works once, for one hour.")
    elif cmd == "chat": print(runtime.handle_message(db, int(rest[0]), " ".join(rest[1:]), today))
    elif cmd == "nightly": runtime.nightly(db, today)
    elif cmd in ("off", "on"): db.set("agents_off", "1" if cmd == "off" else "0")
    elif cmd == "prompt": print(system(rest[0]))
    elif cmd == "tools": show(tools.specs(rest[0]))
    elif cmd == "tool":
        show(tools.call(tools.Ctx(db, rest[0], today, int(rest[1]) or None), rest[2], json.loads(rest[3] if len(rest) > 3 else "{}"))[0])
    else: print(HELP)


main(sys.argv[1:])
