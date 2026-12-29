# Three brains to scale: one window for each billion parameters. A laptop (4), a rented card (14), a home lab still being printed (12).
# python towers.py <pct> <spp> <d|m> <passes: off,on>
from lib import *
import sys
pct,spp,view,passes=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4].split(',')
random.seed(11); s=reset()
con=[concrete('ca',(.42,.42,.43),board=.9),concrete('cb',(.25,.265,.30),board=.9),concrete('cc',(.52,.505,.48),board=0)]
metal=simple('metal',(.03,.032,.04),.35,.9); wood=simple('wood',(.25,.12,.05),.45); blk=simple('blk',(.02,.021,.026),.4); book=[metal,wood,simple('b1',(.45,.42,.36),.7),simple('b2',(.08,.12,.28),.7)]
gl=glass()
def lamp(name,st):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); e.inputs[0].default_value=(1,.50,.13,1); e.inputs[1].default_value=st; return m,e
W,H,PX,PZ=.86,.82,1.14,1.12
def tower(cx,y,cols,rows,m,em,base=.55,d=2.4,kind='desk'):
    w=cols*PX+.36; h=base+rows*PZ+.34; cuts=[]
    for r in range(rows):
        for c in range(cols):
            x=cx+(c-(cols-1)/2)*PX; z=base+r*PZ+.1; a,b,k,l=x-W/2,x+W/2,z,z+H; f=.032; g=y+.14
            cuts.append(box(a,b,y-.05,y+1.2,k,l,None,'cut'))
            for q in[(a,a+f,k,l),(b-f,b,k,l),(a,b,k,k+f),(a,b,l-f,l)]: box(q[0],q[1],g-.03,g+.03,q[2],q[3],metal,'frame')
            box(a,b,g,g+.004,k,l,gl,'glass'); box(a+.12,b-.12,y+.42,y+.72,l-.03,l-.015,em,'lamp')
            if kind=='desk':
                box(a+.12,b-.1,y+.5,y+.8,z+.27,z+.30,wood); box(x-.16,x+.12,y+.62,y+.64,z+.32,z+.50,blk); box(a+.14,a+.17,y+.52,y+.55,z,z+.27,metal); box(b-.15,b-.12,y+.52,y+.55,z,z+.27,metal)
                for t in range(6): box(a+.1+t*.06,a+.14+t*.06,y+1.05,y+1.18,z+.55,z+.55+random.uniform(.08,.14),random.choice(book))
                box(a+.06,b-.3,y+1.02,y+1.19,z+.535,z+.55,wood)
            else:                                    # a machine room: two racks full of drawers
                for rx in(a+.10,x+.11):
                    box(rx,rx+.23,y+.62,y+1.0,z,z+.54,blk,'rack',.006); box(rx+.19,rx+.199,y+.60,y+.604,z+.06,z+.48,em,'led')
                    for t in range(7): box(rx+.02,rx+.17,y+.605,y+.62,z+.04+t*.07,z+.09+t*.07,metal,'u',.004)
    body=box(cx-w/2,cx+w/2,y,y+d,-.02,h,m,'body')
    bpy.ops.object.select_all(action='DESELECT'); [c.select_set(True) for c in cuts]; bpy.context.view_layer.objects.active=cuts[0]; bpy.ops.object.join(); cut=bpy.context.object; cut.hide_render=True
    bo=body.modifiers.new('c','BOOLEAN'); bo.object=cut; bo.solver='EXACT'; bv=body.modifiers.new('b','BEVEL'); bv.width=.02; bv.segments=2; bv.limit_method='ANGLE'
    box(cx-w/2-.08,cx+w/2+.08,y-.08,y+d+.08,-.02,.07,con[1],'plinth',.012); box(cx+w*.05,cx+w*.34,y+d*.4,y+d*.8,h,h+.34,m,'plant',.015); box(cx-w*.3,cx-w*.1,y+d*.35,y+d*.55,h,h+.22,metal,'ac',.01)
    return w,h
ma_,ea=lamp('la',46); mb_,eb=lamp('lb',0); mc_,ec=lamp('lc',30)
XA,XB,XC=-5.75,-.75,5.2
tower(XA,.4,2,2,con[0],ma_); tower(XB,.2,2,7,con[1],mb_,kind='rack')
# the third one: a bare frame, the machine that prints it still standing over it
y=0; cols,rows=3,4; w=cols*PX+.36; d=2.4; b0=.55
def layers(x0,x1,y0,y1,z0,z1,st=.045):               # printed in layers
    z=z0; i=0
    while z<z1-.001:
        g=.007*(i%2); box(x0+g,x1-g,y0+g,y1-g,z,min(z+st,z1),con[2],'lay',.008); z+=st; i+=1
box(XC-w/2,XC+w/2,y,y+d,-.02,b0,con[2],'pod',.02)
for r in range(rows+1):
    z=b0+r*PZ; full=r<rows
    x1=XC+w/2
    box(XC-w/2,x1,y,y+d,z,z+.12,con[2],'slab',.015)
    if r==rows: break
    for c in range(cols+1):
        x=XC+(c-cols/2)*PX
        for yy in(y+.04,y+d-.2): layers(x-.08,x+.08,yy,yy+.16,z+.12,z+PZ)
