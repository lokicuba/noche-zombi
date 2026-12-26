# Zombis nuevos a partir de los dibujos de referencia (frente + perfil): python zombis.py zombie_chubby_original.glb policia|corredor|enfermera|vecino|gordo|obrero|podrido
# El superviviente usa su propio esqueleto: python zombis.py survivor.glb superviviente
# La silueta de frente da el ancho, la de perfil el fondo, y los dos dibujos se envuelven como textura. Esqueleto y animaciones: Quaternius (CC0).
import sys,json,struct,io,numpy as np
from PIL import Image
SRC,NAME=sys.argv[1:3];pi=np.pi
C={
'policia':dict(top=55,gnd=972,cx=569,sx=1462,hip=600,foot=108,H=1.86,
  torso=[(228,46,1420,1500),(244,92,1385,1510),(262,122,1372,1518),(290,126,1360,1530),(330,121,1353,1545),(380,118,1362,1558),(430,117,1372,1562),(478,114,1380,1560),(492,116,1384,1552),(545,122,1384,1556),(562,116,1390,1548),(600,114,1398,1536),(622,108,1404,1530),(638,66,1420,1515)],
  arm=[(462,262,40,1440),(438,286,50,1440),(414,318,50,1438),(388,356,47,1436),(372,378,40,1436),(350,402,40,1440),(318,436,40,1458),(285,466,36,1478),(258,492,24,1494)],elbow=5,
  legc=[(560,512),(640,500),(720,490),(800,484),(860,478),(910,474),(972,452)],knee=745,ankle=915,head=(56,268),neck=215,hs=1.14,hand=.74,
  eyes=((542,157),(596,157)),eyez=6,spine=(505,400),skin=((325,425),(345,450)),tip=(212,575),back=.42),
'corredor':dict(top=48,gnd=992,cx=569,sx=1466,hip=575,foot=95,H=1.84,
  torso=[(218,34,1424,1494),(236,62,1412,1494),(256,84,1402,1500),(285,86,1396,1510),(320,80,1396,1522),(370,81,1405,1527),(430,75,1412,1528),(480,80,1408,1530),(515,86,1408,1528),(560,92,1412,1522),(585,94,1420,1520),(600,60,1428,1512)],
  arm=[(490,256,26,1448),(468,278,34,1448),(449,312,31,1448),(430,346,28,1446),(408,384,28,1446),(384,420,27,1450),(358,456,25,1470),(336,484,21,1488),(322,506,19,1498)],elbow=4,
  legc=[(560,522),(640,512),(720,506),(800,496),(870,491),(920,490),(992,472)],knee=725,ankle=930,head=(46,240),neck=212,hs=1.14,hand=.66,
  eyes=((546,132),(592,132)),eyez=6,spine=(490,380),skin=((442,296),(462,322)),tip=(296,575),back=.35),
'enfermera':dict(top=54,gnd=982,cx=569,sx=1466,hip=600,foot=100,H=1.74,
  torso=[(226,40,1424,1500),(244,66,1414,1512),(264,94,1402,1526),(292,100,1394,1540),(330,90,1394,1554),(370,85,1398,1557),(420,78,1406,1552),(455,82,1404,1550),(500,103,1396,1554),(560,116,1387,1556),(620,125,1382,1557),(660,130,1380,1556),(684,130,1384,1554)],
  arm=[(482,270,22,1448),(462,290,32,1448),(441,322,39,1448),(420,358,42,1446),(404,384,30,1446),(378,412,30,1452),(348,444,28,1470),(322,470,25,1488),(304,490,20,1500)],elbow=5,
  legc=[(560,518),(640,510),(720,504),(800,497),(870,492),(915,488),(982,474)],knee=745,ankle=920,head=(56,264),neck=218,hs=1.14,hand=.62,
  eyes=((543,162),(595,162)),eyez=6,spine=(505,390),skin=((352,414),(376,440)),tip=(270,560),back=.45),
'vecino':dict(top=57,gnd=973,cx=569,sx=1462,hip=562,foot=92,H=1.80,
  torso=[(204,34,1414,1490),(222,62,1402,1498),(244,86,1389,1504),(270,98,1383,1511),(300,98,1381,1517),(340,95,1383,1521),(380,91,1387,1525),(440,93,1386,1529),(490,98,1384,1531),(530,99,1386,1532),(542,98,1394,1518),(570,100,1405,1517),(596,70,1414,1508)],
  arm=[(478,258,26,1440),(456,284,34,1440),(437,316,32,1440),(420,342,31,1440),(403,362,30,1442),(385,380,30,1444),(350,420,29,1458),(320,454,26,1474),(303,476,20,1486)],elbow=5,
  legc=[(560,518),(640,509),(700,503),(760,495),(820,493),(880,491),(910,490),(973,470)],knee=735,ankle=920,head=(57,232),neck=208,hs=1.14,hand=.66,
  eyes=((549,129),(590,129)),eyez=5,spine=(475,375),skin=((280,486),(304,506)),tip=(263,543),back=.42,nk=(32,1436,1492),ch=198,leg=(49,1408,1506),lim=(52,1418),pelo=((66,56,46),(84,72,58),(52,44,36))),
'gordo':dict(top=57,gnd=973,cx=569,sx=1452,hip=605,foot=113,H=1.82,
  torso=[(206,50,1388,1509),(222,84,1352,1511),(244,108,1338,1508),(275,122,1328,1532),(310,126,1326,1555),(350,130,1332,1570),(390,136,1341,1592),(430,141,1342,1604),(470,143,1343,1606),(500,141,1339,1600),(525,139,1336,1582),(560,142,1340,1557),(600,141,1360,1542),(630,110,1372,1532),(644,70,1400,1515)],
  arm=[(455,235,34,1410),(432,264,44,1408),(412,300,46,1406),(398,330,44,1406),(380,356,43,1408),(358,380,42,1412),(330,420,36,1430),(300,448,28,1450),(282,470,22,1462)],elbow=5,
  legc=[(560,504),(640,495),(700,489),(760,480),(820,479),(880,475),(910,470),(973,455)],knee=760,ankle=925,head=(57,240),neck=212,hs=1.12,hand=.76,
  eyes=((547,129),(592,129)),eyez=5,spine=(505,395),skin=((300,415),(328,440)),tip=(241,548),back=.35,nk=(53,1386,1499),ch=212,leg=(66,1372,1532),lim=(54,1398)),
'obrero':dict(top=56,gnd=972,cx=569,sx=1508,hip=570,foot=91,H=1.86,
  torso=[(212,34,1456,1534),(228,72,1444,1528),(250,96,1437,1533),(280,98,1427,1553),(320,97,1424,1566),(360,97,1424,1573),(400,98,1424,1576),(450,98,1422,1579),(495,98,1424,1580),(503,95,1431,1572),(530,97,1434,1566),(560,99,1441,1559),(590,99,1451,1557),(606,66,1458,1550)],
  arm=[(478,262,22,1484),(459,288,34,1484),(443,318,33,1482),(428,340,30,1480),(414,360,26,1480),(394,382,26,1482),(366,420,24,1492),(332,456,19,1510),(314,478,16,1522)],elbow=5,
  legc=[(560,518),(640,509),(700,503),(760,496),(820,494),(880,491),(910,489),(972,461)],knee=745,ankle=920,head=(56,240),neck=214,hs=1.14,hand=.66,
  eyes=((549,145),(590,145)),eyez=5,spine=(480,380),skin=((376,370),(396,394)),tip=(283,555),back=.40,nk=(35,1480,1541),ch=208,leg=(50,1450,1556),lim=(54,1456)),
'podrido':dict(top=56,gnd=973,cx=569,sx=1462,hip=555,foot=79,H=1.80,
  torso=[(204,34,1414,1488),(222,70,1402,1484),(246,92,1393,1497),(280,92,1388,1516),(320,88,1393,1521),(350,83,1398,1525),(390,79,1404,1516),(420,64,1408,1511),(445,70,1406,1514),(470,81,1401,1517),(520,88,1402,1517),(560,91,1413,1517),(588,68,1420,1510)],
  arm=[(484,250,20,1444),(466,278,30,1442),(452,310,30,1440),(438,340,26,1438),(416,362,21,1438),(403,382,20,1440),(375,420,19,1454),(346,458,14,1478),(333,478,13,1488)],elbow=5,
  legc=[(560,520),(640,513),(700,509),(760,502),(820,501),(850,499),(880,498),(910,498),(973,483)],knee=712,ankle=920,head=(56,232),neck=204,hs=1.14,hand=.66,
  eyes=((549,121),(590,121)),eyez=7,spine=(465,365),skin=((372,402),(388,428)),tip=(386,406),back=.42,nk=(27,1438,1484),ch=192,leg=(43,1420,1508),lim=(50,1422),pelo=((72,68,60),(88,83,74),(56,52,46))),
'superviviente':dict(top=57,gnd=973,cx=569,sx=1464,hip=565,foot=96,H=1.78,
  torso=[(196,38,1420,1492),(214,76,1406,1494),(240,98,1393,1512),(275,108,1384,1523),(320,107,1382,1535),(360,106,1384,1539),(410,106,1386,1542),(460,110,1381,1546),(520,112,1383,1548),(532,110,1391,1546),(542,104,1396,1534),(575,109,1407,1524),(600,70,1414,1518)],
  arm=[(466,250,28,1440),(445,278,36,1440),(425,308,36,1440),(408,334,35,1440),(392,358,34,1442),(372,378,33,1444),(335,416,26,1462),(306,442,20,1482),(288,462,17,1494)],elbow=5,
  legc=[(560,516),(640,501),(700,500),(760,492),(820,488),(880,485),(910,483),(973,461)],knee=730,ankle=920,head=(57,228),neck=204,hs=1.12,hand=.64,
  eyes=((548,131),(590,131)),eyez=4,spine=(480,375),skin=((268,480),(288,498)),tip=(246,526),back=.40,nk=(33,1432,1495),ch=194,leg=(52,1413,1519),lim=(52,1420),pelo=((44,37,32),(58,49,42),(34,29,26)))}[NAME]
