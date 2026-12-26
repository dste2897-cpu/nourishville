"""Turns the renders from concept/food3d/food.py into the app's pictures: python3 tools/foodart.py RENDER_DIR [names]. With names, only those dishes are converted."""
import sys
from pathlib import Path
from PIL import Image,ImageEnhance
R=Path(sys.argv[1]);A=Path(__file__).resolve().parent.parent/"art"
N={"scramble":["f_scramble","scramble"],"oat":["f_oat","m_oat"],"toast":["m_toast"],"chicken":["f_chicken","bowl"],"salad":["f_salad"],"lentil":["f_lentil"],"teriyaki":["f_teriyaki"],"curry":["f_curry"],"jollof":["m_jollof"],"bowl":["f_smoothie"],"apple":["m_apple"],"chbowl":["m_bowl"],"salmon":["m_salmon"],"yog":["m_yogurt"],"s1":["s1"],"s2":["s2"],"s3":["s3"],"s4":["s4"]}
NEW=["eggwrap","quesa","tunabean","pnoodle","tray","stuffed","minestrone","hummusplate","bites","parfait","fruitsalad","apples","shak","tacos","ricebowl","tagine"]
N.update({k:[f"f_{k}"] for k in NEW})
ONLY=sys.argv[2:]
if ONLY:N={k:N[k] for k in ONLY}
for k,L in N.items():
    im=Image.open(R/f"{k}.png").convert("RGB");im=ImageEnhance.Color(im).enhance(1.08);w=440 if k[0]=="s" and k[1:].isdigit() else 640
    im=im.resize((w,w*3//4),Image.LANCZOS)
    for n in L:(im if not n.startswith("m_") or L[0]==n and k in("toast","jollof") else im.resize((440,330),Image.LANCZOS)).save(A/f"{n}.webp",quality=84,method=6)
for n in() if ONLY else("bowl_s","bowl_m","bowl_l","bowl_xl"):
    im=Image.open(R/f"{n}.png").convert("RGBA");b=im.getbbox();s=max(b[2]-b[0],b[3]-b[1]);o=Image.new("RGBA",(s,s));o.paste(im.crop(b),((s-b[2]+b[0])//2,(s-b[3]+b[1])//2));o.resize((190,190),Image.LANCZOS).save(A/f"{n}.webp",quality=88)
