# Armas del juego, hechas desde cero: python armas.py 2048  ->  out/armas.glb (una textura de color y otra de brillo para todas)
# Se modela en decímetros (cañón hacia +y, arriba +z, origen en la mano) y se exporta en metros (en el juego, cañón hacia -z)
import sys,os
sys.path.insert(0,os.environ.get('LIB','.'))
from lib import *
sc=start();pi=math.pi;RES=int(sys.argv[1]) if len(sys.argv)>1 else 1024;DX=14;OBJ={};CUR=None
def obj(n):
    global CUR
    if CUR:
        k=len(OBJ)
        for o in PARTS[CUR[1]:]:o.matrix_world=Matrix.Translation((k*DX,0,0))@o.matrix_world
        OBJ[CUR[0]]=k
    CUR=(n,len(PARTS))
# ---- piezas
_tube=tube
def tube(mat,pts,r,**k):return _tube(mat,[p if len(p)==3 else (0,*p) for p in pts],r,**k)
def pr(mat,pts,w,x=0,bevel=.03,seg=2,**k):   # perfil (y,z) con grosor w
    bm=bmesh.new();a=[bm.verts.new((-w/2,p[0],p[1])) for p in pts];b=[bm.verts.new((w/2,p[0],p[1])) for p in pts];n=len(pts)
    bm.faces.new(a);bm.faces.new(b[::-1])
    for i in range(n):bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return finish(bm,mat,(x,0,0),bevel=bevel,seg=seg,smooth=True,grain=1,**k)
def ex(mat,cs,y0,y1,bevel=.0,seg=1,x=0,z=0):   # sección (x,z) a lo largo del cañón
    bm=bmesh.new();a=[bm.verts.new((p[0]+x,y0,p[1]+z)) for p in cs];b=[bm.verts.new((p[0]+x,y1,p[1]+z)) for p in cs];n=len(cs)
    bm.faces.new(a);bm.faces.new(b[::-1])
    for i in range(n):bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return finish(bm,mat,bevel=bevel,seg=seg,smooth=True,grain=1)
def ch(w,z0,z1,c,cb=None):   # rectángulo achaflanado
    w/=2;cb=c if cb is None else cb;return[(-w+cb,z0),(w-cb,z0),(w,z0+cb),(w,z1-c),(w-c,z1),(-w+c,z1),(-w,z1-c),(-w,z0+cb)]
def cy(mat,r,y0,y1,z=0,x=0,n=14,r2=None,bevel=0):return cyl(mat,r,y1-y0,(x,(y0+y1)/2,z),(-pi/2,0,0),n=n,r2=r2,bevel=bevel,grain=2)
def pin(mat,r,y,z,w,n=8):return cyl(mat,r,w,(0,y,z),(0,pi/2,0),n=n)
def b(mat,s,l,r=(0,0,0),bevel=.012,seg=1):return box(mat,s,l,r,bevel=bevel,seg=seg,smooth=True)
def rail(mat,w,y0,y1,z,step=.2):
    ex(mat,ch(w*.7,z,z+.05,.0),y0,y1)
    y=y0+step*.3
    while y<y1-step*.3:b(mat,(w,step*.52,.055),(0,y+step*.1,z+.07),bevel=.012);y+=step
