"""Builds each recipe's picture in 3D from its real ingredients and renders it with Blender (pip install bpy).
   python food.py OUT_DIR WIDTH SAMPLES name name ..."""
import bpy,bmesh,sys,math,random,os
from mathutils import Vector as V,noise,Matrix,Euler
OUT,W,SM=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);NAMES=sys.argv[4:]
pi=math.pi;MAT={};MESH={};rnd=random.Random(3)
def lin(h):
    h=h.lstrip('#');return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(0,2,4)))+(1,)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);MAT.clear();MESH.clear()
def nodes(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;return m,t,t.nodes['Principled BSDF']
def ramp(t,stops):
    r=t.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    while len(e)<len(stops):e.new(.5)
    for q,(p,c) in zip(e,stops):q.position=p;q.color=lin(c)
    return r
def finish(t,b,src,co,rough,sss,coat,bump,bs,vary,rad):
    """little color change from piece to piece, soft light through the food, fine bumps, a wet shine"""
    oi=t.nodes.new('ShaderNodeObjectInfo');hs=t.nodes.new('ShaderNodeHueSaturation');mr=t.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value=1-vary;mr.inputs['To Max'].default_value=1+vary
    t.links.new(oi.outputs['Random'],mr.inputs['Value']);t.links.new(mr.outputs['Result'],hs.inputs['Value']);t.links.new(src,hs.inputs['Color']);t.links.new(hs.outputs['Color'],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough;b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=rad;b.inputs['Subsurface Scale'].default_value=.06
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.12
    if bump:
        n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=bs;n.inputs['Detail'].default_value=4;q=t.nodes.new('ShaderNodeBump');q.inputs['Strength'].default_value=bump;q.inputs['Distance'].default_value=.02
        t.links.new(co.outputs['Object'],n.inputs['Vector']);t.links.new(n.outputs[0],q.inputs['Height']);t.links.new(q.outputs['Normal'],b.inputs['Normal'])
def mat(name,a,c=None,scale=6,rough=.45,sss=.25,coat=.15,bump=.25,bs=22,vary=.1,lo=.35,hi=.65,rad=(1,.5,.25)):
    if name in MAT:return MAT[name]
    m,t,b=nodes(name);co=t.nodes.new('ShaderNodeTexCoord');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=5
    r=ramp(t,[(lo,a),(hi,c or a)]);t.links.new(co.outputs['Object'],n.inputs['Vector']);t.links.new(n.outputs[0],r.inputs['Fac']);finish(t,b,r.outputs['Color'],co,rough,sss,coat,bump,bs,vary,rad);MAT[name]=m;return m
def radial(name,stops,R=1,seeds=None,axis='xy',wob=.05,**k):
    """colors that change from the middle of a slice to its skin"""
    if name in MAT:return MAT[name]
    o=dict(rough=.35,sss=.35,coat=.3,bump=.12,bs=30,vary=.05,rad=(1,.6,.3));o.update(k)
    m,t,b=nodes(name);co=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/R,1/R,0) if axis=='xy' else axis
    n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=9;t.links.new(co.outputs['Object'],n.inputs['Vector'])
    l=t.nodes.new('ShaderNodeVectorMath');l.operation='LENGTH';t.links.new(co.outputs['Object'],mp.inputs['Vector']);t.links.new(mp.outputs['Vector'],l.inputs[0])
    a=t.nodes.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=wob*2;t.links.new(n.outputs[0],a.inputs[0]);t.links.new(l.outputs['Value'],a.inputs[2])
    s=t.nodes.new('ShaderNodeMath');s.operation='SUBTRACT';s.inputs[1].default_value=wob;t.links.new(a.outputs[0],s.inputs[0])
    r=ramp(t,stops);t.links.new(s.outputs[0],r.inputs['Fac']);finish(t,b,r.outputs['Color'],co,vary=o['vary'],rough=o['rough'],sss=o['sss'],coat=o['coat'],bump=o['bump'],bs=o['bs'],rad=o['rad']);MAT[name]=m;return m
def obj(me,m,loc=(0,0,0),rot=(0,0,0),s=1):
    o=bpy.data.objects.new('o',me);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.scale=(s,)*3 if isinstance(s,(int,float)) else s
    if m and not me.materials:me.materials.append(m)
    return o
def done(bm,key,smooth=True):
    me=bpy.data.meshes.new(key);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=smooth
    MESH[key]=me;return me
def wobble(bm,amt,f,seed,octv=2):
    bm.normal_update()
    for v in bm.verts:
        q=v.co*f+V((seed*7.1,seed*3.3,seed*1.7));d=noise.fractal(q,1,2,octv,noise_basis='PERLIN_ORIGINAL');v.co+=v.normal*d*amt
def blob(key,s=(1,1,1),amt=.12,f=1.6,seed=0,sub=4,octv=2):
    if key in MESH:return MESH[key]
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1);wobble(bm,amt,f,seed,octv)
    for v in bm.verts:v.co=V((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
    return done(bm,key)
def block(key,s=(1,1,1),bev=.18,amt=.05,f=2,seed=0,cuts=5):
    """a cut cube with soft corners"""
    if key in MESH:return MESH[key]
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=2);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=cuts*2,use_grid_fill=True)
    for v in bm.verts:
        c=V([max(-1+bev,min(1-bev,x)) for x in v.co]);d=v.co-c;v.co=c+(d.normalized()*bev if d.length>1e-6 else d)
    wobble(bm,amt,f,seed)
    for v in bm.verts:v.co=V((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
    return done(bm,key)
def lathe(key,pts,n=96,close=False):
    if key in MESH:return MESH[key]
    bm=bmesh.new();R=[]
    for r,z in pts:R.append([bm.verts.new((r*math.cos(i/n*2*pi),r*math.sin(i/n*2*pi),z)) for i in range(n)] if r>1e-5 else [bm.verts.new((0,0,z))])
    for a,b in zip(R,R[1:]):
        for i in range(n):
            j=(i+1)%n
            if len(a)==1 and len(b)==1:continue
            if len(a)==1:bm.faces.new((a[0],b[i],b[j]))
            elif len(b)==1:bm.faces.new((a[i],b[0],a[j]))
            else:bm.faces.new((a[i],b[i],b[j],a[j]))
    return done(bm,key)
def coin(key,r=1,h=.3,bev=.06,amt=.02,seed=0,oval=1):
    """a round slice"""
    if key in MESH:return MESH[key]
    P=[(0,h/2)]+[(r*k/6,h/2) for k in range(1,6)]+[(r-bev+bev*math.sin(a),h/2-bev+bev*math.cos(a)) for a in(0,pi/8,pi/4,3*pi/8,pi/2)]+[(r-bev+bev*math.cos(a),-h/2+bev-bev*math.sin(a)) for a in(0,pi/4,pi/2)]+[(0,-h/2)]
    me=lathe(key,P,48);bm=bmesh.new();bm.from_mesh(me);wobble(bm,amt,2.2,seed)
    for v in bm.verts:v.co.x*=oval
    bm.to_mesh(me);bm.free();return me
def leaf(key,l=1,w=.55,curl=.5,ruf=.1,seed=0,n=22):
    if key in MESH:return MESH[key]
    r=random.Random(seed);bm=bmesh.new();G=[];tw=r.uniform(-.5,.5)
    for i in range(n+1):
        u=i/n;hw=w*math.sin(pi*min(1,u**.72*.97+.02))**.8;row=[]
        for j in range(13):
            s=j/6-1;x=s*hw;y=(u-.5)*2*l;z=-curl*(u-.4)**2*l*1.4+abs(s)**1.6*hw*.45+ruf*abs(s)**2*math.sin(u*19+seed+s*2)*.8-.05*math.exp(-(s*6)**2)
            row.append(bm.verts.new((x+tw*u*u*.4,y,z)))
        G.append(row)
    for a,b in zip(G,G[1:]):
        for j in range(12):bm.faces.new((a[j],a[j+1],b[j+1],b[j]))
    me=done(bm,key);return me
def leafo(key,m,*a,th=.018,**k):
    o=obj(leaf(key,**k),m,*a);q=o.modifiers.new('s','SOLIDIFY');q.thickness=th;return o
# ---- surfaces and dishes
def heap(R,H,z0,n,fn,seed=1,rmin=0,edge=.96,layers=1,pw=1.4):
    """spreads n pieces over a rounded mound. fn(point, angle, i, random)"""
    r=random.Random(seed);ga=pi*(3-5**.5)
    for i in range(n):
        q=math.sqrt((i+.5)/n);q=rmin+(edge-rmin)*q;a=i*ga+r.uniform(-.25,.25);x,y=R*q*math.cos(a),R*q*math.sin(a);z=z0+H*(1-q**2)**(1/pw);fn(V((x,y,z)),a,i,r)
def mound(R,H,z0,m,amt=.04,f=5,seed=1,key='mound'):
    P=[(0,z0+H)]+[(R*q,z0+H*(1-q**2)**(1/1.4)) for q in[k/26 for k in range(1,27)]];me=lathe(key,P,120);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.09],cuts=1,use_grid_fill=True);wobble(bm,amt,f,seed,4);bm.to_mesh(me);bm.free();return obj(me,m)
def pool(R,z,m,amt=.012,f=3,seed=2,key='pool'):
    P=[(0,z)]+[(R*k/40,z+(.03*(k/40)**14)) for k in range(1,41)];me=lathe(key,P,140);bm=bmesh.new();bm.from_mesh(me);wobble(bm,amt,f,seed,3);bm.to_mesh(me);bm.free();return obj(me,m)
