# El Carnicero: jefe hecho sobre el esqueleto y las animaciones del zombi gordo (Quaternius, CC0)
import bpy,sys,os
sys.path.insert(0,os.environ.get('LIB','.'))
from lib import *
import lib
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SRC,RES=sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 1024
sc=start();bpy.ops.import_scene.gltf(filepath=SRC);pi=math.pi
for o in [o for o in bpy.data.objects if o.name=='Icosphere']:bpy.data.objects.remove(o)
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');arm.data.pose_position='REST'
# hueso propio para la cuchilla: así no agranda la caja de impacto del brazo
bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT');e=arm.data.edit_bones.new('Cuchilla.R');e.head=(-.95,.2,1.3);e.tail=(-.95,0,1.3);e.parent=arm.data.edit_bones['LowerArm.R'];bpy.ops.object.mode_set(mode='OBJECT')
ms=[o for o in bpy.data.objects if o.type=='MESH'];body=next(o for o in ms if o.name=='Zombie_Chubby')
bpy.ops.object.select_all(action='DESELECT')
for o in ms:o.select_set(True)
bpy.context.view_layer.objects.active=body;bpy.ops.object.join();bpy.context.view_layer.update()
me=body.data;W=body.matrix_world.copy();Wi=W.inverted()
for a in list(me.color_attributes):me.color_attributes.remove(a)
if me.uv_layers:me.uv_layers[0].name='viejo'
grp={g.index:g.name for g in body.vertex_groups}
def dom(v):return max(((g.weight,grp[g.group]) for g in v.groups),default=(0,''))[1]
D=[dom(v) for v in me.vertices]
# --- volumen: brazos gruesos, barriga y joroba
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
for v,d in zip(me.vertices,D):
    p=W@v.co;ax=abs(p.x);side=1 if p.x>0 else -1
    if ax>.27 and p.z>1.1 and not d.startswith('Head'):
        k=1+sm(.27,.45,ax)*(.55 if side<0 else .4)*(1-.35*sm(.6,.9,ax));p.y=.2+(p.y-.2)*k;p.z=1.31+(p.z-1.31)*k
    if p.z<1.12 and p.z>.45:
        q=sm(.45,.75,p.z)*(1-sm(.85,1.12,p.z));p.x*=1+.16*q;p.y=.15+(p.y-.15)*(1+(.32 if p.y<.15 else .1)*q)
    if p.y>.25 and p.z>1:p.y+=.10*sm(1,1.25,p.z)*(1-sm(1.45,1.62,p.z));
    if d.startswith(('UpperLeg','LowerLeg')) and p.z<.42:
        c=.21*side;k=1+.22*sm(.05,.2,p.z);p.x=c+(p.x-c)*k;p.y=.13+(p.y-.13)*k
    v.co=Wi@p
# --- puño derecho cerrado sobre el mango
HC=Vector((-.965,.2,1.262));KN=-.945
for v,d in zip(me.vertices,D):
    if d.endswith('.R') and d[:5] in('Pinky','Middl','Index','Thumb'):
        p=W@v.co
        if d[:5]=='Thumb':
            if p.x<-.86:p.z-=.05
            p.y=max(p.y,.04)
        elif p.x<KN:
            r=max(.035,p.z-HC.z);s=(KN-p.x)*1.15;a=min(s/.062,3.9);p.x=KN-r*math.sin(a)*.9;p.z=HC.z+r*math.cos(a)
        v.co=Wi@p
        for g in list(v.groups):body.vertex_groups[g.group].remove([v.index])
        body.vertex_groups['LowerArm.R'].add([v.index],1,'REPLACE')
me.update();VW=[W@v.co for v in me.vertices];FW=[tuple(p.vertices) for p in me.polygons];TT=BVHTree.FromPolygons(VW,[f for f in FW if not any(D[i].startswith(('UpperArm','LowerArm')) or D[i][:5] in('Pinky','Middl','Index','Thumb') for i in f)]);T=BVHTree.FromPolygons(VW,FW);kd=KDTree(len(VW))
for i,c in enumerate(VW):kd.insert(c,i)
kd.balance()
def hit(o,d):
    r=T.ray_cast(Vector(o),Vector(d).normalized());return r[0],r[1]