def lathe(mat,pr_,n=14,grain=2):   # torneado alrededor de y: [(y,r)]
    bm=bmesh.new();R_=[[bm.verts.new((math.cos(t)*r,y,math.sin(t)*r)) for t in[2*pi*k/n for k in range(n)]] for y,r in pr_]
    for A,B in zip(R_,R_[1:]):
        for k in range(n):bm.faces.new((A[k],A[(k+1)%n],B[(k+1)%n],B[k]))
    bm.faces.new(R_[0]);bm.faces.new(R_[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return finish(bm,mat,smooth=True,grain=1)
# ---- materiales (color); el brillo y el metal van en PBR
steel=paint('pavonado',(.17,.178,.195),-.45,(.62,.62,.62),.04);slate=paint('acero',(.36,.365,.38),-.5,(.7,.7,.7),.03);slide=paint('niquel',(.40,.40,.41),-.40,(.75,.75,.74),.04);frame=paint('armazon',(.105,.11,.118),-.6,(.46,.46,.46),.035)
poly=plain('polimero',(.085,.088,.085),.45);rub=plain('goma',(.035,.035,.036),.3);hole=plain('hueco',(.004,.004,.004),.1);brass=paint('laton',(.55,.36,.10),-.8,(.75,.55,.22));shell=plain('cartucho',(.42,.028,.02),.35)
tan=plain('arena',(.27,.215,.14),.4);lensm=plain('lente',(.02,.10,.09),.3)
def em(n,c):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);nt.links.new(e.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]);return m
verde=paint('verde',(.10,.135,.055),-.35,(.33,.33,.30),.03)
dot=em('punto',(.12,1,.02))
def madera(name,a,b_,blood=0):
    def f(g):
        s=g.noise(g.scale(g.loc,(.7,7,7)),1.4,6,.65);fi=g.noise(g.scale(g.loc,(1.2,34,34)),1,3);c=g.mix(g.step(s,.3,.7),a,b_);c=g.mix(g.m('MULTIPLY',g.step(fi,.5,.75),.55),c,tuple(x*.3 for x in a))
        c=g.mix(g.m('MULTIPLY',g.step(g.edge(.03),.02,.2),.55),c,tuple(min(1,x*2.1) for x in b_))
        if blood:
            y=g.n('ShaderNodeSeparateXYZ',inp={0:g.pos}).outputs[1];k=g.m('MULTIPLY',g.step(g.m('ADD',g.noise(g.pos,1.7,7,.68),g.m('MULTIPLY',g.m('SUBTRACT',y,4.6),.07)),.50,.60),.93);c=g.mix(k,c,(.085,.006,.004))
        return c
    return mk(name,f)
nogal=madera('nogal',(.17,.070,.030),(.27,.125,.055));fresno=madera('fresno',(.36,.23,.12),(.50,.35,.19),1);cinta=cloth('cinta',(.10,.095,.085));cuero=cloth('cuero',(.12,.055,.025))
def hoja_(g):
    y=g.n('ShaderNodeSeparateXYZ',inp={0:g.pos}).outputs;c=g.mix(g.noise(g.scale(g.loc,(1,16,16)),1.5,4),(.20,.205,.21),(.33,.335,.34));c=g.mix(g.m('MULTIPLY',g.step(g.noise(g.loc,2.6,8,.7),.52,.68),.75),c,(.13,.055,.025))
    c=g.mix(g.step(y[2],-.17,-.24),c,(.62,.63,.64));k=g.step(g.m('ADD',g.noise(g.pos,2.0,7,.66),g.m('MULTIPLY',g.m('SUBTRACT',y[1],4.2),.08)),.55,.62);return g.mix(g.m('MULTIPLY',k,.92),c,(.10,.006,.004))
hoja=mk('hoja',hoja_)
PBR=dict(verde=(.55,.25),pavonado=(.34,.62),acero=(.30,.75),niquel=(.30,.72),armazon=(.42,.45),polimero=(.62,0),goma=(.9,0),hueco=(1,0),laton=(.28,.75),cartucho=(.42,0),arena=(.65,0),lente=(.08,.3),punto=(.6,0),nogal=(.42,0),fresno=(.6,0),cinta=(.9,0),cuero=(.75,0),hoja=(.33,.6))
# ================= PISTOLA =================
obj('Pistola')
pr(frame,[(1.32,-.11),(1.32,-.25),(.72,-.27),(.62,-.31),(.16,-.33),(.10,-.42),(-.10,-1.06),(-.60,-.96),(-.36,-.36),(-.40,-.26),(-.56,-.17),(-.56,-.11)],.21,bevel=.035)
pr(nogal,[(.06,-.42),(-.11,-.98),(-.54,-.90),(-.33,-.40),(-.2,-.34)],.33,bevel=.055,seg=3)
for s in(-1,1):
    for y,z in((-.13,-.45),(-.33,-.86)):cyl(slate,.028,.02,(s*.166,y,z),(0,pi/2,0),n=8)
