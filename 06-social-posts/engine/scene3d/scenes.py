"""Blender (bpy) scenes behind the 3-7 Jan 2027 posters. Usage: see README.md in this folder.
python scenes.py <s1..s5> <scale %> <samples>   -> $WORK/<scene>_r.png
s1 eraser on a scribbled page, s2 fold-out carousel, s3 emergency box, s4 map without your pin, s5 kiosk with a tower's shadow
"""
import bpy,sys,os,math,random
from mathutils import Vector
WORK=os.path.abspath(os.environ.get('WORK','.work'))
which,scale,samples=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; C=sc.collection
sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6
sc.render.resolution_x=1080; sc.render.resolution_y=1350; sc.render.resolution_percentage=scale
sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
def world(s,c=(1,1,1)): bg.inputs[0].default_value=(*c,1); bg.inputs[1].default_value=s
def lin(h):
    h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)
def mat(col=None,rough=.5,img=None,alpha=False,metal=0,spec=None):
    m=bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if spec is not None: b.inputs['Specular IOR Level'].default_value=spec
    if col: b.inputs['Base Color'].default_value=(*lin(col),1)
    if img:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); t.interpolation='Cubic'
        nt.links.new(t.outputs[0],b.inputs['Base Color'])
        if alpha: nt.links.new(t.outputs[1],b.inputs['Alpha'])
    return m
def add(me,name='o',m=None,loc=(0,0,0),rot=(0,0,0)):
    o=bpy.data.objects.new(name,me); C.objects.link(o); o.location=loc; o.rotation_euler=rot
    if m: me.materials.append(m)
    return o
