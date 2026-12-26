# Objetos del Pueblo, el Súper y el Cementerio: LIB=. python objetos.py 2048 -> out/objetos.glb
from comun import *
sc=start();RES=int(sys.argv[1]) if len(sys.argv)>1 else 1024
iron=paint('hierro',(.07,.072,.076),.7,(.24,.24,.24));steel=paint('acero',(.27,.275,.28),.45,(.5,.5,.5));blue=paint('azul',(.035,.13,.21),.75);green=paint('verde',(.07,.13,.05),.85);red=paint('rojo',(.33,.032,.022),.85);hred=paint('hidrante',(.42,.035,.022),.6);olive=paint('oliva',(.105,.12,.055),.3)
yel=paint('amarillo',(.50,.30,.03),.45);galv=paint('galva',(.33,.34,.35),.55,(.5,.5,.5));dark=plain('oscuro',(.022,.022,.024),.4);rub=plain('goma',(.035,.035,.036),.4);white=plain('blanco',(.55,.54,.50),.45);bag=plain('bolsa',(.020,.021,.024),.35);amb=plain('ambar',(.62,.24,.02),.3);sg=plain('senal',(.02,.19,.10),.35)
wd=wood('tabla',(.33,.235,.145),(.21,.15,.095));old=wood('viejo',(.19,.165,.14),(.13,.11,.09));sofa=cloth('sofa',(.12,.032,.026));sofb=cloth('sofb',(.20,.165,.11))
luz=em('luz',(1,.72,.34));lcd=plain('lcd',(.20,.24,.15),.2);lnum=plain('lnum',(.015,.02,.012),.1);brasa=em('brasa',(1,.22,.02));quem=paint('quemado',(.045,.040,.038),.75,(.16,.13,.11));carb=wood('carbon',(.05,.04,.035),(.02,.018,.016),(.12,.10,.09))
lr=em('lroja',(.9,.05,.03));la=em('lambar',(.10,.05,.01));lv=em('lverde',(.012,.07,.035));lz=em('cerradura',(.25,1,.10))
def cem(g):
    c=g.mix(g.step(g.noise(g.pos,11,7,.7),.3,.7),(.30,.295,.28),(.17,.168,.16));c=g.mix(g.m('MULTIPLY',g.step(g.noise(g.pos,60,3),.6,.75),.5),c,(.09,.088,.085));return g.mix(g.m('MULTIPLY',g.step(g.edge(.012),.03,.2),.5),c,(.45,.44,.42))
CEM=mk('cemento',cem)
def piedra(g):
    c=g.mix(g.step(g.noise(g.pos,5,7,.7),.3,.7),(.34,.35,.34),(.17,.175,.17));c=g.mix(g.m('MULTIPLY',g.step(g.noise(g.pos,2.2,6),.5,.62),.75),c,(.075,.10,.045))
    c=g.mix(g.m('MULTIPLY',g.step(g.noise(g.scale(g.pos,(9,9,.8)),1.6,4),.52,.68),.65),c,(.04,.042,.04));return g.mix(g.m('MULTIPLY',g.step(g.edge(.02),.03,.2),.55),c,(.5,.5,.47))
ST=mk('piedra',piedra)
def rayas(name,a,b_,n,ax='x'):
    def f(g):
        x=g.n('ShaderNodeSeparateXYZ',inp={0:g.pos}).outputs;u=g.m('FRACT',g.m('MULTIPLY',g.m('ADD',x[0],g.m('MULTIPLY',x[2],1.)),n));c=g.mix(g.m('GREATER_THAN',u,.5),a,b_)
        c=g.mix(g.m('MULTIPLY',g.step(g.noise(g.pos,7,6),.45,.7),.6),c,(.10,.08,.06));return g.mix(g.step(g.m('ADD',g.noise(g.pos,12,7,.7),g.m('MULTIPLY',g.edge(.02),.6)),.63,.67),c,(.17,.07,.03))
    return mk(name,f)
ray=rayas('rayas',(.60,.58,.52),(.55,.12,.02),4.2)
def cono(g):
    z=g.n('ShaderNodeSeparateXYZ',inp={0:g.pos}).outputs[2];k=g.m('MULTIPLY',g.m('GREATER_THAN',z,.27),g.m('LESS_THAN',z,.42));c=g.mix(k,(.62,.13,.02),(.58,.56,.52));return g.mix(g.m('MULTIPLY',g.step(g.noise(g.pos,8,7),.42,.68),.75),c,(.07,.055,.045))
