"""Build the food lists from the USDA National Nutrient Database, release 28 (2015, public domain).

  python3 -I make_foods.py FOLDER     FOLDER holds USDA's own ABBREV.txt and FOOD_DES.txt

Writes foodcat.js (everyday foods named in extra.txt) and usda.js (the long list, opened only when someone asks for it).
extra.txt: our name ~ USDA's name ~ serving ~ grams ~ group"""
import json, re, sys
from pathlib import Path
SRC, OUT = Path(sys.argv[1]), Path(__file__).parent
rows = lambda f: ([x.strip("~") for x in l.rstrip("\r\n").split("^")] for l in open(SRC / f, encoding="latin-1"))
des = {r[0]: (r[1], r[2]) for r in rows("FOOD_DES.txt")}
nut = {r[0]: r for r in rows("ABBREV.txt")}
by = {d[1].lower(): n for n, d in des.items()}
num = lambda x: None if x == "" else float(x)
short = lambda x: "" if x is None else f"{x:g}"
MIC = [(11, 18), (25, 1.7), (31, 2.4), (29, 400), (20, 90), (41, 20), (10, 1300), (14, 4700), (12, 420)]  # column, Daily Value. Percent of it in 100 g, for the "My focus" tags
def mic(n): return ",".join("" if nut[n][c] == "" else str(round(float(nut[n][c]) / dv * 100)) for c, dv in MIC)
def per(n, g=100):  # kcal, protein, carbs, fat, fiber in g grams
    r = nut[n]; return [None if num(r[i]) is None else round(num(r[i]) * g / 100, 0 if i == 3 else 1) for i in (3, 4, 7, 5, 8)]

out = []
for l in (OUT / "extra.txt").read_text().splitlines():
    name, usda, s, g, group = l.split("~")
    v = per(by[usda.lower()], float(g)); assert None not in v[:4], name
    out.append("|".join([name, f"{s} ({g} g)", *map(short, v), group]))
(OUT / "foodcat.js").write_text("/* Made by foods/make_foods.py from USDA release 28. Don't edit by hand. */\nconst MOREFOODS=`" + "\n".join(out) + "`;\nFOODS.push(...MOREFOODS.split('\\n').map(l=>{const[n,s,k,p,c,f,fb,g]=l.split('|');return{n,s,k:+k,p:+p,c:+c,f:+f,fb:fb===''?null:+fb,g}}));\n")

SKIP = {"0300", "3500"}  # baby foods; a small research group
GROUP = {"0100": "dairy", "0400": "fat", "0500": "protein", "0700": "protein", "0900": "fruit", "1000": "protein", "1100": "veg", "1200": "fat", "1300": "protein", "1500": "protein", "1600": "protein", "1700": "protein", "0800": "grain", "2000": "grain"}
big = []
for n, (grp, name) in des.items():
    if grp in SKIP or (grp in {"1000", "1300", "1700"} and (re.search(r"\braw\b", name) or "lean and fat" in name)) or re.search(r"industrial|infant|formula", name, re.I):
        continue
    v = per(n)
    if None in v[:4]:
        continue
    r = nut[n]; g, d = (r[-5], r[-4]) if r[-5] else ("", "")
    if name.startswith(("Avocados", "Olives")): grp = "0400"
    if grp == "0100" and re.match(r"Egg", name): grp = "0500"
    big.append("|".join([re.sub(r"\s*\(includes.*?USDA.*?\)", "", name).replace("|", "/"), *map(short, v), GROUP.get(grp, "other"), d.replace("|", "/").lower(), g, mic(n)]))
big.sort(key=str.lower)
(OUT.parent / "usda.js").write_text("window.USDA=" + json.dumps("\n".join(big), ensure_ascii=False) + ";\n")
print(len(out), "everyday foods,", len(big), "in the long list,", (OUT.parent / "usda.js").stat().st_size // 1024, "KB")
