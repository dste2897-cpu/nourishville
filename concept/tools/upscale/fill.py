import cv2,numpy as np,sys
im=cv2.imread('/home/user/invest-in-you/app/art/town.webp');k=im.shape[1]/960
s=lambda r:tuple(int(v*k) for v in r)
P=dict(sky=(655,0,960,142),imp=(12,145,274,374),hall=(405,383,559,462),falls=(736,288,894,360),dome=(103,512,254,583),market=(708,546,860,618),house=(72,736,209,808),cafe=(748,741,883,813),dog=(66,914,195,986),board=(386,656,575,832),decor=(328,822,628,996),cam=(822,852,952,978))
P={a:s(b) for a,b in P.items()}
B=dict(hall=(340,50,655,450),dome=(55,380,268,590),house=(70,575,345,855),cafe=(640,635,910,880),market=(750,395,945,605),cot=(690,185,790,280),fall=(810,175,895,275),fount=(380,515,615,690),dog=(35,865,325,1005),l1=(312,480,348,570),l2=(624,495,656,580),l3=(704,508,734,595))
J={'sky':('sky',(640,0,998,150),['fall']),'imp':('imp',(0,125,998,400),['hall','dome','cot','fall']),'falls':('falls',(655,200,998,420),['cot','fall','hall','market']),'low':('board decor cam dog',(346,640,998,1035),['cafe','fount','l2','l3']),'hall':('hall',(345,330,650,560),['fount']),'dome':('dome',(20,440,300,625),['house']),'market':('market',(690,440,998,690),['cafe','fount']),'house':('house',(20,650,345,880),['dog']),'cafe':('cafe',(630,690,998,930),['x']),'dog':('dog',(0,860,345,1035),['house'])}
n=sys.argv[1];ps,(x0,y0,x1,y1),ex=J[n];m=np.full(im.shape[:2],255,'u1')
for q in P.values():m[q[1]:q[3],q[0]:q[2]]=0
for e in ex:
    if e in B:
        q=B[e];m[q[1]:q[3],q[0]:q[2]]=0
c=im[y0:y1,x0:x1];lab=cv2.cvtColor(c,cv2.COLOR_BGR2Lab);o=np.zeros_like(lab)
if n=='sky':# a plain evening sky, matched to the row colours beside it
    L=cv2.GaussianBlur(im[:150,640:672].mean(1).astype('f4').reshape(-1,1,3),(1,9),0);R=cv2.GaussianBlur(im[:150,984:996].mean(1).astype('f4').reshape(-1,1,3),(1,9),0)
    t=np.linspace(0,1,x1-x0,dtype='f4')[None,:,None];hz=np.array([222,196,158],'f4');L[40:]=np.linspace(L[36],hz,110);R[40:]=L[40:];o=L*(1-t)+R*t;cl=im[40:125,585:690].astype('f4');bg=np.repeat(np.linspace(cl[0,2],cl[-1,2],85)[:,None],105,1)
    d=cv2.resize(cl-bg,(150,100));d*=np.outer(np.hanning(100)**.3,np.hanning(150)**.3)[...,None];o[36:136,150:300]+=d[:, ::-1];o=o.clip(0,255).astype('u1')
else:
    cv2.xphoto.inpaint(lab,m[y0:y1,x0:x1],o,cv2.xphoto.INPAINT_SHIFTMAP);o=cv2.cvtColor(o,cv2.COLOR_Lab2BGR)
f=im.copy();f[y0:y1,x0:x1]=o;np.save('g_'+n,f)
w=np.zeros(im.shape[:2],'f4')
for a in ps.split():
    if a=='dog' and n!='dog':continue
    q=P[a];w[q[1]:q[3],q[0]:q[2]]=1
np.save('w_'+n,cv2.GaussianBlur(cv2.dilate(w,np.ones((5,5))),(9,9),0))
