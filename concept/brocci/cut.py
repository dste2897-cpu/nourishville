"""Cuts Brocci out of the owner's own artwork (sheet.jpg and mascot.jpg) into app/art. Run: python3 cut.py, then python3 overalls.py, which turns his purple overalls gold"""
import cv2,numpy as np,pathlib
H=pathlib.Path(__file__).parent;A=H.parent.parent/'app'/'art'
def cut(im,box,up,name,size,drop=(),nose=None,holes=(),floor=None,pad=6,keep=0,post=None):
    x0,y0,x1,y1=box;c=im[y0:y1,x0:x1].copy()
    for a,b,d,e in drop:c[b:e,a:d]=(249,251,252)
    c=cv2.resize(c,None,fx=up,fy=up,interpolation=cv2.INTER_LANCZOS4)
    if up>1:c=np.clip(cv2.addWeighted(c,1.55,cv2.GaussianBlur(c,(0,0),up*.75),-.55,0),0,255).astype(np.uint8)
    if post:post(c,lambda x,y:((x-x0)*up,(y-y0)*up),up)
    f=c.astype(np.float32);mx,mn=f.max(2),f.min(2);sat=(mx-mn)/np.maximum(mx,1)
    bg=((sat<.085)&(mx>120)).astype(np.uint8)          # paper and its soft gray shadow
    n,l=cv2.connectedComponents(bg,connectivity=4);e=np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]]);out=np.isin(l,e)&(bg>0)
    for hx,hy in holes:
        q=l[int((hy-y0)*up),int((hx-x0)*up)]
        if q:out|=l==q
    if floor:                                          # near the ground, keep only what touches a shoe: the sole stays, the shadow goes
        d=cv2.distanceTransform((sat<.42).astype(np.uint8),cv2.DIST_L2,5);out|=(d>3.7*up)&(sat<.3)&(np.arange(c.shape[0])[:,None]>(floor-y0)*up)
    m=(~out).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,l,st,_=cv2.connectedComponentsWithStats(m);big=st[1:,4].max()
    for i in range(1,n):
        if st[i,4]<max(keep*up*up,big*.004 if not keep else 0):m[l==i]=0
    if up>1:                                           # the sheet is duller than the main picture: bring purple and green up to match it
        h=cv2.cvtColor(c,cv2.COLOR_BGR2HSV).astype(np.float32);P=(h[...,0]>118)&(h[...,0]<150)&(h[...,1]>60);G=(h[...,0]>28)&(h[...,0]<70)&(h[...,1]>120)
        h[...,1]=np.where(P,h[...,1]*1.38,h[...,1]);h[...,2]=np.where(P,h[...,2]*1.1,np.where(G,h[...,2]*1.05,h[...,2]));h[...,0]=np.where(G,h[...,0]+2.5,h[...,0]);c=cv2.cvtColor(np.clip(h,0,[179,255,255]).astype(np.uint8),cv2.COLOR_HSV2BGR)
    al=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),1.0)
    ys,xs=np.where(al>.05);a,b,d,e=xs.min(),ys.min(),xs.max()+1,ys.max()+1
    # edge colours come from just inside, so no pale halo is left
    inn=cv2.erode(m,np.ones((5,5),np.uint8));u=cv2.inpaint(c,((inn==0)&(cv2.dilate(m,np.ones((5,5),np.uint8))>0)).astype(np.uint8),3,cv2.INPAINT_TELEA) if up*(x1-x0)<1400 else c
    r=np.dstack([u,(al*255).astype(np.uint8)])
    if nose:
        nx,ny,w,h,t=[v*up for v in nose[:4]]+[nose[4]];nx-=x0*up;ny-=y0*up
        for q in range(6):
            k=q/5;col=tuple(int((1-k)*p+k*v)for p,v in zip((30,95,175),(75,165,240)))
            cv2.ellipse(r,(int(nx-w*.22*k),int(ny-h*.3*k)),(max(1,int(w*(1-.75*k))),max(1,int(h*(1-.75*k)))),t,0,360,(*col,255),-1,cv2.LINE_AA)
    r=r[max(0,b-pad):e+pad,max(0,a-pad):d+pad];W,Q=size;s=min(W/r.shape[1],Q/r.shape[0])
    r=r.astype(np.float32);r[...,:3]*=r[...,3:]/255;r=cv2.resize(r,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC);r[...,:3]/=np.maximum(r[...,3:]/255,1e-3);r=np.clip(r,0,255).astype(np.uint8)
    o=np.zeros((Q,W,4),np.uint8);y=Q-r.shape[0];x=(W-r.shape[1])//2;o[y:y+r.shape[0],x:x+r.shape[1]]=r
    cv2.imwrite(str(A/(name+'.webp')),o,[cv2.IMWRITE_WEBP_QUALITY,90])
