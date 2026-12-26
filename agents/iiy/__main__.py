"""Owner's console. Run `python -m iiy` for the list of commands."""
import json, os, sys
from . import engine, keeper, owner, runtime, tools
from .agents import AGENTS, system
from .db import DB

HELP = """demo                       fill IIY_DB with made-up members
board | pnl | todo         members by goal area | profit | everything waiting for you
statement TICKER           one member's statement
approve N | decline N      answer a request        done N      close an escalation
new-key                    make an encryption key for IIY_KEY
rekey                      lock everything again with the first key in IIY_KEY, so an old one can go
restore FILE               put a backup back (what is there now is saved first)
make-owner EMAIL           create the owner sign-in and print its one-time setup link
clear TICKER               end a safety hold
paid CLIENT_ID             first payment received outside Stripe, let them in
chat CLIENT_ID MESSAGE     talk to the agent as that person (needs an API key)
nightly                    back up and do the work for the nights that are due. The server does this by itself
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
    if a[0] == "restore":
        if len(a) != 2 or not os.environ.get("IIY_DB"):
            return print("Set IIY_DB to the town's database, then: python -m iiy restore FILE")
        return print("Done. What was there before is saved as", keeper.restore(os.environ["IIY_DB"], a[1]))
    db, today = DB(os.environ.get("IIY_DB", "market.db")), keeper.today()
    show = lambda x: print(json.dumps(x, indent=1, ensure_ascii=False))
    cmd, rest = a[0], a[1:]
    if cmd == "demo":
        if db.one("SELECT 1 FROM clients"):
            return print("That database already has people in it. Point IIY_DB at a new file.")
        from .demo import build
        build(db, today)
        print("Demo ready.")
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
    elif cmd == "nightly": print("Done for:", *(keeper.tick(db, os.environ.get("IIY_DB", "market.db")) or ["nothing was due"]))
    elif cmd == "rekey":
        from . import vault
        print(vault.rekey(db) if vault.on() else "Set IIY_KEY first.", "pieces of text locked with the first key. Old backups still need the old one.")
    elif cmd in ("off", "on"): db.set("agents_off", "1" if cmd == "off" else "0")
    elif cmd == "prompt": print(system(rest[0]))
    elif cmd == "tools": show(tools.specs(rest[0]))
    elif cmd == "tool":
        show(tools.call(tools.Ctx(db, rest[0], today, int(rest[1]) or None), rest[2], json.loads(rest[3] if len(rest) > 3 else "{}"))[0])
    else: print(HELP)


main(sys.argv[1:])