b(rub,(.23,.54,.07),(0,-.355,-1.03),(-.2,0,0),bevel=.02)
tube(frame,[(.70,-.26),(.72,-.56),(.55,-.66),(.24,-.64),(.09,-.45)],.032,n=6,rc=.12)
tube(slate,[(.42,-.28),(.36,-.42),(.42,-.56)],.028,n=6,rc=.1)
for y in(.80,.94,1.08,1.22):b(frame,(.22,.05,.04),(0,y,-.265),bevel=.008)
b(steel,(.05,.30,.055),(-.125,.40,-.17),bevel=.012);b(steel,(.05,.20,.06),(-.125,-.22,-.20),(.15,0,0),bevel=.012);pin(slate,.035,.10,-.40,.27);pin(slate,.022,.44,-.25,.225)
pr(steel,[(-.40,-.14),(-.50,.02),(-.60,.08),(-.62,.03),(-.54,-.14)],.075,bevel=.012)
obj('Corredera')
ex(slide,ch(.255,-.115,.155,.055,.012),-.42,1.60,bevel=.008)
for i in range(7):
    for s in(-1,1):b(slide,(.018,.024,.19),(s*.130,-.34+i*.05,.02),(-.12,0,0),bevel=.005)
for i in range(4):
    for s in(-1,1):b(slide,(.018,.024,.17),(s*.130,1.24+i*.05,.02),(-.12,0,0),bevel=.005)
b(hole,(.16,.42,.10),(.062,.62,.118),bevel=.004);b(slate,(.13,.38,.09),(.058,.62,.112),bevel=.01)
cy(slate,.082,1.45,1.635);cy(hole,.050,1.60,1.640,n=12);cy(slate,.045,1.45,1.615,z=-.085,n=10)
b(slide,(.055,.14,.075),(0,1.46,.185),bevel=.01);cy(dot,.018,1.383,1.40,z=.195,n=8)
for s in(-1,1):b(slide,(.075,.14,.09),(s*.062,-.32,.19),bevel=.01);cy(dot,.015,-.398,-.385,z=.195,x=s*.066,n=6)
# ================= ESCOPETA =================
obj('Escopeta')
cy(steel,.105,1.5,6.18,n=16);cy(steel,.118,6.10,6.20,n=16);cy(hole,.078,6.16,6.206,n=14)
cy(steel,.108,1.5,5.02,z=-.235,n=14);cy(slate,.118,4.92,5.10,z=-.235,n=14,bevel=.02);ex(steel,ch(.11,-.25,-.02,.02),4.72,4.86,bevel=.01)
pr(steel,[(1.92,.13),(1.92,-.36),(1.75,-.41),(.12,-.41),(.02,-.30),(.02,-.04),(.24,.11),(.5,.15),(1.8,.15)],.36,bevel=.05)
b(hole,(.02,.62,.17),(.180,1.22,.02),bevel=.004);b(slate,(.02,.56,.13),(.183,1.20,.01),bevel=.008);b(hole,(.17,.68,.02),(0,1.30,-.41),bevel=.004)
for y,z in((.45,-.28),(1.62,-.28)):pin(slate,.035,y,z,.38)
pr(frame,[(.98,-.38),(.98,-.44),(.12,-.47),(.12,-.38)],.22,bevel=.015);tube(frame,[(.95,-.42),(.90,-.72),(.40,-.74),(.22,-.45)],.036,n=6,rc=.16);tube(slate,[(.62,-.42),(.55,-.54),(.62,-.66)],.03,n=6,rc=.1)
pr(nogal,[(.10,.02),(-.15,-.09),(-.55,-.20),(-.95,-.19),(-2.72,-.30),(-2.72,-1.45),(-2.55,-1.45),(-1.15,-.83),(-.75,-.72),(-.35,-.66),(.10,-.40)],.33,bevel=.105,seg=3)
pr(rub,[(-2.72,-.27),(-2.88,-.29),(-2.90,-1.49),(-2.72,-1.48)],.33,bevel=.05)
for i,y in enumerate((-1.62,-1.76,-1.90,-2.04)):pr(cinta,[(y,-.215-.01*i),(y-.13,-.22-.01*i),(y-.13,-1.12-.062*i),(y,-1.06-.062*i)],.362,bevel=.10,seg=3)
b(frame,(.035,.86,.24),(-.195,1.05,-.16),bevel=.01)
for i in range(5):
    y=.72+i*.165;cyl(shell,.066,.40,(-.262,y,-.13),n=10,bevel=.01);cyl(brass,.070,.11,(-.262,y,-.36),n=10,bevel=.008)