# --- materiales
img=next(i for i in bpy.data.images if i.size[0]>0)
def piel(g):
    uv=g.n('ShaderNodeUVMap',uv_map='viejo').outputs[0];t=g.n('ShaderNodeTexImage',image=img,inp={0:uv}).outputs[0];s=g.n('ShaderNodeSeparateColor',inp={0:t});r,gg,b=s.outputs[0],s.outputs[1],s.outputs[2]
    esp=g.m('GREATER_THAN',b,g.m('MULTIPLY',r,1.15))   # lo azul es la piel
    n1=g.noise(g.pos,4.2,6);c=g.mix(g.step(n1,.35,.68),(.34,.30,.215),(.20,.215,.145))
    c=g.mix(g.m('MULTIPLY',g.step(g.noise(g.pos,7.5,5,.7),.54,.68),.75),c,(.20,.055,.065))       # moratones
    vo=g.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',inp={'Vector':g.n('ShaderNodeVectorMath',operation='ADD',inp={0:g.pos,1:g.scale(g.n('ShaderNodeTexNoise',inp={'Vector':g.pos,'Scale':6.}).outputs[1],(.16,.16,.16))}).outputs[0],'Scale':5.5}).outputs[0]
    c=g.mix(g.m('MULTIPLY',g.m('SUBTRACT',1,g.step(vo,.0,.045)),g.m('MULTIPLY',g.step(g.noise(g.pos,2.4),.45,.6),.6)),c,(.075,.05,.105))   # venas
    c=g.mix(g.m('MULTIPLY',g.step(g.noise(g.pos,38,3),.62,.72),.5),c,(.42,.33,.2))
    z=g.n('ShaderNodeSeparateXYZ',inp={0:g.pos});ax=g.m('ABSOLUTE',z.outputs[0])
    sg=g.m('ADD',g.noise(g.scale(g.pos,(1,1,.55)),6.5,7,.7),g.m('ADD',g.m('MULTIPLY',g.step(ax,.62,.95),.17),g.m('MULTIPLY',g.m('MULTIPLY',g.step(z.outputs[2],1.0,1.2),g.step(ax,.32,.12)),.10)))
    len_=g.m('MULTIPLY',g.m('GREATER_THAN',r,g.m('MULTIPLY',b,2.6)),g.step(z.outputs[2],1.0,1.05));otro=g.mix(g.m('MULTIPLY',len_,.0 if False else 1.0),g.mix(.45,t,(.03,.02,.015)),g.mix(g.noise(g.pos,20),(.20,.035,.04),(.09,.012,.016)));c=g.mix(esp,otro,c)
    return g.mix(g.m('MULTIPLY',g.step(sg,.60,.66),.88),c,(.085,.006,.005))
P=mk('piel',piel);me.materials.clear();me.materials.append(P)
for p in me.polygons:p.material_index=0;p.use_smooth=True
def cuero(g):
    c=g.mix(g.step(g.noise(g.pos,9,6,.7),.35,.7),(.115,.062,.032),(.20,.125,.07));c=g.mix(g.m('MULTIPLY',g.step(g.edge(.012),.02,.2),.6),c,(.30,.21,.13))
    z=g.n('ShaderNodeSeparateXYZ',inp={0:g.pos}).outputs[2]
    s=g.m('ADD',g.noise(g.scale(g.pos,(1.5,1.5,.55)),4.5,7,.68),g.m('MULTIPLY',g.m('SUBTRACT',.8,z),.10))
    c=g.mix(g.m('MULTIPLY',g.step(s,.56,.64),.85),c,(.12,.007,.005));return g.mix(g.m('MULTIPLY',g.step(s,.66,.71),.9),c,(.045,.003,.003))
AP=mk('cuero',cuero);iron=paint('hierro',(.13,.135,.14),1.0,(.33,.32,.31),.012);chain=paint('cadena',(.17,.165,.16),.9,(.4,.38,.36),.01);dark=plain('negro',(.012,.01,.01),.2);strap=plain('correa',(.07,.04,.022),.6)
def hueso(g):
    c=g.mix(g.noise(g.loc,12),(.56,.49,.34),(.34,.27,.16));return g.mix(g.m('MULTIPLY',g.step(g.noise(g.pos,9,5),.5,.62),.8),c,(.13,.012,.008))
