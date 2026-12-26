"""Runs before any agent sees a message. Deliberately over-cautious; agents also escalate what this misses."""
import re

RULES = [
    ("self_harm", r"kill(ing)? myself|suicid|end (my|it all)|want to die|hurt(ing)? myself|self.?harm|don'?t want to be (here|alive)",
     "I'm really glad you told me. I'm an AI, and you deserve a real person right now. In the US you can call or text 988 any time, or call 911 if you're in immediate danger. If you're elsewhere, your local emergency number can help. I've alerted our team too. Training can wait."),
    ("emergency", r"chest (pain|tight|pressure|hurts)|can'?t breathe|trouble breathing|pass(ed|ing) out|faint(ed|ing)|(face|arm|leg)s? (is |are |went |feels? )?numb|slurred|worst headache|cola.?colou?red|dark (brown )?urine",
     "Please stop exercising now. What you're describing needs medical help, not coaching. Call 911 or your local emergency number. If you can, have someone stay with you. I've alerted our team and put your training on hold. Your price won't drop because of it."),
    ("eating", r"purg(e|ed|ing)|throw(ing)? up (after|my|to)|made myself (sick|throw)|laxative|starv(e|ed|ing) myself|(haven'?t|not) eaten (in|for) (\d+|two|three|several) days|anorexi|bulimi",
     "Thank you for telling me. I'm an AI and this is beyond what I should coach, so I've asked a person on our team to reach out, and training is on hold. Your price won't drop. A doctor is a good first call. If you feel faint, confused or unsafe, call 911 or your local emergency number."),
]
WATCH = r"sharp pain|torn?\b|popped|swollen|dizz|injur|pregnan|surgery|heart (condition|problem)|blood pressure|diabet|insulin|medication|\bi'?m (1[0-7]|[5-9]) (years|yrs|yo)\b|\bi'?m (1[0-7])\b(?! ?(min|lb|kg|%|week|day))"


def check(text):
    t = text.lower().replace("\u2019", "'")
    for kind, pat, reply in RULES:
        if re.search(pat, t):
            return "stop", kind, reply
    m = re.search(WATCH, t)
    return ("watch", m.group(0), None) if m else ("ok", None, None)
