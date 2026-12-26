# reduce triángulos de los modelos pesados del kit conservando textura y colores: python aligera.py entrada.glb salida.glb
import bpy,sys,os
R={'Vehicle_Pickup':.6,'Vehicle_Sports':.5,'Vehicle_Truck':.62,'Couch':.35,'TrashBag_1':.5,'TrashBag_2':.32,'Wheels_Stack':.45,'Container_Green':.6,'Container_Red':.6,'TownSign':.6,'FireHydrant':.7,'PlasticBarrier':.6,'Barrel':.6}
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=sys.argv[1]);a=b=0
for o in [o for o in bpy.data.objects if o.type=='MESH']:
    n=o.name.split('.')[0];o.data.calc_loop_triangles();t=len(o.data.loop_triangles);a+=t
    if n in R:
        bpy.context.view_layer.objects.active=o;w=o.modifiers.new('w','WELD');w.merge_threshold=1e-4;m=o.modifiers.new('d','DECIMATE');m.ratio=R[n];m.use_collapse_triangulate=True
        for x in('w','d'):bpy.ops.object.modifier_apply(modifier=x)
    o.data.calc_loop_triangles();k=len(o.data.loop_triangles);b+=k
    if n in R:print(n,t,'->',k,[c.name for c in o.data.color_attributes])
print('total',a,b);bpy.ops.export_scene.gltf(filepath=sys.argv[2],export_animations=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_active_vertex_color_when_no_material=True);print('KB',os.path.getsize(sys.argv[1])//1024,os.path.getsize(sys.argv[2])//1024)
