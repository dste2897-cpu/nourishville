"""Looks up a food by its barcode. Two databases are asked and compared, so a wrong entry in one is noticed.

Open Food Facts (openfoodfacts.org, Open Database License) and USDA FoodData Central (public domain, sent in by the makers).
Only the barcode number is sent, never who scanned it. Answers are remembered, as both services ask.
"""
import json, os, re, threading, time, urllib.error, urllib.parse, urllib.request
from collections import deque
from concurrent.futures import ThreadPoolExecutor, TimeoutError

OFF = "https://world.openfoodfacts.org/api/v2/product/{}.json?product_type=all&fields=code,product_name,product_name_en,brands,product_type,categories_tags,serving_size,serving_quantity,serving_quantity_unit,nutriments,allergens_tags,traces_tags,last_modified_t"
USDA = "https://api.nal.usda.gov/fdc/v1/foods/search?"
NOT_FOOD = {"en:non-food-products", "en:pet-food", "en:dog-food", "en:cat-food", "en:cosmetics", "en:hygiene", "en:cleaning-products", "en:medicines", "en:tobacco"}
ALLERGENS = {"milk": "milk", "eggs": "egg", "fish": "fish", "crustaceans": "shellfish", "molluscs": "shellfish", "nuts": "nuts", "peanuts": "peanut", "gluten": "gluten", "soybeans": "soy", "sesame-seeds": "sesame"}
GROUPS = {"other": "confectioneries chocolates crisps chips-and-fries sodas desserts sweet-spreads sauces biscuits-and-cakes ice-creams-and-sorbets", "fruit": "fruits fresh-fruits dried-fruits applesauces fruit-juices canned-fruits",
          "veg": "vegetables fresh-vegetables frozen-vegetables canned-vegetables salads tomatoes vegetables-based-foods-only", "dairy": "dairies milks yogurts cheeses", "protein": "meats fishes seafood eggs legumes tofu poultries canned-fishes meats-and-their-products beans protein-bars",
          "fat": "nuts nut-butters vegetable-oils olive-oils butters peanut-butters", "grain": "breakfast-cereals breads pastas rices crackers cereal-grains noodles tortillas"}


class Down(Exception):
    """A database could not answer. Never remembered."""


def digits_ok(code):
    """The last digit of a barcode is a sum of the others. It catches most misreads."""
    if not re.fullmatch(r"\d{8}|\d{12,14}", code or ""):
        return False
    body = [int(c) for c in reversed(code[:-1])]
    return (10 - sum(d * (3 if i % 2 == 0 else 1) for i, d in enumerate(body)) % 10) % 10 == int(code[-1])


def tidy(code):
    """One spelling for each product: 13 digits, or 8 for the short European kind."""
    code = re.sub(r"[\s-]", "", str(code or ""))
    if not code.isascii() or not digits_ok(code):
        raise ValueError("That number doesn't look right. Check each digit under the bars.")
    if len(code) == 14:
        code = code[1:] if code[0] == "0" else code
    return code.zfill(13) if len(code) == 12 else code


def kind(code):
    """Codes that can never be one packaged food."""
    if len(code) == 13:
        if code[:3] in ("977", "978", "979"):
            return "book"
        if code[:2] in ("98", "99", "05"):
            return "coupon"
        if code[0] == "2" or code[:2] in ("02", "04"):
            return "store"
    elif code[0] in "02":
        return "store"
    return ""