ex(frame,ch(.05,.09,.13,.01),1.9,6.05);b(steel,(.05,.12,.09),(0,5.98,.16),bevel=.012);cy(dot,.020,5.905,5.922,z=.175,n=8)
obj('Bomba')
c=[(math.cos(t)*.205,-.255+math.sin(t)*.225) for t in[2*pi*(i+.5)/12 for i in range(12)]]
c=[(x,min(z,-.11)) for x,z in c];ex(nogal,c,2.55,4.15,bevel=.02,seg=2)
for i in range(9):ex(nogal,[(x*1.10,-.255+(z+.255)*1.07) for x,z in c],2.72+i*.15,2.80+i*.15,bevel=.012)
for y in(2.50,4.12):ex(steel,[(x*.93,-.255+(z+.255)*.93) for x,z in c],y,y+.09,bevel=.01)
for s in(-1,1):b(steel,(.03,.75,.06),(s*.13,2.2,-.25),bevel=.006)
# ================= RIFLE =================
obj('Rifle')
cy(steel,.072,4.4,6.3,n=12);cy(steel,.098,6.22,6.70,n=12,bevel=.015);cy(hole,.055,6.6,6.706,n=10)
for i in range(4):
    for a in range(4):t=a*pi/2+pi/4;b(hole,(.03,.07,.03),(math.cos(t)*.092,6.34+i*.09,math.sin(t)*.092),(0,-t,0),bevel=0)
ex(steel,ch(.30,-.12,.215,.075,.02),-.42,1.82,bevel=.012);rail(steel,.21,-.38,1.80,.20)
b(hole,(.02,.52,.15),(.150,.95,.04),bevel=.004);b(slate,(.02,.46,.11),(.153,.95,.035),bevel=.008);b(steel,(.09,.20,.13),(.17,.52,.06),(0,0,.3),bevel=.02);b(steel,(.22,.10,.05),(0,-.40,.16),bevel=.015)
pr(frame,[(1.72,-.10),(1.72,-.62),(1.02,-.62),(.98,-.34),(.05,-.34),(-.12,-.30),(-.46,-.20),(-.46,-.10)],.25,bevel=.03)
pr(poly,[(.10,-.30),(.07,-.48),(-.02,-.60),(-.05,-.78),(-.18,-1.18),(-.56,-1.08),(-.36,-.55),(-.42,-.40),(-.30,-.28)],.25,bevel=.065,seg=3)
for i in range(5):b(poly,(.262,.30,.022),(0,-.24-.035*i,-.66-.09*i),(-.25,0,0),bevel=.006)
tube(frame,[(.98,-.36),(.95,-.60),(.22,-.60),(.08,-.42)],.030,n=6,rc=.1);tube(slate,[(.55,-.32),(.49,-.44),(.55,-.55)],.026,n=6,rc=.1)
pin(slate,.03,1.62,-.18,.27);pin(slate,.03,-.05,-.20,.27);pin(slate,.04,.86,-.24,.28);b(slate,(.03,.18,.05),(-.135,.18,-.20),(.4,0,0),bevel=.01);b(steel,(.04,.10,.22),(-.14,.98,-.10),bevel=.012)
arc=lambda t:(1.37+.42*t*t,-.55-1.32*t)
F=[(arc(t)[0]+.29,arc(t)[1]) for t in(0,.25,.5,.75,1)];K=[(arc(t)[0]-.29,arc(t)[1]-.05*t) for t in(1,.75,.5,.25,0)]
pr(tan,F+K,.19,bevel=.025);pr(tan,[(arc(1)[0]+.34,-1.80),(arc(1)[0]+.36,-1.93),(arc(1)[0]-.32,-2.0),(arc(1)[0]-.31,-1.86)],.23,bevel=.02)
for t in(.3,.45,.6,.75):
    y,z=arc(t);b(tan,(.205,.46,.03),(0,y,z),(.25*t,0,0),bevel=.006)