top=b0+rows*PZ+.12
for c,hh in((0,.62),(1,.40),(2,.13)):                 # the next floor, half printed
    x=XC+(c-cols/2)*PX; layers(x-.08,x+.08,y+.04,y+.2,top,top+hh); layers(x-.08,x+.08,y+d-.2,y+d-.04,top,top+hh)
GX=w/2+.42; GZ=top+1.35
for sx in(-1,1):
    for yy in(y-.25,y+d+.2):
        x=XC+sx*GX
        for a,b in((-.07,-.07),(.07,-.07),(-.07,.07),(.07,.07)): box(x+a-.012,x+a+.012,yy+b-.012,yy+b+.012,0,GZ,metal,'mast')
        z=.3
        while z<GZ: box(x-.08,x+.08,yy-.08,yy+.08,z,z+.02,metal,'rung'); z+=.42
    box(XC+sx*GX-.05,XC+sx*GX+.05,y-.35,y+d+.3,GZ-.55,GZ-.42,metal,'rail',.01)
box(XC-GX,XC+GX,y+.02,y+.10,GZ-.62,GZ-.46,metal,'beam',.01); box(XC-GX,XC+GX,y+.18,y+.22,GZ-.60,GZ-.54,metal,'beam',.01)
hx=XC+(1-cols/2)*PX; box(hx-.16,hx+.16,y-.04,y+.26,GZ-.78,GZ-.40,simple('head',(.62,.60,.56),.35),'head',.02); bpy.ops.mesh.primitive_cone_add(radius1=.02,radius2=.075,depth=GZ-.78-(top+.42),location=(hx,y+.12,(GZ-.78+top+.42)/2)); bpy.context.object.data.materials.append(simple('noz',(.55,.36,.14),.3,1))
box(hx-.03,hx+.03,y+.09,y+.15,top+.405,top+.43,mc_,'hot')
for i,(c,r) in enumerate([(0,0),(2,1),(1,2)]):       # work lights
    x=XC+(c-1)*PX; z=b0+r*PZ+PZ-.18; bpy.ops.mesh.primitive_uv_sphere_add(radius=.045,location=(x,y+1.1,z)); bpy.context.object.data.materials.append(mc_); box(x-.004,x+.004,y+1.098,y+1.102,z,z+.2,metal)
    p=bpy.data.lights.new('w','POINT'); p.energy=26; p.color=(1,.52,.2); p.shadow_soft_size=.05; q=bpy.data.objects.new('w',p); s.collection.objects.link(q); q.location=(x,y+1.1,z-.08)
# ground and far city, as in the hero
g=concrete('ground',(.10,.108,.13),rough=.2,board=0,scale=.45); box(-60,60,-40,80,-.4,-.02,g); far=concrete('far',(.16,.175,.21),board=.6)
j=simple('joint',(.02,.02,.025),.8)
for x in range(-24,25,4): box(x-.012,x+.012,-40,60,-.03,-.0185,j)
for yy in range(-24,41,4): box(-60,60,yy-.012,yy+.012,-.03,-.0186,j)
for i in range(44): x=random.uniform(-34,34); yy=random.uniform(18,46); q=random.uniform(1.8,4.5); box(x-q/2,x+q/2,yy,yy+q,-.02,random.uniform(1.2,5.5),far,'far',.03)
hz=bpy.data.materials.new('haze'); hz.use_nodes=True; t=hz.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); tr=t.nodes.new('ShaderNodeBsdfTransparent'); em=t.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(.20,.24,.45,1); em.inputs[1].default_value=.42; mi=t.nodes.new('ShaderNodeMixShader')
ge=t.nodes.new('ShaderNodeNewGeometry'); sp=t.nodes.new('ShaderNodeSeparateXYZ'); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=0; mr.inputs[2].default_value=9; mr.inputs[3].default_value=.42; mr.inputs[4].default_value=0
t.links.new(ge.outputs['Position'],sp.inputs[0]); t.links.new(sp.outputs[2],mr.inputs[0]); t.links.new(mr.outputs[0],mi.inputs[0]); t.links.new(tr.outputs[0],mi.inputs[1]); t.links.new(em.outputs[0],mi.inputs[2]); t.links.new(mi.outputs[0],o.inputs[0])
for yy in(9,16,23,31): q=box(-70,70,yy,yy+.001,-.02,9,hz,'haze'); q.visible_diffuse=False; q.visible_shadow=False
sky(st=.60); k=area((-20,-14,16),(0,2,3),8,1000,(.70,.80,1)); r=area((24,14,10),(2,2,4),7,2400,(1,.60,.42)); k.visible_glossy=False; r.visible_glossy=False
if view=='d': c=camera((-.6,-27,1.7),(-.6,0,1.7),50,4,27); c.data.shift_y=.135; w,h=1920,1080
else: c=camera((-.1,-27,1.7),(-.1,0,1.7),62,4,27); c.data.shift_y=.30; w,h=1200,1200
from bpy_extras.object_utils import world_to_camera_view as V
s.render.resolution_x=w; s.render.resolution_y=h; bpy.context.view_layer.update()
print({n:[round(v,4) for v in V(s,c,Vector((x,0,0)))[:2]] for n,x in(('a',XA),('b',XB),('c',XC))},flush=True)
os.makedirs('towers',exist_ok=True)
for p in passes:
    eb.inputs[1].default_value=66 if p=='on' else 0
    render(os.path.abspath(f'towers/{view}-{p}-{pct}.png'),w,h,spp,pct); print(p,flush=True)
