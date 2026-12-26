import cv2,numpy as np
im=cv2.imread('/home/user/invest-in-you/app/art/town.webp').astype('f4')
for n in 'sky imp falls low hall dome market house cafe dog'.split():
    w=np.load(f'w_{n}.npy')[...,None];im=im*(1-w)+np.load(f'g_{n}.npy')*w
o=im.clip(0,255).astype('u1');b,g,r=[o[...,i].astype(int) for i in range(3)];m=((b>140)&(r<50)&(g<95)&(b-g>85)).astype('u1');m[:140]=0;m[:,345:620]*=1;z=np.zeros_like(m);z[680:]=m[680:];z=cv2.dilate(z,np.ones((9,9)));o=cv2.inpaint(o,z,7,cv2.INPAINT_TELEA);im=o
cv2.imwrite('clean.png',im)