CO=mk('cono',cono)
def bulto(mat,s,loc,rot=0,n=3,am=.10,fr=5.,flat=.0):   # masa irregular (bolsas, cojines, tela)
    from mathutils import noise
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=n,radius=1);o=Vector((R.uniform(0,40),R.uniform(0,40),R.uniform(0,40)))
    for v in bm.verts:
        q=v.co.normalized();d=1+am*noise.noise(q*fr*.5+o)+am*.7*abs(noise.noise(Vector((q.x*fr,q.y*fr,q.z*1.2))+o));v.co=Vector((q.x*s[0],q.y*s[1],max(q.z,-1+flat)*s[2]))*d
    return finish(bm,mat,loc,(0,0,rot),smooth=True)
# ---- barril
obj('Barrel')
lathe(blue,[(0,.30),(.0,.345),(.03,.35),(.045,.335),(.36,.335),(.385,.35),(.41,.335),(.74,.335),(.765,.35),(.79,.335),(1.105,.335),(1.12,.35),(1.15,.345),(1.15,.32),(1.10,.315)],n=20);cyl(rub,.05,.03,(.17,.05,1.108),n=8);cyl(steel,.025,.03,(-.2,-.08,1.108),n=6)
b(yel,(.30,.012,.24),(0,-.333,.575),bevel=.0) if False else None
# ---- cofre: caja militar
obj('Chest_Special')
b(olive,(.82,.44,.26),(0,0,.15),bevel=.012);b(olive,(.84,.46,.12),(0,0,.345),bevel=.02,seg=2)
for x in(-.30,.30):
    b(iron,(.05,.475,.035),(x,0,.40),bevel=.006);b(iron,(.05,.012,.38),(x,-.232,.20),bevel=.004);b(iron,(.05,.012,.38),(x,.232,.20),bevel=.004);b(steel,(.07,.03,.09),(x,-.24,.29),bevel=.008)
for x in(-.405,.405):
    for y in(-.215,.215):b(iron,(.05,.05,.30),(x,y,.15),bevel=.01)
    tube(iron,[(x*1.02,-.10,.24),(x*1.085,-.08,.19),(x*1.085,.08,.19),(x*1.02,.10,.24)],.012,n=5)
b(iron,(.15,.035,.13),(0,-.235,.285),bevel=.012);b(lz,(.08,.012,.045),(0,-.255,.30),bevel=.004)
for i in range(3):b(yel,(.03,.004,.10),(-.13+i*.045-.06,-.2215,.10),(0,.5,0),bevel=0)
for z in(.02,):b(old,(.80,.07,.04),(0,-.14,z),bevel=.006);b(old,(.80,.07,.04),(0,.14,z),bevel=.006)
# ---- bloque
obj('CinderBlock')
o=box(CEM,(.47,.22,.23),(0,0,.115),bevel=0)
for x in(-.11,.11):
    c=box(CEM,(.165,.16,.4),(x,0,.115),bevel=.02);cut(o,c)
