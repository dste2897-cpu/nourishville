"""Vitamins and minerals for our foods and recipes, from the USDA National Nutrient Database, release 28 (2015, public domain).

  python3 -I make_micro.py FOLDER     FOLDER holds USDA's own ABBREV.txt and FOOD_DES.txt. Run make_foods.py first.

Writes micro.js. Values are amounts in the serving we show; an empty place means USDA has no number, or that it depends on the brand or the cook.
Each of our foods names the USDA entry it starts with ("a & b" = the name must also hold b). Among entries that fit, the one closest to our calories and
macros is used, and a match that is far off stops the build."""
import json, re, sys
from pathlib import Path
SRC, HERE = Path(sys.argv[1]), Path(__file__).parent
rows = lambda f: ([x.strip("~") for x in l.rstrip("\r\n").split("^")] for l in open(SRC / f, encoding="latin-1"))
des = {r[0]: r[2] for r in rows("FOOD_DES.txt")}
nut = {r[0]: r for r in rows("ABBREV.txt")}
# column in ABBREV.txt: iron mg, B6 mg, B12 mcg, folate mcg DFE, C mg, D mcg, calcium mg, potassium mg, magnesium mg
COL = [11, 25, 31, 29, 20, 41, 10, 14, 12]
num = lambda x: None if x == "" else float(x)
low = {n: d.lower() for n, d in des.items() if n in nut}
BAD = []
def find(q, g=None, want=None, skip=()):
    first, *more = [x.strip() for x in q.lower().split("&")]
    L = [n for n, d in low.items() if d.startswith(first) and all(m in d for m in more)]
    if not L:
        BAD.append(f"no USDA entry: {q}"); return "01001", 0
    if not want: return min(L, key=lambda n: len(low[n])), 0
    def far(n):
        v = [(num(nut[n][i]) or 0) * g / 100 for i in (3, 4, 7)]
        return sum(abs(a - b) * k for a, b, k in zip(v, want, (1, 4, 4)))
    n = min(L, key=lambda n: (round(far(n) / 8), sum(nut[n][c] == "" for c in COL), len(low[n])))
    return n, far(n)
def vals(n, g): return [None if num(nut[n][c]) is None else num(nut[n][c]) * g / 100 for c in COL]
rnd = lambda v: "" if v is None else f"{v:.0f}" if v >= 20 else f"{v:.1f}".rstrip("0").rstrip(".") if v >= 1 else f"{v:.2f}".rstrip("0").rstrip(".") or "0"

ours = {}
for l in re.search(r"const FOODS=`(.*?)`", (HERE.parent / "data.js").read_text(), re.S)[1].split("\n"):
    n, s, k, p, c, *_ = l.split("|"); ours[n] = (float(re.search(r"([\d.]+) g\)$", s)[1]), [float(k), float(p), float(c)])
M = {}
for l in (HERE / "micro.txt").read_text().split("== recipes")[0].splitlines():
    if l and not l.startswith("#"): a, b = l.split("~"); M[a] = b
miss = [n for n in ours if n not in M]; extra = [n for n in M if n not in ours]
if miss or extra: raise SystemExit(f"missing {miss}\nunknown {extra}")
out, bad, log = {}, BAD, []
for n, q in M.items():
    if q == "-": continue
    wide = q.startswith("?"); q, *blank = q.lstrip("?").split(" !"); g, w = ours[n]; i, d = find(q, g, w)
    if d > max(22, w[0] * .2) * (3 if wide else 1): bad.append(f"{n}: {des[i]} is off by {d:.0f}")
    v = vals(i, g)
    if blank: v = [None if str(j) in blank[0].split(",") else x for j, x in enumerate(v)]
    out[n] = v; log.append(f"{n}  <-  {des[i]}  ({d:.0f})")
for l in (HERE / "extra.txt").read_text().splitlines():
    n, u, s, g, _ = l.split("~")
    if n in ("Energy drink", "Cranberry juice drink"): continue  # depends on what the brand adds
    i = next(i for i, d in low.items() if d == u.lower()); out[n] = vals(i, float(g))
# recipes: id ~ servings ~ entry=grams; entry=grams
RE = {r["id"]: r for r in map(lambda l: json.JSONDecoder().raw_decode(l)[0], re.findall(r'^\{"id":.*$', (HERE.parent / "data.js").read_text(), re.M))}
rec = {}
for l in (HERE / "micro.txt").read_text().split("== recipes\n")[1].splitlines():
    rid, sv, L = l.split("~"); tot = [0.0] * len(COL); kc = pr = 0; r = RE.pop(rid)
    parts = [x.strip() for x in L.split(";")]
    for x in parts:
        q, g = x.rsplit("=", 1); g, *blank = g.split("!"); g = float(g); i, _ = find(q)
        kc += float(nut[i][3]) * g / 100; pr += float(nut[i][4]) * g / 100
        for j, v in enumerate(vals(i, g)):
            if v is None or (blank and str(j) in blank[0].split(",")): v = None
            tot[j] = None if tot[j] is None or v is None else tot[j] + v
        log.append(f"   {rid}: {x}  <-  {des[i]}")
    wide = 2 if "?" in sv else 1; sv = int(sv.strip("?")); kc /= sv; pr /= sv
    if abs(kc - r["k"]) > max(40, r["k"] * .14) * wide or abs(pr - r["p"]) > max(4, r["p"] * .2) * wide: bad.append(f"recipe {rid}: {kc:.0f} kcal {pr:.0f} g, we say {r['k']} and {r['p']}")
    rec[rid] = [None if v is None else v / sv for v in tot]
if RE: bad.append(f"recipes left out: {list(RE)}")
if "-v" in sys.argv: print("\n".join(log))
if bad: raise SystemExit("CHECK\n" + "\n".join(bad))
J = lambda d: "\n".join(k + "|" + ",".join(map(rnd, v)) for k, v in d.items())
(HERE.parent / "micro.js").write_text("/* Made by foods/make_micro.py from USDA release 28. Don't edit by hand. name|iron mg,B6 mg,B12 mcg,folate mcg DFE,C mg,D mcg,calcium mg,potassium mg,magnesium mg. Empty: not known */\nconst MICF=`" + J(out) + "`,MICR=`" + J(rec) + "`;\n")
print(len(out), "foods,", len(rec), "recipes")