oc=[(math.cos(t)*.235,.02+math.sin(t)*.235) for t in[2*pi*(i+.5)/8 for i in range(8)]]
ex(poly,oc,1.84,4.55,bevel=.018,seg=2);ex(steel,[(x*1.06,.02+(z-.02)*1.06) for x,z in oc],1.80,1.92,bevel=.012);cy(steel,.20,4.52,4.62,z=.02,n=8,bevel=.02);rail(poly,.21,1.95,4.5,.225)
for y in(2.25,2.75,3.25,3.75,4.2):
    for s in(-1,1):b(hole,(.02,.30,.075),(s*.213,y,.02),bevel=.02)
pr(poly,[(3.28,-.18),(3.28,-.30),(3.20,-.36),(3.18,-.92),(2.86,-.92),(2.88,-.36),(2.80,-.30),(2.80,-.18)],.22,bevel=.05,seg=2)
for i in range(4):b(poly,(.235,.35,.025),(0,3.02,-.48-.11*i),bevel=.006)
pr(steel,[(5.02,-.09),(5.02,.10),(4.95,.42),(4.86,.42),(4.72,.10),(4.72,-.09)],.13,bevel=.015);cy(dot,.018,4.835,4.852,z=.38,n=8)
b(steel,(.24,.14,.08),(0,-.24,.33),bevel=.012);
for s in(-1,1):b(steel,(.07,.10,.16),(s*.075,-.24,.40),bevel=.01);cy(dot,.014,-.298,-.288,z=.43,x=s*.075,n=6)
cy(steel,.115,-1.9,-.42,z=.05,n=12)
pr(poly,[(-1.02,.22),(-1.10,-.12),(-1.62,-.28),(-2.22,-.92),(-2.40,-.92),(-2.40,.24)],.25,bevel=.05,seg=2);pr(hole,[(-1.72,-.18),(-2.18,-.66),(-2.22,-.18)],.256,bevel=.0,seg=1);pr(rub,[(-2.38,.25),(-2.50,.23),(-2.50,-.93),(-2.38,-.94)],.26,bevel=.04)
obj('Visor')   # punto rojo del rifle
b(frame,(.24,.55,.08),(0,.72,.335),bevel=.02);lathe_=[(.40,.17),(.42,.19),(.62,.19),(.66,.165),(.92,.165),(.96,.19),(1.10,.19),(1.12,.17)]
o=lathe(frame,lathe_,n=16);o.matrix_world=Matrix.Translation((0,0,.55));cy(lensm,.145,.392,.402,z=.55,n=16);cy(lensm,.145,1.118,1.128,z=.55,n=16);cyl(frame,.07,.10,(0,.78,.74),n=10,bevel=.01);cyl(frame,.07,.10,(.20,.78,.55),(0,pi/2,0),n=10,bevel=.01)
# ================= CUERPO A CUERPO =================
obj('Bate')
lathe(fresno,[(-.80,.10),(-.78,.16),(-.70,.17),(-.63,.125),(-.4,.105),(.8,.115),(1.8,.145),(3.0,.21),(4.2,.275),(5.6,.315),(6.6,.32),(7.0,.295),(7.14,.22),(7.18,.10)],n=16)
for i in range(12):o=cy(cinta,.128+i*.0012,-.52+i*.155,-.36+i*.155,n=12,bevel=.012);o.matrix_world=o.matrix_world@Matrix.Rotation(.07,4,"X")
rad=lambda y:.145+(y-1.8)*.145 if y<3 else .21+(min(y,5.6)-3)*.041
R.seed(3)
for i in range(13):
    y=4.0+i*.22+R.uniform(-.05,.05);a=i*2.4;d=Vector((math.cos(a),R.uniform(-.2,.2),math.sin(a))).normalized();q=d.to_track_quat('Z','Y').to_euler();r=rad(y)
    cyl(slate,.022,.34,Vector((0,y,0))+d*(r+.07),q,n=6,r2=.006);
    if i%2:cyl(slate,.045,.025,Vector((0,y,0))-d*(r+.012),q,n=7)