# ---- contenedores
def cont(mat,name):
    obj(name,'y',.42);n=15;L=5.62;P=[]
    for i in range(n):
        x0=-L/2+.06+i*(L-.12)/n;w=(L-.12)/n;P+=[(x0,0),(x0+w*.30,0),(x0+w*.42,.045),(x0+w*.88,.045)]
    P.append((L/2-.06,0));V=[(x,-1.24+d,z) for z in(.18,2.48) for x,d in P];m=len(P);poly(mat,V,[(i,i+1,m+i+1,m+i) for i in range(m-1)])
    P=[]
    for i in range(7):
        y0=-1.2+i*2.4/7;w=2.4/7;P+=[(y0,0),(y0+w*.3,0),(y0+w*.42,.04),(y0+w*.88,.04)]
    P.append((1.2,0));m=len(P);poly(mat,[(-L/2+.02+d,y,z) for z in(.18,2.48) for y,d in P],[(i,i+1,m+i+1,m+i) for i in range(m-1)])
    b(mat,(L-.06,2.44,.03),(0,0,2.53),bevel=0);b(iron,(L,2.4,.05),(0,0,.10),bevel=0)
    for i in range(12):b(mat,(.20,2.2,.03),(-2.55+i*.464,0,2.55),bevel=.012)
    for z,h in((.12,.16),(2.54,.12)):
        b(mat,(L,.10,h),(0,-1.23,z),bevel=.012);
        for x in(-1,1):b(mat,(.10,2.52,h),(x*L/2,0,z),bevel=.012)
    for x in(-1,1):b(mat,(.14,.14,2.5),(x*(L/2-.03),-1.215,1.33),bevel=.015)
    for x in(-1,1):
        for z in(.11,2.57):b(iron,(.19,.17,.13),(x*(L/2-.05),-1.20,z),bevel=.012)
    b(mat,(.04,1.13,2.26),(L/2-.02,-.60,1.33),bevel=.012);b(dark,(.03,.02,2.26),(L/2,0,1.33),bevel=0)
    for z in(.75,1.33,1.9):b(mat,(.03,.98,.40),(L/2+.005,-.60,z),bevel=.012)
    for y in(-.22,-.88):
        cyl(galv,.018,2.36,(L/2+.04,y,1.33),n=6)
        for z in(.3,.95,1.75,2.35):b(galv,(.05,.08,.05),(L/2+.025,y,z),bevel=.006)
        b(galv,(.02,.26,.035),(L/2+.055,y+.10,1.12),bevel=.004)
cont(green,'Container_Green');cont(red,'Container_Red')
# ---- sofá viejo
obj('Couch')
b(sofa,(2.70,1.02,.26),(0,.14,.30),bevel=.05,seg=2);o=b(sofa,(2.72,.28,.72),(0,.58,.70),(-.14,0,0),bevel=.10,seg=3)
for s in(-1,1):b(sofa,(.32,1.10,.52),(s*1.33,.12,.45),bevel=.10,seg=3);lathe(sofa,[(-.46,.05),(-.45,.15),(-.42,.175),(.56,.175),(.60,.15),(.61,.05)],n=12,ax='y',at=(s*1.33,.02,.70))
for i,x in enumerate((-.80,0,.80)):
    o=b(sofa if i!=2 else sofb,(.79,.80,.20),(x,-.03,.50+(i==1)*-.02),(.02,(.05,-.02,.09)[i],0),bevel=.075,seg=3);b(sofa,(.78,.24,.52),(x,.37+(i==0)*-.05,.83),(-.18-(i==0)*.12,0,(i-1)*.04),bevel=.095,seg=3)
bulto(sofb,(.17,.12,.05),(.05,-.12,.60),0,2);b(sofb,(.42,.42,.16),(-1.02,.02,.70),(.9,.2,.4),bevel=.07,seg=2)
for x in(-1.2,1.2):
    for y in(-.3,.6):b(old,(.09,.09,.18),(x,y,.09),bevel=.01)
# ---- hidrante
obj('FireHydrant')
lathe(hred,[(0,.17),(.0,.185),(.05,.185),(.06,.145),(.09,.135),(.12,.125),(.46,.125),(.48,.15),(.51,.15),(.52,.135),(.56,.13),(.61,.11),(.65,.07),(.67,.035),(.72,.035),(.72,.0)],n=20)
for i in range(6):t=i*pi/3+.3;cyl(steel,.014,.03,(math.cos(t)*.165,math.sin(t)*.165,.06),n=6);cyl(steel,.012,.05,(math.cos(t)*.138,math.sin(t)*.138,.495),n=6)
b(steel,(.045,.045,.06),(0,0,.745),bevel=.006)
for ax,s,r,l in(('x',1,.062,.24),('x',-1,.062,.24),('y',-1,.082,.20)):
    H=[(s*.10,r*.85),(s*(l-.05),r*.85),(s*(l-.05),r*1.12),(s*l,r*1.12),(s*(l+.008),r*.95)];lathe(hred,H,n=14,ax=ax,at=(0,0,.37));p=(s*(l+.018),0,.37) if ax=='x' else (0,s*(l+.018),.37);b(steel,(.03,.03,.03),p,bevel=.004)