def smooth(c,at,up,feats,face):
    """paint over the old eyes, brows and mouth with the skin around them"""
    H,W=c.shape[:2];F=np.zeros((H,W),np.uint8);K=np.zeros((H,W),np.uint8);el=lambda m,e:cv2.ellipse(m,tuple(int(v)for v in at(*e[:2])),(int(e[2]*up),int(e[3]*up)),0,0,360,255,-1)
    el(F,face)
    for e in feats:el(K,e)
    v=((F>0)&(K==0)).astype(np.float32);g=c.astype(np.float32);b=lambda q:cv2.GaussianBlur(q,(0,0),7*up)
    q=b(g*v[...,None])/np.maximum(b(v),1e-3)[...,None];w=cv2.GaussianBlur((K>0).astype(np.float32),(0,0),1.3*up)[...,None];c[:]=np.clip(g*(1-w)+q*w,0,255).astype(np.uint8)
def worried(c,at,up):
    smooth(c,at,up,[(627,973,20,21),(687,973,20,21),(657,1000,26,18),(627,948,17,8),(687,948,17,8),(657,984,9,7),(616,994,13,11),(700,994,13,11)],(657,976,52,42))
    Z=4;H,W=c.shape[:2];big=cv2.resize(c,(W*Z,H*Z),interpolation=cv2.INTER_CUBIC);p=lambda x,y:tuple(int(v*Z)for v in at(x,y));u=up*Z
    E=lambda x,y,a,b,col,t=0:cv2.ellipse(big,p(x,y),(int(a*u),int(b*u)),t,0,360,col[::-1],-1,cv2.LINE_AA)
    g=big.copy();k=np.zeros(big.shape[:2],np.float32)
    for x in(613,701):cv2.ellipse(g,p(x,997),(int(9*u),int(7*u)),0,0,360,(110,140,240),-1,cv2.LINE_AA);cv2.ellipse(k,p(x,997),(int(9*u),int(7*u)),0,0,360,1.,-1,cv2.LINE_AA)
    k=cv2.GaussianBlur(k,(0,0),1.6*u)[...,None]*.85;big[:]=(big*(1-k)+np.float32((110,140,240))*k).astype(np.uint8)
    for x,q in((629,-1),(685,1)):
        E(x,973,16.2,18.2,(24,36,12));E(x,973.4,14.6,16.6,(252,251,240));E(x-q*1.5,975,7,8.4,(18,48,14));E(x-q*1.5,975.5,6,7.2,(44,110,30));E(x-q*1.5,975,4,5,(8,16,6));E(x-q*1.5-2,971.6,1.9,2.2,(255,255,255))
        pts=[]
        for k in np.linspace(0,1,40):
            X=(1-k)**2*(x-q*11)+2*k*(1-k)*x+k*k*(x+q*13);Y=(1-k)**2*944+2*k*(1-k)*944+k*k*952;w=1.4+1.5*np.sin(k*np.pi);E(X,Y,w,w,(38,74,18))
    E(657,1006,14.5,10,(40,12,10));E(657,1006.5,13,8.6,(110,26,22));E(657,1011,8,4,(238,98,72))
    cv2.rectangle(big,p(649,998),p(665,1001.2),(244,253,255),-1,cv2.LINE_AA)
    c[:]=cv2.resize(big,(W,H),interpolation=cv2.INTER_AREA)