BO=mk('hueso',hueso);WO=wood('mango',(.09,.05,.028),(.17,.10,.055))
def hoja(g):
    x=g.n('ShaderNodeSeparateXYZ',inp={0:g.pos}).outputs[0];filo=g.step(x,-1.225,-1.262)
    c=g.mix(g.step(g.noise(g.scale(g.pos,(3,22,3)),3,6),.3,.7),(.17,.17,.175),(.29,.285,.28));c=g.mix(g.m('MULTIPLY',g.step(g.noise(g.pos,8,7,.72),.52,.62),.8),c,(.17,.06,.022));c=g.mix(filo,c,(.55,.54,.52))
    s=g.m('ADD',g.noise(g.scale(g.pos,(.8,1.6,1)),6,7,.7),g.m('MULTIPLY',g.step(x,-1.02,-1.26),.13));return g.mix(g.m('MULTIPLY',g.step(s,.57,.62),.93),c,(.16,.007,.005))
HO=mk('hoja',hoja)
glow=bpy.data.materials.new('ojo');glow.use_nodes=True;nt=glow.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(1,.22,.02,1);nt.links.new(e.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
BON=[]
def reg(ob,b):BON.append((ob,b));return ob
def near(co):   # pesos del cuerpo más cercano
    w={}
    for _,i,d in kd.find_n(co,4):
        for g in me.vertices[i].groups:w[grp[g.group]]=w.get(grp[g.group],0)+g.weight/(d+.02)
    s=sum(w.values()) or 1;return dict(sorted(((k,x/s) for k,x in w.items()),key=lambda q:-q[1])[:4])
# --- máscara de hierro: copia de la parte alta de la cabeza, hacia fuera
bm=bmesh.new();mp={};dW=[Vector((0,.12,1.42))]
Zm=1.485
for f in me.polygons:
    c=sum((VW[i] for i in f.vertices),Vector())/len(f.vertices)
    if c.z>Zm and abs(c.x)<.34 and D[f.vertices[0]] in('Head','TopMouth','Neck','Torso'):
        for i in f.vertices:
            if i not in mp:
                q=VW[i]-dW[0];q=Vector((q.x*1.09,q.y*1.10,q.z*1.09));q.z=max(q.z,Zm-1.42-.02);mp[i]=bm.verts.new(q+dW[0])
        try:bm.faces.new([mp[i] for i in f.vertices])
        except ValueError:pass
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.004)
# el casco se cierra por fuera con la envolvente convexa: queda como chapa doblada
h=bmesh.ops.convex_hull(bm,input=bm.verts);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces or v in h['geom_interior']],context='VERTS');bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.normal.z<-.8 and f.calc_center_median().z<Zm+.03],context='FACES')
bmesh.ops.dissolve_limit(bm,angle_limit=.16,verts=bm.verts,edges=bm.edges);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
hv=[v.co.copy() for v in bm.verts];HT=BVHTree.FromBMesh(bm);reg(finish(bm,iron),'Head')
print('mascara',[(round(min(v[i] for v in hv),2),round(max(v[i] for v in hv),2)) for i in range(3)])
def mask(x,z):
    r=HT.ray_cast(Vector((x,-1,z)),Vector((0,1,0)));return r[0],r[1]
EYES=[]
for s in(-1,1):
    p,n=mask(s*.115,1.535)
    if p is None:print('sin mascara en',s);continue
    q=n.to_track_quat('-Y','Z').to_euler();reg(box(dark,(.115,.02,.042),p,(q.x,q.y-s*.24,q.z),bevel=.004),'Head');reg(box(glow,(.05,.02,.022),p+n*.006,(q.x,q.y-s*.24,q.z),bevel=.003),'Head');EYES.append([round(x,3) for x in p+n*.02])
    reg(box(iron,(.15,.03,.022),p+n*.012+Vector((0,0,.036)),(q.x,q.y-s*.38,q.z),bevel=.004),'Head')
print('OJOS',EYES)
for i in range(9):
    x=-.24+i*.06;p,n=mask(x,1.50)
    if p is not None and abs(abs(x)-.115)>.0:reg(cyl(chain,.011,.012,p,(pi/2,0,0),n=6,smooth=False),'Head')
# cresta de hierro soldada
p,_=T.ray_cast(Vector((0,.05,3)),Vector((0,0,-1)))[:2]
for i,(y,hh) in enumerate(((-.06,.07),(.03,.10),(.12,.11),(.21,.08))):
    r=HT.ray_cast(Vector((0,y,3)),Vector((0,0,-1)))[0]
    if r:reg(cyl(iron,.034,hh,r+Vector((0,0,hh*.42)),(-.25+i*.22,0,0),n=5,r2=.003,smooth=False),'Head')
