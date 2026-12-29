from props import *
import sys
pct,spp=int(sys.argv[1]),int(sys.argv[2]); s=reset(); s.render.fps=24
wal,t,b=mat('walnut'); N=t.nodes; L=t.links; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.35,4.5,4.5); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.4; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.68; n.inputs['Distortion'].default_value=.6
r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.022,.010,.005,1); r.color_ramp.elements[1].color=(.17,.075,.030,1); r.color_ramp.elements[0].position=.34; r.color_ramp.elements[1].position=.68
L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],n.inputs[0]); L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.30; bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.004; L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
box(-8,8,-6,2.4,-.2,0,wal,'desk',.03)
blk=simple('b',(.012,.012,.014),.4); c1=concrete('st',(.30,.31,.34),board=0,scale=2)
box(-.75,.75,.06,.62,0,.34,c1,'stand',.02); box(-.75,.75,-.24,.06,0,.09,c1,'lip',.02)
g=parent(phone(screen('w/0001.png',1.7,seq=120),2.164,2.7),(0,-.02,1.46),(-11,0,0)); 
gr=parent([],(-1.15,0,0),(0,0,-14))
for o in bpy.data.objects:
    if o.name in('grp','stand','lip'): o.parent=gr
# cup, notebook, pen
bpy.ops.mesh.primitive_cylinder_add(radius=.36,depth=.72,location=(-3.05,.75,.36),vertices=64); cup=bpy.context.object; cup.data.materials.append(simple('cup',(.62,.60,.57),.35)); q=cup.modifiers.new('b','BEVEL'); q.width=.03; q.segments=3; q.limit_method='ANGLE'; bpy.ops.object.shade_smooth()
nb=[box(-.95,.95,-1.3,1.3,0,.10,simple('pg',(.75,.73,.68),.8),'pages'),box(-1,1,-1.35,1.35,.10,.13,blk,'cover',.012)]; parent(nb,(2.35,-.35,0),(0,0,19))
bpy.ops.mesh.primitive_cylinder_add(radius=.035,depth=1.7,location=(2.3,-.3,.17),rotation=(math.radians(90),0,math.radians(-28))); bpy.context.object.data.materials.append(simple('pen',(.8,.36,.05),.25,1)); bpy.ops.object.shade_smooth()
# window frame and the real city behind it, out of focus
w=bpy.data.materials.new('view'); w.use_nodes=True; tt=w.node_tree; tt.nodes.clear(); im=tt.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.abspath('final_d.png')); e=tt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=1.3; o=tt.nodes.new('ShaderNodeOutputMaterial'); tt.links.new(im.outputs[0],e.inputs[0]); tt.links.new(e.outputs[0],o.inputs[0])
v=rbox(27,15.2,0,.01,w,'view',seg=1); v.location=(-2.5,17,4.6)
for x in(-5.4,.95,7.3): box(x-.06,x+.06,2.5,2.62,0,8,blk,'mullion')
box(-9,9,2.45,2.65,0,.22,blk,'sill')
world((.10,.17,.42),.16); k=area((-6,1.8,5.5),(0,0,.5),2.6,210,(.55,.70,1)); area((4.6,-.6,3.6),(1.0,-.2,.2),.9,125,(1,.56,.20))
for f0 in(): pass
c=camera((.55,-8.6,2.3),(.35,0,1.55),46,.42,8.3)
A,B=Vector((.85,-8.9,2.5)),Vector((.15,-8.1,2.1))
fr=range(1,121) if sys.argv[3]=='all' else [int(x) for x in sys.argv[3].split(',')]
os.makedirs('f_talos',exist_ok=True)
for f in fr:
    p=os.path.abspath('f_talos/%04d.png'%f)
    if sys.argv[3]=='all' and os.path.exists(p): continue
    s.frame_set(f); t=(f-1)/119; c.location=A.lerp(B,.5-.5*math.cos(math.pi*t)); look(c,(.3,0,1.5)); render(p,1280,800,spp,pct)