def add(name,base,items):
    """lay extra pieces (a hat, drops of sweat) over a finished cut-out"""
    b=cv2.imread(str(A/(base+'.webp')),-1).astype(np.float32)
    for q,(x,y),w,t in items:
        k=w/q.shape[1];M=cv2.getRotationMatrix2D((q.shape[1]/2,q.shape[0]/2),t,k);M[:,2]+=[x-q.shape[1]/2,y-q.shape[0]/2];o=q.astype(np.float32).copy();o[...,:3]*=o[...,3:]/255;o=cv2.warpAffine(o,M,(b.shape[1],b.shape[0]),flags=cv2.INTER_AREA);z=o[...,3:]/255
        al=b[...,3:]/255;b[...,:3]=(o[...,:3]+b[...,:3]*al*(1-z))/np.maximum(z+al*(1-z),1e-3);b[...,3:]=(z+al*(1-z))*255
    cv2.imwrite(str(A/(name+'.webp')),np.clip(b,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
def drop():
    d=np.zeros((160,110,4),np.uint8);cv2.ellipse(d,(55,100),(40,46),0,0,360,(250,205,120,255),-1,cv2.LINE_AA);cv2.fillPoly(d,[np.array([[55,8],[19,82],[91,82]])],(250,205,120,255),cv2.LINE_AA);cv2.ellipse(d,(42,96),(10,18),15,0,360,(255,245,225,255),-1,cv2.LINE_AA);return d
if __name__=='__main__':
    s=cv2.imread(str(H/'sheet.jpg'));m=cv2.imread(str(H/'mascot.jpg'))
    M=(400,440)
    N=(7.6,5.6)
    cut(s,(92,104,392,470),2.5,'b_happy',M,nose=(236.5,299,9.2,7,0),floor=425,holes=[(238,430),(238,445),(238,455)])
    cut(s,(288,547,518,812),3,'b_sad',(400,440),nose=(402,702.5,*N,0),floor=770)
    cut(s,(530,547,776,812),3,'b_sleepy',M,nose=(650,694,*N,-14),keep=60,floor=770)
    cut(s,(790,547,1036,812),3,'b_excited',M,nose=(907,684,*N,0),keep=60,floor=775,holes=[(910,787)])
    cut(s,(1048,547,1290,812),3,'b_waving',M,nose=(1167,686,*N,0),keep=40,floor=775,holes=[(1169,787),(1230,682)])
    cut(s,(32,857,279,1117),3,'b_eating',M,nose=(139,992,*N,0))
    cut(s,(296,845,518,1117),3,'b_party',M,nose=(378,1000,7,5.2,0),keep=25,floor=1080)
    cut(s,(536,857,778,1117),3,'b_cheer',M,nose=(655,984,*N,0),keep=25,floor=1080,holes=[(655,1093)])
    cut(s,(796,848,1026,1096),3,'b_jump',M,drop=[(0,0,64,10)],nose=(906,963,*N,0),keep=25)
    cut(s,(1040,858,1286,1117),3,'b_trophy',M,nose=(1153,978,*N,0),keep=25,floor=1080,holes=[(1158,1087),(1100,992),(1205,1012)])
    cut(m,(100,120,690,872),1,'keeper',(400,520))
    cut(m,(100,120,690,872),1,'pet_broccy',(400,500))
    cut(m,(100,120,690,690),1,'wink',(440,440))
    cut(m,(100,120,690,650),1,'wink2',(400,372))
    # three looks the sheet doesn't have, built from the same artwork
    cut(s,(546,857,768,1117),3,'b_panic',M,drop=[(0,0,22,60),(200,0,222,60)],floor=1080,holes=[(655,1093)],post=worried)
    d=drop();add('b_panic','b_panic',[(d,(62,96),22,35),(d,(36,150),17,60),(d,(338,96),22,-35),(d,(364,150),17,-60)])
    hat=cv2.imread(str(H/'hat.png'),-1)
    cut(m,(100,120,690,872),1,'chef',(380,420));cut(s,(536,857,778,1117),3,'sprout',(400,420),nose=(655,984,*N,0),keep=25,floor=1080,holes=[(655,1093)])
    for n,W,xy,t in(('chef',380,(206,88),-7),('sprout',400,(199,92),0)):
        b=cv2.imread(str(A/(n+'.webp')),-1);o=np.zeros((520,W,4),np.uint8);o[100:]=b;cv2.imwrite(str(A/(n+'.webp')),o,[cv2.IMWRITE_WEBP_QUALITY,95]);add(n,n,[(hat,xy,185,t)])