IM=np.asarray(Image.open(f'ref_zombi_{NAME}.png').convert('RGB')).astype(float);BG=np.median(IM[:40].reshape(-1,3),0);MS=np.abs(IM-BG).max(2)>14
if NAME=='obrero':MS[900:]&=(np.ptp(IM[900:],2)>9)|(IM[900:].max(2)<75)   # sin la sombra del suelo
MS=(sum(np.roll(np.roll(MS,i,0),j,1) for i in(-1,0,1) for j in(-1,0,1))>=5)
# el fondo gris se rellena con el color de la figura más cercano de la fila, para que no se cuele en los bordes
_e=MS.copy()
for _ in range(3):_e&=np.roll(_e,1,0)&np.roll(_e,-1,0)&np.roll(_e,1,1)&np.roll(_e,-1,1)
for y in range(1024):
    for lo,hi in((0,1100),(1100,2048)):
        q=np.flatnonzero(_e[y,lo:hi])+lo
        if len(q):
            x=np.arange(lo,hi);k=np.clip(np.searchsorted(q,x),1,len(q)-1) if len(q)>1 else np.zeros(len(x),int);nn=np.where(np.abs(q[k]-x)<np.abs(q[k-1]-x),q[k],q[k-1]);IM[y,lo:hi]=IM[y,nn]
NV='nk' in C   # los cinco de la segunda tanda
if NV:   # hombros algo más llenos y brazo metido dentro del tronco
    C['arm'][0]=(C['arm'][0][0]+17,C['arm'][0][1]-9,C['arm'][0][2]+4,C['arm'][0][3])
    C['torso']=[(y,w+(8 if 225<=y<=262 else 0),a,b) for y,w,a,b in C['torso']]
mpp=C['H']/(C['gnd']-C['top']);cx,gnd=C['cx'],C['gnd']
def tex(px,py):   # muestreo bilineal
    px=np.clip(px,0,2046.);py=np.clip(py,0,1022.);i=px.astype(int);j=py.astype(int);a=(px-i)[...,None];b=(py-j)[...,None]
    return (IM[j,i]*(1-a)+IM[j,i+1]*a)*(1-b)+(IM[j+1,i]*(1-a)+IM[j+1,i+1]*a)*b
def span(y,seed,lo,hi,gap=9):   # tramo de silueta que contiene a la semilla
    r=np.flatnonzero(MS[int(min(max(y,0),1023)),lo:hi])+lo
    if len(r)==0:return None
    s=np.split(r,np.flatnonzero(np.diff(r)>gap)+1);q=min(s,key=lambda q:0 if q[0]<=seed<=q[-1] else min(abs(q[0]-seed),abs(q[-1]-seed)));return q[0],q[-1]
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def smooth(v,k):
    v=np.asarray(v,float);p=np.pad(v,k,mode='edge');w=np.hanning(2*k+3)[1:-1];return np.convolve(p,w/w.sum(),'valid')