# --- delantal
bm=bmesh.new();NX,NZ=12,13;V=[];zt,zb=1.0,.20;prev=[0]*(NX+1)
for j in range(NZ+1):
    z=zt+(zb-zt)*j/NZ;w=.25+.17*sm(0,.35,j/NZ);row=[]
    for i in range(NX+1):
        x=(-1+2*i/NX)*w;r=hit((x,-1.5,max(z,.52)),(0,1,0))[0];y=(r.y if r and r.y<.2 else .12)-.03
        if j==0:prev[i]=y
        y=min(y,prev[i]+.022);prev[i]=y;zz=z
        if j==NZ:zz+=R.uniform(-.035,.05)
        row.append(bm.verts.new((x,y-(.014*math.sin(i*1.9)*sm(.5,1,j/NZ)),zz)))
    V.append(row)
for j in range(NZ):
    for i in range(NX):
        if j==NZ-1 and i in(3,8):continue
        bm.faces.new((V[j][i],V[j+1][i],V[j+1][i+1],V[j][i+1]))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
if sum((f.normal.y for f in bm.faces))>0:bmesh.ops.reverse_faces(bm,faces=bm.faces)
bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=.012);ap=finish(bm,AP,smooth=True)
def apw(co):
    n=near(co)
    if co.z<.62:
        t=sm(.62,.25,co.z) if False else min(1,(.62-co.z)/.3);leg='UpperLeg.L' if co.x>0 else 'UpperLeg.R';k=min(1,abs(co.x)/.2)*.45*t;return {'Body':1-k,leg:k}
    return {k:x for k,x in n.items() if not k.startswith(('Upper','Lower'))} or {'Body':1}
reg(ap,apw)
# bolsillo y remaches
r=hit((.17,-1.5,.70),(0,1,0))[0];
for x,z in((-.23,.965),(.23,.965)):
    r=hit((x,-1.5,z),(0,1,0))[0];reg(cyl(chain,.02,.02,r+Vector((0,-.045,0)),(pi/2,0,0),n=8,smooth=False),near)
def around(c,nrm,n,off,up=Vector((0,0,1)),rng=None):
    nrm=Vector(nrm).normalized();a=nrm.cross(Vector((0,1,0))).normalized();b=nrm.cross(a);out=[]
    for i in range(n):
        t=2*pi*i/n;d=a*math.cos(t)+b*math.sin(t);r=TT.ray_cast(Vector(c)+d*1.2,-d)[0]
        if r is not None:out.append((r+d*off,d))
    return out
# correa del delantal (cintura) y cadena cruzada con eslabones
L=around((0,.14,.80),(0,0,1),22,.034);reg(tube(strap,[p for p,_ in L],.018,n=5,closed=True),near)
def link(p,t,o,k):
    # eslabón ovalado de sección cuadrada
    bmx=[];u=t.normalized();v=o.cross(u).normalized() if k%2 else o.normalized()
    pts=[p+u*(.036*math.cos(a))+v*(.021*math.sin(a)) for a in[2*pi*i/6 for i in range(6)]];return tube(chain,pts,.0095,n=3,closed=True)
C=around((0,.15,1.0),(.62,.12,1),96,.045);
P_=[p for p,d in C]
def chainrun(P_,step,closed,w):
    acc=0;k=0;Q=P_+([P_[0]] if closed else [])
    for a,b in zip(Q,Q[1:]):
        L_=(b-a).length
        if L_>.2:continue
        while acc<=L_:
            q=a.lerp(b,acc/L_ if L_ else 0);reg(link(q,b-a,(q-Vector((0,.15,q.z))).normalized(),k),w);k+=1;acc+=step
        acc-=L_
    return k
