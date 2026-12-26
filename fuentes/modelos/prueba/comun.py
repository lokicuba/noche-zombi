# utilidades compartidas por carros.py y objetos.py (metros; frente hacia -y, arriba +z)
import sys,os
sys.path.insert(0,os.environ.get('LIB','.'))
from lib import *
import bpy,bmesh,math
pi=math.pi;OBJ={};HALF={};USC={}
class S:cur=None
DX=20
def obj(n,half=None,usc=1.):   # half='x': solo se modela/hornea la mitad y luego se refleja
    if S.cur:
        k=len(OBJ);n0,i=S.cur[:2]
        for o in PARTS[i:]:o.matrix_world=Matrix.Translation((k*DX,0,0))@o.matrix_world
        OBJ[n0]=k;HALF[n0]=S.cur[2];USC[n0]=S.cur[3]
    S.cur=(n,len(PARTS),half,usc) if n else None
def b(mat,s,l,r=(0,0,0),bevel=.012,seg=1):return box(mat,s,l,r,bevel=bevel,seg=seg,smooth=True)
def poly(mat,V,F,bevel=0,seg=1,**k):
    bm=bmesh.new();v=[bm.verts.new(p) for p in V]
    for f in F:bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return finish(bm,mat,bevel=bevel,seg=seg,smooth=True,**k)
def pr(mat,pts,w,x=0,bevel=.02,seg=2,ax='x'):   # perfil (y,z) con grosor w en x  (ax='y': perfil (x,z) con grosor en y)
    f=(lambda s,p:(s+x,p[0],p[1])) if ax=='x' else (lambda s,p:(p[0],s+x,p[1]));n=len(pts)
    return poly(mat,[f(-w/2,p) for p in pts]+[f(w/2,p) for p in pts],[list(range(n)),list(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],bevel,seg)
def loft(mat,R_,close=True,bevel=0):   # une anillos de puntos
    n=len(R_[0]);V=[p for r in R_ for p in r];F=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(R_)-1) for k in range(n)]
    if close:F+=[list(range(n)),list(range((len(R_)-1)*n,len(R_)*n))]
    return poly(mat,V,F,bevel)
def lathe(mat,P,n=16,ax='z',at=(0,0,0),close=False):   # P: [(h,r)]
    f={'z':lambda h,c,s:(c,s,h),'x':lambda h,c,s:(h,c,s),'y':lambda h,c,s:(c,h,s)}[ax]
    return loft(mat,[[tuple(Vector(at)+Vector(f(h,math.cos(t)*r,math.sin(t)*r))) for t in[2*pi*(k+.5)/n for k in range(n)]] for h,r in P],close=not close)
def cut(o,c):   # resta c a o
    bpy.context.view_layer.update();m=o.modifiers.new('b','BOOLEAN');m.operation='DIFFERENCE';m.object=c;m.solver='EXACT';bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
    bpy.ops.object.modifier_apply(modifier='b');PARTS.remove(c);bpy.data.objects.remove(c)
