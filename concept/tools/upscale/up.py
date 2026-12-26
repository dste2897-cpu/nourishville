"""Clean the painted panels out of the town map, then sharpen the scene art (Real-ESRGAN general x4v3, BSD-3)."""
import zipfile,pickle,sys,numpy as np,onnx,onnxruntime as ort,cv2
from onnx import helper as h,numpy_helper as nh,TensorProto as T
from collections import OrderedDict
A='/home/user/invest-in-you/app/art/'
def load(p):
    z=zipfile.ZipFile(p)
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if (m,n)==('collections','OrderedDict'):return OrderedDict
            if n=='_rebuild_tensor_v2':return lambda st,off,size,stride,*a:np.frombuffer(z.read('archive/data/'+st[0]),st[1])[off:off+int(np.prod(size))].reshape(size)
            if n in('FloatStorage','HalfStorage'):return {'FloatStorage':'<f4','HalfStorage':'<f2'}[n]
            raise pickle.UnpicklingError(m+n)
        def persistent_load(s,x):return (x[2],x[1])
    d=U(z.open('archive/data.pkl')).load();return d.get('params',d)
def net():
    w=load('m.pth');I=[];N=[];x='x'
    ks=sorted({int(k.split('.')[1]) for k in w})
    for i in ks:
        a=w[f'body.{i}.weight'].astype('f4');o=f'o{i}'
        if a.ndim==4:
            I+= [nh.from_array(a.copy(),f'w{i}'),nh.from_array(w[f'body.{i}.bias'].astype('f4').copy(),f'b{i}')];N.append(h.make_node('Conv',[x,f'w{i}',f'b{i}'],[o],pads=[1]*4,kernel_shape=[3,3]))
        else:I.append(nh.from_array(a.reshape(-1,1,1).copy(),f'w{i}'));N.append(h.make_node('PRelu',[x,f'w{i}'],[o]))
        x=o
    I.append(nh.from_array(np.array([1,1,4,4],'f4'),'sc'))
    N+=[h.make_node('DepthToSpace',[x],['ps'],blocksize=4,mode='CRD'),h.make_node('Resize',['x','','sc'],['r'],mode='nearest',coordinate_transformation_mode='asymmetric',nearest_mode='floor'),h.make_node('Add',['ps','r'],['y'])]
    g=h.make_graph(N,'g',[h.make_tensor_value_info('x',T.FLOAT,[1,3,None,None])],[h.make_tensor_value_info('y',T.FLOAT,None)],I)
    m=h.make_model(g,opset_imports=[h.make_opsetid('',17)]);m.ir_version=9
    return ort.InferenceSession(m.SerializeToString(),providers=['CPUExecutionProvider'])
S=None
def up(im,t=256,p=12):
    global S;S=S or net();H,W=im.shape[:2];out=np.zeros((H*4,W*4,3),'u1');q=cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_REFLECT)
    for y in range(0,H,t):
        for x in range(0,W,t):
            a=q[y:min(y+t,H)+2*p,x:min(x+t,W)+2*p,::-1].astype('f4')/255
            r=S.run(None,{'x':a.transpose(2,0,1)[None].copy()})[0][0].transpose(1,2,0)[p*4:-p*4,p*4:-p*4,::-1]
            out[y*4:y*4+r.shape[0],x*4:x*4+r.shape[1]]=(r.clip(0,1)*255+.5)
    return out
if __name__=='__main__':
    im=cv2.imread(A+'town.webp');k=im.shape[1]/960
    R=[(660,4,946,140),(14,147,272,372),(405,383,559,462),(736,288,894,360),(103,512,254,583),(708,546,860,618),(72,736,209,808),(748,741,883,813),(66,914,195,986),(388,662,573,830),(330,824,626,996),(824,854,950,976)]
    m=np.full(im.shape[:2],255,'u1')
    for x0,y0,x1,y1 in R:m[int(y0*k):int(y1*k),int(x0*k):int(x1*k)]=0
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2Lab);o=np.zeros_like(lab);cv2.xphoto.inpaint(lab,m,o,cv2.xphoto.INPAINT_SHIFTMAP)
    c=cv2.cvtColor(o,cv2.COLOR_Lab2BGR);cv2.imwrite('clean.png',c)
