"""Build the home screen scene from the concept picture: the clean landscape, and each building cut out so it can stand in it."""
import cv2, numpy as np
from pathlib import Path
H=Path(__file__).parent; OUT=H.parent/'app/art'; FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def im(n): return cv2.imread(str(H/f'{n}.jpg'))
def save(n,a,q=88): cv2.imwrite(str(OUT/f'{n}.webp'),a,[cv2.IMWRITE_WEBP_QUALITY,q])
s=im(2)[0:560].copy(); h,w=s.shape[:2]
# 1. take off the printed panels, title, side buttons and arrow
m=np.zeros((h,w),np.uint8)
for x0,y0,x1,y1 in [(20,10,460,66),(505,8,720,68),(12,72,320,184),(320,74,712,178),(205,186,525,266),(12,204,110,306),(14,300,108,398),(14,394,108,490),(588,428,664,498)]: m[y0:y1,x0:x1]=255
f=s.astype(np.float32); sky=np.zeros_like(f)
for y in range(h):                      # the sky is one colour per row, so rebuild it row by row
    ok=(m[y]==0)&(f[y,:,0]>f[y,:,2]+18)
    sky[y]=np.median(f[y,ok],0) if ok.sum()>12 else np.nan
g=np.where(~np.isnan(sky[:,0,0]))[0]
for c in range(3): sky[:,:,c]=np.interp(np.arange(h),g,sky[g,0,c])[:,None]
sky=cv2.GaussianBlur(sky,(1,61),0)
a=cv2.GaussianBlur((m>0).astype(np.float32),(0,0),5)[:,:,None]; a[m>0]=np.maximum(a[m>0],.98); top=np.zeros((h,1,1),np.float32); top[:272]=1; top[272:290,0,0]=np.linspace(1,0,18)
s2=f*(1-a*top)+sky*a*top
low=m.copy(); low[:285]=0
s3=cv2.inpaint(np.clip(s2,0,255).astype(np.uint8),low,9,cv2.INPAINT_TELEA)
# hills behind the side buttons: borrow the strip next to them, mirrored
one=s3[268:492,110:172]; strip=np.concatenate([one[:,::-1],one],1)[:,62-47:62+47]; strip=np.concatenate([one,one[:,::-1]],1)[:,-94:]; k=np.linspace(0,1,14)[None,:,None]; b=s3[268:492,14:108].astype(np.float32); st=strip.astype(np.float32); st[:,:14]=b[:,:14]*(1-k)+st[:,:14]*k
s3[268:492,14:108]=st; seam=cv2.GaussianBlur(s3,(0,0),4); r=np.zeros((h,w),np.float32); r[262:276,10:112]=1; r[268:492,100:114]=.7; r=cv2.GaussianBlur(r,(0,0),4)[:,:,None]; s3=(s3*(1-r)+seam*r).astype(np.uint8); s3=s3[:546]; h=546; s4=s3
save('scene',s3); sky=sky[:h]; m=m[:h]
# 2. the same land with no house on it, for the other buildings
e=s3.astype(np.float32); y0,y1,x0,x1=0,546,100,612
src=np.concatenate([s3[:,112:172],s3[:,112:172][:,::-1]],1); tile=np.concatenate([src]*8,1)[:,:w].astype(np.float32)
sk=np.clip((np.arange(h)-312)/24,0,1)[:,None,None]; fill=sky*(1-sk)+cv2.GaussianBlur(tile,(0,0),2.4)*sk
al=np.zeros((h,w),np.float32); al[y0:y1,x0:x1]=1; al=cv2.GaussianBlur(al,(0,0),12)[:,:,None]
full=fill; e=e*(1-al)+full*al
yy,xx=np.mgrid[0:h,0:w]; d=((xx-372)/318)**2+((yy-560)/84)**2; pa=np.clip((1.03-d)/.05,0,1)[:,:,None]; rng=np.random.default_rng(3); P=np.stack([rng.uniform(0,w,900),rng.uniform(440,600,900)],1); top2=np.full((2,h,w),1e9,np.float32); who=np.zeros((h,w),int)
for i,(px,py) in enumerate(P):
    dd=np.hypot(xx-px,(yy-py)*2.6).astype(np.float32); near=dd<top2[0]; top2[1]=np.where(near,top2[0],np.minimum(top2[1],dd)); top2[0]=np.where(near,dd,top2[0]); who[near]=i
