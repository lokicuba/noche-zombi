# Los tres carros: LIB=. python carros.py 2048 -> out/carros.glb. Se modela y hornea medio carro y se refleja.
from comun import *
sc=start();RES=int(sys.argv[1]) if len(sys.argv)>1 else 1024
hole=plain('hueco',(.012,.012,.013),.2);rub=plain('goma',(.028,.028,.029),.4);chrome=paint('cromo',(.42,.42,.42),.1,(.6,.6,.6),.01);iron=paint('hierro',(.06,.062,.066),.5,(.2,.2,.2));rim=paint('llanta',(.30,.30,.31),.25,(.5,.5,.5),.01)
def vidrio(g):
    c=g.mix(g.step(g.noise(g.pos,1.6,5),.35,.7),(.012,.017,.02),(.05,.058,.06));return g.mix(g.m('MULTIPLY',g.step(g.noise(g.scale(g.pos,(9,9,2)),1.5,5),.55,.7),.45),c,(.13,.115,.09))
glass=mk('vidrio',vidrio);farol=plain('faro',(.62,.62,.55),.35);rojo=plain('piloto',(.35,.012,.01),.3);ambar=plain('ambar',(.55,.20,.02),.3);placa=plain('placa',(.5,.48,.40),.3);interior=plain('interior',(.05,.035,.025),.4);tela=cloth('lona',(.20,.19,.16))
def pintura(name,col,seams=(),hor=(),rust=.35,stripe=None,low=None):
    def f(g):
        xyz=g.n('ShaderNodeSeparateXYZ',inp={0:g.pos}).outputs;y,z=xyz[1],xyz[2];x=g.m('ABSOLUTE',g.m('SUBTRACT',xyz[0],KX[0]))
        c=g.mix(g.m('MULTIPLY',g.step(g.noise(g.pos,1.3,6),.35,.75),.45),col,tuple(v*.55 for v in col))
        if low:c=g.mix(g.step(z,low[0]+.004,low[0]-.004),c,low[1])
        if stripe:
            k=g.m('MULTIPLY',g.step(x,stripe[0],stripe[0]+.01),g.step(x,stripe[1]+.01,stripe[1]));c=g.mix(k,c,(.02,.02,.022))
        for ln,a0,a1,q in[(s[0],s[1],s[2],0) for s in seams]+[(h[0],h[1],h[2],1) for h in hor]:
            p,o=(y,z) if q==0 else (z,y);k=g.m('LESS_THAN',g.m('ABSOLUTE',g.m('SUBTRACT',p,ln)),.007);k=g.m('MULTIPLY',k,g.m('MULTIPLY',g.m('GREATER_THAN',o,a0),g.m('LESS_THAN',o,a1)));k=g.m('MULTIPLY',k,g.m('GREATER_THAN',x,.75));c=g.mix(k,c,(.008,.008,.008))
        ru=g.mix(g.noise(g.pos,34),(.075,.024,.010),(.23,.085,.03));lowz=g.m('MULTIPLY',g.step(z,.75,.25),.11)
        k=g.step(g.m('ADD',g.m('ADD',g.noise(g.pos,3.1,9,.72),g.m('MULTIPLY',g.edge(.03),.7)),lowz),.70-rust*.16,.735-rust*.16);c=g.mix(k,c,ru)
        d=g.m('MULTIPLY',g.step(z,.85,.2),g.step(g.noise(g.pos,5,6),.25,.7));c=g.mix(g.m('MULTIPLY',d,.75),c,(.075,.058,.038))
        return g.mix(g.m('MULTIPLY',g.step(g.noise(g.scale(g.pos,(1.2,1.2,.7)),2.3,7,.68),.615,.65),.9),c,(.07,.005,.004))
    return mk(name,f)
