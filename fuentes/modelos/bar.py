from lib import *
sc=start();pi=math.pi
old=wood('o',(.17,.105,.06),(.30,.20,.12));dark=wood('d',(.075,.045,.026),(.14,.085,.05),(.24,.16,.1));grey=wood('g',(.11,.10,.085),(.22,.20,.175),(.36,.33,.28));frm=wood('f',(.12,.095,.068),(.22,.18,.135))
stl=paint('s',(.24,.25,.26),.9);sack=cloth('c',(.30,.25,.16));red=paint('r',(.35,.05,.03),.7);blood=plain('bl',(.10,.004,.004),.7)
# marco y puerta (el frente mira a -y)
for x in(-.78,.78):box(frm,(.15,.2,2.36),(x,0,1.18),bevel=.012)
box(frm,(1.74,.22,.16),(0,0,2.42),(0,.012,0),bevel=.012)
for i in range(5):box(dark,(.272,.05,2.2+R.uniform(-.05,.03)),(-.56+i*.28,.045,1.11),bevel=.007)
for z in(.35,1.95):box(dark,(1.36,.035,.13),(0,.085,z),bevel=.006)
cyl(stl,.035,.05,(.5,-.005,1.05),(pi/2,0,0),n=12,bevel=.008);box(stl,(.08,.012,.2),(.5,.015,1.02),bevel=.004)
def nail(x,y,z):cyl(stl,.014,.014,(x,y,z),(pi/2,0,0),n=6,smooth=False)
def plank(z,L,W,a,m,x=0,y=-.115,tip=False):
    T=.036;bm=bmesh.new();n=5
    if tip:
        # punta astillada
        top=[(-L/2,W/2)];pts=[(-L/2,-W/2),(L/2-.02,-W/2),(L/2+.07,-W*.28),(L/2-.05,-W*.1),(L/2+.11,W*.12),(L/2-.01,W*.27),(L/2+.05,W/2),(-L/2,W/2)]
        f=bm.faces.new([bm.verts.new((p[0],-T/2,p[1])) for p in pts]);e=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,vec=(0,T,0),verts=[v for v in e['geom'] if isinstance(v,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);finish(bm,m,(x,y,z),(0,a,0),grain=0)
    else:
        bm.free();box(m,(L,T,W),(x,y,z),(R.uniform(-.02,.02),a,0),bevel=.007,jit=.004,grain=0)
    for s in(-1,1):
        px=s*(.58 if abs(a)>.5 else .78);zz=z-math.sin(a)*(px-x)
        if abs(px-x)<L/2:
            for k in(-.25,.25):nail(px+R.uniform(-.02,.02),y-T/2-.006,zz+k*W)
plank(.62,1.86,.2,.07,old);plank(1.0,1.80,.17,-.13,grey);plank(1.33,1.9,.19,.05,old,y=-.118);plank(1.68,1.35,.18,-.10,frm,x=-.2,tip=True);plank(2.02,1.84,.17,.09,grey)
plank(1.2,2.15,.15,.86,dark,y=-.158)
# chapa ondulada clavada
bm=bmesh.new();n=22;W=.62;H=.62;v=[[bm.verts.new((-W/2+W*i/n,math.sin(i*pi/2)*.014+y,z)) for i in range(n+1)] for y,z in((0,-H/2),(0,H/2),(.006,H/2),(.006,-H/2))]
for a,b in((0,1),(1,2),(2,3),(3,0)):
    for i in range(n):bm.faces.new((v[a][i],v[a][i+1],v[b][i+1],v[b][i]))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces);finish(bm,stl,(.42,-.165,1.58),(0,.1,0));[nail(.42+a,-.185,1.58+b) for a in(-.25,.25) for b in(-.24,.24)]
# puntales detrás
for x in(-.45,.45):box(old,(.1,.07,1.55),(x,.32,.72),(.42,0,0),bevel=.008)
# sacos
def sackf(x,y,z,rz,s=1):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=14,v_segments=10,radius=1)
    for q in bm.verts:
        c=q.co;f=lambda t,p:math.copysign(abs(t)**p,t);q.co=Vector((f(c.x,.42)*.27*s,f(c.y,.5)*.14*(1+.12*abs(c.x)**3),f(c.z,.6)*.082*(1-.55*abs(c.x)**3)))+Vector((0,0,R.uniform(-.006,.006)))
    finish(bm,sack,(x,y,z),(R.uniform(-.06,.06),R.uniform(-.06,.06),rz),smooth=True)
    for e in(-1,1):box(dark,(.012,.22,.012),(x+math.cos(rz)*e*.225*s,y+math.sin(rz)*e*.225*s,z+.052),(0,0,rz),bevel=0)
for i,x in enumerate((-.62,-.1,.42)):sackf(x+.05,-.27+R.uniform(-.02,.02),.085,R.uniform(-.12,.12))
for x in(-.36,.17):sackf(x,-.25,.235,R.uniform(-.15,.15))
sackf(.72,-.22,.235,.5,.8)
# alambre de púas arriba
pts=[(-.85+i*1.7/60,-.03+math.cos(i*.9)*.075,2.58+math.sin(i*.9)*.075) for i in range(61)];tube(stl,pts,.0055,4)
for i in range(3,60,5):p=pts[i];box(stl,(.05,.005,.005),p,(R.uniform(0,3),R.uniform(0,3),0),bevel=0);box(stl,(.005,.005,.05),p,(R.uniform(0,3),0,0),bevel=0)
bake(sc,'barricada');shot(sc,'barricada',(2.0,-3.9,1.75),(0,0,1.22))
