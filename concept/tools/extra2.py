"""town0, medals, header houses, shelf backdrop, badges with the tick corner repaired. python3 extra2.py OUTDIR"""
import sys,cv2,numpy as np
from pathlib import Path
C='/home/user/invest-in-you/concept/';OUT=Path(sys.argv[1]);I=lambda n:cv2.imread(C+f'{n}.jpg')
def save(n,a,up=2,q=88):cv2.imwrite(str(OUT/f'{n}.webp'),cv2.resize(a,None,fx=up,fy=up,interpolation=cv2.INTER_LANCZOS4),[cv2.IMWRITE_WEBP_QUALITY,q])
def feather(a,l=.12,t=.12,r=.12,b=.12):
    h,w=a.shape[:2];x=np.linspace(0,1,w);y=np.linspace(0,1,h);s=lambda v:np.clip(v,0,1)**1.3
    m=(s(x/l) if l else 1)*(s((1-x)/r) if r else 1);n=(s(y/t) if t else np.ones(h))*(s((1-y)/b) if b else np.ones(h));return np.dstack([a,(np.outer(n,m)*255).astype(np.uint8)])
save('h_house',feather(I(9)[64:206,494:704],.2,.12,.06,.06));save('h_house2',feather(I(10)[66:216,498:706],.2,.12,.06,.06))
save('shelf',cv2.GaussianBlur(I(17)[152:250,266:546],(0,0),1.6),2,80)
for n,(a,b) in dict(m7=(411,464),m14=(485,538),m30=(558,613),m60=(630,683)).items():save(n,feather(I(8)[186:246,a:b],.08,.05,.08,.05),3)
B=[(50,123),(158,231),(266,339),(374,447),(482,555),(591,664)]
for names,y0,y1 in (('b_veg b_water b_protein b_breakfast b_start b_choice',386,470),('b_fruit b_plate b_prep _ b_grain b_garden',570,652)):
    im=I(9)
    for n,(a,b) in zip(names.split(),B):
        if n=='_':continue
        c=im[y0:y1,a:b].copy();w=c.shape[1];cx=(w-1)/2
        # centre of the shield: strongest left/right symmetry
        g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype(float);best=min(range(w//2-4,w//2+5),key=lambda k:np.abs(g[30:60,k-28:k]-g[30:60,k+1:k+29][:,::-1]).mean())
        for y in range(0,22):
            for x in range(max(best+1,w-22),w):
                m=2*best-x
                if 0<=m<w:c[y,x]=c[y,m]
        save(n,feather(c,.05,.03,.05,.03),3)
# the town with the printed words and numbers taken out
t=I(25)[64:860].copy();m=np.zeros(t.shape[:2],np.uint8);hs=cv2.cvtColor(t,cv2.COLOR_BGR2HSV)
z=np.zeros_like(m);z[8:106,74:345]=1;tx=(((hs[...,2]>205)|(np.mgrid[0:t.shape[0],0:t.shape[1]][1]>308))&(z>0)).astype(np.uint8);m|=cv2.dilate(tx,np.ones((7,7)));cv2.circle(m,(41,30),29,1,-1)
z=t.astype(np.float32);sk=cv2.inpaint(t,m*255,5,cv2.INPAINT_TELEA)
gb=cv2.GaussianBlur(sk,(0,0),5);a=cv2.GaussianBlur((m>0).astype(np.float32),(0,0),2)[...,None];t=(sk*(1-a)+gb*a).astype(np.uint8)
def flat(x0,y0,x1,y1,k=7):
    p=t[y0:y1,x0:x1];c=np.median(np.concatenate([p[:3].reshape(-1,3),p[-3:].reshape(-1,3),p[:,:3].reshape(-1,3),p[:,-3:].reshape(-1,3)]),0);w=np.zeros(p.shape[:2],np.float32);w[2:-2,2:-2]=1;w=cv2.GaussianBlur(w,(0,0),2)[...,None];t[y0:y1,x0:x1]=(p*(1-w)+c*w).astype(np.uint8)
for b in [(630,20,746,102),(24,130,206,286),(334,316,438,360),(600,238,706,279),(93,416,194,457),(577,445,679,485),(67,597,158,637),(609,602,697,642),(63,741,147,780),(330,546,438,642),(278,672,488,786)]:flat(*b)
save('town0',t,1.3,86)
