# piezas de decorado de los tres mapas: una sola textura para todas (un dibujo por mapa)
import sys,os
sys.path.insert(0,os.environ.get('LIB','.'))
from lib import *
import lib
sc=start();pi=math.pi;RES=int(sys.argv[1]) if len(sys.argv)>1 else 2048
OBJ={};CUR=None;DX=14
def obj(n):
    global CUR
    close();CUR=(n,len(PARTS))
def close():
    if not CUR:return
    k=len(OBJ);n,i=CUR
    for o in PARTS[i:]:o.matrix_world=Matrix.Translation((k*DX,0,0))@o.matrix_world
    OBJ[n]=k
iron=paint('hierro',(.05,.052,.055),.75,(.22,.21,.2));green=paint('verde',(.05,.13,.08),.7);red=paint('rojo',(.34,.035,.025),.45);blue=paint('azul',(.05,.10,.2),.55);white=paint('blanco',(.5,.5,.47),.35,(.3,.3,.3));steel=paint('acero',(.27,.28,.3),.35,(.45,.45,.45));dark=plain('negro',(.02,.02,.022),.3);wd=wood('tabla',(.13,.085,.05),(.26,.18,.11));card=cloth('carton',(.33,.23,.13))
def piedra(g):
    c=g.mix(g.step(g.noise(g.pos,5,7,.7),.3,.7),(.30,.31,.30),(.15,.155,.15));c=g.mix(g.m('MULTIPLY',g.step(g.noise(g.pos,2.2,6),.5,.62),.75),c,(.07,.095,.04));z=g.n('ShaderNodeSeparateXYZ',inp={0:g.pos}).outputs[2]
    c=g.mix(g.m('MULTIPLY',g.step(g.noise(g.scale(g.pos,(9,9,.8)),1.6,4),.52,.68),.6),c,(.04,.042,.04));return g.mix(g.m('MULTIPLY',g.step(g.edge(.015),.03,.2),.5),c,(.45,.45,.42))
ST=mk('piedra',piedra);wax=plain('cera',(.62,.55,.40),.5)
def em(n,c):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);nt.links.new(e.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]);return m
flame=em('llama',(1,.62,.16));lamp=em('luz',(1,.78,.42));glass=plain('cristal',(.035,.055,.06),.6)
COL=[(.45,.05,.04),(.55,.33,.05),(.07,.25,.13),(.07,.12,.32),(.42,.40,.33),(.30,.10,.28),(.5,.2,.04)]
def pack(i,c):
    def f(g):
        z=g.n('ShaderNodeSeparateXYZ',inp={0:g.loc}).outputs
        c1=g.mix(g.m('GREATER_THAN',g.m('FRACT',g.m('MULTIPLY',z[0],9.)),.62),c,(.55,.52,.44));c1=g.mix(g.m('MULTIPLY',g.tint,.35),c1,(.03,.03,.03));return g.mix(g.m('MULTIPLY',g.step(g.noise(g.pos,16,5),.55,.7),.6),c1,(.06,.045,.03))
    return mk('p%d'%i,f)
PK=[pack(i,c) for i,c in enumerate(COL)]
bolsa=plain('bolsa',(.022,.023,.026),.35)
def bulto(mat,s,loc,rot=0,am=.16,fr=7.):   # bolsa de basura arrugada
    from mathutils import noise
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1);o=Vector((R.uniform(0,40),R.uniform(0,40),R.uniform(0,40)))
    for v in bm.verts:
        q=v.co.normalized();d=1+am*noise.noise(q*fr*.5+o)+am*.7*abs(noise.noise(Vector((q.x*fr,q.y*fr,q.z*1.2))+o));v.co=Vector((q.x*s[0],q.y*s[1],q.z*s[2]))*d
    return finish(bm,mat,loc,(0,0,rot),smooth=True)
