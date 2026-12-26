"""Characters whose dark parts need a hand-drawn outline; also habitat0 (Broccy removed) and mirrored badge corners. python3 cutpoly.py OUTDIR"""
import sys,cv2,numpy as np
from pathlib import Path
C='/home/user/invest-in-you/concept/';OUT=Path(sys.argv[1])
P=dict(
boy_bust=(9,[(82,137),(80,120),(83,100),(90,90),(100,81),(112,75),(127,73),(142,75),(155,83),(163,92),(169,108),(169,122),(166,138),(163,150),(152,155),(144,164),(152,172),(160,182),(167,203),(80,203),(86,188),(95,180),(92,174),(100,163),(106,162),(95,152),(86,150)]),
boy_fist=(8,[(54,1010),(50,992),(54,975),(60,963),(68,954),(80,948),(93,945),(108,948),(120,956),(128,970),(128,988),(126,1005),(124,1016),(116,1020),(108,1030),(118,1036),(132,1031),(136,1022),(136,1012),(133,1005),(138,1000),(148,1000),(153,1008),(150,1020),(149,1030),(140,1045),(118,1056),(118,1070),(47,1070),(52,1055),(62,1042),(60,1034),(72,1027),(68,1020),(58,1016)]),
boy_eat=(5,[(428,143),(426,120),(428,105),(435,90),(450,80),(468,73),(490,74),(503,82),(511,95),(518,110),(518,128),(514,140),(514,152),(502,158),(494,162),(500,170),(508,185),(516,205),(514,216),(406,216),(404,205),(408,195),(406,188),(398,183),(386,172),(386,158),(388,152),(382,132),(380,125),(392,122),(398,135),(400,150),(408,160),(414,172),(430,178),(446,170),(452,164),(440,158),(430,152)]),
peek=(17,[(58,145),(57,128),(62,112),(72,100),(90,90),(108,89),(125,92),(145,98),(157,110),(168,125),(170,138),(163,150),(152,156),(142,158),(143,172),(140,180),(150,180),(150,188),(142,198),(130,203),(110,203),(100,198),(92,202),(76,198),(76,187),(84,186),(90,188),(88,175),(86,160),(72,160)]),
keeper=(26,[(438,140),(442,125),(455,112),(468,100),(490,102),(505,96),(522,100),(530,108),(545,115),(550,130),(558,142),(555,158),(545,168),(528,172),(528,188),(526,200),(530,205),(538,215),(548,220),(556,224),(550,232),(540,234),(530,228),(522,218),(524,240),(518,247),(462,247),(460,242),(466,220),(474,205),(462,204),(450,196),(440,190),(438,180),(448,178),(456,186),(468,192),(462,178),(462,160),(446,158),(438,150)]))
for n,(s,p) in P.items():
    im=cv2.imread(C+f'{s}.jpg');p=np.array(p,float);a,b=p.min(0)-8;c,d=p.max(0)+8;a=max(0,int(a));b=max(0,int(b));c=int(c);d=min(int(d),im.shape[0]);bot=p[:,1].max()
    up=3;m=cv2.resize(im[b:d,a:c],None,fx=up,fy=up,interpolation=cv2.INTER_LANCZOS4);q=((p-[a,b])*up).astype(np.int32);z=np.zeros(m.shape[:2],np.uint8);cv2.fillPoly(z,[q],1);K=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)
    g=np.full(z.shape,cv2.GC_PR_BGD,np.uint8);g[z>0]=cv2.GC_PR_FGD;g[cv2.dilate(z,K(8))==0]=0;g[cv2.erode(z,K(7))>0]=1;yb=int((bot-b)*up);g[yb:]=0
    B=np.zeros((1,65));F=np.zeros((1,65));cv2.setRNGSeed(1);cv2.grabCut(m,g,None,B,F,4,cv2.GC_INIT_WITH_MASK);k=((g==1)|(g==3)).astype(np.uint8);k=cv2.morphologyEx(cv2.morphologyEx(k,cv2.MORPH_CLOSE,K(4)),cv2.MORPH_OPEN,K(4))
    al=cv2.GaussianBlur(cv2.erode(k,K(1)).astype(np.float32),(0,0),1.5);al[yb-1:]=0;o=np.dstack([m,(al*255).astype(np.uint8)]);ys,xs=np.where(al>.2);cv2.imwrite(str(OUT/f'{n}.webp'),o[ys.min():ys.max()+1,xs.min():xs.max()+1],[cv2.IMWRITE_WEBP_QUALITY,90])
# habitat without Broccy, so another pet can stand there
h=cv2.imread(C+'14.jpg');m=np.zeros(h.shape[:2],np.uint8);cv2.ellipse(m,(354,404),(84,64),0,0,360,255,-1);cv2.ellipse(m,(358,468),(62,48),0,0,360,255,-1)
f=cv2.inpaint(h,m,5,cv2.INPAINT_TELEA).astype(np.float32)
top=h[330:420,190:360] ;rng=np.random.default_rng(1)
src=h[470:535,220:300].astype(np.float32);t=np.concatenate([src,src[:,::-1]],1);t=np.concatenate([t]*2,1);t=np.concatenate([t[::-1],t,t[::-1]],0)[:180,:200]
hp=t-cv2.GaussianBlur(t,(0,0),9);w=cv2.GaussianBlur((m>0).astype(np.float32),(0,0),4)[:,:,None];y0,x0=338,256;f[y0:y0+180,x0:x0+200]+=hp*w[y0:y0+180,x0:x0+200]
f=np.clip(f,0,255).astype(np.uint8);c=f[192:576,178:638];cv2.imwrite(str(OUT/'habitat0.webp'),cv2.resize(c,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_LANCZOS4),[cv2.IMWRITE_WEBP_QUALITY,86])
