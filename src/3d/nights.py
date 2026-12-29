from props import *
import sys
# 37 nights: one bulb each. 22 lit, 5 embers, 10 dark. nights.py pct spp step
pct,spp,frames=int(sys.argv[1]),int(sys.argv[2]),[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 and sys.argv[3]!='all' else range(28)
s=reset(); cw=concrete('wall',(.30,.315,.35),board=0,scale=1.1); wet=concrete('floor',(.10,.11,.135),rough=.22,board=0,scale=.6)
P=1.0; cuts=[]; L=[]; brass=simple('brass',(.55,.36,.14),.3,1); cer=simple('cer',(.02,.02,.022),.35)
pos=[((i%10-4.5)*P,(3-i//10)*P+.62) for i in range(37)]
wall=box(-9,9,0,1.2,-.6,5.2,cw,'wall')
for i,(x,z) in enumerate(pos):
    c=rbox(.74,.74,1.0,.05,cw,'cut'); c.location=(x,.12,z); cuts.append(c)
bpy.ops.object.select_all(action='DESELECT')
for c in cuts: c.select_set(True)
bpy.context.view_layer.objects.active=cuts[0]; bpy.ops.object.join(); cut=bpy.context.object; cut.hide_render=True; bo=wall.modifiers.new('c','BOOLEAN'); bo.object=cut; bo.solver='EXACT'
bv=wall.modifiers.new('b','BEVEL'); bv.width=.012; bv.segments=2; bv.limit_method='ANGLE'
box(-40,40,-30,0,-.7,-.6,wet)
gm,t,b=mat('bulb'); N=t.nodes; b.inputs['Transmission Weight'].default_value=1; b.inputs['Roughness'].default_value=0; b.inputs['IOR'].default_value=1.08; b.inputs['Base Color'].default_value=(1,.97,.92,1)
for i,(x,z) in enumerate(pos):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.15,segments=40,ring_count=24,location=(x,.30,z-.04)); o=bpy.context.object; o.scale=(1,1,1.12); o.data.materials.append(gm); bpy.ops.object.shade_smooth(); o.visible_shadow=False
    for r,h,zz,m in((.062,.12,z+.17,brass),(.075,.09,z+.26,cer),(.008,.14,z+.34,cer)):
        bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(x,.30,zz),vertices=32); bpy.context.object.data.materials.append(m); bpy.ops.object.shade_smooth()
    em=bpy.data.materials.new('f%d'%i); em.use_nodes=True; tt=em.node_tree; tt.nodes.clear(); e=tt.nodes.new('ShaderNodeEmission'); oo=tt.nodes.new('ShaderNodeOutputMaterial'); tt.links.new(e.outputs[0],oo.inputs[0]); e.inputs[0].default_value=(1,.42,.09,1); e.inputs[1].default_value=0
    for q in range(5):
        a=q*1.256; bpy.ops.mesh.primitive_cylinder_add(radius=.005,depth=.15,location=(x+.045*math.cos(a),.30+.045*math.sin(a),z-.03),rotation=(.12*math.sin(a),-.12*math.cos(a),0),vertices=8); bpy.context.object.data.materials.append(em)
    pl=bpy.data.lights.new('p%d'%i,'POINT'); pl.energy=0; pl.color=(1,.50,.14); pl.shadow_soft_size=.05; po=bpy.data.objects.new('p%d'%i,pl); bpy.context.scene.collection.objects.link(po); po.location=(x,.30,z-.03); po.visible_camera=False; po.visible_glossy=False; po.visible_transmission=False
    L.append((e,pl))
world((.10,.17,.42),.30); k=area((-9,-9,8),(0,0,2),5,560,(.60,.74,1)); k.visible_glossy=False
c=camera((-3.4,-11.5,2.2),(-.55,0,2.0),39,3.2,11.5)
os.makedirs('f_nights',exist_ok=True)
for f in frames:
    for i,(e,p) in enumerate(L):
        on = i<f and i<27; full=i<22
        e.inputs[1].default_value=(120 if full else 2.2) if on else 0; p.energy=(5.5 if full else .10) if on else 0
    render(os.path.abspath('f_nights/%04d.png'%f),1440,900,spp,pct)
