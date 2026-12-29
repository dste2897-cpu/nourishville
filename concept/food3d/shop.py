"""The Nourish Shop's pictures, built in 3D in the same soft, sunny style as the town. python shop.py OUT_DIR WIDTH SAMPLES name ..."""
import sys,os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'food.py')).read()
exec(src[:src.index('for n in NAMES:shoot(n)')])
_l=lin
def lin(h):
    h=h.lstrip('#');return _l(''.join(x*2 for x in h) if len(h)==3 else h)
def P(n,c,c2=None,rough=.42,coat=.25,sss=.12,bump=0,**k):return mat(n,c,c2 or c,scale=3,rough=rough,coat=coat,sss=sss,bump=bump,vary=0,**k)
def box(m,loc,s,bev=.14,rot=(0,0,0)):
    k='bx%.3f_%.3f_%.3f_%.2f'%(*s,bev);bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.scale=s;bpy.ops.object.transform_apply(scale=True)
    b=o.modifiers.new('b','BEVEL');b.width=min(s)*bev*2;b.segments=5;o.data.materials.append(m);o.location=loc;o.rotation_euler=rot
    for f in o.data.polygons:f.use_smooth=True
    return o
def cyl(m,loc,r,h,rot=(0,0,0),r2=None,bev=.04):
    bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=r,radius2=r if r2 is None else r2,depth=h);o=bpy.context.object;b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4;o.data.materials.append(m);o.location=loc;o.rotation_euler=rot
    for f in o.data.polygons:f.use_smooth=True
    return o
def ball(m,loc,s,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24);o=bpy.context.object;o.data.materials.append(m);o.location=loc;o.scale=s if hasattr(s,'__len__') else (s,)*3;o.rotation_euler=rot
    for f in o.data.polygons:f.use_smooth=True
    return o
def ring(m,loc,R,r,rot=(0,0,0),s=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=80,minor_segments=24);o=bpy.context.object;o.data.materials.append(m);o.location=loc;o.rotation_euler=rot;o.scale=s
    for f in o.data.polygons:f.use_smooth=True
    return o
def tube(m,pts,r):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=8;c.use_fill_caps=True;s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
    for b,p in zip(s.bezier_points,pts):b.co=p;b.handle_left_type=b.handle_right_type='AUTO'
    o=bpy.data.objects.new('t',c);bpy.context.scene.collection.objects.link(o);c.materials.append(m);return o
def slab(m,pts,h,loc,rot=(0,0,0),bev=.05,s=1):
    c=bpy.data.curves.new('s','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=h/2;c.bevel_depth=bev;c.bevel_resolution=5;c.resolution_u=24;q=c.splines.new('BEZIER');q.bezier_points.add(len(pts)-1);q.use_cyclic_u=True
    for b,p in zip(q.bezier_points,pts):
        b.co=(p[0],p[1],0);t='VECTOR' if len(p)>2 else 'AUTO';b.handle_left_type=b.handle_right_type=t
    o=bpy.data.objects.new('s',c);bpy.context.scene.collection.objects.link(o);c.materials.append(m);o.location=loc;o.rotation_euler=rot;o.scale=(s,s,s);return o
def glow(n,c,e):
    m,t,b=nodes(n);b.inputs['Base Color'].default_value=lin(c);b.inputs['Emission Color'].default_value=lin(c);b.inputs['Emission Strength'].default_value=e;return m
def glass(n,c,a=.3):
    m,t,b=nodes(n);b.inputs['Base Color'].default_value=lin(c);b.inputs['Roughness'].default_value=.08;b.inputs['Alpha'].default_value=a;b.inputs['Coat Weight'].default_value=.8;return m
def bush(x,y,z,R,c='#6cc24a',c2='#4a9e35',n=26,fl=None,seed=1):
    r=random.Random(seed);g=P('bu'+c,c,c2,rough=.6,coat=0,sss=.2)
    for i in range(n):
        a=r.uniform(0,6.3);e=r.uniform(-.1,1.4);p=V((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)*.85))*R*.72;ball(g,V((x,y,z))+p,R*r.uniform(.34,.46))
    for i in range(16 if fl else 0):
        a=r.uniform(3.4,6.1);e=r.uniform(.05,1.2);p=V((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)*.9))*R*1.04;q=V((x,y,z))+p;f=P('fl'+fl[i%len(fl)],fl[i%len(fl)],rough=.5)
        for k in range(5):ball(f,q+V((math.cos(k*1.257)*R*.1,-.02,math.sin(k*1.257)*R*.1)),R*.085)
        ball(P('fy','#ffd84a'),q+V((0,-R*.07,0)),R*.065)
