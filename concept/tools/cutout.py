"""Transparent versions of concept art. python3 cutout.py OUTDIR [names]"""
import sys,cv2,numpy as np
from pathlib import Path
C='/home/user/invest-in-you/concept/';OUT=Path(sys.argv[1])
J={}
def j(n,**k):
    for a,b in k.items():J[a]=(n,b)
def row(n,names,xs,y0,y1):
    for a,(x0,x1) in zip(names.split(),xs):
        if a!='_':J[a]=(n,(x0,y0,x1,y1))
j(13,pet_broccy=(72,284,222,398),pet_aqua=(290,280,430,398),pet_proteo=(498,280,640,398),pet_sunny=(74,508,216,614),pet_nutrina=(290,502,436,614),pet_fiberon=(494,514,652,614),pet_glowbi=(66,722,232,832),pet_zenza=(283,728,446,830),pet_vitalis=(496,722,656,832))
j(12,chest=(24,76,232,246),w_coins=(48,498,134,572),w_arch=(162,526,270,622),w_smoothie=(296,526,398,628),w_bunny=(430,526,534,628),w_well=(562,526,680,628),w_house=(254,788,436,914),w_dragon=(470,776,666,920))
j(14,a_feed=(80,738,168,812),a_hydrate=(236,738,328,812),a_play=(395,742,487,812),a_praise=(552,740,644,812))
B=[(50,123),(158,231),(266,339),(374,447),(482,555),(591,664)]
row(9,'b_veg b_water b_protein b_breakfast b_start b_choice',B,384,470);row(9,'b_fruit b_plate b_prep _ b_grain b_garden',B,568,652);row(9,'b_30 b_variety _ _ b_fat b_town',B,786,852)
row(10,'r_grower r_chef r_hydrate r_colour r_early r_strong',[(42,128),(153,239),(262,352),(375,461),(486,573),(598,684)],340,442)
R=[(53,140),(184,271),(316,403),(448,535),(581,668)]
row(10,'r_explore _ r_veggie r_nuts r_mindful',R,582,668);row(10,'r_weekend r_balance r_gut r_omega r_legend',R,770,854)
P=[(40,163),(179,303),(317,441),(459,583),(599,723)]
row(17,'g_oats g_rice g_quinoa g_pasta g_chia',P,402,486);row(17,'g_chicken g_salmon g_eggs g_beans g_tofu',P,588,664);row(17,'g_broccoli g_carrots g_spinach g_tomatoes g_blueberries',P,770,844)
j(8,boy_fist=(34,944,158,1074),trophy=(268,196,300,230))
j(9,boy_bust=(74,72,178,204),boy_up=(48,934,148,1018))
j(5,boy_eat=(372,68,534,218));j(7,boy_full=(44,76,170,284),house=(496,404,704,552));j(15,boy_tip=(560,934,644,1028))
j(24,sprout=(26,172,240,384),star=(72,536,178,636),pets=(62,690,222,790),townlet=(44,894,236,1002))
j(19,wink=(66,78,200,206),wink2=(566,942,662,1024));j(17,peek=(50,86,172,210));j(26,keeper=(430,94,560,248));j(23,chef=(62,74,150,172),chef2=(666,826,736,920))
j(20,sprout_wave=(12,282,110,388));j(22,planner=(424,612,490,690));j(16,avocado=(214,856,286,936));j(25,seedling=(30,870,132,952),flower=(630,870,704,940));j(11,mindful=(245,166,480,354))
j(8,trophy=(266,194,302,230),fountain=(562,832,664,932))
for i,n in enumerate('tofu oil onion pepper spinach yeast turmeric salt'.split()):J['x_'+n]=(20,(35,517+i*40,75,556+i*40))
SM={'g_','x_'}
def cut(n,b,name):
    im=cv2.imread(C+f'{n}.jpg');x0,y0,x1,y1=b;w=x1-x0;up=min(3,max(1.6,360/w)) if w<200 else 1.6
    c=im[y0:y1,x0:x1];
    if name[:2] in('b_','r_') and y0<700 and name!='r_x': pass
    c=cv2.resize(c,None,fx=up,fy=up,interpolation=cv2.INTER_LANCZOS4);h,W=c.shape[:2];s=cv2.GaussianBlur(c,(0,0),1.2)
    q=np.full((h,W),cv2.GC_PR_BGD,np.uint8);m=max(2,int(2*up))
    lab=cv2.cvtColor(s,cv2.COLOR_BGR2LAB).astype(float)
    e=np.concatenate([lab[:m].reshape(-1,3),lab[:,:m].reshape(-1,3),lab[:,-m:].reshape(-1,3)]);bg=np.median(e,0)
    d=np.linalg.norm((lab-bg)*[.8,1.4,1.4],axis=2)
    yy,xx=np.mgrid[0:h,0:W];r=np.hypot((xx-W/2)/(W/2),(yy-h*.52)/(h/2))
    if name in ONPIC: q[r<.62]=cv2.GC_PR_FGD
    else: q[d>30]=cv2.GC_PR_FGD
    q[:m]=q[:,:m]=q[:,-m:]=0
    if not name.startswith('boy') and name not in('sprout','peek','keeper','wink2','chef','chef2'):q[-m:]=0
    if name in('boy_fist','boy_bust','boy_full','boy_up','boy_tip','boy_eat'):q[int(h*.55):,int(W*.4):int(W*.62)]=1
    if (name[:2]=='b_' or name[:2]=='r_') and y0<700 or name[:2]=='b_': q[:int(18*up/1.0) if y0<700 else int(12*up),-int((15 if y0<700 else 9)*up):]=0
    B=np.zeros((1,65));F=np.zeros((1,65));cv2.setRNGSeed(1);cv2.grabCut(c,q,None,B,F,6,cv2.GC_INIT_WITH_MASK)
    k=((q==1)|(q==3)).astype(np.uint8);k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((7,7)));k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((3,3)))
    N,L,S,_=cv2.connectedComponentsWithStats(k);big=S[1:,4].max()
    for i in range(1,N):
        if S[i,4]<(big*.5 if name not in KEEP else 30):k[L==i]=0
    N,L,S,_=cv2.connectedComponentsWithStats(1-k)
    for i in range(1,N):
        x,y,ww,hh,a=S[i]
        if x>0 and y>0 and x+ww<W and y+hh<h and name not in HOLE:k[L==i]=1
    al=cv2.GaussianBlur(cv2.erode(k,np.ones((3,3))).astype(np.float32),(0,0),1.1);o=np.dstack([c,(al*255).astype(np.uint8)])
    ys,xs=np.where(al>.1);o=o[ys.min():ys.max()+1,xs.min():xs.max()+1];cv2.imwrite(str(OUT/f'{name}.webp'),o,[cv2.IMWRITE_WEBP_QUALITY,90]);return o
ONPIC={'boy_fist','boy_bust','boy_full','boy_eat','boy_up','boy_tip','keeper','peek','sprout_wave','house'}
KEEP={'x_salt','a_play','a_praise','a_hydrate','star','w_dragon'};HOLE={'w_arch','a_hydrate','a_praise'}
if __name__=='__main__':
    for a,(n,b) in J.items():
        if len(sys.argv)>2 and a not in sys.argv[2:]:continue
        try:cut(n,b,a)
        except Exception as e:print(a,e)
