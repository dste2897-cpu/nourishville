"""Turns the ONNX food model into one small file: a list of steps, then the weights. python conv.py in.onnx out.bin"""
import onnx,json,struct,sys,numpy as np
from onnx import numpy_helper as nh,helper
m=onnx.load(sys.argv[1]);g=m.graph;K={i.name:nh.to_array(i) for i in g.initializer};N=list(g.node);W={};A=lambda n:{a.name:helper.get_attribute_value(a) for a in n.attribute}
use={}
for n in N:
    for i in n.input:use.setdefault(i,[]).append(n)
drop=set()
for n in N:          # int8 weights: value * scale
    if n.op_type=='Cast' and n.input[0] in K:W[n.output[0]]=(K[n.input[0]],None);drop.add(id(n))
    elif n.op_type=='Mul' and any(i in W and W[i][1] is None for i in n.input):
        a,b=n.input;q,s=(a,b) if a in W else (b,a);W[n.output[0]]=(W[q][0],K[s]);drop.add(id(n))
out=[];blob=bytearray();reg={g.input[0].name:0};nx=1
def put(a):
    while len(blob)%4:blob.append(0)
    o=len(blob);blob.extend(a.tobytes());return o
def r(n):return reg[n]
def new(n):
    global nx;reg[n]=nx;nx+=1;return reg[n]
def weight(name):
    if name in W:q,s=W[name];return q.astype(np.int8),np.broadcast_to(np.asarray(s,np.float32).reshape(-1),(q.shape[0],)).astype(np.float32).copy()
    raise SystemExit('float weight '+name)
for n in N:
    if id(n) in drop:continue
    t=n.op_type
    if t in('Conv',):
        a=A(n);q,s=weight(n.input[1]);b=K[n.input[2]].astype(np.float32).copy() if len(n.input)>2 else np.zeros(q.shape[0],np.float32);o=n.output[0];u=use.get(o,[])
        if len(u)==1 and u[0].op_type=='BatchNormalization':
            bn=u[0];gm,be,mu,va=[K[i] for i in bn.input[1:5]];f=gm/np.sqrt(va+A(bn)['epsilon']);s=(s*f).astype(np.float32);b=((b-mu)*f+be).astype(np.float32);drop.add(id(bn));o=bn.output[0]
        assert a['dilations']==[1,1] and a['kernel_shape'][0]==a['kernel_shape'][1] and a['strides'][0]==a['strides'][1] and len(set(a['pads']))==1,(n.name,a)
        assert a['group'] in(1,q.shape[0]),a['group']
        x=r(n.input[0]);out.append(['c',x,new(o),q.shape[0],a['kernel_shape'][0],a['strides'][0],a['pads'][0],int(a['group']>1),put(q),put(s),put(b),q.shape[1]])
    elif t=='Sigmoid':
        u=use[n.output[0]];k=[v for v in u if v.op_type=='Mul' and n.input[0] in v.input]
        if k and len(u)==1:drop.add(id(k[0]));out.append(['w',r(n.input[0]),new(k[0].output[0])])
        else:out.append(['s',r(n.input[0]),new(n.output[0])])
    elif t=='Mul' and n.output[0].startswith('/'):a,b=n.input;out.append(['m',r(a),r(b),new(n.output[0])])
    elif t=='Add':a,b=n.input;out.append(['a',r(a),r(b),new(n.output[0])])
    elif t in('ReduceMean','GlobalAveragePool') and not n.output[0].startswith('gate'):out.append(['g',r(n.input[0]),new(n.output[0])])
    elif t=='Flatten':reg[n.output[0]]=r(n.input[0]);feat=n.output[0]
    elif t=='Gemm' and n.output[0]=='scores':
        a=A(n);assert a.get('transB')==1,a;q,s=weight(n.input[1]) if n.input[1] in W else (None,None);head=dict(x=r(n.input[0]),n=q.shape[0],i=q.shape[1],w=put(q),s=put(s),b=put(K[n.input[2]].astype(np.float32)))
    elif t=='Gemm':a=A(n);gw=K[n.input[1]];gw=gw if a.get('transB') else gw.T;gate=dict(w=put(gw.astype(np.float32)),n=int(gw.shape[1]),b=float(K[n.input[2]].reshape(-1)[0]),alpha=a.get('alpha',1),floor=float(K['gate_floor'].reshape(-1)[0]))
    elif t not in('Softmax','ReduceMax','TopK','Gather','Sub','LogSoftmax','ReduceSum','Neg','ReduceMean','Sqrt','Concat','Min','Mul'):raise SystemExit(t)
# when each picture in memory is last needed, so it can be let go
last={}
for i,o in enumerate(out):
    for x in ([o[1],o[2]] if o[0] in'ma' else [o[1]]):last[x]=i
h=json.dumps(dict(ops=out,last=[last.get(i,len(out)) for i in range(nx)],head=head,gate=gate),separators=(',',':')).encode()
while (len(h)+8)%4:h+=b' '
open(sys.argv[2],'wb').write(b'FOOD'+struct.pack('<I',len(h))+h+bytes(blob));print(len(out),'steps',8+len(h)+len(blob),'bytes')
