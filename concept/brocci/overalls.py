"""Recolors Brocci's overalls in his pictures. Purple in the original art becomes the ramp below; everything else stays.
   Run once on the original (purple) pictures: python3 overalls.py [out-folder] [gold|blue]"""
import sys,pathlib,numpy as np
from PIL import Image,ImageFilter
ART=pathlib.Path(__file__).resolve().parents[2]/'app'/'art'
RAMP={'gold':[(0,'5a2c06'),(.18,'9a5610'),(.42,'e08f17'),(.62,'fbb52c'),(1,'ffe08a')],'blue':[(0,'0f2440'),(.18,'1d4674'),(.42,'2f73b0'),(.62,'4f9ad6'),(1,'bfe0fa')]}
def recolor(im,name='gold'):
    a=np.array(im.convert('RGBA')).astype(float);r,g,b=[a[...,i]/255 for i in range(3)]
    mx=np.maximum(np.maximum(r,g),b);mn=np.minimum(np.minimum(r,g),b);d=np.where(mx-mn<1e-6,1e-6,mx-mn)
    h=np.where(mx==b,4+(r-g)/d,np.where(mx==r,((g-b)/d)%6,2+(b-r)/d))*60;s=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0)
    up=lambda v,x,y:np.clip((v-x)/(y-x),0,1)
    w=up(h,232,248)*(1-up(h,318,334))*up(s,.14,.3)*up(mx,.08,.16)
    w=np.maximum(w,np.array(Image.fromarray((w*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.6)))/255*(w>0))
    L=.3*r+.45*g+.25*b;m=w>.6
    if m.sum()<40:return im
    lo,hi=np.percentile(L[m],[2,98]);t=np.clip((L-lo)/max(.05,hi-lo),0,1)*.8+.08
    K=RAMP[name];xs=[k[0] for k in K];out=np.stack([np.interp(t,xs,[int(k[1][i:i+2],16) for k in K]) for i in(0,2,4)],-1)
    a[...,:3]=a[...,:3]*(1-w[...,None])+out*w[...,None];return Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA')
NAMES='b_cheer b_eating b_excited b_happy b_jump b_panic b_party b_sad b_sleepy b_trophy b_waving chef coach keeper pet_broccy planner sprout wink wink2'.split()
if __name__=='__main__':
    out=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else ART;c=sys.argv[2] if len(sys.argv)>2 else 'gold'
    for n in NAMES:recolor(Image.open(ART/f'{n}.webp'),c).save(out/f'{n}.webp',quality=90,method=6)
