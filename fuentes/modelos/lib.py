import bpy,bmesh,math,random
from mathutils import Vector,Matrix,Euler
R=random.Random(7)
def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils;addon_utils.enable('cycles')
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=24;return sc
PARTS=[]
def finish(bm,mat,loc=(0,0,0),rot=(0,0,0),bevel=0,seg=1,grain=None,smooth=False):
    if bevel: bmesh.ops.bevel(bm,geom=[e for e in bm.edges],offset=bevel,segments=seg,profile=.6,affect='EDGES',clamp_overlap=True)
    me=bpy.data.meshes.new('p');bm.normal_update();bm.to_mesh(me);bm.free()
    co=[v.co.copy() for v in me.vertices];d=[max(c[i] for c in co)-min(c[i] for c in co) for i in range(3)]
    g=grain if grain is not None else d.index(max(d));o=Vector((R.uniform(0,50),R.uniform(0,50),R.uniform(0,50)));t=R.random()
    a=me.attributes.new('loc','FLOAT_VECTOR','POINT');b=me.attributes.new('tint','FLOAT','POINT')
    for i,c in enumerate(co): a.data[i].vector=Vector((c[g],c[(g+1)%3],c[(g+2)%3]))+o;b.data[i].value=t
    for p in me.polygons:p.use_smooth=smooth
    ob=bpy.data.objects.new('p',me);me.materials.append(mat);bpy.context.collection.objects.link(ob)
    ob.matrix_world=Matrix.Translation(loc)@Euler(rot).to_matrix().to_4x4();PARTS.append(ob);return ob
def box(mat,size,loc,rot=(0,0,0),bevel=.008,seg=1,smooth=False,jit=0,**k):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);
    for v in bm.verts:v.co=Vector([v.co[i]*size[i]+(R.uniform(-jit,jit) if jit else 0) for i in range(3)])
    return finish(bm,mat,loc,rot,bevel,seg,smooth=smooth,**k)
def cyl(mat,r,h,loc,rot=(0,0,0),n=16,r2=None,bevel=0,smooth=True,**k):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h)
    if bevel:bmesh.ops.bevel(bm,geom=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-6],offset=bevel,segments=1,affect='EDGES')
    o=finish(bm,mat,loc,rot,0,**k)
    for p in o.data.polygons:p.use_smooth=smooth and len(p.vertices)==4 and abs(p.normal.z)<.9
    return o
def tube(mat,pts,r,n=8,closed=False,rc=.0,cs=3):
    P=[Vector(p) for p in pts]
    if rc:
        Q=[]
        for i,p in enumerate(P):
            if not closed and i in(0,len(P)-1):Q.append(p);continue
            a=P[i-1];b=P[(i+1)%len(P)];u=p+(a-p).normalized()*min(rc,(a-p).length*.45);w=p+(b-p).normalized()*min(rc,(b-p).length*.45)
            for j in range(cs+1):t=j/cs;Q.append(u*(1-t)**2+p*2*t*(1-t)+w*t*t)
        P=Q
    bm=bmesh.new();rings=[];N=len(P);nrm=None
    for i,p in enumerate(P):
        a=P[i-1] if closed or i>0 else p;b=P[(i+1)%N] if closed or i<N-1 else p;t=(b-a).normalized()
        if nrm is None:nrm=t.orthogonal().normalized()
        nrm=(nrm-t*nrm.dot(t)).normalized();bi=t.cross(nrm)
        rings.append([bm.verts.new(p+(nrm*math.cos(q)+bi*math.sin(q))*r) for q in[2*math.pi*k/n for k in range(n)]])
    for i in range(N if closed else N-1):
        A=rings[i];B=rings[(i+1)%N]
        for k in range(n):bm.faces.new((A[k],A[(k+1)%n],B[(k+1)%n],B[k]))
    if not closed:bm.faces.new(rings[0][::-1]);bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return finish(bm,mat,smooth=True)