def ell(mat,r,loc,rot=(0,0,0),u=8,v=6):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=1)
    for w in bm.verts:w.co=Vector((w.co.x*r[0],w.co.y*r[1],w.co.z*r[2]))
    return finish(bm,mat,loc,rot,smooth=True)
def lathe(mat,prof,loc=(0,0,0),n=10,fold=0,sy=1):
    bm=bmesh.new();rg=[]
    for r,z in prof:rg.append([bm.verts.new((math.cos(a)*r*(1+fold*math.cos(a*5)),math.sin(a)*r*sy*(1+fold*math.cos(a*5)),z)) for a in[2*pi*i/n for i in range(n)]])
    for a,b in zip(rg,rg[1:]):
        for k in range(n):bm.faces.new((a[k],a[(k+1)%n],b[(k+1)%n],b[k]))
    bm.faces.new(rg[0][::-1]);bm.faces.new(rg[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return finish(bm,mat,loc,smooth=True)
# ---------------- CEMENTERIO
obj('Angel')
box(ST,(1.1,1.1,.22),(0,0,.11),bevel=.03);box(ST,(.86,.86,.75),(0,0,.6),bevel=.03);box(ST,(1,1,.12),(0,0,1.03),bevel=.03);box(ST,(.56,.03,.34),(0,-.435,.62),bevel=.012)
lathe(ST,[(.40,1.08),(.37,1.2),(.31,1.5),(.24,1.80),(.20,1.98),(.215,2.14),(.235,2.30),(.18,2.43),(.075,2.49),(.07,2.56)],n=22,fold=.13,sy=.85)
ell(ST,(.10,.115,.135),(0,-.075,2.66),(.42,0,0),u=12,v=9);ell(ST,(.145,.15,.17),(0,.01,2.685),(.42,0,0),u=12,v=8);lathe(ST,[(.15,2.44),(.165,2.52),(.13,2.62)],n=12,sy=.95)
for s in(-1,1):
    tube(ST,[(s*.20,.0,2.36),(s*.31,-.06,2.12),(s*.20,-.25,2.13),(s*.03,-.31,2.34)],.055,n=8,rc=.09);tube(ST,[(s*.31,-.05,2.12),(s*.28,-.08,1.86),(s*.22,-.2,1.95)],.05,n=6);box(ST,(.035,.06,.17),(s*.02,-.325,2.41),(-.35,s*-.12,0),bevel=.012)
    # alas plegadas: arco superior y tres filas de plumas que caen
    top=[(s*.10,.17,2.28),(s*.22,.23,2.66),(s*.42,.26,2.92),(s*.62,.25,2.90),(s*.72,.23,2.66)];tube(ST,top,.06,n=7,rc=.12)
    for fila,(n,L0,L1,yy) in enumerate(((8,1.05,1.45,.235),(7,.62,.85,.205),(6,.30,.42,.175))):
        for k in range(n):
            t=k/(n-1);x=.12+.60*t;z=2.36+.54*math.sin(pi*(.12+.62*t));L=L0+(L1-L0)*t;w=.085
            bm=bmesh.new();P=[(-w*.6,0),(-w,-L*.45),(-w*.8,-L*.85),(0,-L),(w*.8,-L*.85),(w,-L*.45),(w*.6,0)];a=[bm.verts.new((p[0],-.012,p[1])) for p in P];b_=[bm.verts.new((p[0],.012,p[1])) for p in P]
            bm.faces.new(a);bm.faces.new(b_[::-1])
            for q in range(7):bm.faces.new((a[q],b_[q],b_[(q+1)%7],a[(q+1)%7]))
            bmesh.ops.recalc_face_normals(bm,faces=bm.faces);finish(bm,ST,(s*x,yy+k*.010,z),(.05,-s*(.02+.10*t),s*.10),bevel=.006)
obj('Porton')
for s in(-1,1):
    box(ST,(.7,.7,.3),(s*2.05,0,.15),bevel=.03);box(ST,(.52,.52,2.5),(s*2.05,0,1.5),bevel=.025);box(ST,(.68,.68,.14),(s*2.05,0,2.8),bevel=.03);lathe(ST,[(.1,2.85),(.2,2.98),(.24,3.12),(.17,3.28),(.03,3.36)],(s*2.05,0,0),n=10)
    # hojas de hierro entreabiertas
    A=s*(.45 if s>0 else .95);piv=Vector((s*1.76,0,0));rot=Matrix.Rotation(A,4,'Z')
    def P(u,z):q=rot@Vector((-s*u,0,0));return(piv.x+q.x,q.y,z)
    for z in(.25,1.25,1.95):tube(iron,[P(.02,z),P(1.62,z)],.022,n=4)
    for k in range(9):
        u=.05+k*.195;h=2.15+.45*math.sin(k/8*pi/2);tube(iron,[P(u,.12),P(u,h)],.017 if 0<k<8 else .03,n=4);q=P(u,h+.08);cyl(iron,.04,.18,q,n=4,r2=.003,smooth=False)
    c=[P(.8+.28*math.cos(a),1.6+.25*math.sin(a)) for a in[2*pi*i/10 for i in range(10)]];tube(iron,c,.014,n=4,closed=True)
arc=[(-2.05+4.1*i/12,0,3.0+.75*math.sin(pi*i/12)) for i in range(13)];tube(iron,arc,.035,n=5);tube(iron,[(x*.97,0,z-.42) for x,_,z in arc],.028,n=5)
for x,_,z in arc[1:-1]:tube(iron,[(x*.985,0,z),(x*.975,0,z-.42)],.014,n=4)
box(iron,(.07,.05,.7),(0,0,4.1),bevel=.006);box(iron,(.42,.05,.07),(0,0,4.2),bevel=.006)
obj('Columna')
box(ST,(.7,.7,.18),(0,0,.09),bevel=.03);lathe(ST,[(.30,.18),(.32,.26),(.25,.34),(.24,.9),(.235,1.45)],n=14,fold=.03)
bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=9,radius1=.235,radius2=.10,depth=.34)
for v in bm.verts:
    if v.co.z>0:v.co+=Vector((R.uniform(-.09,.09),R.uniform(-.09,.09),R.uniform(-.16,.08)))
finish(bm,ST,(0,0,1.6));lathe(ST,[(.235,0),(.24,.5),(.23,.95)],(0,0,0),n=12,fold=.03);o=PARTS[-1];o.matrix_world=Matrix.Translation((.75,.15,.22))@Euler((pi/2,0,.7)).to_matrix().to_4x4()
for i in range(5):box(ST,(.16,.13,.1),(R.uniform(-.6,.9),R.uniform(-.7,.5),.045),(R.random(),R.random(),R.random()*3),bevel=.02,jit=.02)
obj('Farol')
lathe(iron,[(.17,0),(.17,.08),(.09,.16),(.06,.35),(.045,.6),(.04,2.3),(.06,2.34),(.05,2.4)],n=8);tube(iron,[(0,0,2.25),(0,-.25,2.62),(0,-.55,2.6),(0,-.58,2.5)],.022,n=5)
cyl(iron,.15,.12,(0,-.58,2.44),n=6,r2=.03,smooth=False);cyl(lamp,.085,.24,(0,-.58,2.25),n=6,r2=.1,smooth=False);cyl(iron,.11,.04,(0,-.58,2.11),n=6,smooth=False)
for a in range(6):x=math.cos(a*pi/3+.52)*.12;y=math.sin(a*pi/3+.52)*.12;tube(iron,[(x*.85,-.58+y*.85,2.12),(x,-.58+y,2.4)],.009,n=3)
obj('Velas')
for i in range(9):
    a=R.uniform(0,6.28);r=R.uniform(.03,.34);h=R.uniform(.08,.27);x,y=r*math.cos(a),r*math.sin(a)*.7;rr=R.uniform(.026,.042);lathe(wax,[(rr*1.7,0),(rr*1.15,.02),(rr,h*.6),(rr*.95,h)],(x,y,0),n=7);cyl(flame,.012,.06,(x,y,h+.035),n=5,r2=.001,smooth=False)
box(ST,(.3,.05,.22),(.05,.27,.11),(-.2,0,0),bevel=.01)
# ---------------- SUPER
obj('Cabecera')
box(blue,(1.2,.5,.16),(0,0,.08),bevel=.01);box(steel,(1.2,.04,1.75),(0,.23,.95),bevel=.008)
for s in(-1,1):box(blue,(.035,.5,1.35),(s*.59,0,.75),bevel=.006)
for z in(.18,.62,1.04):
    box(steel,(1.16,.47,.03),(0,0,z),bevel=.005);x=-.53
    while x<.5:
        w=R.choice((.10,.13,.16,.2));h=R.uniform(.17,.34);m=R.choice(PK)
        if R.random()<.8:
            y=-.12+R.uniform(-.03,.03)
            if w<.12:lathe(m,[(w*.42,0),(w*.45,h*.7),(w*.2,h*.85),(w*.16,h)],(x+w/2,y,z+.016),n=8)
            else:box(m,(w*.92,.2,h),(x+w/2,y,z+.016+h/2),(0,0,R.uniform(-.12,.12)),bevel=.006)
        x+=w+.008
box(red,(1.2,.05,.3),(0,-.02,1.75),(.15,0,0),bevel=.01);box(white,(.95,.03,.14),(0,-.055,1.75),(.15,0,0),bevel=.006)
obj('Congelador')
box(white,(2,.95,.72),(0,0,.42),bevel=.03);box(dark,(1.9,.85,.08),(0,0,.05));box(steel,(2.04,.99,.05),(0,0,.80),bevel=.012);box(blue,(2.01,.965,.12),(0,0,.62),bevel=.004)
for s in(-1,1):box(glass,(.96,.86,.03),(s*.47-(.18 if s>0 else 0),0,.84+(.02 if s>0 else 0)),bevel=.006);box(steel,(.05,.5,.03),(s*.12,0,.87),bevel=.006)
for i in range(5):box(R.choice(PK),(.2,.15,.1),(.72+R.uniform(-.1,.1),R.uniform(-.3,.3),.86),(0,0,R.random()*3),bevel=.008)
obj('Caja')
box(red,(.75,2.5,.82),(0,0,.47),bevel=.015);box(dark,(.7,2.4,.07),(0,0,.035));box(steel,(.82,2.6,.05),(0,0,.9),bevel=.012);box(dark,(.52,1.45,.025),(0,-.45,.935),bevel=.004);box(steel,(.6,.75,.06),(0,.82,.93),bevel=.01)
box(dark,(.36,.34,.13),(.12,.55,1.0),(0,0,.1),bevel=.012);box(dark,(.34,.04,.27),(.12,.48,1.22),(-.2,0,.1),bevel=.01);box(em('pant',(.10,.42,.2)),(.28,.012,.2),(.118,.455,1.222),(-.2,0,.1),bevel=0)
tube(steel,[(-.3,1.15,.9),(-.3,1.15,2.15)],.022,n=6);box(white,(.34,.12,.26),(-.3,1.15,2.2),bevel=.02);box(lamp,(.2,.126,.17),(-.3,1.15,2.2),bevel=.004)
box(steel,(.28,.75,.55),(-.56,-.75,.8),bevel=.01)
for k in range(3):
    for j in range(5):box(PK[(k*2+j)%7],(.05,.11,.09),(-.72,-1.05+j*.145,.62+k*.17),bevel=.004)
for i in range(4):box(R.choice(PK),(.13,.1,.17),(R.uniform(-.15,.15),-.9+i*.24,1.03),(R.choice((0,pi/2)),0,R.random()*3),bevel=.006)
obj('Carrito')
def T_(p,r=.011,c=False,m=steel):tube(m,p,r,n=4,closed=c)
b0=[(-.2,-.36,.52),(.2,-.36,.52),(.23,.36,.46),(-.23,.36,.46)];t0=[(-.25,-.47,.95),(.25,-.47,.95),(.29,.42,1.0),(-.29,.42,1.0)];L3=lambda a,b,t:tuple(x+(y-x)*t for x,y in zip(a,b))
T_(b0,.012,True);T_(t0,.015,True);T_([L3(a,b,.5) for a,b in zip(b0,t0)],.007,True)
for i in range(4):
    j=(i+1)%4
    for k in range(5):t=k/5;T_([L3(b0[i],b0[j],t),L3(t0[i],t0[j],t)],.007)
for k in range(1,5):T_([L3(b0[0],b0[1],k/5),L3(b0[3],b0[2],k/5)],.007)
T_([(-.29,.42,1.0),(-.29,.52,1.04),(.29,.52,1.04),(.29,.42,1.0)],.014);T_([(-.26,.53,1.04),(.26,.53,1.04)],.022,m=red)
for s in(-1,1):
    T_([(s*.26,.36,.46),(s*.25,.40,.16),(s*.19,-.42,.14),(s*.2,-.36,.52)],.014)
    for y in(-.4,.38):cyl(dark,.06,.035,(s*.22,y,.06),(0,pi/2,0),n=8)
# ---------------- PUEBLO
obj('Cabina')
box(steel,(1,1,.1),(0,0,.05),bevel=.01);box(red,(1.02,1.02,.34),(0,0,2.38),bevel=.03);box(lamp,(.8,1.03,.15),(0,0,2.38),bevel=.004);box(red,(.95,.95,.06),(0,0,2.57),bevel=.02)
for x in(-1,1):
    for y in(-1,1):box(red,(.09,.09,2.15),(x*.455,y*.455,1.17),bevel=.01)
for z in(.18,.8,1.4,2.0):
    box(red,(.86,.05,.05),(0,.455,z),bevel=.005)
    for s in(-1,1):box(red,(.05,.86,.05),(s*.455,0,z),bevel=.005)
box(glass,(.85,.012,.6),(0,.455,.5),bevel=0);box(glass,(.012,.85,.6),(.455,0,.5),bevel=0)
box(dark,(.36,.16,.55),(0,.33,1.4),bevel=.02);box(steel,(.2,.02,.17),(.04,.24,1.45),bevel=.004);tube(dark,[(-.14,.22,1.55),(-.17,.17,1.42),(-.14,.22,1.3)],.028,n=6);tube(steel,[(-.14,.22,1.3),(-.16,.1,.95),(-.05,.08,.62),(-.03,.05,.75)],.010,n=4);tube(dark,[(-.03,.02,.76),(-.06,-.02,.62),(-.03,.03,.5)],.027,n=6)
obj('Parada')
box(steel,(3,1.5,.08),(0,0,.04),bevel=.01);box(green,(3.1,1.7,.1),(0,0,2.42),(.05,0,0),bevel=.02)
for x in(-1.4,1.4):
    for y in(-.62,.62):box(green,(.08,.08,2.3),(x,y,1.2),bevel=.008)
box(glass,(2.7,.02,1.6),(0,.62,1.35),bevel=0);box(green,(2.75,.05,.06),(0,.62,.52),bevel=.006);box(green,(2.75,.05,.06),(0,.62,2.16),bevel=.006)
box(white,(.03,1,1.5),(1.4,0,1.35),bevel=.006);box(PK[3],(.04,.85,1.3),(1.4,0,1.35),bevel=0)
for y in(.12,.27,.42):box(wd,(1.9,.12,.04),(-.25,y,.5),bevel=.008)
for x in(-1,.5):box(iron,(.06,.4,.46),(x,.27,.25),bevel=.006)
obj('Contenedor')
bm=bmesh.new();V=[bm.verts.new(p) for p in((-.85,-.38,.14),(.85,-.38,.14),(.85,.45,.14),(-.85,.45,.14),(-.92,-.55,1.05),(.92,-.55,1.05),(.92,.5,1.3),(-.92,.5,1.3))]
for f in((3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):bm.faces.new([V[i] for i in f])
bmesh.ops.recalc_face_normals(bm,faces=bm.faces);finish(bm,green,bevel=.015)
for x in(-.55,0,.55):box(green,(.07,.05,.8),(x,-.50,.62),(.18,0,0),bevel=.008)
box(dark,(.95,1.1,.045),(-.47,-.02,1.23),(.24,0,0),bevel=.012);box(dark,(.93,1.1,.045),(.47,.42,1.78),(1.35,0,0),bevel=.012)
for i,(x,y) in enumerate(((.26,-.12),(.64,.05),(.48,-.24))):bulto(bolsa,(.25,.22,.20),(x,y,1.27),i*2)
box(card,(.42,.30,.26),(.30,.22,1.30),(.3,.25,.5),bevel=.006)
for s in(-1,1):
    box(iron,(.12,.34,.09),(s*.95,-.02,.85),bevel=.01)
    for y in(-.28,.35):cyl(dark,.075,.05,(s*.7,y,.075),(0,pi/2,0),n=8)
obj('Buzon')
box(blue,(.52,.48,.85),(0,0,.67),bevel=.02);cyl(blue,.24,.535,(0,0,1.09),(0,pi/2,0),n=14);box(dark,(.36,.02,.07),(0,-.243,1.05),bevel=.004);box(white,(.3,.012,.2),(0,-.245,.75),bevel=.002)
for x in(-.2,.2):
    for y in(-.18,.18):box(iron,(.06,.06,.26),(x,y,.13),bevel=.006)
obj('Banco')
for z,y,r in((.45,-.13,0),(.45,.02,0),(.46,.17,0),(.66,.27,1.35),(.84,.31,1.35)):box(wd,(1.6,.12,.04),(0,y,z),(r,0,0),bevel=.008)
for s in(-1,1):tube(iron,[(s*.65,-.2,0),(s*.65,-.17,.42),(s*.65,.2,.42),(s*.65,.33,.95)],.025,n=5);tube(iron,[(s*.65,.2,.42),(s*.65,.3,0)],.025,n=5)
close()
# ---------------- horneado conjunto y separación
from collections import Counter
W=[];CNT=Counter()
for o in PARTS:o.data.calc_loop_triangles();CNT[round(o.matrix_world.translation.x/DX)]+=len(o.data.loop_triangles)
print({n:CNT[k] for n,k in OBJ.items()},sum(CNT.values()))
sc.cycles.samples=int(os.environ.get('SAM','10'));ex=bpy.ops.export_scene.gltf
ob=bake(sc,'escena',RES)
me=ob.data;out=[]
for n,k in OBJ.items():
    o=ob.copy();o.data=me.copy();sc.collection.objects.link(o);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if round(v.co.x/DX)!=k],context='VERTS')
    for v in bm.verts:v.co.x-=k*DX
    bm.to_mesh(o.data);bm.free()
    if n in('Angel','Contenedor'):bpy.context.view_layer.objects.active=o;d=o.modifiers.new('d','DECIMATE');d.ratio=.55;bpy.ops.object.modifier_apply(modifier='d')
    o.name=n;o.data.name=n;out.append(o);co=[v.co for v in o.data.vertices];print(n,[round(max(c[i] for c in co)-min(c[i] for c in co),2) for i in range(3)])
bpy.ops.object.select_all(action='DESELECT')
for o in out:o.select_set(True)
bpy.context.view_layer.objects.active=out[0];bpy.ops.export_scene.gltf(filepath='out/escena.glb',use_selection=True,export_image_format='JPEG',export_image_quality=86,export_animations=False);print('KB',os.path.getsize('out/escena.glb')//1024)