# ---- palés
def pale(name,skip=(),extra=False):
    obj(name)
    for y in(-.55,0,.55):
        if not(extra and y==.55):b(wd,(.88,.09,.018),(0,y,.012),bevel=.003)
        for x in(-.39,0,.39):b(wd,(.10,.10,.075),(x,y,.058),(0,0,R.uniform(-.06,.06)),bevel=.005)
        b(wd,(.89,.09,.018),(0,y,.104),bevel=.003)
    for i in range(7):
        if i in skip:continue
        x=-.40+i*.1333;b(wd,(.095,1.2,.02),(x,0,.123),(0,0,R.uniform(-.012,.012)),bevel=.004)
        for y in(-.55,0,.55):cyl(iron,.006,.006,(x,y,.135),n=5)
pale('Pallet');pale('Pallet_Broken',(2,3,5),True)
b(wd,(.095,.72,.02),(-.10,-.20,.145),(.03,.02,.42),bevel=.004);b(wd,(.09,.46,.02),(.03,.34,.137),(-.02,0,-.25),bevel=.004);b(wd,(.05,.16,.018),(.27,-.52,.13),(.1,0,.1),bevel=.003)
# ---- barrera plástica
obj('PlasticBarrier')
o=pr(amb,[(-.17,0),(-.17,.09),(-.115,.20),(-.075,.56),(-.05,.60),(.05,.60),(.075,.56),(.115,.20),(.17,.09),(.17,0)],1.03,bevel=.022,seg=2)
for x in(-.25,.25):cut(o,box(amb,(.17,.6,.10),(x,0,-.02),bevel=.01))
for s in(-1,1):b(white,(.80,.012,.11),(0,s*.092,.42),(s*.11,0,0),bevel=.003);b(dark,(.012,.10,.42),(s*.514,0,.34),bevel=.004)
cyl(dark,.035,.02,(.3,0,.60),n=8)
# ---- pórtico de carretera
obj('TownSign')
G=galv
for x in(0,.36):
    for y in(-.16,.16):tube(G,[(x,y,.12),(x,y,5.25)],.035,n=6)
for i in range(9):
    z=.3+i*.55
    for y in(-.16,.16):tube(G,[(0,y,z),(.36,y,z+.5)],.014,n=4)
    tube(G,[(0,-.16,z),(0,.16,z+.5)],.014,n=4);tube(G,[(.36,.16,z),(.36,-.16,z+.5)],.014,n=4)
b(CEM,(.85,1.0,.14),(.18,0,.07),bevel=.02)
for z in(4.62,5.22):
    for y in(-.16,.16):tube(G,[(-5.5,y,z),(.40,y,z)],.035,n=6)
for i in range(11):
    x=-5.45+i*.53
    for y in(-.16,.16):tube(G,[(x,y,4.62 if i%2 else 5.22),(x+.53,y,5.22 if i%2 else 4.62)],.014,n=4)
    tube(G,[(x,-.16,5.22),(x,.16,5.22)],.012,n=4)
