from city import *; from cams import *
import sys, time
k=sys.argv[1]; pct=int(sys.argv[2]); spp=int(sys.argv[3])
s,lamps=build(); c,w,h=setcam(k)
bg=sky(st=.62)
r=next(n for n in bg.id_data.nodes if n.type=='VALTORGB').color_ramp.elements
key=area((-20,-14,16),(0,2,3),8,1100,(.70,.80,1)); rim=area((24,14,10),(2,2,4),7,2400,(1,.60,.42))
sun=bpy.data.lights.new('sun','SUN'); sun.energy=0; sun.angle=.012; sun.color=(1,.86,.70); so=bpy.data.objects.new('sun',sun); bpy.context.scene.collection.objects.link(so); so.rotation_euler=(math.radians(52),0,math.radians(-52))
for o in(key,rim): o.visible_glossy=False
haze=[n for n in bpy.data.materials['haze'].node_tree.nodes if n.type=='EMISSION'][0]
s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='16'; s.render.image_settings.color_mode='RGB'
vl=bpy.context.view_layer; out=os.path.abspath('p_'+k); os.makedirs(out,exist_ok=True)
def go(n,sp=spp):
    if os.path.exists(f'{out}/{n}.exr'): return
    t=time.time(); render(f'{out}/{n}.exr',w,h,sp,pct); print(n,round(time.time()-t),flush=True)
go('dusk')
r[0].color=(1.0,.93,.84,1); r[1].color=(.42,.62,.95,1); r[2].color=(.16,.33,.78,1); bg.inputs[1].default_value=1.0
haze.inputs[0].default_value=(.85,.88,.95,1); haze.inputs[1].default_value=1; key.data.energy=0; rim.data.energy=0; sun.energy=4.2
go('day')
sun.energy=0; bg.inputs[1].default_value=0; haze.inputs[1].default_value=0
s.cycles.adaptive_threshold=.05
for id in ['patron','db','desk','documents','business','school','studio','doctor']+[x[0] for x in SEC if '1' not in x[2] and x[1]>0]:
    if id in('arsenal','tooling','knowledge','projects','operations'): continue
    for q,e in lamps.items(): e.inputs[1].default_value=70 if q==id else 0
    go('l_'+id)
# geometry: position as emission
s.cycles.use_denoising=False; s.cycles.samples=8
m=bpy.data.materials.new('pos'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); g=t.nodes.new('ShaderNodeNewGeometry'); e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(g.outputs['Position'],e.inputs[0]); t.links.new(e.outputs[0],o.inputs[0])
for ob in bpy.data.objects:
    if ob.name.startswith('haze'): ob.hide_render=True
vl.material_override=m; c.data.dof.use_dof=False; go('pos',8)
print('DONE')