KX=[0]
def rueda(y,z,r,w,xo):   # xo: cara exterior
    P=[(xo-w,r*.62),(xo-w,r*.93),(xo-w+.03,r),(xo-.03,r),(xo,r*.93),(xo-.012,r*.66),(xo-.03,r*.60)];lathe(rub,P,n=20,ax='x',at=(0,y,z))
    lathe(rim,[(xo-.06,r*.62),(xo-.015,r*.63),(xo-.018,r*.57),(xo-.06,r*.50),(xo-.045,r*.26),(xo-.01,r*.22),(xo-.008,r*.05)],n=20,ax='x',at=(0,y,z))
    for k in range(5):t=2*pi*k/5;b(hole,(.02,r*.17,r*.15),(xo-.048,y+math.cos(t)*r*.40,z+math.sin(t)*r*.40),(t,0,0),bevel=.01);cyl(chrome,.014,.03,(xo-.01,y+math.cos(t+.6)*r*.14,z+math.sin(t+.6)*r*.14),(0,pi/2,0),n=6)
def caja(mat,ST,ws,wr,wd,xo):   # carrocería: estaciones (y, medio ancho, alto, bajo)
    R_=[]
    for y,w,zt,zb in ST:
        h=zt-zb;H=[(w*.88,zb),(w*.97,zb+.06),(w,zb+h*.42),(w*.995,zb+h*.62),(w*.975,zt-.11),(w*.94,zt-.035),(w*.86,zt-.004)]
        R_.append([(x,y,z) for x,z in H]+[(w*.4,y,zt+.018),(-w*.4,y,zt+.018)]+[(-x,y,z) for x,z in H[::-1]])
    o=loft(mat,R_)
    for y,z in ws:
        for s in(1,):
            c=lathe(hole,[(xo-wd,wr),(xo+.3,wr)],n=26,ax='x',at=(0,y,z));cut(o,c)
        # aleta
        A=[(xo-.03,y+math.cos(t)*(wr+.012),z+math.sin(t)*(wr+.012)) for t in[pi*(-.05+1.1*i/14) for i in range(15)]];tube(mat,A,.022,n=6)
    return o
def cabina(mat,L,wb,wt,zb,zt,pil=(),rt=.05,roof=None):   # L=(y luna abajo, luna arriba, trasera arriba, trasera abajo)
    a,b_,c,d=L;e=.03
    V=[(s*wb,y,zb) for s in(-1,1) for y in(a,d)]+[(s*wt,y,zt) for s in(-1,1) for y in(b_,c)]
    poly(glass,V,[(0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6)])
    q=lambda t,p0,p1:Vector(p0).lerp(Vector(p1),t)
    B=lambda y0,z0,y1,z1,r=.05:tube(mat,[(wb+.012,y0,z0),(wt+.012,y1,z1)],r,n=6)
    B(a,zb-.02,b_,zt);B(d,zb-.02,c,zt,.06)
    for y,w in pil:pr(mat,[(y-w/2,zb-.03),(y+w/2,zb-.03),(y+w/2,zt+.01),(y-w/2,zt+.01)],.03,bevel=.006,seg=1).matrix_world=Matrix.Translation((wt+.02+(wb-wt)/2,0,0))@Matrix.Shear('XY',4,(0,0)) if False else Matrix.Translation((0,0,0))
    for y,w in pil:poly(mat,[(wb+k,y+s*w/2,zb-.03) for k in(-.02,.02) for s in(-1,1)]+[(wt+k,y+s*w/2,zt+.01) for k in(-.02,.02) for s in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6)],bevel=.006)
    rm=roof or mat;y0,y1=b_-.05,c+.05
    loft(rm,[[(s*(wt+.03)*k,y,zt+dz) for s,k,dz in((-1,1,-.02),(1,1,-.02),(1,1.0,.02),(1,.88,rt),(1,.4,rt+.018),(-1,.4,rt+.018),(-1,.88,rt),(-1,1.0,.02))] if 0<i<3 else [(s*(wt+.03)*k*.98,y,zt+dz*.45) for s,k,dz in((-1,1,-.02),(1,1,-.02),(1,1.0,.02),(1,.88,rt),(1,.4,rt+.018),(-1,.4,rt+.018),(-1,.88,rt),(-1,1.0,.02))] for i,y in enumerate((y0,y0+.12,y1-.12,y1))])
    tube(rub,[(wb+.02,a,zb),(wb+.02,d,zb)],.014,n=4)