P=[]
for i in range(0,121):
    t=i/20*2*pi;y=4.15+i/120*2.35;r=rad(y)+.018;P.append((math.cos(t)*r,y,math.sin(t)*r))
tube(slate,P,.013,n=4)
for i in range(3,120,5):
    p=Vector(P[i]);d=Vector((p.x,0,p.z)).normalized();u=d.cross(Vector((0,1,0)))
    for s in(-1,1):e=(d*.8+u*s*.5+Vector((0,.35*s,0))).normalized();cyl(slate,.011,.12,p+e*.06,e.to_track_quat('Z','Y').to_euler(),n=4,r2=.002)
obj('Machete')
pr(nogal,[(-.72,.10),(-.80,-.02),(-.78,-.24),(-.66,-.30),(-.50,-.16),(.0,-.13),(.35,-.17),(.66,-.13),(.68,.12),(.3,.14),(-.3,.12)],.21,bevel=.065,seg=3)
for y in(-.45,.05,.5):pin(brass,.042,y,-.005,.225,n=10)
b(steel,(.13,.09,.42),(0,.72,-.02),bevel=.02)
S=[(.72,.12,-.13),(1.4,.125,-.16),(2.6,.13,-.21),(3.8,.14,-.28),(4.7,.15,-.33),(5.3,.155,-.32),(5.65,.13,-.24),(5.85,.05,-.12),(5.92,-.02,-.04)]
bm=bmesh.new();rr=[]
for y,t,e in S:
    m=e+(t-e)*.30;w=.022*(1 if y<5.6 else .5);rr.append([bm.verts.new(p) for p in((-w,y,t),(w,y,t),(w,y,m),(0,y,e),(-w,y,m))])
for A,B in zip(rr,rr[1:]):
    for k in range(5):bm.faces.new((A[k],A[(k+1)%5],B[(k+1)%5],B[k]))
bm.faces.new(rr[0]);bm.faces.new(rr[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);finish(bm,hoja,smooth=True,grain=1)
# ================= LINTERNA Y CARGADORES (centrados en su origen) =================
obj('Linterna')
lathe(frame,[(-.42,.07),(-.40,.105),(-.30,.105),(.05,.105),(.12,.15),(.30,.155),(.32,.14),(.32,.125)],n=16)
for y in(-.24,-.17,-.10):cy(frame,.113,y,y+.035,n=16)
b(frame,(.12,.26,.10),(0,-.10,.12),bevel=.015);cy(rub,.055,-.46,-.40,n=10)
obj('CargadorPistola')
b(steel,(.20,.38,1.0),(0,0,0),bevel=.03);b(rub,(.25,.46,.08),(0,.02,-.53),bevel=.02);cyl(brass,.05,.30,(0,.02,.55),(-pi/2,0,0),n=8)
obj('CargadorRifle')
g=[(y-1.55,z+1.2) for y,z in F+K];pr(tan,g,.19,bevel=.025);cyl(brass,.05,.45,(0,-.18,.68),(-pi/2,0,0),n=8)
obj('Cartucho')
cyl(shell,.10,.44,(0,0,.06),n=10,bevel=.012);cyl(brass,.106,.16,(0,0,-.20),n=10,bevel=.01)
obj('Granada')
P=[(math.sin(t)*.36-.02,max(.10,.30*math.cos(t)**.8)) for t in[-1.45+2.9*i/14 for i in range(15)]]
o=lathe(verde,P,n=16);o.matrix_world=Matrix.Rotation(pi/2,4,"X");bm=bmesh.new();bm.from_mesh(o.data)
fs=[f for f in bm.faces if len(f.verts)==4 and abs(f.calc_center_median().y)<.27];q=bmesh.ops.inset_individual(bm,faces=fs,thickness=.013,depth=.022);bm.to_mesh(o.data);bm.free()
cyl(slate,.095,.14,(0,0,.38),n=10,bevel=.012);b(slate,(.13,.16,.10),(0,.02,.47),bevel=.02);pr(steel,[(-.02,.53),(.14,.52),(.26,.42),(.36,.10),(.36,-.16),(.33,-.16),(.33,.09),(.23,.38),(.12,.47),(-.02,.48)],.10,bevel=.006,seg=1)
tube(brass,[(-.10+math.cos(t)*.0,-.03+math.sin(t)*.11,.47+math.cos(t)*.11) for t in[2*pi*i/12 for i in range(12)]],.012,n=5,closed=True)
obj(None)
# ---------------- horneado
from collections import Counter
CNT=Counter()
for o in PARTS:o.data.calc_loop_triangles();CNT[round(o.matrix_world.translation.x/DX)]+=len(o.data.loop_triangles)
print({n:CNT[k] for n,k in OBJ.items()},sum(CNT.values()))
sel=lambda l:(bpy.ops.object.select_all(action='DESELECT'),[o.select_set(True) for o in l],setattr(bpy.context.view_layer.objects,'active',l[0]))
sel(PARTS);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);bpy.ops.object.join();ob=bpy.context.object;me=ob.data
me.set_sharp_from_angle(angle=math.radians(50));wn=ob.modifiers.new('w','WEIGHTED_NORMAL');wn.keep_sharp=True;wn.weight=60;bpy.ops.object.modifier_apply(modifier='w')
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.001,scale_to_bounds=False);bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=.0015);bpy.ops.object.mode_set(mode='OBJECT')
sc.cycles.samples=int(os.environ.get('SAM','8'));sc.render.bake.margin=4
def bk(name,res,space):
    img=bpy.data.images.new(name,res,res);img.colorspace_settings.name=space
    for m in me.materials:
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=img;m.node_tree.nodes.active=t;t.select=True
    bpy.ops.object.bake(type='EMIT');img.filepath_raw='out/'+name+'.png';img.file_format='PNG';img.save();return img