b(sg,(2.5,.05,1.15),(-4.05,-.24,4.72),bevel=.02);
for z in(4.18,5.26):b(white,(2.42,.01,.025),(-4.05,-.268,z),bevel=0)
for x in(-5.26,-2.84):b(white,(.025,.01,1.08),(x,-.268,4.72),bevel=0)
text(white,'SALIDA',.42,(-4.05,-.268,4.95));text(white,'El Pueblo  2 km',.25,(-4.05,-.268,4.47));
for r in(.42,-.42):b(red,(2.3,.006,.09),(-4.05,-.282,4.72),(0,r,0),bevel=0)
for x in(-4.8,-3.3):b(iron,(.18,.30,.10),(x,-.42,4.02),bevel=.02);tube(G,[(x,-.2,4.62),(x,-.42,4.08)],.016,n=4)
# ---- valla
obj('TrafficBarrier_1')
for z in(.42,.70,.98):b(ray,(1.55,.035,.20),(0,-.03,z),bevel=.006)
for x in(-.52,.52):b(galv,(.05,.05,1.06),(x,.015,.56),bevel=.006);b(galv,(.05,.88,.05),(x,0,.03),bevel=.006);tube(galv,[(x,.36,.05),(x,.02,.42)],.014,n=4);b(iron,(.12,.10,.03),(x,-.36,.065),bevel=.006)
for x in(-.62,.62):lathe(dark,[(1.075,.04),(1.10,.05)],n=10,at=(x,-.03,0));cyl(amb,.055,.045,(x,-.03,1.09),(pi/2,0,0),n=12,bevel=.01) if False else None
# ---- cono
obj('TrafficCone_1')
b(rub,(.50,.50,.045),(0,0,.022),bevel=.012,seg=2);lathe(CO,[(.045,.20),(.06,.17),(.27,.125),(.272,.130),(.42,.095),(.422,.088),(.64,.036),(.66,.030),(.66,.018),(.60,.016)],n=18)
# ---- semáforo
obj('TrafficLight_1')
lathe(galv,[(0,.17),(.03,.17),(.05,.12),(.32,.11),(.36,.075),(4.55,.055),(4.60,.03)],n=12);b(dark,(.08,.03,.16),(0,-.10,.75),bevel=.006);b(yel,(.10,.05,.16),(0,-.085,1.15),bevel=.012);cyl(steel,.02,.02,(0,-.115,1.17),(pi/2,0,0),n=8)
def cab(p,ang):
    M=Matrix.Translation(p)@Matrix.Rotation(ang,4,'Z');i=len(PARTS)
    b(yel,(.30,.20,.94),(0,0,0),bevel=.03,seg=2);b(dark,(.44,.02,1.08),(0,.05,0),bevel=.02)
    for z,m in((.29,lr),(0,la),(-.29,lv)):
        cyl(m,.105,.03,(0,-.10,z),(pi/2,0,0),n=16);bm=bmesh.new();n=10;A=[pi*(-.08+1.16*k/n) for k in range(n+1)];v=[[bm.verts.new((math.cos(t)*r,y,z+math.sin(t)*r)) for t in A] for y,r in((-.09,.125),(-.27,.128),(-.27,.116),(-.09,.113))]
        for a_,b_ in zip(v,v[1:]+v[:1]):
            for k in range(n):bm.faces.new((a_[k],a_[k+1],b_[k+1],b_[k]))
        for e in(0,n):bm.faces.new([w[e] for w in v])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);finish(bm,yel,smooth=True)
    for o in PARTS[i:]:bpy.context.view_layer.update();o.matrix_world=M@o.matrix_world
cab((0,-.24,4.08),0);cab((.24,0,4.08),pi/2);b(galv,(.10,.20,.06),(0,-.10,4.4),bevel=.01);b(galv,(.20,.10,.06),(.10,0,4.4),bevel=.01);b(galv,(.10,.20,.06),(0,-.10,3.72),bevel=.01);b(galv,(.20,.10,.06),(.10,0,3.72),bevel=.01)
b(sg,(1.20,.025,.26),(.68,0,3.30),bevel=.006);text(white,'AV. NORTE',.17,(.68,-.013,3.30));text(white,'AV. NORTE',.17,(.68,.013,3.30),(pi/2,0,pi))
b(sg,(.025,1.20,.26),(0,-.68,3.02),bevel=.006);text(white,'CALLE 11',.17,(.013,-.68,3.02),(pi/2,0,pi/2));text(white,'CALLE 11',.17,(-.013,-.68,3.02),(pi/2,0,-pi/2))
# ---- bolsas de basura
def bolsa(x,y,s,h,rot):bulto(bag,(s,s*.92,h*.44),(x,y,h*.40),rot,3,.16,7.,.12);lathe(bag,[(h*.76,s*.42),(h*.84,s*.13),(h*.89,s*.10),(h*.95,s*.22),(h*1.02,s*.27),(h*.96,s*.05)],n=9,at=(x,y,0));cyl(yel,s*.12,.015,(x,y,h*.875),n=8)
obj('TrashBag_1');bolsa(0,0,.23,.53,0)
obj('TrashBag_2');bolsa(-.22,.03,.24,.46,1);bolsa(.18,-.05,.22,.50,2)
# ---- depósito de agua
obj('WaterTower',None,.6)
lathe(steel,[(6.05,.10),(6.12,1.02),(6.15,1.08),(6.60,1.08),(6.62,1.11),(6.68,1.11),(6.70,1.08),(7.35,1.08),(7.37,1.11),(7.43,1.11),(7.45,1.08),(8.0,1.08),(8.03,1.16),(8.08,1.18),(9.15,.10),(9.22,.09),(9.35,.02)],n=20)
b(iron,(2.5,2.5,.10),(0,0,6.0),bevel=.01)
for sx in(-1,1):
    for sy in(-1,1):tube(iron,[(sx*1.22,sy*1.22,.05),(sx*1.02,sy*1.02,6.0)],.06,n=6);b(CEM,(.34,.34,.14),(sx*1.20,sy*1.20,.06),bevel=.02)
