"""Build preview/: NourishVille as three files that open without a server. python3 make_preview.py"""
import base64, json, shutil, sys
from pathlib import Path
HERE = Path(__file__).parent
OUT = HERE / (sys.argv[1] if len(sys.argv) > 1 else "preview")
data = {"ai": json.loads((HERE / "ai.json").read_text()), "safety": json.loads((HERE.parent / "agents" / "iiy" / "safety_patterns.json").read_text())}
page, tag = (HERE / "index.html").read_text(), '<script id="demo" type="application/json">'


def fence(css):
    """Keep the food screens' styles out of the 3D rooms: every rule only reaches inside #app and #dlg."""
    import re
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)

    def one(m):
        pre = m[1].strip()
        if pre.startswith("@") or re.fullmatch(r"(from|to|[\d.]+%)(\s*,\s*(from|to|[\d.]+%))*", pre):  # animation steps are not selectors
            return m[1] + "{"
        parts = re.split(r",(?![^()]*\))", pre)
        return ",".join(x if x.strip().startswith(("#", ".conf", ".vh", "body:")) else ":where(#app,#dlg,#brop) " + x.strip() for x in parts) + "{"

    return re.sub(r"([^{}]+)\{", one, css)


js = "\n".join((HERE / f).read_text() for f in ("core.js", "amount.js", "brain.js", "data.js", "foods/foodcat.js", "works.js", "muscle.js", "trainer.js", "micro.js", "words.js", "spell.js", "eye.js", "foodpics.js", "panfacts.js", "store.js"))
page = page.replace("/*FOOD_CSS*/", fence((HERE / "food.css").read_text())).replace("/*FOOD_JS*/", (HERE / "food.js").read_text().replace("/*PROGPAGE_JS*/", (HERE / "progpage.js").read_text()).replace("/*UPG_JS*/", (HERE / "upgrades.js").read_text()).replace("/*UPG2_JS*/", (HERE / "round2.js").read_text() + "\n" + (HERE / "round3.js").read_text() + "\n" + (HERE / "simple.js").read_text() + "\n" + (HERE / "scan.js").read_text() + "\n" + (HERE / "freelog.js").read_text() + "\n" + (HERE / "musclepage.js").read_text() + "\n" + (HERE / "recipes.js").read_text() + "\n" + (HERE / "focus.js").read_text() + "\n" + (HERE / "anatomy.js").read_text() + "\n" + (HERE / "howto.js").read_text() + "\n" + (HERE / "nav.js").read_text() + "\n" + (HERE / "gymlevel.js").read_text() + "\n" + (HERE / "hello.js").read_text() + "\n" + (HERE / "broci.js").read_text() + "\n" + (HERE / "welcome.js").read_text() + "\n" + (HERE / "feedback.js").read_text() + "\n" + (HERE / "restday.js").read_text() + "\n" + (HERE / "path.js").read_text() + "\n" + (HERE / "done.js").read_text()).replace("/*ONBOARD_JS*/", (HERE / "onboard.js").read_text()).replace("/*ROUTINE_JS*/", (HERE / "routine.js").read_text()).replace("/*FRIENDS_JS*/", (HERE / "friendpage.js").read_text()).replace("/*HABITS_JS*/", (HERE / "habits.js").read_text()).replace("/*VILLAGE_JS*/", (HERE / "village.js").read_text().replace("/*FUN_JS*/", (HERE / "fun.js").read_text() + "\n" + (HERE / "fest.js").read_text()))).replace("/*OUTSIDE_JS*/", (HERE / "outside.js").read_text()).replace("/*OWN_JS*/", js + (HERE / "own.js").read_text() + "\n" + (HERE / "gym.js").read_text().replace("/*QUICK_JS*/", (HERE / "quick.js").read_text() + "\n" + (HERE / "gymroom.js").read_text()) + "\n" + (HERE / "program.js").read_text() + "\n" + (HERE / "grow.js").read_text() + "\n" + (HERE / "decor.js").read_text() + "\n" + (HERE / "house.js").read_text().replace("/*ROOMS_JS*/", (HERE / "rooms.js").read_text()) + "\n" + (HERE / "walk.js").read_text() + "\n" + (HERE / "camera.js").read_text() + "\n" + (HERE / "land.js").read_text() + "\n" + (HERE / "chibi.js").read_text().replace("/*BROCCI_JS*/", (HERE / "brocci3d.js").read_text()) + "\n" + (HERE / "people.js").read_text() + "\n" + (HERE / "lofi.js").read_text() + "\n" + (HERE / "stations.js").read_text() + "\n" + (HERE / "amb.js").read_text() + "\n" + (HERE / "medals.js").read_text() + "\n" + (HERE / "friends.js").read_text() + "\n" + (HERE / "tips.js").read_text() + "\n" + (HERE / "phone.js").read_text() + "\n" + (HERE / "glow.js").read_text() + "\n" + (HERE / "streakfx.js").read_text() + "\n" + (HERE / "mgym.js").read_text() + "\n" + (HERE / "jgym.js").read_text())
page = page.replace('<script src="three.min.js"', '<script src="art.js"></script>\n<script src="three.min.js"').replace('<script src="/three.min.js"', '<script src="art.js"></script>\n<script src="/three.min.js"')
assert page.count(tag + "null") == 1
(OUT).mkdir(exist_ok=True)
(OUT / "index.html").write_text(page.replace(tag + "null", tag + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")))
for f in ("three.min.js", "usda.js", "reader/reader.js", "reader/zxing_reader.wasm"):
    shutil.copy(HERE / f, OUT / Path(f).name)
# the photo reader's model, fetched only when someone uses a photo
(OUT / "eyedata.js").write_text("window.EYEB=\"" + base64.b64encode((HERE / "eye/food.bin").read_bytes()).decode() + "\"")
# all artwork in one file, so the page is three files instead of 160
(OUT / "art.js").write_text("window.ART=" + json.dumps({f.stem: "data:image/webp;base64," + base64.b64encode(f.read_bytes()).decode() for f in sorted((HERE / "art").glob("*.webp")) if f.stem != "town"}))