CREAM,WOOD,GRN,TEAL,COR,YEL,PUR='#fff0d6','#b9783f','#5fb84a','#45b8a8','#ff7f66','#ffc83d','#8b62d9'
def leafpic(m,loc,s,rot=(pi/2,0,-.5)):
    slab(m,[(0,-1,1),(.62,-.1),(0,1.05,1),(-.62,-.1)],.12,loc,rot,.05,s)
def I_fountain():
    st=P('st','#f6e6cc','#ead3b0',rough=.55);wa=P('wa','#4cc3f0','#7bdcff',rough=.12,coat=.9);dr=glass('dr','#bdf0ff',.62)
    cyl(st,(0,0,.12),1.5,.24);ring(st,(0,0,.42),1.32,.17);cyl(st,(0,0,.3),1.3,.2);cyl(wa,(0,0,.43),1.24,.06)
    cyl(st,(0,0,.85),.2,1.0,r2=.15);cyl(st,(0,0,1.28),.3,.22,r2=.72);ring(st,(0,0,1.4),.72,.09);cyl(wa,(0,0,1.4),.68,.05)
    cyl(st,(0,0,1.72),.11,.6);ball(P('or',TEAL),(0,0,2.1),.17)
    for i in range(12):a=i/12*2*pi;tube(dr,[(math.cos(a)*.7,math.sin(a)*.7,1.42),(math.cos(a)*.86,math.sin(a)*.86,1.3),(math.cos(a)*.95,math.sin(a)*.95,.48)],.045)
    for i in range(7):a=i/7*2*pi;tube(dr,[(0,0,2.22),(math.cos(a)*.24,math.sin(a)*.24,2.42),(math.cos(a)*.45,math.sin(a)*.45,1.44)],.035)
    for i in range(14):a=i/14*2*pi+.2;ball(P('p%d'%(i%3),['#ff9ec4','#fff','#ffd84a'][i%3]),(math.cos(a)*1.62,math.sin(a)*1.62,.1),.11)
def I_greenhouse():
    w=P('gw','#fffaf0');g=glass('gg','#b9f0e6',.42);b=P('gb',COR,rough=.5);s=P('gs','#f3dfc0')
    box(s,(0,0,.1),(2.7,2.1,.2));box(b,(0,0,.36),(2.4,1.8,.36))
    box(g,(0,0,1.0),(2.3,1.7,1.0),.05)
    for x in(-1.16,-.4,.4,1.16):
        for y in(-.86,.86):box(w,(x,y,1.0),(.09,.09,1.02))
    for y in(-.86,.86):box(w,(0,y,1.52),(2.45,.12,.12))
    for x in(-1.16,1.16):box(w,(x,0,1.52),(.12,1.84,.12))
    for sg in(-1,1):
        box(g,(0,sg*.46,1.9),(2.36,1.2,.05),.1,(sg*-.68,0,0))
        for x in(-1.16,-.4,.4,1.16):box(w,(x,sg*.46,1.93),(.09,1.24,.09),.2,(sg*-.68,0,0))
    box(w,(0,0,2.3),(2.5,.14,.14))
    for i,(x,y) in enumerate(((-.78,.1),(0,.25),(.78,.1),(-.75,-.45),(.75,-.45))):bush(x,y,.86,.36,'#6cc24a' if i%2 else '#8bd45c','#4a9e35' if i%2 else '#5fae3f',18,['#ff8fb4','#ffd84a','#fff'] if i%2==0 else ['#ff6f5e'],i+2)
    box(P('dw','#4aa88c'),(0,-.93,.72),(.62,.1,1.1),.12);box(g,(0,-.985,.9),(.4,.04,.5),.2);ball(P('kn',YEL),(.2,-1.0,.62),.05)
    for x in(-1.3,1.3):cyl(P('pt',WOOD),(x,-1.05,.3),.18,.3,r2=.24);bush(x,-1.05,.58,.27,n=14,fl=['#ff9ec4','#fff'],seed=9+int(x))
