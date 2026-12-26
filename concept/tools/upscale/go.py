import cv2,sys,numpy as np;from up import up,A
n=sys.argv[1];im=cv2.imread('clean.png' if n=='town' else A+n+'.webp');u=up(im);W={'town':1900,'scene':1500,'scene_open':1200}.get(n,im.shape[1]*2)
o=cv2.resize(u,(W,round(W*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA);b=cv2.resize(im,o.shape[1::-1],interpolation=cv2.INTER_CUBIC);cv2.imwrite(f'hi_{n}.png',cv2.addWeighted(o,.85,b,.15,0))