def glaze(name,c,c2=None):return mat(name,c,c2 or c,scale=2,rough=.22,sss=.08,coat=.7,bump=.03,bs=6,vary=0)
def bowl(c='#fff4e0',band='#5fae5a',R=1.5,H=.86):
    P=[(0,.06),(R*.4,.06),(R*.42,0),(R*.5,0),(R*.52,.08),(R*.74,.24),(R*.92,.52),(R,H-.04),(R*1.0,H+.01),(R*.975,H+.035),(R*.945,H+.01),(R*.87,.54),(R*.68,.3),(R*.4,.17),(0,.15)]
    # smooth the outline
    Q=[]
    for i in range(len(P)-1):
        p0,p1,p2,p3=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
        for t in(0,.25,.5,.75):Q.append(tuple(max(0,.5*((2*p1[k])+(-p0[k]+p2[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t*t+(-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t**3)) for k in(0,1)))
    Q.append(P[-1]);o=obj(lathe('bowl',Q,140),glaze('glz',c));
    b=lathe('band',[(R*.965,.66),(R*.985,.7),(R*1.0,.775),(R*.99,.775)],140);obj(b,glaze('glb',band));return o
def plate(c='#fff4e0',band='#f08a3c',R=1.75):
    P=[(0,.04),(R*.55,.04),(R*.6,.0),(R*.66,.03),(R*.8,.1),(R*.97,.2),(R,.235),(R*.985,.265),(R*.94,.255),(R*.78,.16),(R*.66,.1),(R*.6,.085),(0,.085)];obj(lathe('plate',P,140),glaze('glz',c));obj(lathe('band',[(R*.86,.214),(R*.9,.238),(R*.93,.256),(R*.92,.258),(R*.86,.216)],140),glaze('glb',band))
def pan(c='#3a4150'):
    R=1.72;m=mat('pan',c,'#454d5e',scale=3,rough=.36,sss=0,coat=.35,bump=.04,bs=60,vary=0);P=[(0,0),(R*.86,0),(R*.93,.05),(R,.42),(R*1.02,.46),(R*.99,.475),(R*.955,.44),(R*.89,.11),(R*.84,.07),(0,.07)];obj(lathe('pan',P,140),m)
    w=mat('hand','#b9753c','#8f5526',scale=2,rough=.4,sss=.05,coat=.4,bump=.1,vary=0);obj(block('ph',(.62,.13,.09),.4,.0),w,(2.45,.62,.5),(0,-.1,.25));obj(block('ps',(.2,.1,.05),.3,0),m,(1.82,.46,.43),(0,-.12,.25))
def table():
    m,t,b=nodes('table');co=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.35,3.2,1);n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.4;n.inputs['Detail'].default_value=8;n.inputs['Distortion'].default_value=.6
    r=ramp(t,[(.25,'#d9a05e'),(.5,'#e6b577'),(.75,'#efc78e')]);t.links.new(co.outputs['Object'],mp.inputs['Vector']);t.links.new(mp.outputs['Vector'],n.inputs['Vector']);t.links.new(n.outputs[0],r.inputs['Fac']);t.links.new(r.outputs['Color'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.5;b.inputs['Coat Weight'].default_value=.12
    for i in range(-9,14):
        o=obj(block('plank',(9,.44,.12),.05,0,cuts=1),m,(rnd.uniform(-1,1),i*.9,-.12),(0,0,0));
def cloth(c,c2='#fffaf0'):
    m,t,b=nodes('cloth');co=t.nodes.new('ShaderNodeTexCoord');ch=t.nodes.new('ShaderNodeTexChecker');ch.inputs['Scale'].default_value=3.4;ch.inputs['Color1'].default_value=lin(c);ch.inputs['Color2'].default_value=lin(c2);t.links.new(co.outputs['Object'],ch.inputs['Vector']);t.links.new(ch.outputs['Color'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.9
    bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=90,y_segments=90,size=1.95)
    for v in bm.verts:v.co.z=.02+.035*max(0,noise.noise(v.co*1.1+V((3,1,0))))
    o=obj(done(bm,'cloth'),m,(.1,-.1,0),(0,0,.42));q=o.modifiers.new('s','SOLIDIFY');q.thickness=.03;q.offset=1
# ---- foods. Sizes are in the same units as the bowls (a bowl is 3 wide)
def rr(r):return(r.uniform(0,6.3),r.uniform(0,6.3),r.uniform(0,6.3))
def flat(r,t=.35):return(r.uniform(-t,t),r.uniform(-t,t),r.uniform(0,6.3))
def tofu(p,r,s=.17,c='gold',rot=None):
    m={'gold':lambda:mat('tofug','#f3cf86','#d99a45',scale=5,rough=.5,bump=.35,bs=34,sss=.35),'raw':lambda:mat('tofur','#fff3d8','#f8e6be',scale=5,rough=.55,bump=.3,bs=30,sss=.4),'teri':lambda:mat('tofut','#c9762c','#8a4414',scale=4,rough=.2,coat=.9,bump=.25,bs=26,sss=.2)}[c]();i=r.randrange(4);return obj(block(f'tofu{i}{c}',(1,.95,.82),.2,.05,seed=i),m,p,rot or(r.uniform(-.7,.7),r.uniform(-.7,.7),r.uniform(0,6.3)),s*r.uniform(.88,1.1))
def crumb(p,r,s=.13,raw=False):
    m=mat('crr','#fffaf0','#fdedcf',scale=6,rough=.6,bump=.5,bs=24,sss=.08) if raw else mat('cry','#ffdc6a','#ffb52e',scale=6,rough=.5,bump=.5,bs=24,sss=.3,rad=(1,.6,.25));i=r.randrange(6);return obj(blob(f'cr{i}{raw}',(1,.86,.76),.5,1.5,i,3,3),m,p,rr(r),s*r.uniform(.65,1.3))
def dice(p,r,kind,s=.09):
    m={'pep':lambda:mat('pep','#ef3f2a','#d42a1c',rough=.18,coat=.8,bump=.05,sss=.3),'onion':lambda:mat('oni','#fffaf2','#fbecd8',rough=.3,coat=.4,bump=.08,sss=.1),'carrot':lambda:mat('car','#ff8a1e','#f27208',rough=.35,coat=.4,bump=.12,sss=.35)}[kind]();i=r.randrange(3);return obj(block(f'd{kind}{i}',(1,.9,.42 if kind!='carrot' else .85),.2,.12,seed=i),m,p,rr(r),s*r.uniform(.8,1.2))
def spin(p,r,s=.3,c='sp'):
    m=mat('spin','#3f9a35','#226b22',scale=4,rough=.35,coat=.35,bump=.2,bs=14,sss=.2,rad=(.4,1,.2)) if c=='sp' else mat('lett','#9fd84a','#62b332',scale=2.5,rough=.32,coat=.3,bump=.2,bs=12,sss=.35,rad=(.5,1,.2));i=r.randrange(5);return leafo(f'lf{c}{i}',m,p,(r.uniform(-.5,.6),r.uniform(-.5,.5),r.uniform(0,6.3)),s*r.uniform(.8,1.15),l=1,w=.62 if c=='sp' else .8,curl=.6,ruf=.09 if c=='sp' else .2,seed=i)
def banana(p,rot,s=.27):
    return obj(coin('ban',1,.42,.12,.03),radial('ban',[(0,'#e8c877'),(.2,'#f7e3a4'),(.5,'#fff0bf'),(.86,'#fbe39a'),(1,'#f0cd6a')],wob=.09),p,rot,s)
def blue(p,r,s=.13):
    o=obj(blob('blu',(1,1,.92),.03,2,3,4),mat('blu','#3c4f97','#27336e',scale=3,rough=.5,coat=.12,bump=.12,sss=.1,vary=.18),p,(r.uniform(-.6,.6),r.uniform(-.6,.6),r.uniform(0,6)),s);k=lathe('cal',[(.16,.9),(.3,.97),(.36,.94),(.2,.88)],10);c=obj(k,mat('cal','#1e2752','#2f3c78',rough=.7,bump=.1));c.parent=o;return o
def rasp(p,r,s=.16):
    e=bpy.data.objects.new('e',None);bpy.context.scene.collection.objects.link(e);m=mat('ras','#e8284a','#c3143a',rough=.25,coat=.5,bump=.05,sss=.4)
    for i in range(7):
        n=[1,6,9,10,10,8,6][i];t=i/6*pi*.72
        for j in range(n):
            a=j/n*2*pi+i*.5;o=obj(blob('dr',(1,1,1),.02,1,1,3),m,(math.sin(t)*.78*math.cos(a),math.sin(t)*.78*math.sin(a),math.cos(t)*.95),(0,0,0),.25);o.parent=e
    e.location=p;e.rotation_euler=(r.uniform(-1,1),r.uniform(-1,1),r.uniform(0,6));e.scale=(s,)*3
def straw(p,r,rot,s=.24):
    bm=None;m=radial('str',[(0,'#ffd9cf'),(.3,'#ff9a8a'),(.6,'#f2402f'),(1,'#d81f1c')],axis=(1.15,.8,0),coat=.5,sss=.35)
    if 'strw' not in MESH:
        me=coin('strw',1,.34,.12,.02);bm=bmesh.new();bm.from_mesh(me)
        for v in bm.verts:k=max(0,(v.co.y+1)/2);v.co.x*=.45+.6*k**.7;v.co.y*=1.15
        bm.to_mesh(me);bm.free()
    return obj(MESH['strw'],m,p,rot,s)
def grain(p,r,kind,s):
    m={'rice':lambda:mat('rice','#fffaf0','#fff3dc',rough=.5,coat=.05,bump=0,sss=0,vary=.03),'joll':lambda:mat('joll','#fb8f3c','#e4662a',rough=.4,coat=.15,bump=0,sss=0,vary=.12),'quin':lambda:mat('quin','#ffe9b8','#efc987',rough=.5,coat=.05,bump=0,sss=0,vary=.1),'oat':lambda:mat('oatf','#ffe9bf','#eccb91',rough=.6,coat=.1,bump=.4,bs=16,sss=.1,vary=.08),'len':lambda:mat('len','#f08a34','#d9641c',rough=.35,coat=.4,bump=.05,sss=.35,vary=.12),'chia':lambda:mat('chia','#4b4a52','#24232a',rough=.35,bump=.1,sss=0,vary=.3)}[kind]()
    sh={'rice':(.34,.34,1),'joll':(.34,.34,1),'quin':(1,1,.8),'oat':(1,.72,.2),'len':(1,1,.42),'chia':(.7,.7,1)}[kind];return obj(blob('g'+kind,sh,.04 if kind!='oat' else .25,1.5,2,2 if kind!='oat' else 3),m,p,rr(r) if kind!='oat' else flat(r,.6),s*r.uniform(.88,1.1))
def broc(p,rot=(0,0,0),s=.34,seed=0):
    e=bpy.data.objects.new('e',None);bpy.context.scene.collection.objects.link(e);r=random.Random(seed);st=mat('brs','#a9d466','#86bd48',rough=.4,coat=.3,bump=.1,sss=.35,rad=(.5,1,.2));hd=mat('brh','#4fa534','#2f7f26',scale=9,rough=.55,coat=.1,bump=.9,bs=46,sss=.2,rad=(.4,1,.2))
    L=[obj(lathe('bst',[(0,-1),(.24,-.98),(.27,-.8),(.24,-.3),(.42,.1),(0,.2)],20),st)]
    for i in range(24):
        q=math.sqrt((i+.5)/24);a=i*2.4;t=q*pi*.56;L.append(obj(blob(f'bh{i%4}',(1,1,.95),.42,4.6,i%4,4,3),hd,(math.sin(t)*.68*math.cos(a),math.sin(t)*.68*math.sin(a),math.cos(t)*.56+.12),(r.uniform(0,6),)*3,.3*r.uniform(.85,1.15)))
    for o in L:o.parent=e
    e.location=p;e.rotation_euler=rot;e.scale=(s,)*3
def tomato(p,rot,s=.2):
    """a cherry tomato cut in half"""
    a=lathe('tomh',[(0,-.95),(.35,-.88),(.68,-.66),(.9,-.35),(1,-.02),(.97,.03),(0,.03)],48);o=obj(a,mat('tomsk','#f23a22','#d92716',rough=.12,coat=.9,bump=0,sss=.35),p,rot,s);k=obj(lathe('tomc',[(0,.05),(.5,.052),(.9,.045),(.96,.03)],48),radial('tomc',[(0,'#ffb08a'),(.18,'#ff8a5e'),(.34,'#e8341e'),(.66,'#f0523a'),(.8,'#f77a58'),(1,'#e02a18')],wob=.12,coat=.9,rough=.12));k.parent=o
    for i in range(9):
        t=i/9*2*pi;j=obj(blob('seed',(.6,1,.4),0,1,1,2),mat('seed','#ffe9a8','#f5cf78',rough=.2,coat=.8,sss=.5),(math.cos(t)*.46,math.sin(t)*.46,.06),(0,0,t+pi/2),.1);j.parent=o
def cuke(p,rot,s=.27):
    o=obj(coin('cuk',1,.24,.05,.01),radial('cuk',[(0,'#eef7c4'),(.4,'#dff0a8'),(.55,'#cbe88e'),(.84,'#d9efaa'),(.92,'#8cc455'),(.97,'#2f7a2a'),(1,'#24661f')],wob=.03),p,rot,s)
    for i in range(12):
        t=i/12*2*pi+.1*(i%3);j=obj(blob('seed2',(.5,1,.3),0,1,1,2),mat('seed2','#fbf9dc','#e6ecb4',rough=.3,coat=.5,sss=.5),(math.cos(t)*(.34+.08*(i%2)),math.sin(t)*(.34+.08*(i%2)),.125),(0,0,t+pi/2),.1);j.parent=o
def chickm(cut=False):
    n='chc' if cut else 'chw'
    if n in MAT:return MAT[n]
    m,t,b=nodes(n);co=t.nodes.new('ShaderNodeTexCoord');nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=3.5;nz.inputs['Detail'].default_value=6;t.links.new(co.outputs['Object'],nz.inputs['Vector']);r=ramp(t,[(.3,'#b8651f'),(.5,'#dc9440'),(.7,'#f0b562')]);t.links.new(nz.outputs[0],r.inputs['Fac'])
    w=t.nodes.new('ShaderNodeTexWave');w.inputs['Scale'].default_value=.72 if not cut else 1.2;w.inputs['Distortion'].default_value=1.6;w.inputs['Detail'].default_value=3;w.inputs['Detail Scale'].default_value=1.4;mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,.5);t.links.new(co.outputs['Object'],mp.inputs['Vector']);t.links.new(mp.outputs['Vector'],w.inputs['Vector']);wr=ramp(t,[(.78,'#000000'),(.97,'#c8c8c8')]);t.links.new(w.outputs[0],wr.inputs['Fac'])
    def mix(f,a,c):
        x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';t.links.new(f,x.inputs['Factor']);
        for k,s in((6,a),(7,c)):
            if isinstance(s,str):x.inputs[k].default_value=lin(s)
            else:t.links.new(s,x.inputs[k])
        return x.outputs[2]
    out=mix(wr.outputs['Color'],r.outputs['Color'],'#5e2c10')
    if cut:
        sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(co.outputs['Object'],sp.inputs[0]);nn=t.nodes.new('ShaderNodeMath');nn.operation='MULTIPLY_ADD';nn.inputs[1].default_value=.18;t.links.new(nz.outputs[0],nn.inputs[0]);t.links.new(sp.outputs['Z'],nn.inputs[2]);zr=ramp(t,[(.5,'#000000'),(.6,'#ffffff')]);t.links.new(nn.outputs[0],zr.inputs['Fac'])
        me=ramp(t,[(.3,'#f7e2c2'),(.7,'#fff3df')]);t.links.new(nz.outputs[0],me.inputs['Fac']);out=mix(zr.outputs['Color'],me.outputs['Color'],out)
    finish(t,b,out,co,.34,.25,.5,.5,16,.06,(1,.5,.25));MAT[n]=m;return m
def thigh(p,rot,s,i=0):return obj(blob(f'th{i}',(1,.72,.42),.3,1.3,i+4,5,4),chickm(),p,rot,s)
def slicec(p,rot,s,i=0):return obj(block(f'sl{i%3}',(.26,1,.6),.42,.12,1.6,i%3,8),chickm(True),p,rot,s)
def plant(p,rot,s=.3):return obj(coin('pla',1,.34,.12,.06,2,1.45),radial('pla',[(0,'#c9731f'),(.25,'#f0a63a'),(.6,'#f8bf4c'),(.85,'#d98425'),(1,'#8f4712')],axis=(.69,1,0),wob=.2,coat=.7,rough=.25),p,rot,s)
# ---- the recipes
def scramble(z=.62,R=1.32,H=.42,parts='tpos'):
    if parts=='tpos':mound(R,H*.8,z,mat('cry','#ffdc6a','#ffb52e',scale=6,rough=.5,bump=.5,bs=24,sss=.3,rad=(1,.6,.25)),.05)
    def f(p,a,i,r):
        k=i%10
        if k in(1,6):dice(p+V((0,0,.05)),r,'pep',.105)
        elif k==4:dice(p+V((0,0,.04)),r,'onion',.095)
        elif k==8:spin(p+V((0,0,.07)),r,.24)
        else:crumb(p+V((0,0,.02)),r,.145)
    heap(R,H,z,330,f)
def D_scramble():bowl('#fff4e0','#8a5bdc');cloth('#c9b2f2');scramble()
def D_oat():
    bowl('#eaf6ff','#4b9be0');cloth('#a8d4f5');pool(1.42,.76,mat('por','#fff0d0','#f5dcae',scale=5,rough=.35,coat=.4,bump=.5,bs=9,sss=.4),.05,4)
    heap(1.36,.05,.76,330,lambda p,a,i,r:grain(p,r,'oat',.085),4)
    for i in range(7):banana(V((-.95+i*.23,.62-.05*(i-3)**2+.12*i,.93+.02*i)),(.5,-.28,.2),.29)
    r=random.Random(5)
    for x,y in((-.3,-.35),(-.02,-.52),(.24,-.3),(.02,-.2),(.45,-.55),(-.52,-.6),(.62,-.22),(.2,-.75)):blue(V((x,y,.93)),r,.15)
    blue(V((.08,-.38,1.12)),r,.15);h=mat('honey','#ffb31a','#f59a08',rough=.06,coat=1,bump=0,sss=.5,vary=0)
    c=bpy.data.curves.new('h','CURVE');c.dimensions='3D';c.bevel_depth=.026;s=c.splines.new('NURBS');P=[(-1.0,-.1),(-.85,-.55),(-.62,.12),(-.45,-.85),(-.2,.14),(-.02,-1.0),(.22,.16),(.4,-.98),(.64,.16),(.78,-.75),(.98,.05)];s.points.add(len(P)-1)
    for q,(x,y) in zip(s.points,P):q.co=(x*1.05,y*1.12,.925,1)
    s.order_u=4;s.use_endpoint_u=True;o=bpy.data.objects.new('h',c);bpy.context.scene.collection.objects.link(o);c.materials.append(h)
def D_toast():
    plate('#fff4e0','#5fae5a');cloth('#bfe6a8')
    cr=radial('crust',[(0,'#f6d9a0'),(.8,'#eec27a'),(.93,'#c9833a'),(1,'#a05e22')],axis=(.82,.9,0),bump=.7,bs=26,coat=0,rough=.75,sss=.2)
    def bread(p,rot):
        k='bread'
        if k not in MESH:
            bm=bmesh.new();me=block(k,(1.12,1.0,.15),.12,.03,2,1,14);bm.from_mesh(me)
            for v in bm.verts:
                y=v.co.y;v.co.x*=1+(.1*math.sin(max(0,(y-.25))*3.6) if y>.2 else -.03);v.co.y+=.12*math.cos(v.co.x*1.35)*(1 if y>.6 else 0)*(y-.6)/.4 if y>.6 else 0
            bm.to_mesh(me);bm.free()
        o=obj(MESH[k],cr,p,rot,.92)
        g=mat('gua','#b9d957','#8dbb35',scale=5,rough=.35,coat=.35,bump=.8,bs=9,sss=.4,rad=(.5,1,.2));gu=obj(blob('gua',(.98,.9,.13),.22,2.4,5,5,4),g,(0,.03,.2),(0,0,0),.95);gu.parent=o;return o
    o=bread(V((-.5,.18,.34)),(.0,.0,.3));o2=bread(V((.62,-.22,.42)),(.06,-.12,-.22));r=random.Random(2)
    wh=mat('eggw','#fffef8','#fbf6ea',rough=.28,coat=.4,bump=.04,sss=.5,vary=.02);yo=mat('yolk','#ffb51f','#f79d10',scale=4,rough=.4,coat=.3,bump=.15,sss=.4,vary=.03)
    for b,L in((o,[(-.5,.3,.0),(-.05,.32,.4),(.42,.28,.2)]),(o2,[(-.45,-.32,.3),(.0,-.34,.1),(.45,-.3,.5)])):
        for x,y,a in L:
            e=obj(coin('egg',1,.2,.09,.01,1,1.22),wh,(x,y,.37),(.24,-.12,a),.285);e.parent=b;k=obj(coin('yol',.56,.06,.03,.01),yo,(0,0,.1));k.parent=e
    for b,L in((o,[(-.55,-.35),(-.12,-.4),(.33,-.36),(.62,-.05)]),(o2,[(-.6,.28),(-.18,.34),(.25,.3),(.62,.22)])):
        for x,y in L:
            n=len(bpy.data.objects);k=set(bpy.data.objects);tomato(V((x,y,.4)),(r.uniform(-.3,.3),r.uniform(-.3,.3),r.uniform(0,6)),.185)
            for q in set(bpy.data.objects)-k:
                if not q.parent:q.parent=b
    pe=mat('ppr','#2c241c','#4a3c2c',rough=.7,bump=.1)
    for i in range(46):
        b=(o,o2)[i%2];q=obj(blob('ppr',(1,.8,.7),.3,2,1,2),pe,(r.uniform(-.8,.8),r.uniform(-.7,.7),.345),rr(r),r.uniform(.008,.017));q.parent=b
def veg3(L,r):
    for k,x,y,z,s in L:
        if k=='b':broc(V((x,y,z)),(r.uniform(-.5,.2),r.uniform(-.4,.4),r.uniform(0,6)),s,r.randrange(9))
        if k=='c':obj(coin('carc',1,.3,.1,.03),radial('carc',[(0,'#ffb347'),(.35,'#ff9a2a'),(.5,'#ff8412'),(1,'#f0700a')],wob=.08),V((x,y,z)),flat(r,.8),s)
def D_chicken():
    bowl('#fff4e0','#f08a3c');cloth('#ffc98f');r=random.Random(8);mound(1.38,.24,.62,mat('quinb','#f6d9a0','#dfb573',bump=.6,bs=20,sss=0),.03);heap(1.36,.27,.63,1500,lambda p,a,i,r:grain(p,r,'quin',.036),3)
    for i in range(6):slicec(V((-.62+i*.25,-.42+.05*i,1.04-.012*(i-2)**2)),(.0,-.5,.12+.03*i),.47,i)
    veg3([('b',-.78,.62,1.0,.36),('b',-.28,.82,1.05,.38),('b',-1.02,.18,.96,.3),('c',.35,.66,1.0,.19),('c',.62,.52,1.0,.2),('c',.52,.86,.98,.18),('c',.86,.34,.95,.19),('c',.2,.95,.98,.18),('c',.95,.68,.9,.18),('c',.68,.72,1.1,.19)],r)
def D_salad():
    bowl('#fff4e0','#5fae5a');cloth('#bfe6a8');r=random.Random(4);mound(1.3,.3,.55,mat('lett','#9fd84a','#62b332',scale=2.5,rough=.32,coat=.3,bump=.2,bs=12,sss=.35),.08)
    heap(1.32,.34,.68,46,lambda p,a,i,r:spin(p,r,.46,'le' if i%3 else 'sp'),6)
    for x,y in((-.75,-.1),(-.5,-.5),(-.35,.05),(-.05,-.72),(.05,-.28),(-.82,.4),(.35,-.6),(-.1,.35)):tofu(V((x,y,1.16-.12*(x*x+y*y))),r,.17)
    for x,y,a in((.55,.05,.4),(.8,.3,.7),(.42,.42,.3),(.72,-.32,.6),(.12,.72,.5)):cuke(V((x,y,1.15-.12*(x*x+y*y))),(r.uniform(-.7,-.1),r.uniform(-.2,.5),a),.29)
    for x,y in((-.48,.72),(-.2,-.05),(.98,-.02),(.18,.12),(-.95,-.42),(.62,.75),(.2,-.9)):tomato(V((x,y,1.18-.14*(x*x+y*y))),(r.uniform(-.7,.1),r.uniform(-.5,.5),r.uniform(0,6)),.19)
    se=mat('ses','#fff0cc','#f0d79e',rough=.4,bump=.1,sss=.3)
    heap(1.15,.36,.92,90,lambda p,a,i,r:obj(blob('ses',(.6,1,.35),.03,1,1,2),se,p+V((0,0,.05)),rr(r),.03),9)
def D_lentil():
    bowl('#fff4e0','#e2574c');cloth('#f7b3a6');pool(1.42,.74,mat('sou','#ee8a34','#dc6a1e',scale=4,rough=.18,coat=.8,bump=.18,bs=9,sss=.25,vary=0),.018,5);r=random.Random(3)
    heap(1.36,.01,.752,300,lambda p,a,i,r:grain(p,r,'len',.05),4)
    heap(1.25,.01,.76,20,lambda p,a,i,r:dice(p,r,'carrot',.08),7);heap(1.1,.01,.765,9,lambda p,a,i,r:dice(p,r,'onion',.08),8)
    heap(.46,.12,.76,60,lambda p,a,i,r:grain(p,r,'len',.075),2);heap(.34,.16,.8,9,lambda p,a,i,r:dice(p,r,'carrot',.085),5)
def ricehalf(side=1):
    def f(p,a,i,r):
        if p.y*.35+p.x*side>-.35:grain(p,r,'rice',.075)
    mound(1.32,.24,.62,mat('ricb','#fff6e4','#f6e8cc',rough=.6,coat=0,bump=.5,bs=22,sss=0),.02);heap(1.36,.3,.63,2300,f,3)
def D_teriyaki():
    bowl('#fff4e0','#4a4f5e');cloth('#ffd98a');ricehalf();r=random.Random(7)
    for x,y in((-.35,-.55),(-.7,-.25),(-.12,-.2),(-.45,.12),(-.95,.12),(-.75,-.65),(-.05,-.85),(-.62,.5),(-.22,.5)):tofu(V((x,y,1.02-.09*(x*x+y*y))),r,.2,'teri')
    veg3([('b',-.98,-.3,.96,.33),('b',-.42,-.2,1.12,.34),('b',-.9,.55,.96,.34),('b',-.32,-.98,.93,.31),('b',-.1,.85,.98,.33)],r);pm=mat('pep','#ef3f2a','#d42a1c',rough=.18,coat=.8,bump=.05,sss=.3)
    for i,(x,y) in enumerate(((-.2,.18),(-.72,.05),(-.55,-.45),(.02,-.5),(-.5,.8),(-.05,.35),(-.95,-.0))):obj(block('strip',(1,.22,.16),.35,.12,1.2),pm,V((x,y,1.12-.09*(x*x+y*y))),(r.uniform(-.4,.4),r.uniform(-.35,.35),r.uniform(0,6)),.25)
def D_curry():
    bowl('#fff4e0','#f6c945');cloth('#ffe9a3');pool(1.42,.74,mat('cur','#f7b52e','#ea9414',scale=3,rough=.16,coat=.8,bump=.2,bs=7,sss=.4,vary=0),.03,4);r=random.Random(9)
    def f(p,a,i,r):
        if p.x>.34+.22*math.sin(p.y*2.2):grain(p,r,'rice',.075)
    heap(1.36,.3,.68,2300,f,3);heap(1.36,.2,.68,1500,f,5)
    for x,y in((-.35,-.55),(-.75,-.3),(-.2,-.05),(-.55,.2),(-1.0,.15),(-.75,.62),(-.2,.52),(-.15,-.98),(-.7,-.8)):tofu(V((x,y,.84)),r,.19,'gold',flat(r,.35))
    veg3([('c',-.95,-.12,.83,.15),('c',-.5,-.15,.84,.16),('c',-.45,.75,.83,.15),('c',0,.25,.84,.15),('c',-.4,-.9,.83,.15),('c',.02,-.6,.83,.15),('c',-.85,.4,.83,.15),('c',-.3,.22,.83,.15)],r);pe=mat('pea','#7fcb3c','#55a826',rough=.3,coat=.4,bump=.1,sss=.4,rad=(.5,1,.2))
    for i in range(26):
        a=r.uniform(1.4,4.9);q=r.uniform(.15,1.2);obj(blob('pea',(1,1,1),.05,2,1,3),pe,(q*math.cos(a)-.05,q*math.sin(a),.82),rr(r),.085)
def D_jollof():
    plate('#fff4e0','#e2574c');cloth('#a8dcc4');r=random.Random(6);mound(1.25,.36,.09,mat('jolb','#ea7430','#cc5522',bump=.5,bs=20,sss=0),.03);heap(1.3,.4,.1,2700,lambda p,a,i,r:grain(p,r,'joll',.078),3)
    thigh(V((-.52,-.3,.6)),(.15,.1,.75),.56,0);thigh(V((.12,.42,.66)),(-.1,-.12,-.35),.58,1)
    for i,(x,y) in enumerate(((.52,-.62),(.78,-.36),(.98,-.05),(.24,-.82),(1.05,.3))):plant(V((x,y,.47-.1*(x*x+y*y)+.05)),(.35,.25,.5+i*.35),.25)
    heap(.9,.3,.32,26,lambda p,a,i,r:dice(p,r,'pep',.05),5)
def D_bowl():
    bowl('#f3ecff','#e0609c');cloth('#f9c0d8');pool(1.42,.76,mat('smo','#b04a9c','#8f3488',scale=2,rough=.24,coat=.6,bump=.25,bs=5,sss=.4,vary=0),.045,2.2);r=random.Random(12)
    for i in range(7):banana(V((-1.02+i*.2,.28+.62*math.sin((i+1.2)/7*pi)-.05,.88+.012*i)),(.42,-.3,-.5+i*.12),.27)
    for i,(x,y,a) in enumerate(((.42,.62,2.2),(.72,.42,1.9),(.92,.12,1.6))):straw(V((x,y,.92)),r,(.4,.3,a),.25)
    for x,y in((.1,-.2),(-.28,-.3),(.38,-.12),(.62,-.32)):rasp(V((x,y,.93)),r,.18)
    for x,y in((-.08,-.52),(.24,-.5),(-.5,-.1),(.45,-.66),(-.55,-.52),(.86,-.18),(.1,.08)):blue(V((x,y,.9)),r,.135)
    for i in range(170):x,y=-.35+r.gauss(0,.42),-.55+r.gauss(0,.22);(x*x+y*y<1.6) and grain(V((x,y,.8)),r,'chia',.022)
def D_apple():
    plate('#fff4e0','#5fae5a',1.45);cloth('#bfe6a8');P=[(0,.62)]+[(.98*math.sin(t)*(1+.12*math.cos(t))*1.0,.9-.86*math.cos(pi-t)*-1*1-.9+.62 if False else .86*math.cos(t)+(-.24*math.exp(-(math.sin(t)/.28)**2) if t<1.5 else .12*math.exp(-(math.sin(t)/.3)**2))) for t in[pi*k/40 for k in range(1,40)]]+[(0,-.74)];P[0]=(0,.6)
    m,t,b=nodes('appl');co=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(5,5,.5);n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.6;n.inputs['Detail'].default_value=6;t.links.new(co.outputs['Object'],mp.inputs['Vector']);t.links.new(mp.outputs['Vector'],n.inputs['Vector']);r=ramp(t,[(.3,'#ffb347'),(.44,'#f0452e'),(.7,'#cf1f22')]);t.links.new(n.outputs[0],r.inputs['Fac']);finish(t,b,r.outputs['Color'],co,.16,.2,.9,0,1,0,(1,.4,.2));obj(lathe('app',P,96),m,(0,0,.98),(.1,-.12,0),1.02)
    obj(lathe('stm',[(0,-.3),(.035,-.3),(.03,.2),(.05,.32),(0,.33)],12),mat('stm','#7a4a24','#5c3518',bump=.3),(-.08,0,1.72),(.1,-.2,0));leafo('apl',mat('spin','#5fb53f','#2f8a2a',scale=4,rough=.3,coat=.4,bump=.15,bs=14,sss=.2),V((.28,-.02,1.86)),(.3,.2,-1.2),.33,l=1,w=.5,curl=.5,ruf=.03,seed=2)
def D_chbowl():
    bowl('#fff4e0','#4b9be0');cloth('#a8d4f5');r=random.Random(8);mound(1.32,.24,.62,mat('ricb','#fff6e4','#f6e8cc',rough=.6,coat=0,bump=.5,bs=22,sss=0),.02);heap(1.36,.3,.63,2300,lambda p,a,i,r:grain(p,r,'rice',.075),3)
    for i in range(6):slicec(V((-.85+i*.24,-.4+.05*i,1.04-.012*(i-2)**2)),(.0,-.5,.12+.03*i),.47,i)
    veg3([('b',-.7,.6,1.02,.38),('b',-.2,.82,1.05,.4),('b',.35,.72,1.05,.38),('b',.82,.42,.98,.36),('b',.92,-.05,.95,.33),('b',.1,.45,1.14,.36)],r)
def S1():pan();cloth('#c9b2f2');heap(1.36,.2,.1,300,lambda p,a,i,r:crumb(p,r,.15,True))
def S2():
    pan();cloth('#c9b2f2');pool(1.52,.085,mat('oil','#f5c44a','#eeb02e',rough=.08,coat=1,bump=0,sss=.2,vary=0),.003,3);heap(1.3,.1,.13,230,lambda p,a,i,r:dice(p+V((0,0,r.uniform(0,.05))),r,'pep' if i%2 else 'onion',.115))
def S3():
    pan();cloth('#c9b2f2')
    heap(1.36,.2,.1,310,lambda p,a,i,r:crumb(p,r,.15) if i%4 else dice(p+V((0,0,.05)),r,'pep' if i%8 else 'onion',.11))
def S4():pan();cloth('#c9b2f2');scramble(.1,1.36,.24)
def D_salmon():
    plate('#fff4e0','#4b9be0');cloth('#a8d4f5');r=random.Random(5);n='salm';m,t,b=nodes(n);co=t.nodes.new('ShaderNodeTexCoord');w=t.nodes.new('ShaderNodeTexWave');w.inputs['Scale'].default_value=1.15;w.inputs['Distortion'].default_value=2.2;w.inputs['Detail'].default_value=1;mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,.75);t.links.new(co.outputs['Object'],mp.inputs['Vector']);t.links.new(mp.outputs['Vector'],w.inputs['Vector']);q=ramp(t,[(.0,'#ffe6cd'),(.14,'#f7b283'),(.6,'#ee9762'),(1,'#d97f48')]);t.links.new(w.outputs[0],q.inputs['Fac']);finish(t,b,q.outputs['Color'],co,.3,.3,.5,.35,14,0,(1,.4,.2))
    obj(block('sal',(1.02,.5,.24),.5,.1,1.5,2,9),m,V((-.38,-.32,.36)),(.05,.0,.32))
    veg3([('b',-.75,.62,.42,.36),('b',-.3,.86,.42,.36),('b',-.3,.5,.46,.34),('c',.22,.82,.3,.2),('c',.42,.6,.3,.2),('c',.12,.52,.32,.19),('c',.5,.88,.28,.19)],r)
    sk=mat('spud','#c98f4e','#a56c34',scale=7,rough=.7,coat=0,bump=.6,bs=18,sss=.1);fl=mat('spudi','#fff0bd','#ffe093',scale=6,rough=.6,coat=.1,bump=.6,bs=12,sss=.2);o=obj(blob('spud',(1,.68,.55),.12,1.4,3,5),sk,V((.86,-.1,.38)),(0,0,1.15),.6);k=obj(blob('spudi',(.72,.27,.22),.3,2.6,4,5,3),fl,(0,0,.5),(0,0,0));k.parent=o;obj(block('butr',(.13,.12,.07),.3,.03),mat('butr','#ffe169','#ffd23f',rough=.2,coat=.7,bump=0,sss=.5),V((.86,-.1,.77)),(.1,.1,.5),1)
def D_yog():
    bowl('#eaf6ff','#e0609c');cloth('#f9c0d8');pool(1.42,.76,mat('yog','#fffdf8','#fff6ea',scale=2,rough=.3,coat=.4,bump=.2,bs=4,sss=.2,vary=0),.06,2.2);r=random.Random(12)
    for i in range(11):
        a=i*2.4;q=.95*math.sqrt((i+.4)/11);straw(V((q*math.cos(a),q*math.sin(a),.9)),r,(r.uniform(.1,.6),r.uniform(-.3,.3),r.uniform(0,6)),.27)
def port(R,H,f,top=0):
    bowl('#fff4e0','#8a5bdc');import bmesh as _b
    # how full the bowl is
    z=.3+.46*f;rad=1.42*min(1,.62+.38*f**.7);pool(rad,z,mat('sou','#f5a23a','#ea8420',scale=4,rough=.2,coat=.7,bump=.15,bs=9,sss=.25,vary=0),.02,5);r=random.Random(3)
    if top:mound(1.32,.62,.74,mat('sou','#f5a23a','#ea8420'),.05)
    heap(rad*.86,.6 if top else .02,z+.02,int(46*f)+8,lambda p,a,i,r:dice(p,r,('carrot','pep','onion')[i%3],.12) if i%4 else grain(p,r,'len',.12),4)
    for i in range(3+int(4*f)):
        a=i*2.4;q=rad*.62*math.sqrt((i+.3)/7);broc(V((q*math.cos(a),q*math.sin(a),z+.1+((.6*(1-(q/1.42)**2)) if top else 0))),(0,0,i),.24,i)
# ---- recipes that open when the Grill and the Garden grow
def tort():return mat('tort','#f4dcaa','#c98a45',scale=3.2,rough=.7,sss=.15,coat=0,bump=.35,bs=14,vary=.03,lo=.46,hi=.72)
def bean(p,r,c='bbn',s=.12):
    m={'bbn':lambda:mat('bbn','#3a2733','#251820',rough=.3,coat=.5,bump=.05,sss=.05),'wbn':lambda:mat('wbn','#fff3d9','#f0dcb4',rough=.35,coat=.35,bump=.06,sss=.3),'kbn':lambda:mat('kbn','#a8323a','#7c1f29',rough=.28,coat=.5,bump=.05,sss=.15),'chk':lambda:mat('chk','#f0cb84','#d29a4a',scale=5,rough=.5,coat=.15,bump=.25,sss=.25)}[c]()
    return obj(blob('bn'+c,(1,.66,.6) if c!='chk' else (1,.95,.92),.1,1.4,3,3),m,p,rr(r),s*r.uniform(.9,1.12))
def cheddar():return mat('ched','#ffc23c','#f7a51e',scale=3,rough=.3,coat=.4,bump=.12,bs=10,sss=.4,vary=.04)
def peas(p,r,s=.09):return obj(blob('pea',(1,1,1),.05,2,1,3),mat('pea','#7fcb3c','#55a826',rough=.3,coat=.4,bump=.1,sss=.4,rad=(.5,1,.2)),p,rr(r),s)
def strip(p,rot,s=.34):return obj(block('strip2',(1,.2,.13),.35,.1,1.2),mat('pep','#ef3f2a','#d42a1c',rough=.18,coat=.8,bump=.05,sss=.3),p,rot,s)
def D_eggwrap():
    plate('#fff4e0','#f08a3c');cloth('#ffc98f');r=random.Random(4)
    for x,y,a in((-.45,.22,.35),(.42,-.32,.35)):
        e=bpy.data.objects.new('e',None);bpy.context.scene.collection.objects.link(e)
        P=[(0,-1),(.35,-.98),(.46,-.88),(.5,-.6),(.5,.62),(.47,.64),(.44,.6),(.42,.45),(0,.42)];b=obj(lathe('wrap',P,64),tort(),(0,0,0),(0,0,0));b.parent=e
        for i in range(70):
            q=.42*math.sqrt((i+.5)/70);t=i*2.4;v=V((q*math.cos(t),q*math.sin(t),.5+r.uniform(0,.12)));k=len(bpy.data.objects);o=spin(v,r,.16) if i%5==0 else crumb(v,r,.12) if i%6 else obj(block('cs',(1,.25,.2),.3,.05),cheddar(),v,rr(r),.1);o.parent=e
        e.location=(x,y,.56);e.rotation_euler=(1.2,.0,a-.15);e.scale=(.92,.92,.92)
    for i in range(7):spin(V((-1.05+.1*i+r.uniform(-.1,.1),-.75+.12*(i%3),.28)),r,.3)
def D_quesa():
    plate('#fff4e0','#e2574c');cloth('#f7b3a6');r=random.Random(6)
    def wedge(key,R,h,z):
        if key in MESH:return MESH[key]
        bm=bmesh.new();n=22;A=.52;T=[];B=[]
        for i in range(n+1):
            a=-A+2*A*i/n;T.append((R*math.cos(a),R*math.sin(a)));
        pts=[(0,0)]+T;t=[bm.verts.new((x,y,z+h+.02*noise.noise(V((x*3,y*3,1))))) for x,y in pts];b=[bm.verts.new((x,y,z)) for x,y in pts];bm.faces.new(t);bm.faces.new(b[::-1])
        for i in range(len(pts)):j=(i+1)%len(pts);bm.faces.new((t[i],b[i],b[j],t[j]))
        me=done(bm,key,False);return me
    for i,(x,y,z,a,t) in enumerate(((-.95,-.35,.2,.15,0),(-.1,.98,.2,-1.15,0),(1.2,.15,.24,2.95,0),(.3,-1.05,.3,1.75,-.1))):
        e=bpy.data.objects.new('e',None);bpy.context.scene.collection.objects.link(e)
        for k,h,zz,m in(('wb',.06,0,tort()),('wt',.06,.25,tort())):
            o=obj(wedge(k,1.22,h,zz),m);q=o.modifiers.new('b','BEVEL');q.width=.025;q.segments=3;o.parent=e
        c=obj(wedge('wc',1.16,.17,.07),cheddar());c.parent=e
        for j in range(26):
            u=r.uniform(.1,1.08);sd=r.choice((-1,1,0));aa=sd*.5 if sd else r.uniform(-.5,.5);u=1.14 if not sd else u;o=(bean if j%3 else dice)(V((u*math.cos(aa),u*math.sin(aa),.16+r.uniform(-.04,.05))),r,*(('bbn',.085) if j%3 else ('pep',.06)));o.parent=e
        e.location=(x,y,z);e.rotation_euler=(t,.0,a)
def D_tunabean():
    bowl('#eaf6ff','#4b9be0');cloth('#a8d4f5');r=random.Random(5);mound(1.3,.3,.55,mat('lett','#9fd84a','#62b332',scale=2.5,rough=.32,coat=.3,bump=.2,bs=12,sss=.35),.08);heap(1.32,.32,.66,34,lambda p,a,i,r:spin(p,r,.44,'le' if i%3 else 'sp'),6)
    heap(1.12,.34,.86,46,lambda p,a,i,r:bean(p+V((0,0,.05)),r,'wbn',.13),2);tm=mat('tun','#f6d3b6','#dca988',scale=6,rough=.5,bump=.6,bs=20,sss=.3)
    heap(.85,.3,.98,24,lambda p,a,i,r:obj(block(f'tn{i%4}',(1,.62,.34),.3,.22,1.8,i%4),tm,p,flat(r,.5),.2*r.uniform(.8,1.25)),7)
    for x,y in((-.72,.3),(-.3,.72),(.8,.1),(.35,-.72),(-.55,-.6),(.6,.62),(.05,.1)):tomato(V((x,y,1.3-.24*(x*x+y*y))),(r.uniform(-.7,.1),r.uniform(-.4,.4),r.uniform(0,6)),.2)
def D_pnoodle():
    bowl('#fff4e0','#8a5bdc');cloth('#c9b2f2');r=random.Random(3);pool(1.3,.5,mat('psc','#d99a4e','#c07c34',rough=.2,coat=.7,sss=.3,vary=0),.03);m=mat('nood','#efb768','#dd9440',scale=2,rough=.2,coat=.8,bump=.04,sss=.35,vary=.08)
    for i in range(130):
        c=bpy.data.curves.new('n','CURVE');c.dimensions='3D';c.bevel_depth=.036;c.bevel_resolution=3;c.resolution_u=6;s=c.splines.new('NURBS');q=r.uniform(0,1)**.6*.85;t=r.uniform(0,6.3);cx,cy=q*math.cos(t),q*math.sin(t);rr0=r.uniform(.25,.62);a0=r.uniform(0,6.3);n=11;s.points.add(n-1)
        for k,pt in enumerate(s.points):
            a=a0+k*.62;x=cx+rr0*math.cos(a)*(1-.03*k);y=cy+rr0*math.sin(a)*(1-.03*k);d=math.hypot(x,y)
            if d>1.3:x*=1.3/d;y*=1.3/d;d=1.3
            pt.co=(x,y,.7+.42*(1-(d/1.4)**2)*r.uniform(.8,1.12)+.05*math.sin(k*1.7+i),1)
        s.use_endpoint_u=True;o=bpy.data.objects.new('n',c);bpy.context.scene.collection.objects.link(o);c.materials.append(m)
    heap(1.0,.38,.86,52,lambda p,a,i,r:peas(p,r,.095),4)
def D_tray():
    r=random.Random(7);m=mat('trm','#9aa6b4','#8794a3',scale=2,rough=.35,sss=0,coat=.4,bump=.05,vary=0);obj(block('trb',(1.95,1.45,.05),.1,0,cuts=2),m,(0,0,.06))
    for x,y,a,b in((0,1.45,1.97,.06),(0,-1.45,1.97,.06),(1.95,0,.06,1.47),(-1.95,0,.06,1.47)):obj(block(f'tr{x}{y}',(a,b,.16),.05,0,cuts=1),m,(x,y,.17))
    L=[];i=0
    while len(L)<34 and i<4000:
        i+=1;x,y=r.uniform(-1.62,1.62),r.uniform(-1.12,1.12)
        if all((x-a)**2+(y-b)**2>.135 for a,b in L):L.append((x,y))
    for i,(x,y) in enumerate(L):
        if i%3==0:broc(V((x,y,.36)),(r.uniform(-.6,.4),r.uniform(-.5,.5),r.uniform(0,6)),.33,i)
        elif i%3==1:obj(coin('carc',1,.3,.1,.03),radial('carc',[(0,'#ffb347'),(.35,'#ff9a2a'),(.5,'#ff8412'),(1,'#d8600a')],wob=.08),V((x,y,.2)),flat(r,.4),.23)
        else:strip(V((x,y,.2)),flat(r,.3),.33)
    for i in range(95):bean(V((r.uniform(-1.75,1.75),r.uniform(-1.25,1.25),.2)),r,'chk',.1)
def D_stuffed():
    plate('#fff4e0','#5fae5a');cloth('#bfe6a8');pm=mat('pep','#ef3f2a','#d42a1c',rough=.18,coat=.8,bump=.05,sss=.3);gm=mat('stmg','#7fae3c','#4f8428',rough=.5,bump=.2)
    for n,(x,y,a) in enumerate(((-.72,.42,.5),(.62,.62,-.35),(-.5,-.72,-.2),(.8,-.45,.6))):
        r=random.Random(n);e=bpy.data.objects.new('e',None);bpy.context.scene.collection.objects.link(e)
        if 'ppb' not in MESH:
            me=lathe('ppb',[(0,-.62),(.4,-.6),(.75,-.45),(.95,-.12),(1,.12),(.95,.14),(.88,.1),(.8,-.05),(0,-.1)],60);bm=bmesh.new();bm.from_mesh(me)
            for v in bm.verts:t=math.atan2(v.co.y,v.co.x);k=1+.07*math.cos(3*t);v.co.x*=k*1.12;v.co.y*=k*.86
            bm.to_mesh(me);bm.free()
        o=obj(MESH['ppb'],pm);o.parent=e;st=obj(block('pst',(.22,.07,.07),.4,.1),gm,(1.2,0,.02),(0,-.3,0));st.parent=e
        def f(p,aa,i,r):
            p=V((p.x*1.08,p.y*.82,p.z));o=bean(p,r,'bbn',.13) if i%9==0 else dice(p,r,'pep',.08) if i%13==0 else grain(p,r,'quin' if i%2 else 'rice',.075);o.parent=e
        heap(.88,.22,.03,260,f,n)
        def g(p,aa,i,r):
            o=obj(blob(f'mc{i%3}',(1,.5,.2),.35,1.6,i%3,4),cheddar(),V((p.x*1.05,p.y*.8,p.z+.05)),flat(r,.3),.2*r.uniform(.7,1.3));o.parent=e
        heap(.72,.2,.08,13,g,n+9);e.location=(x,y,.5);e.rotation_euler=(.04,.02,a);e.scale=(.62,.62,.62)
def D_minestrone():
    bowl('#fff4e0','#e2574c');cloth('#a8dcc4');pool(1.42,.74,mat('mins','#e0512a','#c23c1c',scale=4,rough=.15,coat=.85,bump=.12,bs=8,sss=.25,vary=0),.018,5);r=random.Random(8);L=[];i=0
    while len(L)<54 and i<5000:
        i+=1;t,q=r.uniform(0,6.3),1.26*math.sqrt(r.random());x,y=q*math.cos(t),q*math.sin(t)
        if all((x-a)**2+(y-b)**2>.038 for a,b in L):L.append((x,y))
    zm=radial('zuc',[(0,'#f6f3cc'),(.5,'#e6efaa'),(.85,'#cfe38a'),(.93,'#5f9a35'),(1,'#3a7a2a')],wob=.04);pa=mat('mac','#ffe6a8','#f2c874',rough=.3,coat=.4,bump=.03,sss=.4)
    tb=lathe('tube',[(.6,-1),(1,-1),(1,1),(.6,1),(.6,-1)],24)
    for i,(x,y) in enumerate(L):
        p=V((x,y,.785+.05*(1-(x*x+y*y)/1.6)));k=i%5
        if k==0:obj(coin('zuc',1,.3,.08,.02),zm,p,flat(r,.45),.19)
        elif k==1:dice(p,r,'carrot',.105)
        elif k==2:bean(p,r,'kbn',.125)
        else:obj(tb,pa,p,(pi/2+r.uniform(-.3,.3),r.uniform(-.3,.3),r.uniform(0,6)),(.075,.075,.13))
    for x,y in((-.1,.15),(.14,.05),(.02,-.12)):spin(V((x,y,.9)),r,.2,'le')
def D_hummusplate():
    plate('#fff4e0','#f6c945');cloth('#ffe9a3');r=random.Random(2);gl=glaze('glb2','#4b9be0');P=[(0,.0),(.42,0),(.6,.1),(.72,.34),(.74,.42),(.7,.44),(.66,.4),(.56,.2),(0,.14)];obj(lathe('dip',P,90),gl,(-.1,.22,.12));h=mat('hum','#f3dca8','#e3c07c',scale=5,rough=.5,coat=.15,bump=.3,bs=16,sss=.3,vary=0);o=mound(.65,.1,.36,h,.03,6,4,'humm');o.location=(-.1,.22,.12)
    for i in range(3):
        t=i*2.1;bean(V((-.1+.16*math.cos(t),.22+.16*math.sin(t),.62)),r,'chk',.1)
    cm=mat('stick','#ff9326','#f27208',scale=3,rough=.35,coat=.35,bump=.12,sss=.35)
    for i in range(9):obj(block('stk',(.52,.075,.075),.25,.03),cm,V((.95+.05*(i%3),.42-.13*i+.18*(i//5),.3+.1*(i%2))),(0,.03*(i%3),-.15+.05*(i%4)))
    for i in range(8):strip(V((-1.12+.05*(i%2),-.5+.17*i-.1*(i//5),.3+.07*(i%3))),(.1*(i%3),0,.2+.08*(i%4)),.42)
    for i in range(7):cuke(V((-.72+.24*i,-.78-.1*math.sin(i*.6)+.02*i,.32+.02*i)),(.55,-.15,.1),.29)
    for x,y in((-.55,1.12),(-.2,1.22),(.16,1.2),(.5,1.05),(-.02,1.02)):tomato(V((x,y,.36)),(r.uniform(-.4,.1),r.uniform(-.3,.3),r.uniform(0,6)),.2)
def pbm():return mat('pbm','#d3903f','#b06f28',scale=3,rough=.25,sss=.25,coat=.65,bump=.12,bs=7,vary=.05)
def nutp(p,r,s=.14):return obj(blob(f'wn{r.randrange(3)}',(1,.75,.6),.42,2.6,r.randrange(3)),mat('wnut','#b9793c','#7d4a20',scale=5,rough=.6,coat=.1,bump=.5,bs=20),p,rr(r),s)
def D_bites():
    plate('#fff4e0','#f2b21f');cloth('#ffe08a');r=random.Random(5);P=[(0,0)]+[(.86*math.cos(i*pi/3+.3),.86*math.sin(i*pi/3+.3)) for i in range(6)]
    for i,(x,y) in enumerate(P):
        banana(V((x,y,.3)),(0,0,i*1.3),.4);obj(blob(f'dol{i%3}',(1,1,.5),.14,1.8,i%3,4,2),pbm(),(x,y,.47),(0,0,i),.29);obj(blob('dolt',(1,1,.9),.1,2,4),pbm(),(x+.03,y-.02,.62),(0,0,i),.13)
        for _ in range(26):q=r.uniform(0,.26);a=r.uniform(0,6.3);grain(V((x+q*math.cos(a),y+q*math.sin(a),.68-q*q*2.2)),r,'chia',.036)
def D_parfait():
    bowl('#eaf6ff','#7a5bd0');cloth('#c9b2f2');pool(1.42,.76,mat('yog','#fffdf8','#fff6ea',scale=2,rough=.3,coat=.4,bump=.2,bs=4,sss=.2,vary=0),.06,2.2);r=random.Random(3)
    for i in range(210):
        x=-.55+r.gauss(0,.3);y=.1+r.gauss(0,.5)
        if x*x+y*y<1.5:grain(V((x,y,.84+.1*r.random())),r,'oat',.085)
    for i in range(16):
        x=-.55+r.gauss(0,.24);y=.1+r.gauss(0,.42);x*x+y*y<1.2 and nutp(V((x,y,.93)),r,.11)
    for i,(x,y) in enumerate(((.35,.72),(.78,.42),(.42,.2),(.95,-.05),(.55,-.3),(.12,-.62),(.72,-.68))):straw(V((x,y,.92)),r,(r.uniform(.1,.5),r.uniform(-.3,.3),i*1.1),.27)
    for x,y in((.1,.45),(.62,.02),(.2,-.1),(.35,-.55),(-.12,-.85),(.9,-.4),(.02,.95),(.6,.72)):blue(V((x,y,.92)),r,.135)
def kiwi(p,rot,s=.32):
    o=obj(coin('kiw',1,.24,.06,.02,1),radial('kiw',[(0,'#f6f3cf'),(.2,'#eaf0b0'),(.32,'#9fd14a'),(.8,'#7dbb2f'),(.95,'#8fca45'),(1,'#7a5a30')],wob=.04,coat=.6,sss=.4),p,rot,s)
    for i in range(20):
        t=i/20*2*pi;q=.4+.06*(i%2);j=obj(blob('gchiak',(.45,1,.4),0,1,1,2),mat('kseed','#26221f','#15120f',rough=.3),(math.cos(t)*q,math.sin(t)*q,.125),(0,0,t+pi/2),.07);j.parent=o
def orng(p,rot,s=.36):
    o=obj(coin('org',1,.26,.07,.01),radial('org',[(0,'#ffe2a8'),(.1,'#ffb03a'),(.8,'#ff9a1f'),(.86,'#fff0cf'),(.93,'#ffc05a'),(1,'#ff8a12')],wob=.02,coat=.7,sss=.45),p,rot,s)
    for i in range(9):
        t=i/9*2*pi;j=obj(block('orl',(1,.05,.05),.3,.02),mat('orl','#ffe9bd','#ffdf9f',rough=.4),(math.cos(t)*.42,math.sin(t)*.42,.125),(0,0,t),.42);j.parent=o
def D_fruitsalad():
    bowl('#fff4e0','#ff8a3c');cloth('#ffc98f');r=random.Random(9);mound(1.3,.28,.5,mat('frb','#ffb35a','#f0803a',rough=.3,coat=.5))
    K=[(.35,-1.05),(-.95,-.62),(-.62,.42),(.5,.62),(.1,-.08),(.88,-.3),(-.35,-.72)];O=[(-.25,-1.12),(1.12,.1),(-.08,.62),(-.95,-.12),(.42,-.62)]
    for x,y in O:orng(V((x,y,.93)),(r.uniform(-.35,.45),r.uniform(-.35,.35),r.uniform(0,6)),.38)
    for x,y in K:kiwi(V((x,y,.97)),(r.uniform(-.3,.45),r.uniform(-.35,.35),r.uniform(0,6)),.32)
    for x,y in((.9,.22),(-.42,.02),(.5,.16),(-.7,-.45),(.05,-1.0),(-.45,.9),(.85,-.92),(-.62,-1.0),(1.15,-.45)):straw(V((x,y,1.02)),r,(r.uniform(.1,.5),r.uniform(-.3,.3),r.uniform(0,6)),.28)
    g=mat('grp','#8c3f9c','#5e2474',scale=2,rough=.2,coat=.7,bump=.04,sss=.35)
    for x,y in((-.22,.3),(.28,.3),(.72,.0),(-.05,-.42),(.78,-.62),(-.98,.25),(.2,.95),(-.62,-.12),(.15,-.72),(.08,-1.2),(.62,-1.1),(-.88,-.95),(-1.2,-.35)):obj(blob('grp',(1,1,1.2),.03,1,2,4),g,(x,y,1.02),rr(r),.17)
def D_apples():
    bowl('#fff4e0','#c98a45');cloth('#f3d3a8');r=random.Random(6);mound(1.25,.2,.5,glaze('car','#c97a2a','#a85a18'))
    fl=mat('apf','#f6cf82','#e0a04c',scale=3,rough=.28,coat=.7,bump=.12,bs=8,sss=.4);sk=mat('apsk','#d23a24','#a82418',scale=3,rough=.2,coat=.8,bump=.03)
    def w(p,a,i,q):
        o=obj(block(f'apw{i%3}',(1,.5,.42),.4,.1,1.4,i%3,6),fl,p,(q.uniform(-.35,.35),q.uniform(-.3,.3),q.uniform(0,6.3)),.27);k=obj(block('aps',(.92,.1,.36),.4,.06,1.4,1,6),sk,(0,.47,0),(0,0,0),1);k.parent=o
    heap(1.2,.34,.66,46,w,4)
    for i in range(12):a=i*2.4;q=.45+.7*r.random();nutp(V((q*math.cos(a),q*math.sin(a),1.03-.12*q)),r,.15)
    obj(blob('dolly',(1,1,.6),.12,1.6,2,5,2),mat('yog','#fffdf8','#fff6ea',scale=2,rough=.3,coat=.4,bump=.1,bs=4,sss=.2,vary=0),(.05,.05,1.1),(0,0,0),.42)
    for i in range(60):q=r.uniform(0,.3);a=r.uniform(0,6.3);grain(V((.05+q*math.cos(a),.05+q*math.sin(a),1.35-q*q*1.4)),r,'chia',.012)
def egg9(x,y,z,R=.5,seed=1):
    r=random.Random(seed);a=R;P=[(0,.09),(a*.45,.085),(a*.78,.07),(a*.95,.035),(a,.0),(a*.9,-.02),(0,-.02)]
    obj(lathe('eggw',P,64),mat('eggw','#fffdf5','#f7efdc',scale=3,rough=.25,coat=.5,bump=.06,bs=6,sss=.4,vary=0),(x,y,z),(r.uniform(-.06,.06),r.uniform(-.06,.06),r.uniform(0,6)),(1.05,.92,1))
    obj(blob('yolk',(1,1,.55),.02,1,2,4),mat('yolk','#ffb21c','#ff9a0c',scale=2,rough=.12,coat=.9,bump=.01,sss=.5,vary=0),(x+.02,y-.02,z+.09),(0,0,0),a*.42)
def herb(R,z,n,seed=1):heap(R,.03,z,n,lambda p,a,i,r:obj(leaf('hb',1,.6,.4,.12,2,8),mat('hb','#5fb83a','#3f9226',rough=.4,sss=.4,coat=.2,bump=.1),p+V((0,0,.03)),flat(r,.6),r.uniform(.07,.12)),seed)
def D_shak():
    pan();cloth('#f7b3a6');pool(1.42,.24,mat('shs','#e2452a','#b92c18',scale=3.5,rough=.2,coat=.75,bump=.4,bs=8,sss=.25,vary=.03),.05,4);r=random.Random(4)
    heap(1.34,.05,.25,60,lambda p,a,i,r:tomato(p,rr(r),.12) if i%5==0 else dice(p,r,'onion' if i%3 else 'pep',.07),6)
    for i in range(16):a=r.uniform(0,6.3);q=r.uniform(.5,1.25);strip(V((q*math.cos(a),q*math.sin(a),.31)),(r.uniform(-.2,.2),r.uniform(-.2,.2),r.uniform(0,6)),.24)
    for i,(x,y) in enumerate(((-.55,.45),(.5,.55),(.05,-.55))):egg9(x,y,.33,.5,i)
    fe=mat('feta','#fffdf6','#f1e9d8',rough=.7,coat=0,bump=.3,sss=.3)
    for i in range(22):a=r.uniform(0,6.3);q=r.uniform(.2,1.3);obj(blob('fe',(1,.8,.7),.3,2,3,2),fe,(q*math.cos(a),q*math.sin(a),.36),rr(r),r.uniform(.05,.09))
    herb(1.3,.36,34,3)
def D_tacos():
    plate('#fff4e0','#ffc531');cloth('#ffe9a3');r=random.Random(5);cab=mat('cab','#8d3f8f','#c878b8',scale=4,rough=.35,coat=.35,bump=.15,sss=.3);av=mat('avo','#cfe07a','#8fbf45',scale=2,rough=.4,coat=.3,bump=.08,sss=.35)
    def shell():
        if 'tsh' in MESH:return MESH['tsh']
        bm=bmesh.new();n=26;m=10;G=[]
        for i in range(n+1):
            t=-1.12+2.24*i/n;w=.82*math.sqrt(max(.02,1-(t/1.3)**2));row=[]
            for j in range(m+1):x=(-1+2*j/m)*w;a=t*1.25;row.append(bm.verts.new((x,.36*math.sin(a)*(1+.2*abs(t)),.62-.62*math.cos(a)+.03*math.sin(j*1.7+i*.6))))
            G.append(row)
        for i in range(n):
            for j in range(m):bm.faces.new((G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]))
        return done(bm,'tsh')
    for k,(y,a) in enumerate(((-.82,.06),(0,-.04),(.82,.08))):
        e=bpy.data.objects.new('e',None);bpy.context.scene.collection.objects.link(e);o=obj(shell(),tort());q=o.modifiers.new('s','SOLIDIFY');q.thickness=.05;o.parent=e
        L=[]
        for i in range(46):x=r.uniform(-.62,.62);L.append(bean(V((x,r.uniform(-.15,.15),.22+r.uniform(0,.24))),r,'bbn',.085))
        for i in range(34):x=r.uniform(-.62,.62);L.append(obj(block('cb',(1,.12,.07),.3,.12,2),cab,(x,r.uniform(-.2,.2),.54+r.uniform(0,.12)),flat(r,.5),.2))
        for i in range(8):L.append(obj(block('av',(1,.8,.7),.4,.08),av,(-.56+i*.16,r.uniform(-.13,.13),.68),rr(r),.1))
        for i in range(9):L.append(dice(V((r.uniform(-.55,.55),r.uniform(-.16,.16),.7)),r,'pep',.06))
        for i in range(8):L.append(obj(block('ch',(1,.25,.2),.3,.05),cheddar(),(r.uniform(-.55,.55),r.uniform(-.14,.14),.72),rr(r),.1))
        for o in L:o.parent=e
        e.location=(0,y,.13);e.rotation_euler=(.0,0,a);e.scale=(1.18,1.0,1.0)
    lime=mat('lim','#9fd84a','#6fb52e',scale=2,rough=.3,coat=.5,bump=.08,sss=.4)
    for x,y,a in((1.28,.42,.5),(1.3,-.35,2.2)):obj(block('lw',(1,.45,.5),.5,.03),lime,(x,y,.32),(.3,.1,a),.24)
def D_ricebowl():
    bowl('#4a4f5e','#ff8a5c');cloth('#a8dcc4');r=random.Random(7);mound(1.34,.24,.62,mat('ricb','#fff6e4','#f6e8cc',rough=.6,coat=0,bump=.5,bs=22,sss=0),.02);heap(1.36,.27,.63,1500,lambda p,a,i,r:grain(p,r,'rice',.075),3)
    ca=mat('crs','#ff8f2c','#ee6f14',scale=3,rough=.28,coat=.5,bump=.05,sss=.3);mu=mat('mus','#c99a68','#8d6239',scale=3,rough=.35,coat=.4,bump=.15,sss=.25);sprt=mat('bsp','#fff6df','#ecdcae',scale=2,rough=.3,coat=.4,bump=.04,sss=.45);to=mat('tofg','#e8a848','#bd7426',scale=4,rough=.35,coat=.4,bump=.2,sss=.25)
    def zone(c,n,f):
        for i in range(n):
            a=c+r.uniform(-.52,.52);q=r.uniform(.55,1.2);f(V((q*math.cos(a),q*math.sin(a),.98-.14*q*q+r.uniform(0,.1))))
    zone(.2,52,lambda p:obj(block('mt',(1,.13,.11),.3,.05),ca,p,flat(r,.3),.24))
    zone(1.46,46,lambda p:spin(p,r,.26))
    zone(2.72,20,lambda p:obj(block('ms',(1,.62,.2),.45,.1,1.6),mu,p,flat(r,.5),.2))
    zone(3.97,50,lambda p:obj(block('bs',(1,.12,.12),.45,.18,1.4),sprt,p,flat(r,.35),.26))
    zone(5.23,16,lambda p:tofu(p+V((0,0,.03)),r,.16,'gold',flat(r,.35)))
    egg9(0,0,1.06,.52,3);se=mat('ses','#fff0cc','#f0d79e',rough=.4,bump=.1,sss=.3);heap(1.1,.2,.98,70,lambda p,a,i,r:obj(blob('ses',(.6,1,.35),.03,1,1,2),se,p+V((0,0,.05)),rr(r),.028),9)
def D_tagine():
    bowl('#eaf6ff','#3f7fc4');cloth('#ffd98a');r=random.Random(8)
    pool(1.42,.72,mat('tgs','#e8792a','#c4541a',scale=3.5,rough=.2,coat=.7,bump=.3,bs=8,sss=.3,vary=.02),.03,4)
    cb=mat('cob','#f8dfa4','#e6bd70',bump=.7,bs=30,sss=0);obj(blob('cbm',(.62,1.05,.3),.05,1,2,4),cb,(-.72,0,.7))
    for i in range(3400):
        a=r.uniform(0,6.3);q=math.sqrt(r.uniform(0,1));x=q*math.cos(a);y=q*math.sin(a);o=grain(V((-.72+x*.64,y*1.08,.7+.31*math.sqrt(max(0,1-q*q))+.012)),r,'quin',.034)
    ap=mat('apr','#ff9d2e','#e8741a',scale=2,rough=.25,coat=.5,bump=.1,sss=.5);zu=mat('zuc','#d8e88a','#8fc048',scale=2,rough=.35,coat=.4,bump=.08,sss=.35)
    for i in range(74):a=r.uniform(-1.75,1.75);q=r.uniform(.05,1.22);bean(V((q*math.cos(a)+.08,q*math.sin(a),.82+r.uniform(0,.08))),r,'chk',.125)
    for i in range(15):a=r.uniform(-1.3,1.3);q=r.uniform(.2,1.15);dice(V((q*math.cos(a)+.05,q*math.sin(a),.9)),r,'carrot',.11)
    for i in range(10):a=r.uniform(-1.2,1.2);q=r.uniform(.2,1.1);obj(blob('ap',(1,.8,.4),.16,1.5,4,3),ap,(q*math.cos(a)+.05,q*math.sin(a),.93),flat(r,.5),.14)
    for i in range(11):a=r.uniform(-1.25,1.25);q=r.uniform(.2,1.1);obj(coin('zc',1,.35,.1,.03,2),zu,(q*math.cos(a)+.05,q*math.sin(a),.91),flat(r,.5),.14)
    al=mat('alm','#f6e2bd','#dcb983',scale=3,rough=.5,bump=.15,sss=.3)
    for i in range(24):a=r.uniform(0,6.3);q=r.uniform(.1,1.15);obj(blob('al',(1,.55,.13),.04,1,2,2),al,(q*math.cos(a),q*math.sin(a),1.0 if math.cos(a)>0 else .98),flat(r,.4),.1)
    herb(1.15,.98,26,5)
NEW={'shak':D_shak,'tacos':D_tacos,'ricebowl':D_ricebowl,'tagine':D_tagine,'bites':D_bites,'parfait':D_parfait,'fruitsalad':D_fruitsalad,'apples':D_apples,'eggwrap':D_eggwrap,'quesa':D_quesa,'tunabean':D_tunabean,'pnoodle':D_pnoodle,'tray':D_tray,'stuffed':D_stuffed,'minestrone':D_minestrone,'hummusplate':D_hummusplate}
D={**NEW,'salmon':D_salmon,'yog':D_yog,'bowl_s':lambda:port(1,1,.14),'bowl_m':lambda:port(1,1,.45),'bowl_l':lambda:port(1,1,1),'bowl_xl':lambda:port(1,1,1,1),'scramble':D_scramble,'oat':D_oat,'toast':D_toast,'chicken':D_chicken,'salad':D_salad,'lentil':D_lentil,'teriyaki':D_teriyaki,'curry':D_curry,'jollof':D_jollof,'bowl':D_bowl,'apple':D_apple,'chbowl':D_chbowl,'s1':S1,'s2':S2,'s3':S3,'s4':S4}
def shoot(name):
    reset();s=bpy.context.scene;ic=name.startswith('bowl_');ic or table();D[name]();s.render.film_transparent=ic;fl=name in('jollof','toast','salmon','eggwrap','quesa','tray','stuffed','hummusplate','bites','tacos') or name[0]=='s' and name[1:].isdigit()
    cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);s.collection.objects.link(co);s.camera=co;cam.lens=70;tgt=V((0,0,.3 if fl else .52));d=7.7 if name[0]!='s' or name in('salad','scramble','stuffed') else 8.5;e=.86;co.location=tgt+V((0,-math.cos(e)*d,math.sin(e)*d));co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler()
    cam.dof.use_dof=True;cam.dof.focus_distance=d-.5;cam.dof.aperture_fstop=1.1
    def area(p,sz,pw,c):
        l=bpy.data.lights.new('l','AREA');l.size=sz;l.energy=pw;l.color=lin(c)[:3];o=bpy.data.objects.new('l',l);s.collection.objects.link(o);o.location=p;o.rotation_euler=(V((0,0,.4))-V(p)).to_track_quat('-Z','Y').to_euler()
    area((-3.6,3.2,4.6),2.6,330,'#fff0d8');area((4,-3,4),4,90,'#e4f1ff')
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground');bg.inputs[0].default_value=lin('#fff6e6');bg.inputs[1].default_value=.72
    s.render.engine='CYCLES';s.cycles.samples=SM;s.cycles.use_denoising=True;s.cycles.max_bounces=6;s.render.resolution_x=W;s.render.resolution_y=W if ic else W*3//4;s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('TH','2'));s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA' if ic else 'RGB';s.render.filepath=os.path.join(OUT,name+'.png');bpy.ops.render.render(write_still=True)
for n in NAMES:shoot(n);print('DONE',n,flush=True)