# ---------- esqueleto
b=open(SRC,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:]
CT={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def rd(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];d=np.dtype(CT[a['componentType']]);k=NC[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride') or d.itemsize*k
    r=np.frombuffer(B[o:o+st*(a['count']-1)+d.itemsize*k]+bytes(st),'u1')[:st*a['count']].reshape(a['count'],st)[:,:d.itemsize*k];return np.frombuffer(r.tobytes(),d).reshape(a['count'],k)
N=J['nodes'];ID={o.get('name'):i for i,o in enumerate(N)};PA={c:i for i,o in enumerate(N) for c in o.get('children',[])};SK=J['skins'][0];JN=SK['joints']
def q2m(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def m2q(m):
    K=np.array([[m[0,0]-m[1,1]-m[2,2],0,0,0],[m[0,1]+m[1,0],m[1,1]-m[0,0]-m[2,2],0,0],[m[0,2]+m[2,0],m[1,2]+m[2,1],m[2,2]-m[0,0]-m[1,1],0],[m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1],m[0,0]+m[1,1]+m[2,2]]])/3
    w,v=np.linalg.eigh(K,UPLO='L');return v[:,-1]
IBM={j:np.linalg.inv(rd(SK['inverseBindMatrices'])[k].reshape(4,4).T) for k,j in enumerate(JN)}
R0={N[j]['name']:m[:3,:3]/np.linalg.norm(m[:3,:3],axis=0) for j,m in IBM.items()};P0={N[j]['name']:m[:3,3] for j,m in IBM.items()}
R1={k:v.copy() for k,v in R0.items()};P1={}
def W(px,py,sx=None):return np.array([(px-cx)*mpp,(gnd-py)*mpp,((sx if sx else C['sx'])-C['sx'])*mpp+Z0])
s=((gnd-C['hip'])*mpp-.02)/(P0['UpperLeg.L'][1]-.02);xs=C['foot']*mpp/P0['Foot.L'][0];Z0=P0['Foot.L'][2]*s
low=[k for k in P0 if k.startswith(('Root','Foot','Body','UpperLeg','LowerLeg','PoleT'))]
for k in low:P1[k]=P0[k]*np.array([xs,s,s])
a1,a2=C['spine'];cz=lambda y:float(np.interp(y,[t[0] for t in C['torso']],[(t[2]+t[3])/2 for t in C['torso']]))
hy=(C['head'][0]+C['head'][1])/2
for k,p in(('Hips',W(cx,C['hip']-20,cz(C['hip'])-8)),('Abdomen',W(cx,a1,cz(a1)-10)),('Torso',W(cx,a2,cz(a2)-10)),('Neck',W(cx,C['neck']+22,cz(240))),('Head',W(cx,C['neck']-4,cz(230)+4))):P1[k]=p
for k in P0:
    if k.startswith(('Top','Bottom','Tongue','Eyelid')):P1[k]=P1['Head']+(P0[k]-P0['Head'])
def rot(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
ARM=C['arm'];EL=C['elbow'];QF={}
for sd,mir in(('R',0),('L',1)):
    f=lambda t:W(2*cx-t[0] if mir else t[0],t[1],t[3])
    u,e,w=f(ARM[1]),f(ARM[EL]),f(ARM[-1]);P1['Shoulder.'+sd]=W(cx+(1 if mir else -1)*28,a2-70,cz(300)-6);P1['UpperArm.'+sd]=u;P1['LowerArm.'+sd]=e
    WR=P0['Middle1.'+sd]   # la muñeca original
    Qu=rot(P0['LowerArm.'+sd]-P0['UpperArm.'+sd],e-u);Qf=rot(WR-P0['LowerArm.'+sd],w-e);R1['UpperArm.'+sd]=Qu@R0['UpperArm.'+sd];R1['LowerArm.'+sd]=Qf@R0['LowerArm.'+sd];QF[sd]=(Qf,WR,w)
    for k in P0:
        if k.endswith('.'+sd) and k[:5] in('Pinky','Middl','Index','Thumb'):P1[k]=w+Qf@(P0[k]-WR)*C['hand'];R1[k]=Qf@R0[k]
# ---------- malla: tubos con sección de superelipse
V=[];NO=[];UV=[];JI=[];JW=[];TR=[];AT=np.zeros((1024,1024,3));AT[:]=90;jid={N[j]['name']:k for k,j in enumerate(JN)}
def add(P,F,uv,wf,flip=None,Nn=None):
    P=np.asarray(P);F=np.asarray(F,int);o=sum(len(v) for v in V)
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    if Nn is None:
        Nn=np.zeros_like(P);[np.add.at(Nn,F[:,i],fn) for i in range(3)]
        key={}  # une normales de la costura
        for i,p in enumerate(np.round(P,5)):key.setdefault(tuple(p),[]).append(i)
        for g in key.values():
            if len(g)>1:Nn[g]=Nn[g].sum(0)
    Nn=Nn*np.where(Nn[:,1:2]<0,np.array([1,.3,1.]),1.) if len(Nn)>300 else Nn;Nn=Nn/np.maximum(np.linalg.norm(Nn,axis=1,keepdims=True),1e-9);V.append(P);NO.append(Nn);UV.append(np.asarray(uv));TR.append(F+o)
    for i,p in enumerate(P):
        w=wf(i,p);w=sorted(((k,x) for k,x in w.items() if x>.01),key=lambda t:-t[1])[:4];t=sum(x for _,x in w);w+=[(w[0][0],0)]*(4-len(w));JI.append([jid[k] for k,_ in w]);JW.append([x/t for _,x in w])
def grid(nr,nc,out=True):
    F=[]
    for i in range(nr-1):
        for j in range(nc-1):
            a=i*nc+j;q=a+nc;F+=[(a,q,a+1),(a+1,q,q+1)]
    return F
def rect(r,u,v):x,y,w,h=r;return np.stack([(x+3+u*(w-6))/1024,(y+3+v*(h-6))/1024],-1)
def paint(r,fn):   # rellena un parche del atlas: fn(theta -pi..pi, v 0..1) -> color
    x,y,w,h=r;u=(np.arange(w)-3+.5)/(w-6);v=(np.arange(h)-3+.5)/(h-6);T,VV=np.meshgrid((np.clip(u,0,1)*2-1)*pi,np.clip(v,0,1));AT[y:y+h,x:x+w]=fn(T,VV)
EX=.86
def sec(th):   # superelipse: x (derecha) y z (frente) de -1 a 1
    return np.sign(np.sin(th))*np.abs(np.sin(th))**EX,np.sign(np.cos(th))*np.abs(np.cos(th))**EX
def loft(rows,xc,hw,zb,zf,r,wf,nc=17,color=None,bump=None,cap=True):
    # rows: alturas en píxeles; xc,hw: centro y medio ancho; zb,zf: espalda y frente en el perfil
    th=np.linspace(-pi,pi,nc);X,Z=sec(th);P=[];uv=[];y0,y1=rows[0],rows[-1]
    for i,y in enumerate(rows):
        zc=(zb[i]+zf[i])/2;d=(zf[i]-zb[i])/2;px=xc[i]+hw[i]*X;pz=zc+d*Z
        if bump is not None:px,pz=bump(y,px,pz,th)
        P+=[W(a,y,q) for a,q in zip(px,pz)];uv.append(rect(r,(th+pi)/(2*pi),np.full(nc,(y-y0)/(y1-y0))))
    F=grid(len(rows),nc);uv=list(np.concatenate(uv))
    if cap:
        for i,fl in((0,0),(len(rows)-1,1)):
            c=len(P);P.append(np.mean(P[i*nc:i*nc+nc-1],0));uv.append(uv[i*nc+nc//2]);F+=[(c,i*nc+j,i*nc+j+1) if not fl else (c,i*nc+j+1,i*nc+j) for j in range(nc-1)]
    add(P,F,uv,wf);paint(r,lambda T,Q:color(T,y0+Q*(y1-y0)))
    return P
ip=lambda y,t,k:np.interp(y,[q[0] for q in t],[q[k] for q in t])
# tronco
T_=C['torso'];rows=np.array([t[0] for t in T_]);rows=np.unique(np.concatenate([rows,(rows[1:]+rows[:-1])/2])).astype(float)
Yj={k:gnd-P1[k][1]/mpp for k in('Hips','Abdomen','Torso','Neck','Head')}
def spine(y):
    ks=['Hips','Abdomen','Torso','Neck'];ys=[Yj['Hips']-10,(Yj['Hips']+Yj['Abdomen'])/2-20,(Yj['Abdomen']+Yj['Torso'])/2-10,Yj['Neck']+4]
    y=float(y)
    if y>=ys[0]:return {'Hips':1.}
    if y<=ys[3]:return {'Neck':.5,'Torso':.5}
    for a in range(3):
        if ys[a+1]<=y<=ys[a]:t=float(sm(ys[a],ys[a+1],-y) if False else (ys[a]-y)/(ys[a]-ys[a+1]));return {ks[a]:1-t,ks[a+1]:t}
def wt(i,p):
    y=gnd-p[1]/mpp;px=p[0]/mpp;w=spine(y);k=float(sm(.55,1,abs(px)/110)*sm(400,290,y) if False else np.clip((abs(px)-55)/60,0,1)*np.clip((390-y)/90,0,1))*.55
    if k>0:w={a:x*(1-k) for a,x in w.items()};w['Shoulder.'+('L' if px>0 else 'R')]=k
    t=float(np.clip((y-C['hip']+15)/90,0,1))*(.62 if NAME=='enfermera' else .3)*min(1,abs(px)/45)
    if t>0:w={a:x*(1-t) for a,x in w.items()};w['UpperLeg.'+('L' if px>0 else 'R')]=t
    return w
def ctorso(T,Y):
    a=np.abs(T);t=np.where(a<pi/2,a/(pi/2),(pi-a)/(pi/2));f=.45*np.sin(t*pi/2)+.55*t;bk=C['back']+(1-C['back'])*f;k=sm(pi/2*.96,pi/2*1.12,a);f=f*(1-k)+bk*k
    Yb=np.where((a>pi/2*1.04)&(Y>385)&(Y<505),300+(Y-385)*.7,Y) if NAME=='gordo' else Y;return tex(cx+np.sign(T)*f*ip(Y,T_,1)*.93,Yb)
loft(rows,np.full(len(rows),cx),ip(rows,T_,1),ip(rows,T_,2),ip(rows,T_,3),(0,0,512,512),wt,nc=21,color=ctorso)
# cabeza
h0,h1=C['head'];hr=np.concatenate([[h0,h0+4,h0+11],np.linspace(h0+22,h1,15)]);ay=np.arange(h0,h1+1)
ex_=lambda y,a,b:(lambda q:(q[0]+a,q[-1]+a) if len(q) else None)(np.flatnonzero(MS[y,a:b]));fr=np.array([(ex_(y,cx-84,cx+84) if y<236 else span(y,cx,cx-60,cx+60)) or (cx-20,cx+20) for y in ay]);sd=np.array([span(y,1480,1340,1600) or (1470,1490) for y in ay])
nk=Yj['Neck']-14
FX0,FX1=smooth(fr[:,0],7),smooth(fr[:,1],7);S0r,S1r=smooth(sd[:,0],7),smooth(sd[:,1],2);
if NAME=='obrero':sd[(ay>104)&(ay<136),1]=1566;S1r=smooth(sd[:,1],2)
S1s=smooth(sd[:,1],20)
if NAME!='policia':
    # cuello: bajo la barbilla manda la tabla del cuello
    pass
nw,ns0,ns1={'policia':(44,1428,1506),'corredor':(33,1428,1492),'enfermera':(33,1436,1500)}.get(NAME) or C['nk'];ch={'policia':240,'corredor':210,'enfermera':237}.get(NAME) or C['ch']
kk=sm(ch-8,ch+8,ay.astype(float));FX0=FX0*(1-kk)+(cx-nw)*kk;FX1=FX1*(1-kk)+(cx+nw)*kk;S0r=np.maximum(S0r,0)*(1-kk)+ns0*kk;S1r=S1r*(1-kk)+ns1*kk;S1s=S1s*(1-kk)+ns1*kk
if NAME=='enfermera':   # el moño va aparte: la nuca no llega hasta él
    S0r=np.maximum(S0r,1409)*(1-kk)+ns0*kk;lim=sm(56,100,ay.astype(float));FX0=np.maximum(FX0,cx-68);FX1=np.minimum(FX1,cx+68)
if NAME=='corredor':FX0=np.maximum(FX0,cx-56);FX1=np.minimum(FX1,cx+56);S0r=np.maximum(S0r,1424)
if 'lim' in C:
    w_,b_=C['lim'];FX0=np.maximum(FX0,cx-w_);FX1=np.minimum(FX1,cx+w_);S0r=np.maximum(S0r,b_)*(1-kk)+ns0*kk
hi=lambda y,a:np.interp(y,ay,a);hs=C['hs'];hcz=float(np.mean([ns0,ns1]))
def big(y,px,pz):k=1+(hs-1)*float(sm(ch+14,ch-26,-y) if False else np.clip((ch+14-y)/40,0,1));return cx+(px-cx)*k,hcz+(pz-hcz)*k
def hb(y,px,pz,th):
    e=(hi(y,S1r)-hi(y,S1s))*(NAME!='policia');f=np.cos(th)>0;pz=pz+f*e*np.exp(-((px-cx)/13)**2)
    for ex,ey in C['eyes']:
        if NAME!='policia':pz=pz-f*C['eyez']*np.exp(-((px-ex)/10)**2-((y-ey)/11)**2)
    return big(y,px,pz)
hw=(hi(hr,FX1)-hi(hr,FX0))/2;hx=(hi(hr,FX1)+hi(hr,FX0))/2;hw[0]*=.45;hx[0]=hx[1]
z0,z1=hi(hr,S0r),hi(hr,S1s);zc=(z0[1]+z1[1])/2;z0[0]=zc+(z0[0]-zc)*.45;z1[0]=zc+(z1[0]-zc)*.45
def chead(T,Y):
    a=np.abs(T);X,Z=sec(T);xm=(hi(Y,FX0)+hi(Y,FX1))/2;w=(hi(Y,FX1)-hi(Y,FX0))/2;c1=tex(xm+w*X*.95,Y)
    q0,q1=hi(Y,S0r),hi(Y,S1s);bz=np.clip(a,0,pi*(.66 if NAME=='gordo' else .80));Zs=np.sign(np.cos(bz))*np.abs(np.cos(bz))**EX;Zs=np.minimum(Zs,.42) if NV else Zs;c2=tex((q0+q1)/2+(q1-q0)/2*Zs*.93,Y)
    if NAME=='policia':
        pass
    k=sm(*((.86,1.12) if NAME=='policia' else (.72,1.02) if NV else (.9,1.2)),a)[...,None];return c1*(1-k)+c2*k
# la cabeza se construye a escala natural y se agranda un poco desde el cuello (altura incluida)
yb=ch+14
def grow(P):
    P=np.array(P);o=W(cx,yb,hcz)[1];P[:,1]=np.where(P[:,1]>o,o+(P[:,1]-o)*hs,P[:,1]);return P
n0=len(V)
loft(hr,hx,hw,z0,z1,(512,0,512,256),lambda i,p:(lambda t:{'Head':1-t,'Neck':t*.7,'Torso':t*.3})(float(np.clip((gnd-p[1]/mpp-ch+4)/22,0,1))),nc=25,color=chead,bump=hb)
V[n0]=grow(V[n0])
def hp(px,py,sx):x,z=big(py,np.array(px,float),np.array(sx,float));return grow([W(float(x),py,float(z))])[0]
# piernas y zapatos
lr=np.unique(np.concatenate([np.linspace(C['hip']-25,C['ankle']-30,11),np.linspace(C['ankle']-25,gnd-1,9)]))
LC=C['legc'];sel=lambda y:float(ip(y,LC,1))
for sd_,mir,r in(('R',0,(0,512,256,512)),('L',1,(256,512,256,512))):
    A=[];
    for y in range(int(lr[0]),gnd):
        c=sel(y);c=2*cx-c if mir else c;q=span(y,c,*((cx,cx+175) if mir else (cx-175,cx)),gap=6) if y>655 else None
        half={'policia':57,'corredor':47,'enfermera':50}.get(NAME) or C['leg'][0]
        if NAME=='enfermera' and y<700:q=None
        if q is None or q[1]-q[0]>150:q=(c-half,c+half)
        z=span(y,1450,1340,1600,gap=12) if y>650 else None
        if NAME=='enfermera' and y<695:z=None
        A.append((*q,*(z or ({'policia':(1408,1530),'corredor':(1420,1518),'enfermera':(1420,1518)}.get(NAME) or C['leg'][1:]))))
    A=np.array(A,float)
    if NV:   # el empeine: la punta del zapato empieza abajo, no a media caña
        y_=np.arange(int(lr[0]),gnd);i0=int(np.argmin(abs(y_-868)));l_=A[i0,3]+(y_-868)*.55;m_=(y_>868)&(y_<928);A[m_,3]=np.minimum(A[m_,3],l_[m_])
    A=np.stack([smooth(A[:,i],6) for i in range(4)],1);yy=np.arange(int(lr[0]),gnd);g=lambda y,i:np.interp(y,yy,A[:,i])
    half=(g(lr,1)-g(lr,0))/2;z0_,z1_=g(lr,2),g(lr,3)
    def wl(i,p,sd_=sd_):
        y=gnd-p[1]/mpp;k=float(np.clip((y-C['knee']+28)/56,0,1));f=float(np.clip((y-C['ankle']+22)/44,0,1));t=float(np.clip((C['hip']+45-y)/80,0,1))*.55
        w={'UpperLeg.'+sd_:(1-k)*(1-t),'LowerLeg.'+sd_:k*(1-f),'Foot.'+sd_:f,'Hips':t};return w
    def cleg(T,Y,g=g):
        a=np.abs(T);X,Z=sec(T);c1=tex((g(Y,0)+g(Y,1))/2+(g(Y,1)-g(Y,0))/2*X*.9,Y);bz=np.clip(a,0,pi*.82);Zs=np.sign(np.cos(bz))*np.abs(np.cos(bz))**EX;c2=tex((g(Y,2)+g(Y,3))/2+(g(Y,3)-g(Y,2))/2*Zs*.92,Y)
        k=sm(.95,1.25,a)
        if NAME=='enfermera':k=k*sm(692,704,Y)
        else:k=k*(sm(640,730,Y) if NV else sm(645,665,Y))
        return c1*(1-k[...,None])+c2*k[...,None]
    if NAME=='enfermera':
        old=cleg;cleg=lambda T,Y,o=old:o(T,np.maximum(Y,706.))
    loft(lr,(g(lr,1)+g(lr,0))/2,half,z0_,z1_,r,wl,nc=13,color=cleg)
# brazos: tubo a lo largo del eje medido en el dibujo
hz=[];src=J['meshes'][(next((o for o in N if 'Chubby' in o.get('name','') and 'mesh' in o),None) or next(o for o in N if 'mesh' in o and 'skin' in o))['mesh']];parts=[(rd(p['attributes']['POSITION']),rd(p['attributes']['JOINTS_0']),rd(p['attributes']['WEIGHTS_0']),rd(p['indices']).ravel()) for p in src['primitives']]
mn=next(o for o in N if 'mesh' in o and J['meshes'][o['mesh']] is src);print('nodo malla',{k:v for k,v in mn.items() if k!='name'})
ar=np.array(ARM,float);d_=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(ar[:,:2],axis=0).T))]);tt=np.linspace(0,d_[-1],13);AX=np.stack([np.interp(tt,d_,smooth(ar[:,i],1) if i>9 else ar[:,i]) for i in range(4)],1)
for sd_,mir,r in(('R',0,(512,256,160,384)),('L',1,(672,256,160,384))):
    ax=AX.copy()
    if mir:ax[:,0]=2*cx-ax[:,0]
    tg=np.gradient(ax[:,:2],axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);nm=np.stack([-tg[:,1],tg[:,0]],1)
    lo=[];hi_=[]
    for q,m_ in zip(ax,nm):
        o=[]
        for sg in(-1,1):
            k=0
            while k<q[2] and MS[int(q[1]+sg*k*m_[1]),int(q[0]+sg*k*m_[0])]:k+=1
            o.append(max(k,q[2]*.55)-1)
        lo.append(o[0]);hi_.append(o[1])
    lo,hi_=smooth(lo,1),smooth(hi_,1);nc=11;th=np.linspace(-pi,pi,nc);X,Z=sec(th);P=[];uv=[]
    for i,(q,m_) in enumerate(zip(ax,nm)):
        c=(hi_[i]-lo[i])/2;h=(hi_[i]+lo[i])/2;e=(.6 if NV else .35) if i==0 else 1.
        for x,z in zip(X,Z):P.append(W(q[0]+m_[0]*(c+h*x*e),q[1]+m_[1]*(c+h*x*e),q[3]+h*z*.95*e))
        uv.append(rect(r,(th+pi)/(2*pi),np.full(nc,i/12)))
    F=grid(13,nc);
    # sentido de las caras hacia fuera
    P=np.array(P);f0=F[len(F)//2];ctr=P[(6*nc):(6*nc+nc-1)].mean(0);nn=np.cross(P[f0[1]]-P[f0[0]],P[f0[2]]-P[f0[0]])
    if nn@(P[f0[0]]-ctr)<0:F=[(a,c_,b_) for a,b_,c_ in F]
    uv=np.concatenate(uv);tE=d_[EL]/d_[-1]
    def wa(i,p,sd_=sd_):
        t=(i//nc)/12;k=float(np.clip((t-tE+.11)/.22,0,1));h=float(np.clip((.16-t)/.16,0,1))*.6;return {'UpperArm.'+sd_:(1-k)*(1-h),'LowerArm.'+sd_:k,'Shoulder.'+sd_:h*(1-k)}
    add(P,F,uv,wa)
    def carm(T,Q,ax=ax,nm=nm,lo=lo,hi_=hi_):
        X,Z=sec(T);t=Q*12;g=np.arange(13);f=lambda a:np.interp(t,g,a);c=(f(hi_)-f(lo))/2;h=(f(hi_)+f(lo))/2*.84;return tex(f(ax[:,0])+f(nm[:,0])*(c+h*X),f(ax[:,1])+f(nm[:,1])*(c+h*X))
    paint(r,carm)
    # mano del modelo original, colocada en la muñeca
    Qf,WR,w=QF[sd_];sg=1 if mir else -1
    for p,j_,w_,ix in parts:
        nmj=np.array([N[JN[k]]['name'] for k in range(len(JN))]);dom=nmj[j_[np.arange(len(p)),w_.argmax(1)]];wx=abs(P0['LowerArm.'+sd_][0])+.86*(abs(WR[0])-abs(P0['LowerArm.'+sd_][0]))
        ok=np.array([(k.endswith('.'+sd_) and (k[:5] in('Pinky','Middl','Index','Thumb') or (k.startswith('LowerArm') and abs(q[0])>wx))) for k,q in zip(dom,p)]);T3=ix.reshape(-1,3);T3=T3[ok[T3].all(1)]
        if len(T3)<20:continue
        us,inv=np.unique(T3,return_inverse=True);T3=inv.reshape(-1,3);q=p[us];Pn=w+(q-WR)@Qf.T*C['hand']
        _a=np.clip((np.abs(q[:,0])-wx)/.10,0,1)[:,None];_x=(Pn-w)@(Qf[:,0]*1.);_ax=w+_x[:,None]*Qf[:,0];Pn=_ax+(Pn-_ax)*(.62+.38*_a);al=np.clip((np.abs(q[:,0])-wx)/(np.abs(q[:,0]).max()-wx),0,1);ac=(q[:,2]-q[:,2].min())/np.ptp(q[:,2]);uvh=rect((832,256,192,192),ac,al)
        jj,ww=j_[us],w_[us];add(Pn,T3,uvh,lambda i,_:{N[JN[a]]['name']:float(x) for a,x in zip(jj[i],ww[i]) if x>0});print('mano',sd_,len(T3))
(x0,y0),(x1,y1)=C['skin'];x,y=np.meshgrid(np.linspace(0,1,192),np.linspace(0,1,192));q=tex(x0+(x1-x0)*(.5-.5*np.cos(x*pi*3)),y0+(y1-y0)*(.5-.5*np.cos(y*pi*2)));tp=tex(np.array([float(C['tip'][0])]),np.array([float(C['tip'][1])]))[0];k=sm(.35,.95,y)[...,None]*.8;AT[256:448,832:1024]=q*(1-k)+(tp*(.75+.25*q/ q.mean((0,1))))*k
# ---------- piezas propias de cada uno
def sw(i,c):   # muestra lisa con algo de grano
    X0=832+(i%6)*32;Y0=448+(i//6)*32;rg=np.random.default_rng(i);AT[Y0:Y0+32,X0:X0+32]=np.clip(np.array(c)*(1+rg.normal(0,.07,(32,32,1))),0,255);return ((X0+16)/1024,(Y0+16)/1024)
def box(px,py,hw_,hh,z0,z1,bone,uvc=None,taper=.86):   # bolsillo: la cara de delante toma su trozo del dibujo
    P=[];uv=[];F=[]
    def tuv(x,y):
        X=(x-cx)/(ip(y,T_,1)*.93);t=np.linspace(0,1,200);f=.45*np.sin(t*pi/2)+.55*t;a=np.interp(abs(X),f,t)*pi/2*np.sign(X);return rect((0,0,512,512),(a+pi)/(2*pi),(y-rows[0])/(rows[-1]-rows[0]))
    cs=[(-1,-1),(1,-1),(1,1),(-1,1)];A=[W(px+a*hw_,py+b_*hh,z0) for a,b_ in cs];Bf=[W(px+a*hw_*taper,py+b_*hh*taper,z1) for a,b_ in cs]
    ua=[tuv(px+a*hw_*.97,py+b_*hh*.97) for a,b_ in cs];ub=[tuv(px+a*hw_*.8,py+b_*hh*.8) for a,b_ in cs]
    P+=Bf;uv+=ub;F+=[(0,2,1),(0,3,2)]
    for i in range(4):
        j=(i+1)%4;o=len(P);P+=[A[i],A[j],Bf[j],Bf[i]];uv+=[ua[i],ua[j],ub[j],ub[i]];F+=[(o,o+2,o+1),(o,o+3,o+2)]
    P=np.array(P);c=P.mean(0)
    F=[f if np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]])@(P[list(f)].mean(0)-c)>0 else (f[0],f[2],f[1]) for f in F]
    add(P,F,uv,lambda i,p:spine(py))
def ball(c,rad,uvc,bone,nu=10,nv=7):
    P=[];F=[]
    for i in range(nv):
        a=pi*i/(nv-1)
        for j in range(nu+1):t=2*pi*j/nu;P.append(c+np.array([np.sin(a)*np.cos(t)*rad[0],np.cos(a)*rad[1],np.sin(a)*np.sin(t)*rad[2]]))
    F=[(a,c_,b_) for a,b_,c_ in grid(nv,nu+1)];uv=[(uvc[0]+.012*np.cos(j),uvc[1]+.012*np.sin(j)) for j in range(len(P))];add(P,F,uv,lambda i,p:{bone:1.})
def cone(a,b,ra,uvc,bone,n=5):
    d=b-a;d=d/np.linalg.norm(d);u=np.cross(d,[.3,.2,.9]);u/=np.linalg.norm(u);v=np.cross(d,u);P=[a+ra*(np.cos(2*pi*k/n)*u+np.sin(2*pi*k/n)*v) for k in range(n)]+[b];F=[(k,(k+1)%n,n) for k in range(n)];add(P,F,[uvc]*len(P),lambda i,p:{bone:1.})
def strip(pts,wd,rc,bone,two=True):   # tira de tela: pts en espacio del modelo, wd vector de ancho
    P=[];uv=[];n=len(pts)
    for i,p in enumerate(pts):
        for k in(-1,1):P.append(p+wd*k);uv.append((rc[0]+(k+1)/2*rc[2],rc[1]+i/(n-1)*rc[3]))
    F=grid(n,2);add(P,F,uv,lambda i,p:{bone:1.} if isinstance(bone,str) else bone);add(P,[(a,c_,b_) for a,b_,c_ in F],uv,lambda i,p:{bone:1.})
rgn=lambda x,y,w,h:((x)/1024,(y)/1024,w/1024,h/1024)
rng=np.random.default_rng(4)
if NAME=='policia':
    f=lambda y:float(ip(y,T_,3))
    for x,y,a,h,d in((488,430,21,42,17),(526,430,21,42,20),(610,430,21,42,20),(650,430,21,42,17),(605,345,16,29,12),(640,345,16,29,11),(516,344,33,28,8),(490,531,20,30,14),(648,531,22,30,14),(569,529,23,18,9)):box(x,y,a,h,f(y)-26-(abs(x-cx)>60)*14,f(y)-2+d-(abs(x-cx)>60)*13,None)
    # funda en la cadera y visera del casco
    dk=sw(0,(38,38,40));
    for sg,h in((-1,.085),(1,.05)):ball(W(cx+sg*126,555,1450),np.array([.035,h,.06]),dk,'Hips',8,6)
    P=[];n=13
    for i in range(n):
        t=-1.75+3.5*i/(n-1)
        for y,o in((113,1),(114,4),(125,5),(127,1)):
            a=.5*(hi(y,FX1)-hi(y,FX0))+o;z_=(hi(y,S0r)+hi(y,S1s))/2;d=(hi(y,S1s)-hi(y,S0r))/2+o-2;P.append(hp(cx+a*np.sin(t),y,z_+d*np.cos(t)))
    F=[]
    for i in range(n-1):
        for k in range(3):a=i*4+k;F+=[(a,a+4,a+1),(a+1,a+4,a+5)]
    P=np.array(P);o=hp(cx,119,1480);F=[q if np.cross(P[q[1]]-P[q[0]],P[q[2]]-P[q[0]])@(P[list(q)].mean(0)-o)>-1e-9 else (q[0],q[2],q[1]) for q in F];add(P,F,[dk]*len(P),lambda i,p:{'Head':1.})
if NAME=='corredor':
    hc=[sw(i,c) for i,c in enumerate(((62,58,54),(78,73,67),(50,47,45)))]
    for k in range(46):   # mechones peinados hacia atrás y hacia abajo
        t=rng.uniform(-pi,pi);y=rng.uniform(56,84) if abs(t)<1.2 else rng.uniform(60,150 if abs(t)>2 else 100)
        a=(hi(y,FX1)-hi(y,FX0))/2*.9;zc_=(hi(y,S0r)+hi(y,S1s))/2;d=(hi(y,S1s)-hi(y,S0r))/2*.9;p=hp(cx+a*np.sin(t),y,zc_+d*np.cos(t));up=np.array([np.sin(t)*.8,.35 if y<78 else -.5,np.cos(t)*.8-.25]);up+=rng.normal(0,.2,3);up/=np.linalg.norm(up);cone(p-up*.012,p+up*rng.uniform(.03,.055),.021,hc[k%3],'Head')
    eq=sw(4,(150,140,110))
if NAME=='obrero':   # ala del casco
    am=sw(0,(196,150,34));P=[];n=17
    for i in range(n):
        t=-pi+2*pi*i/(n-1);f=max(0,np.cos(t))**2
        for y,o in((117,-3),(121,7+17*f),(126,8+18*f),(128,-3)):
            a=.5*(hi(y,FX1)-hi(y,FX0))+min(o,9);z_=(hi(y,S0r)+hi(y,S1s))/2;d=(hi(y,S1s)-hi(y,S0r))/2+o;P.append(hp(cx+a*np.sin(t),y,z_+d*np.cos(t)))
    F=[]
    for i in range(n-1):
        for k in range(3):a=i*4+k;F+=[(a,a+4,a+1),(a+1,a+4,a+5)]
    P=np.array(P);o=hp(cx,122,1512);F=[q if np.cross(P[q[1]]-P[q[0]],P[q[2]]-P[q[0]])@(P[list(q)].mean(0)-o)>-1e-9 else (q[0],q[2],q[1]) for q in F];add(P,F,[am]*len(P),lambda i,p:{'Head':1.})
if 'pelo' in C:   # mechones cortos
    hc=[sw(i,c) for i,c in enumerate(C['pelo'])];largo=NAME=='podrido'
    for k in range(40):
        t=rng.uniform(-pi,pi);fr_=abs(t)<1.1
        y=rng.uniform(62,72) if fr_ else rng.uniform(64,150 if abs(t)>2 else 108)
        a=(hi(y,FX1)-hi(y,FX0))/2*.9;zc_=(hi(y,S0r)+hi(y,S1s))/2;d=(hi(y,S1s)-hi(y,S0r))/2*.9;p=hp(cx+a*np.sin(t),y,zc_+d*np.cos(t))
        up=np.array([np.sin(t)*.7,.3 if y<76 and not largo else -.9,np.cos(t)*.7]);up+=rng.normal(0,.15,3);up/=np.linalg.norm(up);cone(p-up*.012,p+up*(rng.uniform(.06,.11) if largo and not fr_ else rng.uniform(.025,.042)),.017,hc[k%3],'Head')
if NAME=='enfermera':
    hc=[sw(i,c) for i,c in enumerate(((58,53,55),(74,68,70),(46,42,44)))]
    c=hp(cx,96,1404);ball(c,np.array([.075,.075,.07]),hc[0],'Head',12,8)
    for k in range(14):
        d=rng.normal(0,1,3);d[2]-=.6;d/=np.linalg.norm(d);cone(c+d*.055,c+d*rng.uniform(.10,.14),.016,hc[k%3],'Head')
    for x,y,l in((506,140,.16),(630,150,.15),(516,170,.12),(622,120,.12)):
        p=hp(x,y,1500);cone(p,p+np.array([np.sign(x-cx)*.02,-l,.012]),.016,hc[1],'Head')
    # mascarilla colgando de una oreja
    w=96;h=72;xs_,ys_=np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h));o=np.array([126,190,208.])*(1-.10*np.abs(np.sin(ys_*pi*4)))[...,None];o[ys_<.08]=(225,232,236);o[ys_>.92]=(225,232,236);o*=1-.25*(sm(.55,.75,np.sin(xs_*9+ys_*5)*.5+.5)*sm(.4,1,ys_))[...,None];AT[512:512+h,832:832+w]=o
    a=hp(508,200,1492)+np.array([-.022,0,.02]);strip([a+np.array([-.012*np.sin(t*pi),-.13*t,.028*np.sin(t*pi)]) for t in np.linspace(0,1,5)],np.array([.030,.006,.034]),rgn(834,514,92,68),'Head')
    wh=sw(4,(214,220,224));e=hp(508,176,1476);cone(e,a,.004,wh,'Head',4)
    q=P1['LowerArm.L']+(QF['L'][2]-P1['LowerArm.L'])*.35;
    pts=[q+np.array([.0,.03,.055]),q+np.array([.02,-.03,.075]),q+np.array([.01,-.12,.07]),q+np.array([.015,-.22,.05])]
    for a_,b_ in zip(pts,pts[1:]):
        P=[];d=b_-a_;d/=np.linalg.norm(d);u=np.cross(d,[1,0,.2]);u/=np.linalg.norm(u);v=np.cross(d,u)
        for t in(a_,b_):P+=[t+.007*(np.cos(2*pi*k/4)*u+np.sin(2*pi*k/4)*v) for k in range(4)]
        add(P,[t for k in range(4) for t in((k,(k+1)%4,k+4),((k+1)%4,(k+1)%4+4,k+4))],[wh]*8,lambda i,p:{'LowerArm.L':1.})