q=lambda z:1.22-.20*z/6
for z0,z1 in((.2,2.0),(2.0,3.9),(3.9,5.9)):
    for k in range(4):
        c_=[(-1,-1),(1,-1),(1,1),(-1,1)];a,d=c_[k],c_[(k+1)%4]
        tube(iron,[(a[0]*q(z1),a[1]*q(z1),z1),(d[0]*q(z1),d[1]*q(z1),z1)],.032,n=5);tube(iron,[(a[0]*q(z0),a[1]*q(z0),z0),(d[0]*q(z1),d[1]*q(z1),z1)],.016,n=4);tube(iron,[(d[0]*q(z0),d[1]*q(z0),z0),(a[0]*q(z1),a[1]*q(z1),z1)],.016,n=4)
for s in(-.17,.17):tube(iron,[(s,1.28,.3),(s,1.14,6.0),(s,1.14,8.0)],.018,n=4)
for i in range(26):b(iron,(.34,.02,.02),(0,1.28-.14*min(1,i*.3/5.7),.4+i*.3),bevel=0)
tube(iron,[(.0,.0,6.0),(0,0,.1)],.08,n=8);text(red,'SOS',.62,(0,-1.10,7.02),depth=.02)
# ---- ruedas
obj('Wheels_Stack')
for i,(x,y,t) in enumerate(((-.03,0,0),(.03,.01,.05),(-.05,-.01,-.08))):
    n=len(PARTS);lathe(rub,[(-.095,.165),(-.10,.20),(-.085,.255),(-.055,.275),(.055,.275),(.085,.255),(.10,.20),(.095,.165),(.06,.150),(.05,.23),(-.05,.23),(-.06,.150),(-.095,.165)],n=22,close=True)
    for k in range(18):a=2*pi*k/18;b(rub,(.020,.045,.12),(math.cos(a)*.274,math.sin(a)*.274,0),(0,0,a),bevel=0)
    if i==1:lathe(steel,[(-.03,.225),(.02,.225),(.03,.15),(0,.13),(.02,.05),(.02,.02)],n=16)
    for o in PARTS[n:]:bpy.context.view_layer.update();o.matrix_world=Matrix.Translation((x,y,.105+i*.2))@Matrix.Rotation(t,4,'X')@o.matrix_world
# ---- surtidor de gasolina (dos caras)
obj('Surtidor')
b(CEM,(1.05,.75,.10),(0,0,.05),bevel=.02);b(dark,(.86,.56,.12),(0,0,.16),bevel=.01);b(hred,(.88,.58,.72),(0,0,.57),bevel=.03,seg=2);b(white,(.88,.58,.62),(0,0,1.25),bevel=.03,seg=2);b(steel,(.90,.60,.04),(0,0,.935),bevel=.008);b(hred,(.96,.64,.26),(0,0,1.70),bevel=.04,seg=2)
for sy in(-1,1):
    y=sy*.292;q=0 if sy<0 else pi
    b(dark,(.56,.02,.34),(-sy*-.08*-1,y,1.33),bevel=.01);
    for k,z in enumerate((1.42,1.31)):b(lcd,(.34,.012,.075),(-.08*sy,y+sy*.010,z),bevel=.002);text(lnum,('24.83','07.41')[k],.075,(-.08*sy,y+sy*.017,z),(pi/2,0,q),depth=.002)
    text(white,'GASOLINA',.135,(0,sy*.322,1.70),(pi/2,0,q),depth=.004);b(yel,(.16,.012,.10),(-.28*sy*-1,y,1.09),bevel=.004);b(steel,(.30,.014,.46),(.18*sy,y,.56),bevel=.008)
    for i in range(4):b(dark,(.24,.02,.015),(.18*sy,y+sy*.004,.44+i*.05),bevel=0)