def box(sx,sy,sz,m,loc=(0,0,0),rot=(0,0,0),bev=.05,seg=4):
    x,y,z=sx/2,sy/2,sz/2
    v=[(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    me=bpy.data.meshes.new('b'); me.from_pydata(v,[],f); me.update()
    o=add(me,'box',m,loc,rot)
    if bev:
        d=o.modifiers.new('b','BEVEL'); d.width=bev; d.segments=seg
        for p in me.polygons: p.use_smooth=True
    return o
def quad(pts,m,uv=((0,0),(1,0),(1,1),(0,1)),name='q'):
    me=bpy.data.meshes.new('q'); me.from_pydata(pts,[],[(0,1,2,3)]); l=me.uv_layers.new()
    for i,u in enumerate(uv): l.data[i].uv=u
    me.update(); return add(me,name,m)
def shape(polys,ext,bev,m,loc=(0,0,0),rot=(0,0,0),res=4):
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=ext; cu.bevel_depth=bev; cu.bevel_resolution=res
    for p in polys:
        s=cu.splines.new('POLY'); s.points.add(len(p)-1)
        for i,(x,y) in enumerate(p): s.points[i].co=(x,y,0,1)
        s.use_cyclic_u=True
    return add(cu,'s',m,loc,rot)
def rr(w,h,r,n=10,tail=None):
    p=[]
    for cx,cy,a in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):
            t=math.radians(a+90*i/n); p.append((cx+r*math.cos(t),cy+r*math.sin(t)))
        if a==180 and tail: p+=tail
    return p
def circ(r,cx=0,cy=0,n=48): return [(cx+r*math.cos(2*math.pi*i/n),cy+r*math.sin(2*math.pi*i/n)) for i in range(n)]
def area(loc,tgt,size,power,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=power; l.color=col; o=add(l,'a',None,loc)
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def sun(d,power,ang):
    l=bpy.data.lights.new('s','SUN'); l.energy=power; l.angle=math.radians(ang); o=add(l,'s'); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); return o
def cam(loc,tgt,lens=50,ortho=None,sx=0,sy=0,up='Y'):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=30; c.shift_x=sx; c.shift_y=sy
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    o=add(c,'cam',None,loc); o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z',up).to_euler(); sc.camera=o
G,K,W='#00bf63','#0a0a0a','#ffffff'
def pinshape(r=1,hole=.42,tip=2.1):
    # teardrop: circle top, tangents to tip at (0,-tip)
    a=math.asin(r/tip); p=[]
    n=40; s=-a; e=math.pi+a
    for i in range(n+1):
        t=s+(e-s)*i/n; p.append((r*math.cos(t),r*math.sin(t)))
    p.append((-.05,-tip+.03)); p.append((.05,-tip+.03))
    return [p,circ(r*hole)]

if which=='s1':
    world(.55); 
    quad([(-5.4,-6.75,0),(5.4,-6.75,0),(5.4,6.75,0),(-5.4,6.75,0)],mat(img=WORK+'/s1.png',rough=.9,spec=0))
    quad([(-30,-30,-.02),(30,-30,-.02),(30,30,-.02),(-30,30,-.02)],mat('#1a2180',.9,spec=0))
    h=15; cam((0,0,h),(0,0,0),lens=30*h/13.5)
    e=bpy.data.objects.new('E',None); C.objects.link(e)
    body=box(2.1,5.0,1.25,mat('#fbfbfb',.75),bev=.28,seg=8)
    sl=box(2.16,3.1,1.31,mat(G,.45),(0,.55,0),bev=.26,seg=8)
    x=quad([(-.72,-.17,.657),(.72,-.17,.657),(.72,1.27,.657),(-.72,1.27,.657)],mat(img=WORK+'/x.png',alpha=True,rough=.45))
    st1=box(2.17,.16,1.32,mat(K,.5),(0,-.86,0),bev=.05); st2=box(2.17,.16,1.32,mat(K,.5),(0,1.96,0),bev=.05)
    for o in(body,sl,x,st1,st2): o.parent=e
    e.location=(-3.55,-.05,1.12); e.rotation_euler=(math.radians(0),math.radians(24),math.radians(-7))
    r=random.Random(5)
    cm=[mat('#ffffff',.9),mat('#cfd3ee',.9),mat(G,.8)]
    for i in range(70):
        x=-2.6+abs(r.gauss(0,1.0)); y=r.choice([r.uniform(-2.6,-1.9),r.uniform(1.8,2.6),r.gauss(-2.2,.3)]) if r.random()<.8 else r.uniform(-2,2)
        s=r.uniform(.04,.11)
        o=box(s*r.uniform(1.5,3.2),s,s*.8,r.choice(cm[:2]+cm),(x,y,.05),(r.uniform(-.3,.3),r.uniform(-.3,.3),r.uniform(0,6)),bev=s*.35,seg=2)
    area((-7,7,9),(0,0,0),3,1500); area((8,2,12),(0,0,0),8,420)

if which=='s2':
    world(.75)
    quad([(-900,-60,0),(900,-60,0),(900,2500,0),(-900,2500,0)],mat('#dcdedd',.95))
    n=6; tex=mat(img=WORK+'/s2.png',rough=.55); pw,ph=1.86,2.33
    pts=[]; d=Vector((-1,-.72)).normalized(); perp=Vector((-d.y,d.x))
    half=pw*math.cos(math.radians(23)); off=pw*math.sin(math.radians(23))
    base=Vector((4.2,3.6))
    for i in range(n+1):
        q=base+d*half*i+perp*(off/2 if i%2 else -off/2); pts.append(q)
    me=bpy.data.meshes.new('acc'); v=[];f=[]
    for q in pts: v+=[(q.x,q.y,0.01),(q.x,q.y,ph)]
    for i in range(n): f.append((2*(i+1),2*i,2*i+1,2*(i+1)+1))
    me.from_pydata(v,[],f); l=me.uv_layers.new()
    for i in range(n):
        u0=(n-1-i)/n; u1=u0+1/n
        for k,uv in enumerate(((u0,0),(u1,0),(u1,1),(u0,1))): l.data[i*4+k].uv=uv
    me.update(); o=add(me,'acc',tex); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.03
    sc.cycles.diffuse_bounces=1
    cam((-.5,-14.5,10.5),(-.38,0,2.6),lens=38.5,sy=.085)
    world(1.0); sun((.55,.5,-.75),1.35,3)

if which=='s3':
    world(.62)
    red=mat('#121212',.8,spec=0); quad([(-30,0,-30),(30,0,-30),(30,0,30),(-30,0,30)],red)
    wh=mat('#f7f7f7',.35)
    BW,BH,D,T=6.5,8.7,1.1,.42
    for s in(-1,1):
        box(T,D,BH,wh,(s*(BW-T)/2,-D/2,0),bev=.07); box(BW-2*T+.1,D-.03,T,wh,(0,-D/2,s*(BH-T)/2),bev=.05)
    box(BW-.2,.06,BH-.2,mat('#eef0f0',.8),(0,-.04,0),bev=0)
    for z in(2.6,-2.6): 
        box(.16,.2,.9,mat('#c8c8c8',.25,metal=1),(-BW/2-.02,-D+.02,z),bev=.04)
    # lock
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.13,depth=.12,location=(BW/2-.21,-D-.04,0),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(mat('#c8c8c8',.25,metal=1))
    tw,th=5.35,7.58
    t=quad([(-tw/2,-D+.3,-th/2),(tw/2,-D+.3,-th/2),(tw/2,-D+.3,th/2),(-tw/2,-D+.3,th/2)],mat(img=WORK+'/s3.png',alpha=True,rough=.6))
    # bubble
    bw,bh=5.0,2.75
    shape([rr(bw,bh,.62,tail=[(-1.35,-bh/2),(-1.75,-bh/2-.62),(-.55,-bh/2)])],.16,.09,mat(G,.3),(0,-.42,-.12),(math.pi/2,0,0))
    quad([(-2.25,-.69,-.12-1.425),(2.25,-.69,-.12-1.425),(2.25,-.69,-.12+1.425),(-2.25,-.69,-.12+1.425)],mat(img=WORK+'/s3b.png',alpha=True,rough=.6))
    # glass
    gm=bpy.data.materials.new('g'); gm.use_nodes=True; nt=gm.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); mx=nt.nodes.new('ShaderNodeMixShader'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); gl=nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.02
    fr=nt.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.12
    nt.links.new(fr.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(gl.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
    a,b=BW/2-T,BH/2-T; quad([(-a,-D+.12,-b),(a,-D+.12,-b),(a,-D+.12,b),(-a,-D+.12,b)],gm).visible_shadow=False
    gm.node_tree.nodes
    sk=bpy.data.materials.new('k'); sk.use_nodes=True; n2=sk.node_tree; n2.nodes.clear(); o2=n2.nodes.new('ShaderNodeOutputMaterial'); m2=n2.nodes.new('ShaderNodeMixShader'); m2.inputs[0].default_value=.13; t2=n2.nodes.new('ShaderNodeBsdfTransparent'); e2=n2.nodes.new('ShaderNodeEmission'); n2.links.new(t2.outputs[0],m2.inputs[1]); n2.links.new(e2.outputs[0],m2.inputs[2]); n2.links.new(m2.outputs[0],o2.inputs[0])
    for x0,wd in((-.9,.7),(.1,.25)):
        q=quad([(x0-1.6,-D+.1,.9),(x0-1.6+wd,-D+.1,.9),(x0+1.45+wd,-D+.1,b),(x0+1.45,-D+.1,b)],sk); q.visible_shadow=False
    # hammer
    yel=mat('#ff1f1f',.4); blk=mat(K,.4); st=mat('#d8d8d8',.22,metal=1)
    hx=4.35
    box(.2,.5,.2,st,(hx,-.25,2.35),bev=.04)
    H=bpy.data.objects.new('H',None); C.objects.link(H)
    parts=[box(.3,.3,2.9,yel,(0,0,-1.45),bev=.12,seg=6),box(.36,.36,1.2,blk,(0,0,-2.45),bev=.14,seg=6),box(1.35,.52,.52,st,(0,0,0.1),bev=.08,seg=5)]
    for p in parts:p.parent=H
    H.location=(hx,-.55,2.2); H.rotation_euler=(0,math.radians(7),0)
    cam((.0,-24,.35),(.38,0,.35),lens=51,up='Y',sy=-.035)
    area((-5,-14,8),(0,0,0),2.5,1500); area((9,-10,2),(0,0,0),6,250)

if which=='s4':
    world(.72)
    quad([(-60,-60,-3),(60,-60,-3),(60,60,-3),(-60,60,-3)],mat('#00bf63',.9))
    r=random.Random(4); wh=mat('#ffffff',.7); blk=mat(K,.35); g2=mat('#00a556',.9); lt=mat('#c9f2dc',.8); lot=mat('#7fe0b1',.9)
    step=3.0; S0=9.9
    box(S0,S0,.7,mat('#ffffff',.6),(0,0,-.35),bev=.18,seg=6)
    P=pinshape(.54,.42,1.32)
    rotp=(math.radians(66),0,math.radians(-45))
    H={(-1,1):1.5,(0,1):2.2,(1,1):2.7,(1,0):2.1,(1,-1):1.3,(-1,0):.8,(0,-1):.75}
    for i in(-1,0,1):
        for j in(-1,0,1):
            x,y=i*step,j*step
            box(2.4,2.4,.12,lot if (i,j)!=(0,0) else mat('#ffffff',.8),(x,y,.05),bev=.05)
            if (i,j)==(0,0): continue
            if (i,j) in((-1,-1),(1,1)):
                for q in range(7 if i<0 else 3):
                    rd=r.uniform(.28,.45)
                    bpy.ops.mesh.primitive_uv_sphere_add(radius=rd,location=(x+r.uniform(-.75,.75),y+r.uniform(-.75,.75),rd*.9)); bpy.context.object.data.materials.append(g2); bpy.ops.object.shade_smooth()
                continue
            hh=H[(i,j)]
            box(.95,1.9,hh,wh,(x-.5,y,hh/2+.1),bev=.07); h2=hh*r.uniform(.6,.85); box(.9,1.9,h2,lt,(x+.48,y,h2/2+.1),bev=.07)
            shape(P,.13,.07,blk,(x,y,hh+1.5),rotp)
    y1=mat('#ffd400',.5); bw=mat('#ffffff',.6)
    box(1.95,1.95,1.45,y1,(0,0,.8),bev=.07)
    box(1.3,.06,.9,blk,(0,-.98,.6),bev=.02); box(.06,1.3,.9,blk,(-.98,0,.6),bev=.02)
    for a in range(6):
        box(.33,.62,.08,blk if a%2 else bw,(-.82+.33*a,-1.24,1.28),(math.radians(26),0,0),bev=.02)
        box(.62,.33,.08,blk if a%2 else bw,(-1.24,-.82+.33*a,1.28),(0,math.radians(-26),0),bev=.02)
    from math import hypot
    pts=P[0]+[P[0][0]]; L=[0]
    for a,b in zip(pts,pts[1:]): L.append(L[-1]+hypot(b[0]-a[0],b[1]-a[1]))
    tot=L[-1]; N=15
    def at(d):
        d%=tot
        for q in range(len(L)-1):
            if L[q+1]>=d:
                t=(d-L[q])/((L[q+1]-L[q]) or 1); return (pts[q][0]+(pts[q+1][0]-pts[q][0])*t,pts[q][1]+(pts[q+1][1]-pts[q][1])*t)
    S=2.3
    cu=bpy.data.curves.new('d','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.11; cu.use_fill_caps=True
    for q in range(N):
        s_=cu.splines.new('POLY'); s_.points.add(5)
        for z in range(6):
            X,Y=at((q+.58*z/5)*tot/N); s_.points[z].co=(X*S,Y*S,0,1)
    add(cu,'d',mat('#ffd400',.5),(.8,.8,2.05+1.32*S*.914),rotp)
    cam((-20,-20,19),(0,0,0),ortho=19.4,sy=.128,sx=0)
    sun((.75,-.12,-.8),1.35,4)

if which=='s5':
    world(.62)
    pm=mat('#d3d6d5',.95)
    # cyc
    prof=[(-40,0)]+[(6-2+2*math.sin(math.radians(a)),2-2*math.cos(math.radians(a))) for a in range(0,91,6)]+[(6,60)]
    v=[];f=[]
    for y,z in prof: v+=[(-60,y,z),(60,y,z)]
    for i in range(len(prof)-1): f.append((2*i,2*i+1,2*i+3,2*i+2))
    me=bpy.data.meshes.new('cyc'); me.from_pydata(v,[],f); me.update()
    for p in me.polygons:p.use_smooth=True
    add(me,'cyc',pm)
    wh=mat('#ffffff',.55); blk=mat(K,.45); gr=mat(G,.5); ye=mat('#ffd400',.5)
    kx=-1.9; ky=1.2
    e=bpy.data.objects.new('E',None); C.objects.link(e); e.location=(kx,ky,0); e.rotation_euler=(0,0,math.radians(14)); e.scale=(1.12,)*3
    A=[]
    A.append(box(2.6,1.7,1.05,gr,(0,0,.525),bev=.05)); A.append(box(2.8,2.0,.12,wh,(0,-.06,1.1),bev=.03))
    for sx in(-1.2,1.2):
        for sy in(-.75,.75): A.append(box(.13,.13,1.5,wh,(sx,sy,1.85),bev=.02))
    A.append(box(2.5,.08,1.5,blk,(0,.78,1.85),bev=.01)); A.append(box(2.8,1.9,.14,blk,(0,0,2.65),bev=.03))
    for i in range(8): A.append(box(.35,.95,.07,gr if i%2 else wh,(-1.225+.35*i,-1.28,2.42),(math.radians(28),0,0),bev=.02))
    A.append(box(2.3,.14,.62,blk,(0,-.75,3.02),bev=.03))
    A.append(quad([(-1.1,-.83,2.76),(1.1,-.83,2.76),(1.1,-.83,3.28),(-1.1,-.83,3.28)],mat(img=WORK+'/s5s.png',rough=.6)))
    r=random.Random(2)
    for i in range(5):
        h=r.uniform(.28,.5); A.append(box(.3,.3,h,[ye,wh,ye,ye,wh][i],(-.95+.47*i,-.45,1.16+h/2),(0,0,r.uniform(-.3,.3)),bev=.04))
    for i in range(6):
        h=r.uniform(.3,.5); A.append(box(.28,.2,h,[wh,ye,wh,wh,ye,wh][i],(-.95+.38*i,.6,1.75+h/2),bev=.03))
    A.append(box(2.3,.3,.05,wh,(0,.6,1.72),bev=0))
    for o in A:o.parent=e
    # skyscraper shadow caster (shadow rays only)
    def rect(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    out=[(-2.0,-1),(2.0,-1),(2.0,6.6),(1.45,6.6),(1.45,8.3),(.8,8.3),(.8,9.3),(.09,9.3),(.09,11),(-.09,11),(-.09,9.3),(-.8,9.3),(-.8,8.3),(-1.45,8.3),(-1.45,6.6),(-2.0,6.6)]
    wins=[rect(-1.62+.68*c,2.9+.62*q,-1.62+.68*c+.4,2.9+.62*q+.32) for c in range(5) for q in range(6)]+[rect(-1.05+.56*c+.12,6.95+.5*q,-1.05+.56*c+.44,6.95+.5*q+.26) for c in range(4) for q in range(3) if q<3 and c<4 and 6.95+.5*q+.26<8.25]
    o=shape([out]+wins,.02,0,blk,(-2.35,4.4,0),(math.pi/2,0,0))
    for a in('visible_camera','visible_diffuse','visible_glossy','visible_transmission'): setattr(o,a,False)
    sun((.12,1,-.30),2.7,1.2)
    cam((.25,-17,4.6),(.25,0,4.6),lens=42.5)
sc.render.image_settings.file_format='PNG'; sc.render.filepath=f'{WORK}/{which}_r.png'
bpy.ops.render.render(write_still=True)