# ---------- escribe el GLB
V_=np.concatenate(V).astype('<f4');N_=np.concatenate(NO).astype('<f4');U_=np.concatenate(UV).astype('<f4');F_=np.concatenate(TR);JI=np.array(JI,'u1');JW=np.array(JW,'<f4')
assert np.isfinite(V_).all() and np.isfinite(N_).all() and U_.min()>=0 and U_.max()<=1,(U_.min(),U_.max())
out=bytearray();bv=[];ac=[];memo={}
def wr(raw,tgt=None):
    while len(out)%4:out.append(0)
    v={'buffer':0,'byteOffset':len(out),'byteLength':len(raw)}
    if tgt:v['target']=tgt
    out.extend(raw);bv.append(v);return len(bv)-1
def acc(x,ty,ct,tgt=None,mm=False,norm=None):
    x=np.asarray(x);k=(x.tobytes(),ty,ct)
    if k in memo:return memo[k]
    a={'bufferView':wr(x.tobytes(),tgt),'componentType':ct,'count':len(x),'type':ty}
    if mm:a['min']=x.reshape(len(x),-1).min(0).tolist();a['max']=x.reshape(len(x),-1).max(0).tolist()
    ac.append(a);memo[k]=len(ac)-1;return memo[k]
prim={'attributes':{'POSITION':acc(V_,'VEC3',5126,34962,True),'NORMAL':acc(N_,'VEC3',5126,34962),'TEXCOORD_0':acc(U_,'VEC2',5126,34962),'JOINTS_0':acc(JI,'VEC4',5121,34962),'WEIGHTS_0':acc(JW,'VEC4',5126,34962)},'indices':acc(F_.ravel().astype('<u2'),'SCALAR',5123,34963),'material':0}
# reposo nuevo y animaciones adaptadas
newT={};oldT={};rat={}
for nme in P1:
    i=ID[nme];p=PA.get(i);pn=N[p]['name'] if p is not None and N[p].get('name') in P1 else None;oldT[nme]=np.array(N[i].get('translation',[0,0,0]),float)
    if pn is None:newT[nme]=oldT[nme]*np.array([xs,s,s]);rat[nme]=s;print('raíz',nme,oldT[nme]);continue
    if nme in low:
        loc=R0[pn].T@(P1[nme]-P1[pn]);d=R0[pn].T@(P0[nme]-P0[pn]);newT[nme]=loc;rat[nme]='low'
    else:newT[nme]=R1[pn].T@(P1[nme]-P1[pn]);rat[nme]=np.linalg.norm(P1[nme]-P1[pn])/max(np.linalg.norm(P0[nme]-P0[pn]),1e-6)
