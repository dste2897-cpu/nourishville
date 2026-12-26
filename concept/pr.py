import sys
from PIL import Image
def j(ids,o,w=640):
    H=int(w*1.5);s=Image.new('RGB',((w+10)*len(ids),H*2+10),'#fff')
    for k,i in enumerate(ids):
        a=Image.open(f'/home/user/invest-in-you/concept/{i}.jpg').convert('RGB');a=a.resize((w,int(a.height*w/a.width))).crop((0,0,w,H));s.paste(a,(k*(w+10),0))
        b=Image.open(f'q_{i}_724.png').convert('RGB');s.paste(b.resize((w,int(b.height*w/b.width))),(k*(w+10),H+10))
    s.save(o)
j([5,4,7,8],'P1.png');j([9,10,11,12],'P2.png');j([13,14,15,16],'P3.png');j([17,19,20,21],'P4.png');j([22,23,24,25,26],'P5.png',520)