print('eslabones',chainrun(P_,.054,True,near))
# --- huesos que salen de la espalda y un gancho clavado
for i,(x,z,l,s) in enumerate(((0,1.44,.24,0),(.02,1.28,.32,0),(-.02,1.12,.29,0),(.15,1.36,.22,.5),(-.16,1.33,.25,-.5),(.18,1.14,.2,.55),(-.19,1.1,.21,-.55))):
    r,n=hit((x,2,z),(0,-1,0))
    if r:
        pts=[r+Vector((s*l*t*.8,l*t*.95-.03,l*(.15*t+.55*t*t))) for t in(0,.33,.66,1)]
        rad=(.036,.03,.02,.004);bm=bmesh.new();rg=[]
        for q,ra in zip(pts,rad):rg.append([bm.verts.new(q+Vector((math.cos(a)*ra,math.sin(a)*ra*.35,math.sin(a)*ra))) for a in[2*pi*k/6 for k in range(6)]])
        for a,b in zip(rg,rg[1:]):
            for k in range(6):bm.faces.new((a[k],a[(k+1)%6],b[(k+1)%6],b[k]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);reg(finish(bm,BO,smooth=True),'Torso')
# --- hombrera izquierda con pinchos
bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=8,radius=1);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.05],context='VERTS')
for v in bm.verts:v.co=Vector((v.co.x*.20,v.co.y*.19,v.co.z*.17))
bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=.016);reg(finish(bm,iron,(.37,.18,1.335),(0,.28,0),smooth=True),'UpperArm.L')
for a,b,l in((0,0,.15),(.75,.0,.13),(-.6,.0,.10),(0,.7,.11),(0,-.7,.11)):
    d=Vector((math.sin(a),math.sin(b),math.cos(a)*math.cos(b)));p=Vector((.37,.18,1.335))+Euler((0,.28,0)).to_matrix()@Vector((d.x*.2,d.y*.19,d.z*.17));d=Euler((0,.28,0)).to_matrix()@d
    reg(cyl(iron,.028,l,p+d*l*.42,d.to_track_quat('Z','Y').to_euler(),n=6,r2=.003,smooth=False),'UpperArm.L')
# brazaletes de cuero y argolla con cadena rota en la muñeca izquierda
for x,b in((-.72,'LowerArm.R'),(.76,'LowerArm.L')):
    def aro(X):
        o=Vector((X,.21,1.31));out=[]
        for i in range(10):
            d=Vector((0,math.cos(2*pi*i/10),math.sin(2*pi*i/10)));h_=T.ray_cast(o+d*.4,-d)[0];out.append(h_+d*.008 if h_ else o+d*.08)
        return out
    zb_=min(p.z for p in aro(x))
    for k in(-.045,.045):reg(tube(iron if x>0 else strap,aro(x+k),.02,n=4,closed=True),b)
for k in range(6):reg(link(Vector((.76,.21,zb_-.02-k*.05)),Vector((0,0,1)),Vector((1,0,0)),k),'LowerArm.L')
# --- cuchilla enorme en el puño derecho (el filo mira hacia fuera)
hx,hy,hz=HC;reg(cyl(WO,.03,.34,(hx-.012,hy+.02,hz),(pi/2,0,0),n=8,bevel=.006),'Cuchilla.R');reg(cyl(iron,.036,.03,(hx-.012,hy+.185,hz),(pi/2,0,0),n=8,smooth=False),'Cuchilla.R');reg(cyl(iron,.037,.04,(hx-.012,hy-.14,hz),(pi/2,0,0),n=8,smooth=False),'Cuchilla.R')
y0=hy-.16;prof=[(hx+.018,y0),(hx+.018,y0-.10),(hx+.085,y0-.15),(hx+.095,y0-.62),(hx+.02,y0-.70),(-1.235,y0-.66),(-1.25,y0-.50),(-1.228,y0-.47),(-1.252,y0-.44),(-1.265,y0-.22),(-1.24,y0-.10),(hx-.05,y0-.06),(hx-.045,y0)]
bm=bmesh.new();up=[];dn=[]
for x,y in prof:
    t=.004 if x<-1.2 else .013;up.append(bm.verts.new((x,y,hz+t)));dn.append(bm.verts.new((x,y,hz-t)))
n=len(prof);bm.faces.new(up);bm.faces.new(dn[::-1])
for i in range(n):bm.faces.new((up[i],dn[i],dn[(i+1)%n],up[(i+1)%n]))
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);reg(finish(bm,HO,grain=1),'Cuchilla.R')
reg(cyl(dark,.034,.029,(hx+.035,y0-.57,hz),(0,0,0),n=10,smooth=False),'Cuchilla.R')
# --- pesos, unión y horneado
from collections import Counter
CN=Counter()
for ob,b in BON:ob.data.calc_loop_triangles();CN[ob.data.materials[0].name]+=len(ob.data.loop_triangles)
me.calc_loop_triangles();print('partes',dict(CN),'cuerpo',len(me.loop_triangles))
for ob,b in BON:
    for i,v in enumerate(ob.data.vertices):
        w={b:1} if isinstance(b,str) else b(ob.matrix_world@v.co)
        for k,x in w.items():(ob.vertex_groups.get(k) or ob.vertex_groups.new(name=k)).add([i],x,'REPLACE')