SC=np.array([xs,s,s])
for nme in P1:N[ID[nme]]['translation']=[float(x) for x in newT[nme]]
AN=[]
for a in J['animations']:
    S=[];Cn=[]
    for c in a['channels']:
        nd=N[c['target']['node']]['name'];pt=c['target']['path'];t=a['samplers'][c['sampler']];x=rd(t['output']).astype(float)
        if nd.startswith(('Top','Bottom','Tongue','Eyelid')) or nd not in P1:continue
        if pt=='scale' and np.abs(x-1).max()<1e-3:continue
        if pt=='translation':
            pn=N[PA[ID[nd]]]['name'] if ID[nd] in PA else None
            if rat[nd]=='low':
                M=R0[pn].T@np.diag(SC)@R0[pn] if nd in('Body',) or nd.startswith(('Foot','Pole','Upper','Lower')) else np.eye(3);x=newT[nd]+(x-oldT[nd])@M.T
            elif isinstance(rat[nd],float) and nd=='Root':x=x*SC
            else:x=newT[nd]+(x-oldT[nd])*min(rat[nd],1.6)
        x=x.astype('<f4');ti=rd(t['input']).astype('<f4')
        if t.get('interpolation','LINEAR')!='CUBICSPLINE' and np.abs(x-x[0]).max()<1e-4:x=x[:1];ti=ti[:1]
        S.append({'interpolation':t.get('interpolation','LINEAR'),'input':acc(ti,'SCALAR',5126,None,True),'output':acc(x,'VEC4' if x.shape[1]==4 else 'VEC3',5126)});Cn.append({'sampler':len(S)-1,'target':c['target']})
    AN.append({'name':a['name'],'samplers':S,'channels':Cn})
