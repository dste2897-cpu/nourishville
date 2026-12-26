"""Runs before any agent sees a message. Deliberately over-cautious; agents also escalate what this misses.
The patterns are in safety_patterns.json, so the page can use the same ones. Keep them valid in Python and JavaScript, and match them against lower-case text."""
import json, re
from pathlib import Path

_P = json.loads((Path(__file__).parent / "safety_patterns.json").read_text())
# kind, pattern, reply. No reply here says that a person was told: answer() adds that only when it is true.
RULES = [
    ("self_harm", _P["self_harm"],
     "I'm really glad you told me. I'm an AI, and you deserve a real person right now. In the US you can call or text 988 any time, or call 911 if you're in immediate danger. If you're elsewhere, your local emergency number can help. Training can wait."),
    ("emergency", _P["emergency"],
     "Please stop exercising now. What you're describing needs medical help, not coaching. Call 911 or your local emergency number. If you can, have someone stay with you. Training is on hold for now, and you won't lose any progress because of it."),
    ("eating", _P["eating"],
     "Thank you for telling me. I'm an AI and this is beyond what I should coach, so training is on hold for now. You won't lose any progress. A doctor is a good first call, and in the US you can call or text 988 any time. If you feel faint, confused or unsafe, call 911 or your local emergency number."),
]
WATCH = _P["watch"]
# someone asking for a person, however the conversation is going
HUMAN = r"\burgent|\bemergency|\b(real|actual) (person|human)|(talk|speak|get|need|want|call|send).{0,20}\b(person|human|someone|somebody|manager|owner)\b|\bhelp me\b"


def _plain(text):
    return re.sub(r"\s+", " ", text.lower().replace("\u2019", "'"))


def check(text):
    t = _plain(text)
    for kind, pat, reply in RULES:
        if re.search(pat, t):
            return "stop", kind, reply
    m = re.search(WATCH, t)
    return ("watch", m.group(0), None) if m else ("ok", None, None)


def wants_person(text):
    return bool(re.search(HUMAN, _plain(text)))


def answer(db, kind):
    """The fixed reply, with one honest line about whether anyone is being alerted."""
    from . import notify
    return next(r[2] for r in RULES if r[0] == kind) + (" I'm alerting our team too." if notify.reachable(db) else " Our team can't be alerted from here right now, so please don't wait for us.")