def limpia(a,z,w):
    for x in(.25,.8):tube(hole,[(x*w,a-.02,z+.02),(x*w-.42,a+.12,z+.15)],.009,n=4)
def espejo(mat,y,z,w):b(mat,(.17,.07,.13),(w+.09,y,z),bevel=.02);tube(mat,[(w-.02,y+.04,z-.07),(w+.05,y+.01,z-.03)],.014,n=4);b(glass,(.14,.01,.10),(w+.09,y+.036,z),bevel=0)
def tirador(y,z,w):b(chrome,(.03,.15,.03),(w+.008,y,z),bevel=.008)
# ================= CAMIONETA =================
obj('Vehicle_Pickup','x');KX[0]=0*DX
P=pintura('azul',(.085,.215,.30),[(-.98,.45,1.12),(.32,.45,1.12),(.46,.6,1.2)],[(1.02,-2.3,-1.0)],.85,low=(.70,(.42,.41,.37)))
ST=[(-2.60,1.00,.98,.46),(-2.50,1.06,1.06,.40),(-2.1,1.085,1.10,.38),(-1.05,1.10,1.15,.36),(.42,1.10,1.16,.36),(.43,1.10,1.16,.36),(1.6,1.10,1.16,.38),(2.32,1.08,1.16,.42),(2.38,1.06,1.14,.46)]
W=[(-1.72,.43),(1.42,.43)];o=caja(P,ST,W,.50,.42,1.10)
c=poly(interior,[(s*.92,y,z) for s in(-1,1) for y in(.56,2.30) for z in(.70,1.4)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);cut(o,c)
for y,z in W:rueda(y,z,.43,.27,1.08)
for i in range(6):b(interior,(1.8,.03,.02),(0,.75+i*.28,.71),bevel=.005)
b(tela,(.62,.9,.34),(.30,1.55,.86),(.06,.1,.3),bevel=.10,seg=2);tube(P,[(1.02,.52,1.19),(1.02,2.32,1.18)],.035,n=6)
cabina(P,(-1.02,-.52,.30,.40),1.0,.83,1.15,1.72,[(.24,.13)]);limpia(-1.0,1.16,1)
b(hole,(1.62,.05,.30),(0,-2.60,.80),bevel=.01)
for i in range(4):b(chrome,(1.60,.03,.022),(0,-2.632,.69+i*.073),bevel=.004)
for i in range(5):b(chrome,(.02,.03,.28),(.15+i*.17-.02,-2.628,.80),bevel=.003)
b(chrome,(.32,.05,.30),(.86,-2.615,.80),bevel=.02);cyl(farol,.115,.06,(.86,-2.635,.81),(pi/2,0,0),n=16,bevel=.01);b(ambar,(.24,.03,.06),(.86,-2.63,.60),bevel=.008)
pr(chrome,[(-2.72,.42),(-2.72,.58),(-2.62,.62),(-2.50,.60),(-2.50,.40),(-2.62,.38)],2.16,bevel=.02);b(placa,(.36,.02,.15),(0,-2.735,.50),bevel=.005)
pr(chrome,[(2.36,.44),(2.36,.60),(2.50,.60),(2.50,.44)],2.10,bevel=.02);b(rojo,(.07,.05,.30),(1.0,2.375,.86),bevel=.01);b(P,(1.86,.03,.52),(0,2.385,.86),bevel=.012);b(P,(1.5,.02,.26),(0,2.40,.86),bevel=.01);b(hole,(.24,.02,.06),(0,2.402,1.03),bevel=.005)
espejo(P,-.80,1.26,1.0);tirador(.18,.98,1.10);b(iron,(1.7,4.6,.12),(0,-.1,.42),bevel=.02)
# ================= DEPORTIVO =================
obj('Vehicle_Sports','x');KX[0]=1*DX
P=pintura('amarillo',(.52,.30,.025),[(-.86,.42,1.0),(.62,.42,1.0),(2.05,.98,1.3)],[(.36,-1.1,.9)],.70,stripe=(.13,.42))
ST=[(-2.80,1.02,.72,.40),(-2.72,1.14,.84,.34),(-2.3,1.23,.93,.31),(-1.5,1.27,.99,.30),(-.9,1.26,1.02,.30),(.5,1.25,1.04,.30),(1.35,1.29,1.08,.31),(2.1,1.27,1.10,.34),(2.55,1.20,1.10,.42),(2.66,1.14,1.06,.52)]
W=[(-1.78,.42),(1.55,.43)];caja(P,ST,W,.50,.46,1.29)
rueda(-1.78,.42,.42,.28,1.23);rueda(1.55,.43,.43,.32,1.26)
cabina(P,(-1.0,-.18,.72,1.86),1.08,.82,1.03,1.52,[(.66,.10)],rt=.045);limpia(-.98,1.04,1.05)
poly(P,[(k,y,z) for k in(1.06,.86) for y,z in((.75,1.05),(1.95,1.05),(.72,1.50))]+[],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)],bevel=.008)
b(hole,(1.9,.05,.22),(0,-2.785,.60),bevel=.02)
for i in range(3):b(iron,(1.86,.03,.014),(0,-2.80,.54+i*.06),bevel=.003)
for x in(.70,.93):cyl(chrome,.105,.05,(x,-2.79,.61),(pi/2,0,0),n=16);cyl(farol,.088,.06,(x,-2.80,.61),(pi/2,0,0),n=16,bevel=.008)
pr(P,[(-2.90,.30),(-2.92,.42),(-2.80,.46),(-2.66,.44),(-2.60,.30)],2.20,bevel=.03);pr(hole,[(-2.90,.24),(-2.90,.30),(-2.4,.30),(-2.4,.24)],2.1,bevel=.01)
b(ambar,(.18,.03,.05),(.95,-2.91,.38),bevel=.008);b(P,(.42,.62,.09),(.0,-1.75,1.02),(-.05,0,0),bevel=.03,seg=2);b(hole,(.30,.02,.05),(0,-2.06,1.03),bevel=.004)
pr(P,[(2.36,1.09),(2.46,1.25),(2.74,1.29),(2.74,1.25),(2.56,1.09)],2.24,bevel=.012)
b(hole,(2.0,.04,.20),(0,2.665,.86),bevel=.015)
for x in(.42,.66,.90):b(rojo,(.21,.03,.14),(x,2.685,.86),bevel=.012)
pr(P,[(2.56,.44),(2.56,.66),(2.70,.66),(2.72,.44)],2.26,bevel=.03);b(placa,(.36,.02,.15),(0,2.725,.55),bevel=.005)
for x in(.55,.68):cyl(chrome,.042,.22,(x,2.66,.36),(pi/2,0,0),n=10);cyl(hole,.032,.224,(x,2.664,.36),(pi/2,0,0),n=10)
espejo(P,-.62,1.14,1.12);tirador(.42,.86,1.245);b(iron,(1.9,4.7,.10),(0,0,.37),bevel=.02)
# ================= FURGÓN =================
obj('Vehicle_Truck','x',.8);KX[0]=2*DX
P=pintura('crema',(.42,.40,.33),[(-1.35,.5,1.42),(-.52,.5,1.42)],[(1.30,-2.1,-.5)],.8,low=(.92,(.045,.15,.10)));Q=pintura('cajon',(.46,.45,.40),[],[(1.62,-.4,3)],.75)
ST=[(-2.10,1.04,1.06,.50),(-2.02,1.12,1.20,.44),(-1.72,1.16,1.40,.42),(-.52,1.18,1.46,.42),(-.44,1.18,1.46,.44)]
W=[(-1.30,.45)];caja(P,ST,W,.52,.44,1.18);rueda(-1.30,.45,.45,.28,1.16);rueda(1.75,.45,.45,.36,1.24)
cabina(P,(-1.78,-1.32,-.56,-.46),1.08,.94,1.43,2.14,[(-.60,.16)],rt=.06);limpia(-1.76,1.44,1.08)
o=pr(Q,[(-.40,.74),(-.40,2.62),(3.02,2.62),(3.02,.74)],2.58,bevel=.03);b(hole,(1.6,3.3,.24),(0,1.3,.62),bevel=.02)
c=lathe(hole,[(.86,.54),(1.6,.54)],n=24,ax='x',at=(0,1.75,.45));cut(o,c)
for y in(-.38,3.0):b(iron,(2.62,.07,1.92),(0,y,1.68),bevel=.015) if False else None
for z in(.76,2.60):
    b(iron,(.05,3.44,.07),(1.285,1.31,z),bevel=.012);b(iron,(2.6,.05,.07),(0,-.40,z),bevel=.012);b(iron,(2.6,.05,.07),(0,3.03,z),bevel=.012)