ic=bk('armas_c',RES,'sRGB')
for m in me.materials:
    N=m.node_tree;e=next(n for n in N.nodes if n.type=='EMISSION')
    r,mt=PBR[m.name]
    for l in list(e.inputs[0].links):N.links.remove(l)
    e.inputs[0].default_value=(1,r,mt,1)
sc.cycles.samples=1;io=bk('armas_orm',RES//2,'Non-Color')
fm=bpy.data.materials.new('armas');fm.use_nodes=True;nt=fm.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');t=nt.nodes.new('ShaderNodeTexImage');t.image=ic;nt.links.new(t.outputs[0],bs.inputs['Base Color'])
t=nt.nodes.new('ShaderNodeTexImage');t.image=io;s=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(t.outputs[0],s.inputs[0]);nt.links.new(s.outputs[1],bs.inputs['Roughness']);nt.links.new(s.outputs[2],bs.inputs['Metallic'])
me.materials.clear();me.materials.append(fm)
for p in me.polygons:p.material_index=0
for a in('loc','tint'):me.attributes.remove(me.attributes[a])
out=[]
for n,k in OBJ.items():
    o=ob.copy();o.data=me.copy();sc.collection.objects.link(o);sel([o])
    bm=bmesh.new();bm.from_mesh(o.data);kill=[v.index for v in bm.verts if round(v.co.x/DX)!=k];bm.free()
    for v in o.data.vertices:v.select=False
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_mode(type='VERT');bpy.ops.mesh.select_all(action='DESELECT');bpy.ops.object.mode_set(mode='OBJECT')
    for i in kill:o.data.vertices[i].select=True
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.delete(type='VERT');bpy.ops.object.mode_set(mode='OBJECT')
    o.data.transform(Matrix.Scale(.1,4)@Matrix.Translation((-k*DX,0,0)));o.name=n;o.data.name=n;out.append(o);print(n,[round(x,3) for x in o.dimensions])
sel(out);bpy.ops.export_scene.gltf(filepath='out/armas.glb',use_selection=True,export_image_format='JPEG',export_image_quality=88,export_animations=False);print('KB',os.path.getsize('out/armas.glb')//1024)