# ---- materiales: todo sale por emisión para poder hornear color+sombra+desgaste de una vez
def mk(name,build):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=nt.nodes;L=nt.links
    class G:pass
    g=G()
    def n(t,**k):
        x=N.new(t)
        for a,b in k.items():
            if a=='inp':
                for i,v in b.items():
                    if hasattr(v,'is_output'):L.new(v,x.inputs[i])
                    else:x.inputs[i].default_value=v
            else:setattr(x,a,b)
        return x
    g.n=n
    att=lambda s:n('ShaderNodeAttribute',attribute_name=s)
    g.loc=att('loc').outputs['Vector'];g.tint=att('tint').outputs['Fac']
    g.pos=n('ShaderNodeNewGeometry').outputs['Position']
    def m_(op,a,b=0,c=False):return n('ShaderNodeMath',operation=op,use_clamp=c,inp={0:a,1:b}).outputs[0]
    g.m=m_
    g.scale=lambda v,s:n('ShaderNodeVectorMath',operation='MULTIPLY',inp={0:v,1:s}).outputs[0]
    g.noise=lambda v,s,d=4,r=.6:n('ShaderNodeTexNoise',inp={'Vector':v,'Scale':s,'Detail':d,'Roughness':r}).outputs[0]
    g.step=lambda v,a,b:n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP',inp={0:v,1:a,2:b}).outputs[0]
    rgb=lambda c:(*c,1) if isinstance(c,tuple) else c
    g.mix=lambda f,a,b,t='MIX':(lambda x:(L.new(f,x.inputs[0]) if hasattr(f,'is_output') else setattr(x.inputs[0],'default_value',f),[L.new(v,x.inputs[i]) if hasattr(v,'is_output') else setattr(x.inputs[i],'default_value',rgb(v)) for i,v in((6,a),(7,b))],x.outputs[2])[-1])(n('ShaderNodeMix',data_type='RGBA',blend_type=t))
    def edge(r):
        b=n('ShaderNodeBevel',samples=6,inp={0:r}).outputs[0];q=n('ShaderNodeNewGeometry').outputs['Normal']
        return m_('SUBTRACT',1,n('ShaderNodeVectorMath',operation='DOT_PRODUCT',inp={0:b,1:q}).outputs['Value'])
    g.edge=edge
    c=build(g);ao=n('ShaderNodeAmbientOcclusion',samples=16,inp={'Distance':.28}).outputs['AO'];ao=m_('ADD',m_('MULTIPLY',m_('POWER',ao,1.3),.78),.22)
    z=n('ShaderNodeSeparateXYZ',inp={0:g.pos}).outputs[2]
    grime=m_('MULTIPLY',g.step(m_('SUBTRACT',g.noise(g.pos,5),m_('MULTIPLY',z,.35)),.32,.62),.5);c=g.mix(grime,c,(.035,.027,.018))
    c=g.mix(1.0,c,n('ShaderNodeCombineColor',inp={0:ao,1:ao,2:ao}).outputs[0],'MULTIPLY')
    e=n('ShaderNodeEmission',inp={0:c});L.new(e.outputs[0],n('ShaderNodeOutputMaterial').inputs[0]);return m
def wood(name,a,b,wear=(.42,.33,.23)):
    def f(g):
        s=g.noise(g.scale(g.loc,(1.6,26,26)),1,6,.65);f2=g.noise(g.scale(g.loc,(3,110,110)),1,3)
        c=g.mix(g.step(s,.3,.7),a,b);c=g.mix(g.m('MULTIPLY',g.step(f2,.55,.75),.6),c,tuple(x*.35 for x in a))
        c=g.mix(g.m('MULTIPLY',g.tint,.45),c,tuple(x*.5 for x in a));c=g.mix(g.m('MULTIPLY',g.step(g.noise(g.loc,2.2,3),.55,.75),.35),c,(.12,.12,.11))
        c=g.mix(g.m('MULTIPLY',g.step(g.edge(.012),.02,.22),.6),c,wear)
        return g.mix(g.m('MULTIPLY',g.step(g.noise(g.scale(g.pos,(1.6,1.6,.9)),2.1,7,.68),.585,.63),.9),c,(.055,.004,.003))
    return mk(name,f)