no=(rng.uniform(-11,11,900)[who]-26*np.exp(-((top2[1]-top2[0])/1.6)**2))[:,:,None]
ped=np.array([88,132,176],np.float32)+no; e=e*(1-pa)+ped*pa
sh=np.exp(-(((xx-392)/215)**2+((yy-522)/16)**2)*1.4)[:,:,None]*.45; e*=1-sh
save('scene_open',np.clip(e,0,255).astype(np.uint8))
# 3. cut the buildings out
def cut(n,img,rect,bg=(),up=1.8,it=6,keep=1,fg=None):
    x0,y0,x1,y1=rect; pad=14; X0,Y0=max(0,x0-pad),max(0,y0-pad); c=img[Y0:y1+pad,X0:x1+pad]; c=cv2.resize(c,None,fx=up,fy=up,interpolation=cv2.INTER_LANCZOS4)
    q=np.zeros(c.shape[:2],np.uint8); r=[int(v*up) for v in (x0-X0,y0-Y0,x1-x0,y1-y0)]
    q[:]=cv2.GC_BGD; q[r[1]:r[1]+r[3],r[0]:r[0]+r[2]]=cv2.GC_PR_FGD
    for bx0,by0,bx1,by1,v in bg: q[int((by0-Y0)*up):int((by1-Y0)*up),int((bx0-X0)*up):int((bx1-X0)*up)]=v
    B=np.zeros((1,65));F=np.zeros((1,65)); cv2.setRNGSeed(1); cv2.grabCut(c,q,None,B,F,it,cv2.GC_INIT_WITH_MASK)
    k=((q==1)|(q==3)).astype(np.uint8); k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((9,9)));k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((5,5)))
    N,L,S,_=cv2.connectedComponentsWithStats(k); k=(L==1+np.argmax(S[1:,4])).astype(np.uint8)
    inv=1-k; N,L,S,_=cv2.connectedComponentsWithStats(inv)
    for i in range(1,N):
        if S[i,4]<2500: k[L==i]=1
    al=cv2.GaussianBlur(cv2.erode(k,np.ones((3,3))).astype(np.float32),(0,0),1.2); o=np.dstack([c,(al*255).astype(np.uint8)]); ys,xs=np.where(al>.1); o=o[ys.min():ys.max()+1,xs.min():xs.max()+1]; save('cut_'+n,o); return o
if __name__=='__main__':
    t=im(6); FG,BG=1,0
    cut('market',t,(44,630,240,790),[(60,672,225,762,FG),(36,745,84,830,BG),(118,764,212,812,BG)])
    cut('grill',t,(494,586,694,768),[(515,615,680,730,FG),(505,732,598,780,BG)])
    cut('greenhouse',t,(470,364,668,532),[(490,420,650,505,FG),(480,400,570,418,3)])
    cut('smoothie',im(2),(434,564,536,652),[(455,600,520,640,FG),(430,560,446,634,BG),(486,560,540,581,BG),(526,560,545,604,BG),(446,560,452,600,BG),(430,560,484,564,BG)],up=3.4)
    from PIL import Image,ImageDraw,ImageFont
    P=OUT/'cut_smoothie.webp'; o=Image.open(P).convert('RGBA'); k=Image.new('RGBA',(176,44)); d=ImageDraw.Draw(k); d.rounded_rectangle((0,0,175,43),13,fill=(122,34,62,255)); d.rounded_rectangle((3,3,172,40),10,fill=(196,70,104,255)); F0=ImageFont.truetype(FONT,28); d.text((88,21),'SMOOTHIE',font=F0,fill=(255,244,238,255),anchor='mm'); k=k.rotate(3,expand=True,resample=Image.BICUBIC); o.alpha_composite(k,(76,76)); o.save(P,quality=90)
    # the workout fronts, rendered in daylight on magenta
    R=cv2.INTER_AREA
    for n,x in dict(gym=118,yoga=118,dance=118,lake=124,closet=124,home=124).items():
        g=cv2.imread(str(H/'fronts'/f'dy_{n}.png')); k=840/450
        cut(n,g,tuple(int(v*k) for v in (x-4,44,x+204,224)),[tuple(int(v*k) for v in (x+20,75,x+180,190))+(FG,),tuple(int(v*k) for v in (x-20,130,x+1,230))+(BG,)],up=1)
    op=Image.open(OUT/'scene_open.webp').convert('RGBA')
    for n in ('gym','yoga','dance','lake','closet','home'):
        c=Image.open(OUT/f'cut_{n}.webp').convert('RGBA'); b=op.crop((170,195,614,546)).copy(); w2=330; h2=int(c.height*w2/c.width); c=c.resize((w2,h2),Image.LANCZOS); b.alpha_composite(c,(222-w2//2,335-h2)); b.convert('RGB').save(OUT/f'w_{n}.webp',quality=86)
    # icons: make the dark square behind each one see-through
    for n in 'leaf flame coin veg fruit protein water grain fat i_goals i_recipes i_camera n_world n_people n_shop n_town bell club1 club2 club3'.split():
        a=cv2.imread(str(OUT/f'{n}.webp'))[:,:,:3]; h1,w1=a.shape[:2]; f=a.astype(np.float32); e=np.concatenate([f[0],f[-1],f[:,0],f[:,-1]]); e=e[e.sum(1)<=np.percentile(e.sum(1),60)]; bgc=np.median(e,0); d=np.linalg.norm(f-bgc,axis=2); k=(d>34).astype(np.uint8)
        N,L,S,_=cv2.connectedComponentsWithStats(1-k); edge=set(L[0])|set(L[-1])|set(L[:,0])|set(L[:,-1])
        solid=np.ones((h1,w1),np.uint8)
        for i in range(1,N):
            if i in edge and k[L==i].max()==0: solid[L==i]=0
        soft=np.maximum(np.clip((d-14)/26,0,1)*(cv2.dilate(solid,np.ones((3,3)))),cv2.erode(solid,np.ones((3,3))))
        if n=='bell': soft[:12,-12:]=0
        save(n,np.dstack([a,(cv2.GaussianBlur(soft.astype(np.float32),(0,0),.6)*255).astype(np.uint8)]),92)