for s in(-1,1):
    b(dark,(.05,.20,.30),(.455,s*.15,1.22),bevel=.012);b(iron,(.05,.05,.20),(.50,s*.15,1.26),(.0,.25,0),bevel=.012);b(dark,(.07,.045,.07),(.51,s*.15,1.36),bevel=.012);tube(steel,[(.50,s*.15,1.17),(.53,s*.15,1.08),(.58,s*.15,1.03)],.014,n=5)
    tube(rub,[(.50,s*.15,1.38),(.66,s*.17,1.30),(.72,s*.20,.85),(.66,s*.22,.42),(.52,s*.20,.34),(.44,s*.18,.42)],.020,n=6,rc=.16)
# ---- farola
obj('Farola')
lathe(iron,[(0,.21),(.05,.21),(.07,.17),(.22,.15),(.28,.17),(.33,.15),(.48,.10),(.55,.115),(.60,.085),(2.2,.068),(2.24,.085),(2.30,.085),(2.34,.066),(4.05,.055),(4.10,.09),(4.16,.09),(4.20,.05),(4.30,.05)],n=12)
for i in range(6):t=i*pi/3;b(iron,(.030,.030,1.5),(math.cos(t)*.080,math.sin(t)*.080,1.38),(0,0,t),bevel=0)
lathe(iron,[(4.28,.10),(4.31,.155),(4.34,.155)],n=8);lathe(luz,[(4.34,.13),(4.46,.17),(4.62,.20)],n=8);lathe(iron,[(4.62,.25),(4.65,.26),(4.74,.17),(4.82,.06),(4.86,.03),(4.94,.035),(5.0,.005)],n=8)
for i in range(8):t=2*pi*(i+.5)/8;tube(iron,[(math.cos(t)*.137,math.sin(t)*.137,4.33),(math.cos(t)*.207,math.sin(t)*.207,4.63)],.010,n=4)
for s in(-1,1):tube(iron,[(0,0,3.86),(s*.34,0,3.92),(s*.38,0,3.98)],.018,n=5);tube(iron,[(s*.07,0,3.60),(s*.16,0,3.80),(s*.26,0,3.90)],.012,n=4)
# ---- barril con fuego
obj('BarrilFuego')
o=lathe(quem,[(0,.27),(.0,.295),(.03,.30),(.05,.288),(.30,.288),(.32,.302),(.34,.288),(.60,.288),(.62,.302),(.64,.288),(.86,.288),(.88,.302),(.90,.298),(.90,.275),(.62,.27),(.60,.01)],n=20)
for i in range(7):t=i*2*pi/7;cut(o,cyl(brasa,.035,.2,(math.cos(t)*.29,math.sin(t)*.29,.17+(i%2)*.10),(0,pi/2,t),n=7))
for i in range(5):t=i*1.3;b(carb,(.06,.40,.06),(math.cos(t)*.07,math.sin(t)*.07,.80+.02*i),(.9,.2,t*2),bevel=.012)
for i in range(9):t=i*2.4;b(brasa,(.09,.09,.06),(math.cos(t)*.02*i,math.sin(t)*.02*i,.64),(i,i*2,i*3),bevel=.015)
obj(None)
if __name__=='__main__':salir(sc,'objetos',RES,dict(hierro=(.6,.3),acero=(.4,.6),azul=(.42,.2),verde=(.55,.1),rojo=(.55,.1),hidrante=(.35,.15),oliva=(.55,.1),amarillo=(.4,.1),galva=(.42,.55),goma=(.88,0),blanco=(.5,0),bolsa=(.22,0),ambar=(.45,0),senal=(.35,.1),cono=(.5,0),rayas=(.5,0)),LIG=dict(Surtidor=.85,TrafficLight_1=.55,Wheels_Stack=.45,Couch=.55,TrashBag_1=.6,TrashBag_2=.6,Container_Green=.5,Container_Red=.5,Pallet=.55,Pallet_Broken=.55,FireHydrant=.6,TownSign=.7,WaterTower=.7,Farola=.75))