def paint(name,col,rust=.5,bare=(.34,.33,.32),wearr=.008):
    def f(g):
        c=g.mix(g.m('MULTIPLY',g.noise(g.loc,9),.5),col,tuple(x*.45 for x in col))
        r=g.mix(g.noise(g.loc,60),(.10,.032,.012),(.30,.11,.035))
        k=g.step(g.m('ADD',g.noise(g.loc,6,8,.7),g.m('MULTIPLY',g.edge(.03),1.2)),.70-rust*.16,.76-rust*.16);c=g.mix(k,c,r)
        w=g.step(g.m('MULTIPLY',g.edge(wearr),g.m('ADD',g.noise(g.loc,30),.4)),.05,.13);return g.mix(w,c,bare)
    return mk(name,f)
def plain(name,col,var=.4):
    return mk(name,lambda g:g.mix(g.m('MULTIPLY',g.noise(g.loc,14),var),col,tuple(x*.35 for x in col)))
def cloth(name,a):
    def f(g):
        w=g.noise(g.scale(g.loc,(90,90,90)),1,2);c=g.mix(g.step(w,.35,.65),tuple(x*.7 for x in a),a);return g.mix(g.m('MULTIPLY',g.step(g.noise(g.loc,5),.5,.7),.5),c,tuple(x*.4 for x in a))
    return mk(name,f)
def stripes(name,a,b,n=9):
    def f(g):
        x=n and g.n('ShaderNodeSeparateXYZ',inp={0:g.pos});u=g.m('FRACT',g.m('MULTIPLY',g.m('ADD',x.outputs[0],x.outputs[2]),n));c=g.mix(g.m('GREATER_THAN',u,.5),a,b)
        return g.mix(g.step(g.m('ADD',g.noise(g.loc,14,6),g.edge(.02)),.55,.62),c,(.13,.05,.02))
    return mk(name,f)
def bake(sc,name,res=1024):
    bpy.ops.object.select_all(action='DESELECT')
    for o in PARTS:o.select_set(True)
    bpy.context.view_layer.objects.active=PARTS[0];bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);bpy.ops.object.join();ob=bpy.context.object;ob.name=name;ob.data.name=name
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.003,scale_to_bounds=False)
    bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=.004);bpy.ops.object.mode_set(mode='OBJECT')
    img=bpy.data.images.new(name,res,res)
    for m in ob.data.materials:
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=img;m.node_tree.nodes.active=t;t.select=True
    sc.render.bake.margin=6;bpy.ops.object.bake(type='EMIT');img.filepath_raw='out/'+name+'.png';img.file_format='PNG';img.save()
    fm=bpy.data.materials.new(name);fm.use_nodes=True;nt=fm.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');t=nt.nodes.new('ShaderNodeTexImage');t.image=img;nt.links.new(t.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.72;bs.inputs['Metallic'].default_value=.1
    ob.data.materials.clear();ob.data.materials.append(fm)
    for p in ob.data.polygons:p.material_index=0
    for a in('loc','tint'):ob.data.attributes.remove(ob.data.attributes[a])
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);ob.data.calc_loop_triangles();print('##',name,len(ob.data.loop_triangles),'tri',[round(x,2) for x in ob.dimensions])
    bpy.ops.export_scene.gltf(filepath='out/'+name+'.glb',use_selection=True,export_image_format='JPEG',export_image_quality=88,export_animations=False);return ob
def shot(sc,name,cam,look):
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);co.location=cam;co.rotation_euler=(Vector(look)-Vector(cam)).to_track_quat('-Z','Y').to_euler();c.lens=42;sc.camera=co
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.13,.18,1)
    for e,l,col in((260,(-2.5,-3.5,4),(1,.88,.7)),(120,(3.5,-1.5,2.5),(.55,.7,1))):
        d=bpy.data.lights.new('l','AREA');d.energy=e;d.size=1.5;d.color=col;lo=bpy.data.objects.new('l',d);sc.collection.objects.link(lo);lo.location=l;lo.rotation_euler=(Vector(look)-Vector(l)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=200);sc.render.resolution_x=900;sc.render.resolution_y=800;sc.cycles.samples=40;sc.cycles.use_denoising=False;sc.view_settings.view_transform='AgX';sc.render.filepath=bpy.path.abspath(__import__('os').path.abspath('out/'+name+'_vista.png'));bpy.ops.render.render(write_still=True)