I=[]
for j in JN:
    nme=N[j]['name'];m=np.eye(4);m[:3,:3]=R1[nme];m[:3,3]=P1[nme];I.append(np.linalg.inv(m).T.ravel())
# en el reposo guardado también giran los brazos, para que coincida con la malla
for nme in P1:
    p=PA.get(ID[nme]);pn=N[p]['name'] if p is not None and N[p].get('name') in P1 else None
    if pn and (nme.startswith(('UpperArm','LowerArm','Pinky','Middle','Index','Thumb'))):N[ID[nme]]['rotation']=[float(x) for x in m2q(R1[pn].T@R1[nme])]
SK['inverseBindMatrices']=acc(np.array(I,'<f4'),'MAT4',5126);SK.pop('skeleton',None)
im=Image.fromarray(np.clip(AT,0,255).astype('u1'));im.save(f'out/{NAME}.png');bio=io.BytesIO();im.save(bio,'JPEG',quality=88,optimize=True);iv=wr(bio.getvalue())
# un solo nodo de malla, colgado de donde estaba el original
keep=ID[mn['name']];rm=[i for i,o in enumerate(N) if 'mesh' in o and i!=keep]
for o in N:
    if 'children' in o:o['children']=[c for c in o['children'] if c not in rm]
for sc in J['scenes']:sc['nodes']=[c for c in sc['nodes'] if c not in rm]
for i in rm:N[i]={'name':'vacio%d'%i}
N[keep]={'name':'Zombi_'+NAME,'mesh':0,'skin':0}
G={'asset':{'version':'2.0','generator':'zombis.py'},'scene':0,'scenes':J['scenes'],'nodes':N,'skins':[SK],'animations':AN,'meshes':[{'name':'Zombi_'+NAME,'primitives':[prim]}],'materials':[{'name':'Zombi_'+NAME,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.85}}],'textures':[{'source':0,'sampler':0}],'samplers':[{'magFilter':9729,'minFilter':9987}],'images':[{'mimeType':'image/jpeg','bufferView':iv}]}
while len(out)%4:out.append(0)
G['bufferViews']=bv;G['accessors']=ac;G['buffers']=[{'byteLength':len(out)}];js=json.dumps(G,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
f=f'out/zombie_{NAME}.glb';open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(out))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(out),0x004E4942)+out)
hz=lambda e:[round(float(x),3) for x in e]
print('##',NAME,'tri',len(F_),'KB',(28+len(js)+len(out))//1024,'alto',round(float(np.ptp(V_[:,1])),2),'s',round(s,2),'xs',round(xs,2),'OJOS',[hz(hp(ex,ey,float(hi(ey,S1s))-(6 if NAME!='policia' else 2))) for ex,ey in C['eyes']])