def I_kitchen():
    c=P('kc','#7cc8b4');t=P('kt','#fff3dc');d=P('kd','#66b29e');s=P('ks','#dfe4ec',rough=.25,coat=.6);k=P('kk','#3b4254',rough=.3);y=P('ky',YEL)
    box(c,(-.78,0,.55),(1.0,.95,1.1),.05);box(c,(1.0,0,.55),(.72,.95,1.1),.05);box(s,(.18,-.02,.55),(.9,.98,1.12),.05);box(t,(0,0,1.15),(2.85,1.08,.12),.25)
    for x in(-1.02,-.54):box(d,(x,-.49,.48),(.42,.05,.72),.2);ball(y,(x+(.13 if x<-.8 else -.13),-.54,.7),.045)
    box(d,(1.0,-.49,.48),(.58,.05,.72),.2);ball(y,(.8,-.54,.7),.045);box(d,(-.78,-.49,.96),(.88,.05,.16),.3);box(d,(1.0,-.49,.96),(.58,.05,.16),.3)
    box(k,(.18,-.52,.5),(.64,.05,.5),.15);tube(s,[(-.12,-.6,.84),(.18,-.62,.84),(.48,-.6,.84)],.03)
    for i in range(4):cyl(P('kq',COR),(-.1+i*.19,-.53,1.0),.045,.06,(pi/2,0,0))
    for x in(-.03,.4):ring(k,(x,-.1,1.22),.15,.02)
    pot=P('po',COR);cyl(pot,(.4,-.02,1.42),.27,.36);cyl(pot,(.4,-.02,1.63),.29,.06);ball(y,(.4,-.02,1.71),.055)
    for sg in(-1,1):ring(pot,(.4+sg*.29,-.02,1.48),.07,.025,(0,0,0))
    wd=P('wo',WOOD,'#a3642f');box(wd,(-.85,-.05,1.24),(.62,.44,.06),.3)
    for i,(x,yy,cc) in enumerate(((-1.0,-.08,'#ff5b4a'),(-.82,.02,'#ff5b4a'),(-.7,-.12,'#ffa62e'))):ball(P('ve%d'%i,cc),(x,yy,1.36),.1)
    box(t,(0,.5,1.75),(2.85,.1,1.1),.05);box(c,(-.98,.36,2.05),(.8,.34,.55),.07);box(c,(1.02,.36,2.05),(.7,.34,.55),.07);box(d,(-.98,.18,2.05),(.66,.03,.42),.2);box(d,(1.02,.18,2.05),(.56,.03,.42),.2);cyl(s,(.18,.32,1.98),.42,.42,r2=.2)
    cyl(P('pp',COR),(1.08,.05,1.32),.13,.2,r2=.17);bush(1.08,.05,1.52,.2,n=14)
def I_bed():
    p=P('bd',PUR,'#7a50c9',rough=.75,coat=0);l=P('bl','#cdb6ff',rough=.85,coat=0);ring(p,(0,0,.3),1.08,.34,s=(1.12,.92,.9));ball(l,(0,0,.18),(1.02,.84,.22));ball(l,(0,.05,.36),(.86,.68,.14))
    w=P('bn','#fff6e2',rough=.5);h=V((-.25,-1.33,.36))
    tube(w,[h+V((-.16,0,0)),h+V((.16,0,0))],.055)
    for x in(-.19,.19):
        for z in(-.055,.055):ball(w,h+V((x,-.01,z)),.08)
    ball(P('tb',COR),(.95,-1.42,.24),.24);ring(P('ts','#fff6e2'),(.95,-1.42,.24),.236,.022,(1.1,.5,0))
    d=P('dg','#d99a5b','#c98848',rough=.7,coat=0);cr=P('dc','#fff0d6',rough=.7,coat=0);bk=P('db','#33251f',rough=.2,coat=.8);e=P('de','#a4673a',rough=.75,coat=0)
    ball(d,(.12,.14,.64),(.62,.5,.36));hd=V((-.36,-.32,.92));ball(d,hd,(.46,.42,.4));ball(cr,hd+V((0,-.31,-.1)),(.21,.18,.15));ball(bk,hd+V((0,-.48,-.02)),(.075,.05,.055))
    for sg in(-1,1):ball(e,hd+V((sg*.42,.02,-.02)),(.13,.2,.3),(0,sg*-.3,0));tube(bk,[hd+V((sg*.24,-.38,.1)),hd+V((sg*.17,-.41,.065)),hd+V((sg*.1,-.40,.1))],.017)
    for x in(-.62,-.12):ball(d,(x,-.66,.55),(.15,.22,.12));ball(cr,(x,-.8,.54),(.115,.1,.09))
    tube(d,[(.66,.2,.7),(.86,-.1,.68),(.7,-.42,.62)],.1);tube(P('co',TEAL),[hd+V((-.3,-.16,-.3)),hd+V((0,-.34,-.34)),hd+V((.32,-.12,-.3))],.05)