bpy.ops.object.select_all(action='DESELECT')
for ob,_ in BON:ob.select_set(True)
bpy.context.view_layer.objects.active=BON[0][0];bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
body.select_set(True);bpy.context.view_layer.objects.active=body;bpy.ops.object.join();body=bpy.context.object;body.name='Jefe';me=body.data;me.name='Jefe'
nu=me.uv_layers.new(name='UVMap');me.uv_layers.active=nu;nu.active_render=True
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.002);bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=.003);bpy.ops.object.mode_set(mode='OBJECT')
im=bpy.data.images.new('jefe',RES,RES)
for m in me.materials:t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;m.node_tree.nodes.active=t
sc.cycles.samples=int(os.environ.get('SAM','12'));sc.render.bake.margin=6;bpy.ops.object.bake(type='EMIT');im.filepath_raw=os.path.abspath('out/jefe.png');im.file_format='PNG';im.save()
fm=bpy.data.materials.new('Jefe');fm.use_nodes=True;nt=fm.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');t=nt.nodes.new('ShaderNodeTexImage');t.image=im;nt.links.new(t.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.8
me.materials.clear();me.materials.append(fm)
for p in me.polygons:p.material_index=0
me.uv_layers.remove(me.uv_layers['viejo'])
for a in('loc','tint'):
    if a in me.attributes:me.attributes.remove(me.attributes[a])
me.validate(verbose=False);me.calc_loop_triangles();print('## tri',len(me.loop_triangles),'z',max((body.matrix_world@v.co).z for v in me.vertices))
arm.data.pose_position='POSE';bpy.ops.object.select_all(action='DESELECT');body.select_set(True);arm.select_set(True)
bpy.ops.export_scene.gltf(filepath='out/zombie_jefe.glb',use_selection=True,export_image_format='JPEG',export_image_quality=88,export_animation_mode='ACTIONS',export_optimize_animation_size=True)
# --- adelgaza las animaciones: fuera escalas que valen 1 y pistas constantes con una sola clave
import json,struct,numpy as np
f='out/zombie_jefe.glb';b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:]
CT={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def rd(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];assert 'byteStride' not in v;return np.frombuffer(B,CT[a['componentType']],a['count']*NC[a['type']],v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
out=bytearray();bv=[];ac=[];memo={}
def wr(raw,tgt=None):
    while len(out)%4:out.append(0)
    v={'buffer':0,'byteOffset':len(out),'byteLength':len(raw)}
    if tgt:v['target']=tgt
    out.extend(raw);bv.append(v);return len(bv)-1
def cp(i,one=False):
    if (i,one) in memo:return memo[i,one]
    a=dict(J['accessors'][i]);x=rd(i)
    if one:x=x[:1];a['count']=1
    if 'min' in a and one:a['min']=a['max']=x[0].tolist()
    a['bufferView']=wr(x.tobytes(),J['bufferViews'][a['bufferView']].get('target') if 'bufferView' in a else None);a.pop('byteOffset',None);ac.append(a);memo[i,one]=len(ac)-1;return len(ac)-1
for m in J['meshes']:
    for p in m['primitives']:p['attributes']={k:cp(v) for k,v in p['attributes'].items()};p['indices']=cp(p['indices'])
for k in J['skins']:k['inverseBindMatrices']=cp(k['inverseBindMatrices'])
q=0
for a in J['animations']:
    S=[];C=[]
    for c in a['channels']:
        t=a['samplers'][c['sampler']];x=rd(t['output']);cte=t.get('interpolation','LINEAR')!='CUBICSPLINE' and np.abs(x-x[0]).max()<1e-4
        if c['target']['path']=='scale' and np.abs(x-1).max()<1e-3 and np.abs(np.array(J['nodes'][c['target']['node']].get('scale',[1,1,1]))-1).max()<1e-3:q+=1;continue
        S.append({**t,'input':cp(t['input'],cte),'output':cp(t['output'],cte)});C.append({**c,'sampler':len(S)-1})
    a['samplers']=S;a['channels']=C
for i in J['images']:v=J['bufferViews'][i['bufferView']];o=v.get('byteOffset',0);i['bufferView']=wr(B[o:o+v['byteLength']])
while len(out)%4:out.append(0)
J['bufferViews']=bv;J['accessors']=ac;J['buffers']=[{'byteLength':len(out)}];js=json.dumps(J,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(out))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(out),0x004E4942)+out)
print('pistas fuera',q,'KB',os.path.getsize(f)//1024)
