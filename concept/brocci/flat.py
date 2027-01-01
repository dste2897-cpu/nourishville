"""Fit the pictures drawn by flat.js to the sizes the app uses. Run: python3 flat.py folder"""
import sys,pathlib
from PIL import Image
D=pathlib.Path(sys.argv[1]);ART=pathlib.Path(__file__).resolve().parents[2]/'app'/'art'
OUT={**{f'b_{k}':(k,400,440) for k in 'happy waving cheer excited jump panic party sad sleepy trophy eating'.split()},'keeper':('keeper',400,520),'chef':('chef',380,520),'sprout':('sprout',400,520),'coach':('coach',369,420),'planner':('planner',366,404),'wink':('wink',440,440),'wink2':('wink2',400,372),'pet_broccy':('pet',400,500)}
for n,(k,W,H) in OUT.items():
    # the drawing's own frame is 580 x 656 with his feet at the bottom; keep him there so the still and the moving Brocci line up
    a=Image.open(D/f'{k}.png').convert('RGBA');q=min(W/580,H/656);w,h=W/q,H/q;x=160+290-w/2;y=200+656-h
    a=a.transform((W*2,H*2),Image.AFFINE,(w/(W*2),0,x,0,h/(H*2),y),Image.BICUBIC).resize((W,H),Image.LANCZOS);a.save(ART/f'{n}.webp',quality=92,method=6)
# the app icon is the owner's own; the two alert faces match it
I=ART.parent/'icons';bg=Image.open(pathlib.Path(__file__).parent/'app-icon.png').convert('RGB');bg.resize((512,512),Image.LANCZOS).save(I/'happy.png',optimize=True)
for k in('panic','sad'):
    a=Image.open(D/f'{k}.png').convert('RGBA');x0,y0,x1,_=a.getbbox();a=a.crop((x0,y0,x1,720));s=470/a.width;a=a.resize((470,round(a.height*s)),Image.LANCZOS);o=Image.new('RGB',(512,512),bg.getpixel((8,8)));y=max(36,512-a.height);o.paste(a,(21,y),a);o.save(I/f'{k}.png',optimize=True)
# the kitchen picture had an old broccoli friend on the counter: paint him out and stand the new Brocci there
import cv2,numpy as np
K=ART/'kitchen.webp';mk=pathlib.Path(__file__).parent/'kitchen-before.webp'
if not mk.exists():mk.write_bytes(K.read_bytes())
c=cv2.cvtColor(np.array(Image.open(mk).convert('RGB')),cv2.COLOR_RGB2BGR);m=np.zeros(c.shape[:2],np.uint8)
cv2.ellipse(m,(434,278),(97,74),0,0,360,255,-1);cv2.rectangle(m,(366,318),(502,398),255,-1)
c=cv2.inpaint(c,m,5,cv2.INPAINT_TELEA);o=Image.fromarray(cv2.cvtColor(c,cv2.COLOR_BGR2RGB))
b=Image.open(ART/'wink.webp').convert('RGBA');b=b.crop(b.getbbox());w=186;b=b.resize((w,round(b.height*w/b.width)),Image.LANCZOS)
sh=Image.new('RGBA',o.size,(0,0,0,0));from PIL import ImageDraw,ImageFilter,ImageEnhance
ImageDraw.Draw(sh).ellipse((386,384,482,402),fill=(40,18,6,150));o=Image.alpha_composite(o.convert('RGBA'),sh.filter(ImageFilter.GaussianBlur(4)))
al=b.getchannel('A');t=ImageEnhance.Brightness(b.convert('RGB')).enhance(.9);o.paste(t,(434-w//2,394-b.height),al);o.convert('RGB').save(K,quality=90,method=6)
