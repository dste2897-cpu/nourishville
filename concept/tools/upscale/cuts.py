import cv2,numpy as np,glob,os;from up import up,A
for f in sorted(glob.glob(A+'cut_*.webp')+glob.glob(A+'th_*.webp')):
    im=cv2.imread(f,cv2.IMREAD_UNCHANGED);n=os.path.basename(f)[:-5];rgb=im[...,:3]
    if im.shape[2]==4:
        a=im[...,3];rgb=cv2.inpaint(rgb,(a<40).astype('u1'),3,cv2.INPAINT_TELEA)
    h,w=im.shape[:2];u=cv2.resize(up(rgb),(w*2,h*2),interpolation=cv2.INTER_AREA)
    if im.shape[2]==4:u=np.dstack([u,cv2.resize(a,(w*2,h*2),interpolation=cv2.INTER_CUBIC)])
    cv2.imwrite(f'hi_{n}.png',u)