def text(mat,s,size,loc,rot=(pi/2,0,0),depth=.004,align='CENTER'):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.size=size;c.align_x=align;c.align_y='CENTER';c.extrude=depth;c.resolution_u=2;o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o);bpy.data.objects.remove(o);bm=bmesh.new();bm.from_mesh(me);return finish(bm,mat,loc,rot)
def em(n,c):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);nt.links.new(e.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]);return m
def sel(l):bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in l];bpy.context.view_layer.objects.active=l[0]
def salir(sc,name,RES,PBR,ang=42,LIG={},LD=1):
    from collections import Counter
    # mitades
    bpy.context.view_layer.update()
    for n,k in OBJ.items():
        if not HALF[n]:continue
        ax=HALF[n]
        for o in list(PARTS):
            if round(o.matrix_world.translation.x/DX)!=k and round((o.matrix_world@Vector(o.bound_box[0])).x/DX)!=k:continue
            w=o.matrix_world.copy();o.data.transform(w);o.matrix_world=Matrix.Identity(4);bm=bmesh.new();bm.from_mesh(o.data)
            co=(k*DX,0,0);no=(-1,0,0) if ax=='x' else (0,1,0)
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_outer=True)
            if not bm.faces:bm.free();PARTS.remove(o);bpy.data.objects.remove(o);continue
            bm.to_mesh(o.data);bm.free()
    sel(PARTS);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);bpy.ops.object.join();ob=bpy.context.object;me=ob.data
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.001,scale_to_bounds=False);bpy.ops.uv.average_islands_scale();bpy.ops.object.mode_set(mode='OBJECT')
    uv=me.uv_layers.active.data
    for p in me.polygons:
        k=round(p.center.x/DX);s=[USC[n] for n,q in OBJ.items() if q==k][0]
        if s!=1:
            for l in p.loop_indices:uv[l].uv=uv[l].uv*s
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(margin=.0012);bpy.ops.object.mode_set(mode='OBJECT')
    sc.cycles.samples=int(os.environ.get('SAM','8'));sc.render.bake.margin=4
    def bk(nm,res,space):
        img=bpy.data.images.new(nm,res,res);img.colorspace_settings.name=space
        for m in me.materials:
            t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=img;m.node_tree.nodes.active=t;t.select=True
        bpy.ops.object.bake(type='EMIT');img.filepath_raw='out/'+nm+'.png';img.file_format='PNG';img.save();return img
    ic=bk(name+'_c',RES,'sRGB')
    for m in me.materials:
        N=m.node_tree;e=next(n for n in N.nodes if n.type=='EMISSION');r,mt=PBR.get(m.name,(.85,0))
        for l in list(e.inputs[0].links):N.links.remove(l)
        e.inputs[0].default_value=(1,r,mt,1)
    sc.cycles.samples=1;io=bk(name+'_orm',RES//2,'Non-Color')
    fm=bpy.data.materials.new(name);fm.use_nodes=True;nt=fm.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');t=nt.nodes.new('ShaderNodeTexImage');t.image=ic;nt.links.new(t.outputs[0],bs.inputs['Base Color'])
    t=nt.nodes.new('ShaderNodeTexImage');t.image=io;s=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(t.outputs[0],s.inputs[0]);nt.links.new(s.outputs[1],bs.inputs['Roughness']);nt.links.new(s.outputs[2],bs.inputs['Metallic'])
    me.materials.clear();me.materials.append(fm)
    for p in me.polygons:p.material_index=0
    for a in('loc','tint'):me.attributes.remove(me.attributes[a])
    out=[]
    for n,k in OBJ.items():
        o=ob.copy();o.data=me.copy();sc.collection.objects.link(o);bm=bmesh.new();bm.from_mesh(o.data)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if round(v.co.x/DX)!=k],context='VERTS')
        for v in bm.verts:v.co.x-=k*DX
        q=LIG.get(n,LD)
        if q<1:   # se aligera la mitad antes de reflejarla, para no estropear la textura en la unión
            bm.to_mesh(o.data);bm.free();sel([o]);d=o.modifiers.new('d','DECIMATE');d.ratio=q;d.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d');bm=bmesh.new();bm.from_mesh(o.data)
            if HALF[n]:
                for v in bm.verts:
                    e_=0 if HALF[n]=='x' else 1
                    if abs(v.co[e_])<.004:v.co[e_]=0
        if HALF[n]:
            i=0 if HALF[n]=='x' else 1;d=bmesh.ops.duplicate(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:])['geom'];nv=[g for g in d if isinstance(g,bmesh.types.BMVert)]
            for v in nv:v.co[i]*=-1
            bmesh.ops.reverse_faces(bm,faces=[g for g in d if isinstance(g,bmesh.types.BMFace)]);bmesh.ops.remove_doubles(bm,verts=[v for v in bm.verts if abs(v.co[i])<1e-4],dist=2e-4)
        bm.to_mesh(o.data);bm.free();o.name=n;o.data.name=n;sel([o]);
        o.data.set_sharp_from_angle(angle=math.radians(ang));w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True;w.weight=60;bpy.ops.object.modifier_apply(modifier='w')
        o.data.calc_loop_triangles();co=[v.co for v in o.data.vertices];print(n,len(o.data.loop_triangles),'tri',[(round(min(c[i] for c in co),2),round(max(c[i] for c in co),2)) for i in range(3)]);out.append(o)
    sel(out);bpy.ops.export_scene.gltf(filepath='out/'+name+'.glb',use_selection=True,export_image_format='JPEG',export_image_quality=87,export_animations=False);print('KB',os.path.getsize('out/'+name+'.glb')//1024)