def I_blender():
    k=P('bk',TEAL,rough=.3,coat=.6);g=glass('jg','#e6fbff',.26);s=P('sm','#8ddb5c','#6cc540',rough=.35);w=P('bw','#fff6e2');cyl(k,(0,0,.3),.62,.6,r2=.48,bev=.09);cyl(w,(0,-.56,.3),.15,.1,(pi/2,0,0));cyl(P('bo',YEL),(0,-.62,.3),.08,.08,(pi/2,0,0));cyl(P('ba','#3b9d90'),(0,0,.66),.38,.14)
    cyl(s,(0,0,1.22),.37,.98,r2=.5);cyl(g,(0,0,1.36),.42,1.3,r2=.6);cyl(k,(0,0,2.06),.61,.15,bev=.05);cyl(w,(0,0,2.19),.2,.16,bev=.05);tube(k,[(.5,0,1.85),(.95,0,1.78),(.92,0,1.15),(.45,0,1.0)],.075)
    r=random.Random(3)
    for i in range(9):ball(P('bb','#c4f59a'),(r.uniform(-.3,.3),-.36+r.uniform(-.02,.02),r.uniform(.95,1.6)),r.uniform(.02,.05))
    st=P('sb','#ff5b5b','#ef3f4a',rough=.35)
    for x,y in((-.85,-.4),(-1.15,-.1)):cyl(st,(x,y,.24),.06,.4,r2=.23,bev=.05);bush(x,y,.46,.12,n=9,seed=4)
    ba=P('bn2','#ffd84a','#ffcf2e');tube(ba,[(.62,-.62,.12),(1.0,-.78,.14),(1.35,-.55,.24),(1.48,-.2,.42)],.13)
    for i in range(5):ball(P('bbl','#5b6fe0','#4452c4'),(-.45+i%3*.2,-.86-(i//3)*.18,.11),.11)
def I_lantern():
    k=P('lk','#3f6f66',rough=.4,coat=.4);y=glow('lg','#ffdf8a',2.2);g=glass('lgl','#fff3c4',.25);cyl(P('lb','#f3dfc0'),(0,0,.08),.55,.16);cyl(k,(0,0,.26),.24,.24,r2=.12);cyl(k,(0,0,1.2),.075,1.9)
    tube(k,[(0,0,2.0),(.12,0,2.28),(.5,0,2.32),(.62,0,2.12)],.05);x=.62;cyl(k,(x,0,2.05),.1,.16,r2=.05);cyl(k,(x,0,1.92),.33,.2,r2=.1);cyl(g,(x,0,1.58),.2,.52,r2=.28);ball(y,(x,0,1.58),(.15,.15,.2));cyl(k,(x,0,1.29),.24,.09)
    for i in range(4):a=i*pi/2+pi/4;tube(k,[(x+math.cos(a)*.2,math.sin(a)*.2,1.32),(x+math.cos(a)*.28,math.sin(a)*.28,1.86)],.022)
    tube(k,[(0,0,1.62),(-.3,0,1.72),(-.6,0,1.62)],.04)
    for a in range(3):q=a*2.09;tube(k,[(-.6,0,1.62),(-.6+math.cos(q)*.3,math.sin(q)*.3,1.12)],.014)
    cyl(P('hb',WOOD),(-.6,0,1.0),.18,.3,r2=.34);bush(-.6,0,1.22,.36,n=22,fl=['#ff8fb4','#b48cff','#fff','#ffd84a'],seed=6)
    for xx,yy in((-.45,-.42),(.42,-.36),(.05,-.55)):bush(xx,yy,.14,.18,n=10,fl=['#fff','#ff9ec4'],seed=int(xx*10)+7)
def I_outfit():
    w=P('ow','#fffdf6','#f6eedd',rough=.7,coat=0);p=P('op',PUR,rough=.6);y=P('oy',YEL);wd=P('owd',WOOD);cyl(wd,(0,0,.1),.5,.18);cyl(wd,(0,0,.4),.07,.6)
    slab(w,[(-.62,-.72,1),(.62,-.72,1),(.56,.1),(.66,.62,1),(.3,.78,1),(-.3,.78,1),(-.66,.62,1),(-.56,.1)],.42,(0,0,1.22),(pi/2,0,0),.14)
    for sg in(-1,1):tube(w,[(sg*.62,0,1.78),(sg*.92,-.06,1.42),(sg*.96,-.14,1.0)],.19);ring(p,(sg*.96,-.15,.98),.15,.07,(.1,0,0));
    slab(p,[(-.3,.02,1),(.3,.02,1),(.22,.26,1),(-.22,.26,1)],.4,(0,0,1.96),(pi/2,0,0),.06)
    for x in(-.2,.2):
        for z in(1.02,1.34,1.66):ball(p,(x,-.37,z),(.075,.05,.075))
    leafpic(P('ol',GRN),(-.42,-.37,1.56),.11)
    cyl(w,(0,0,2.38),.4,.4);r=random.Random(2);ring(p,(0,0,2.26),.4,.05)
    for i in range(9):a=i/9*2*pi;ball(w,(math.cos(a)*.36,math.sin(a)*.36,2.72),.27)
    ball(w,(0,0,2.86),(.42,.42,.3))
def I_shield():
    o=[(0,1.12,1),(.55,.92),(.98,.86,1),(.92,-.1),(0,-1.2,1),(-.92,-.1),(-.98,.86,1),(-.55,.92)];slab(P('sy',YEL,rough=.25,coat=.7),o,.3,(0,.06,1.35),(pi/2,0,0),.09,1.08);slab(P('sp',PUR,'#7a50c9',rough=.3,coat=.6),o,.3,(0,-.08,1.36),(pi/2,0,0),.09,.9)
    m=P('sl','#a8f070','#7fd850',rough=.3,coat=.5);leafpic(m,(0,-.36,1.42),.56,(pi/2,-.45,0));tube(P('sv','#fffbe6'),[(-.36,-.48,.72),(-.1,-.5,1.2),(.2,-.48,1.76)],.035)
    for x,z,q in((-1.2,2.3,.1),(1.25,2.0,.07),(1.1,.5,.08)):
        for a in(0,pi/4*2):ball(P('sk','#fff2a8'),(x,-.2,z),(q*.35,q*.35,q*1.6),(0,a,0))
IT={n[2:]:f for n,f in list(globals().items()) if n.startswith('I_')};AIM={'fountain':(1.12,8.6,.42),'greenhouse':(1.1,8.7,.36),'kitchen':(1.2,8.6,.3),'bed':(.58,7.6,.55),'blender':(1.1,7.6,.24),'lantern':(1.22,7.9,.2),'outfit':(1.55,8.2,.12),'shield':(1.35,7.4,.06)}
for n in NAMES:
    reset();s=bpy.context.scene;IT[n]();h,d,e=AIM[n];tgt=V((0,0,h));yaw=0 if n in('shield','outfit','blender','lantern') else -.42;cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);s.collection.objects.link(co);s.camera=co;cam.lens=70;co.location=tgt+V((math.sin(yaw)*math.cos(e)*d,-math.cos(yaw)*math.cos(e)*d,math.sin(e)*d));co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler()
    for p,sz,pw,c in(((-3.6,-3.6,5.6),2.4,520,'#fff0d8'),((4.5,-2,3),4,150,'#e4f1ff'),((1,4,5),3,260,'#fff6e0')):
        l=bpy.data.lights.new('l','AREA');l.size=sz;l.energy=pw;l.color=lin(c)[:3];o=bpy.data.objects.new('l',l);s.collection.objects.link(o);o.location=p;o.rotation_euler=(tgt-V(p)).to_track_quat('-Z','Y').to_euler()
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground');bg.inputs[0].default_value=lin('#fff6e6');bg.inputs[1].default_value=.7
    s.render.film_transparent=True;s.render.engine='CYCLES';s.cycles.samples=SM;s.cycles.use_denoising=True;s.cycles.max_bounces=6;s.cycles.transparent_max_bounces=16;s.render.resolution_x=W;s.render.resolution_y=W;s.view_settings.view_transform='Standard';s.view_settings.look='None';s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('TH','2'));s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.filepath=os.path.join(OUT,n+'.png');bpy.ops.render.render(write_still=True);print('DONE',n,flush=True)