class _Stay(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None


_web = urllib.request.build_opener(_Stay)


def fetch(url, agent):
    """Returns (status, JSON or None, where it wanted to send us)."""
    try:
        with _web.open(urllib.request.Request(url, headers={"User-Agent": agent, "Accept": "application/json"}), timeout=7) as r:
            return r.status, json.loads(r.read(600_000)), ""
    except urllib.error.HTTPError as e:
        try:
            j = json.loads(e.read(60_000))
        except ValueError:
            j = None
        return e.code, j, e.headers.get("location") or ""
    except (OSError, ValueError) as e:
        raise Down(type(e).__name__)


def num(v, hi):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return round(v, 2) if 0 <= v <= hi else None


def clean(s, n=90):
    return re.sub(r"\s+", " ", re.sub(r"[\x00-\x1f<>]", " ", str(s or ""))).strip()[:n]


def title(s):
    return re.sub(r"[A-Za-z][A-Za-z']*", lambda m: m[0].capitalize(), s)


def from_off(code, agent):
    status, j, to = fetch(OFF.format(code), agent)
    if status in (301, 302, 303, 307, 308):  # their other sites hold beauty products, pet food and everything else
        host = urllib.parse.urlsplit(to).hostname or ""
        if re.search(r"open(beauty|products|petfood)facts", host):
            return {"not_food": True}
        raise Down("moved")
    if status == 404 or (isinstance(j, dict) and j.get("status") == 0):
        return None
    if status != 200 or not isinstance(j, dict) or not isinstance(j.get("product"), dict):
        raise Down(str(status))
    p, n = j["product"], j["product"].get("nutriments") or {}
    cats = {c for c in p.get("categories_tags") or [] if isinstance(c, str)}
    if p.get("product_type") not in (None, "", "food") or cats & NOT_FOOD:
        return {"not_food": True}
    per = {"k": num(n.get("energy-kcal_100g"), 9999), "p": num(n.get("proteins_100g"), 999), "c": num(n.get("carbohydrates_100g"), 999), "f": num(n.get("fat_100g"), 999), "fb": num(n.get("fiber_100g"), 999)}
    if per["k"] is None and num(n.get("energy-kj_100g"), 9999) is not None:
        per["k"] = round(n["energy-kj_100g"] / 4.184, 1)
    tags = lambda k: sorted({ALLERGENS[t[3:]] for t in p.get(k) or [] if isinstance(t, str) and t[3:] in ALLERGENS})
    unit = "ml" if (p.get("serving_quantity_unit") or "").lower() == "ml" else "g"
    return {"src": "off", "n": clean(p.get("product_name_en") or p.get("product_name")), "b": clean((p.get("brands") or "").split(",")[0], 40), "per": per, "sg": num(p.get("serving_quantity"), 5000), "u": unit, "st": clean(p.get("serving_size"), 40),
            "ks": num(n.get("energy-kcal_serving"), 9999), "g": group(cats), "al": tags("allergens_tags"), "tr": tags("traces_tags"), "alc": bool(cats & {"en:alcoholic-beverages"}), "pol": num(n.get("polyols_100g"), 100) or 0}


def group(cats):
    return next((g for g, words in GROUPS.items() if cats & {"en:" + w for w in words.split()}), "other")


def from_usda(code, agent):
    status, j, _ = fetch(USDA + urllib.parse.urlencode({"api_key": os.environ.get("FDC_KEY") or "DEMO_KEY", "query": f"gtinUpc:{code.zfill(14)}", "dataType": "Branded", "pageSize": 5}), agent)
    if status != 200 or not isinstance(j, dict):
        raise Down(str(status))
    same = [f for f in j.get("foods") or [] if str(f.get("gtinUpc") or "").zfill(14) == code.zfill(14)]
    if not same:
        return None
    f = max(same, key=lambda f: str(f.get("publishedDate") or ""))
    if re.search(r"pet food|dog food|cat food", str(f.get("foodCategory") or ""), re.I):
        return {"not_food": True}
    n = {x.get("nutrientId"): x.get("value") for x in f.get("foodNutrients") or []}
    unit = "ml" if str(f.get("servingSizeUnit") or "").lower() in ("ml", "mlt") else "g"
    name = clean(f.get("description"))
    return {"src": "usda", "n": title(name) if name.isupper() else name, "b": title(clean(f.get("brandName") or f.get("brandOwner"), 40)), "per": {"k": num(n.get(1008), 9999), "p": num(n.get(1003), 999), "c": num(n.get(1005), 999), "f": num(n.get(1004), 999), "fb": num(n.get(1079), 999)},
            "sg": num(f.get("servingSize"), 5000), "u": unit, "st": clean(f.get("householdServingFullText"), 40).lower(), "ks": None, "g": "other", "al": [], "tr": [], "alc": bool(re.search(r"alcohol|beer|wine|liquor", str(f.get("foodCategory") or ""), re.I)), "pol": 0}


def believable(s):
    """Can this entry's own numbers be true? A wrong entry is dropped, never repaired."""
    k, p, c, f = (s["per"][x] for x in "kpcf")
    if None in (k, p, c, f):
        return False
    if k > 905 or max(p, c, f) > 100.5 or p + c + f > 106:
        return False
    made, soft = 4 * p + 4 * c + 9 * f, 2.6 * ((s["per"]["fb"] or 0) + s["pol"])  # fiber and sugar alcohols carry fewer calories
    if s["alc"]:
        return k >= made * .7
    return made - soft - max(18, .2 * made) <= k <= made + max(18, .2 * made)


def serving(s):
    """The serving in grams, or None when it makes no sense (a crowd-made entry may say 1 g)."""
    g = s["sg"]
    if not g or g > 1500 or (g < 4 and s["per"]["k"] * g / 100 < 5 < s["per"]["k"]):
        return None
    if s["ks"] is not None and abs(s["ks"] - s["per"]["k"] * g / 100) > max(12, .15 * s["per"]["k"] * g / 100):
        return None  # its own per-serving and per-100 numbers disagree
    return g


def near(a, b):
    return abs(a - b) <= max(8, .08 * max(a, b))


def as_food(s):
    """Numbers for one serving, or for 100 g when the serving isn't known."""
    g = serving(s)
    words = re.sub(r"\s*\(?\s*about\b", "", s["st"]) if g else ""
    words = re.sub(r"\s*\(?[\d.,]+\s*(g|ml|grm|mlt)\)?\s*$", "", words, flags=re.I).strip(" (")
    base, u = g or 100, s["u"]
    size = f"{base:g} {u}"
    per = {k: (None if v is None else round(v * base / 100, 1)) for k, v in s["per"].items()}
    return {**per, "s": f"{words} ({size})" if words and words != size else size, "whole": bool(g)}


def combine(off, usda):
    if any(x and x.get("not_food") for x in (off, usda)):
        return {"found": "not_food"}
    both = [x for x in (usda, off) if x]
    if not both:
        return {"found": "no"}
    good = [x for x in both if believable(x)]
    named = next((x for x in both if x["n"]), both[0])  # makers write their own names in the USDA list
    out = {"found": "yes", "n": named["n"] or named["b"] or "Food", "b": named["b"] or both[0]["b"], "g": next((x["g"] for x in both if x["g"] != "other"), "other"),
           "al": sorted({a for x in both for a in x["al"]}), "tr": sorted({a for x in both for a in x["tr"]}), "from": [x["src"] for x in both]}
    if not good:
        return {**out, "sure": "none"}
    first = next((x for x in good if serving(x)), good[0])
    out |= as_food(first)
    out["src"] = first["src"]
    if len(good) == 2:
        a, b = good
        same = near(a["per"]["k"], b["per"]["k"]) and all(abs(a["per"][m] - b["per"][m]) <= max(2.5, .15 * max(a["per"][m], b["per"][m])) for m in "pcf")
        out["sure"] = "two" if same else "differ"
        if not same:
            other = b if first is a else a
            out["other"] = as_food(other) | {"src": other["src"]}
    else:
        out["sure"] = "one"
    return out


_gate = threading.Lock()
_pool = ThreadPoolExecutor(8)
AGENT = "FoodLogApp/1.0"  # a plain name: the databases never learn whose app this is
_asked = deque()  # both services limit how often one app may ask
_busy = {}  # a database that said "too many" gets a minute's rest


def ask(which, code, agent):
    if time.time() < _busy.get(which.__name__, 0):
        raise Down("resting")
    try:
        return which(code, agent)
    except Down as e:
        if str(e) in ("429", "503"):
            _busy[which.__name__] = time.time() + (60 if which is from_off else 600)
        raise


def look_up(db, code, agent=AGENT):
    code = tidy(code)
    what = kind(code)
    if what:
        return {"found": what, "code": code}
    row = db.one("SELECT data, at FROM barcodes WHERE code=?", code)
    if row:
        kept = json.loads(row["data"])
        age = time.time() - row["at"]
        if age < 86400 * (30 if kept["found"] == "yes" and not kept.get("half") else 2):
            return kept
    with _gate:
        while _asked and _asked[0] < time.time() - 60:
            _asked.popleft()
        if len(_asked) >= 60:
            raise Down("many")
        _asked.append(time.time())
    jobs = [_pool.submit(ask, w, code, agent) for w in (from_off, from_usda)]
    got, down = [], 0
    for j in jobs:
        try:
            got.append(j.result(timeout=16))
        except (Down, TimeoutError):
            got.append(None)
            down += 1
    if down == 2 or (down and not any(got)):  # never say "not found" when one of them couldn't answer
        if row:
            return json.loads(row["data"])
        raise Down("both" if down == 2 else "one")
    out = combine(*got) | {"code": code}
    if down:
        out["half"] = True
    db.run("INSERT OR REPLACE INTO barcodes VALUES(?,?,?)", code, json.dumps(out, ensure_ascii=False), time.time())
    return out