for y in(-.38,3.01):b(iron,(.07,.07,1.9),(1.27,y,1.68),bevel=.015)
for i in range(8):b(Q,(.02,.05,1.76),(1.294,.02+i*.375,1.68),bevel=.006)
b(iron,(1.0,.03,1.6),(.53,3.03,1.70),bevel=.015);b(Q,(.94,.03,1.52),(.53,3.045,1.70),bevel=.01);tube(chrome,[(.12,3.075,1.0),(.12,3.075,2.4)],.016,n=5);b(chrome,(.05,.05,.12),(.12,3.075,1.6),bevel=.01)
b(iron,(.8,.6,.20),(0,.4,2.70),bevel=.03,seg=2);b(hole,(.7,.02,.12),(0,.095,2.70),bevel=.004)
b(hole,(1.3,.04,.30),(0,-2.11,.80),bevel=.02)
for i in range(4):b(iron,(1.28,.03,.03),(0,-2.13,.69+i*.073),bevel=.005)
b(iron,(.30,.04,.26),(.83,-2.09,.80),bevel=.02);b(farol,(.24,.04,.18),(.83,-2.11,.82),bevel=.02);b(ambar,(.24,.03,.05),(.83,-2.11,.67),bevel=.006)
pr(iron,[(-2.19,.42),(-2.19,.60),(-2.05,.62),(-2.0,.42)],2.24,bevel=.025);b(placa,(.36,.02,.15),(0,-2.20,.51),bevel=.005)
b(iron,(2.2,.12,.12),(0,3.0,.56),bevel=.02);b(rojo,(.16,.03,.10),(.95,3.065,.60),bevel=.008);b(iron,(1.4,4.9,.12),(0,.4,.48),bevel=.02);b(iron,(.40,.7,.34),(.98,.55,.52),bevel=.03)
for z in(1.55,1.86):tube(iron,[(1.10,-1.62,z),(1.30,-1.66,z+.03)],.012,n=4)
b(iron,(.05,.12,.42),(1.30,-1.66,1.72),bevel=.015);b(glass,(.04,.01,.36),(1.30,-1.598,1.72),bevel=0);tirador(-.68,1.18,1.18)
obj(None)
salir(sc,'carros',RES,dict(hueco=(.95,0),goma=(.88,0),cromo=(.22,.85),hierro=(.6,.3),llanta=(.35,.6),vidrio=(.06,.35),faro=(.10,.1),piloto=(.15,0),ambar=(.2,0),placa=(.5,0),interior=(.9,0),lona=(.95,0),azul=(.30,.22),amarillo=(.24,.22),crema=(.34,.15),cajon=(.5,.1)),LD=.55)
