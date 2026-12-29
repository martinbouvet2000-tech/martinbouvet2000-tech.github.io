import bpy, math, random, json, os
from mathutils import Vector
random.seed(7)
C = bpy.context
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine='CYCLES'; c=s.cycles
    c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.use_adaptive_sampling=True; c.adaptive_threshold=0.03
    c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=8
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4
    s.render.use_persistent_data=True
    s.view_settings.view_transform='AgX'
    return s
def mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True
    return m, m.node_tree, m.node_tree.nodes.get('Principled BSDF') or next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def concrete(name, col=(.36,.37,.39), rough=.82, board=1.0, scale=1.0):
    m,t,b=mat(name); N=t.nodes; L=t.links
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3
    oi=N.new('ShaderNodeObjectInfo')
    add=N.new('ShaderNodeVectorMath'); add.operation='ADD'
    rnd=N.new('ShaderNodeVectorMath'); rnd.operation='SCALE'; rnd.inputs[0].default_value=(31,17,5); L.new(oi.outputs['Random'],rnd.inputs['Scale'])
    L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],add.inputs[0]); L.new(rnd.outputs[0],add.inputs[1])
    def noise(s,d,r=.6,strech=None):
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r
        if strech:
            q=N.new('ShaderNodeMapping'); q.inputs['Scale'].default_value=strech; L.new(add.outputs[0],q.inputs[0]); L.new(q.outputs[0],n.inputs['Vector'])
        else: L.new(add.outputs[0],n.inputs['Vector'])
        return n.outputs[0]
    big=noise(.55,5); mid=noise(3.2,8,.7); streak=noise(1.6,6,.65,(3.5,3.5,.22)); fine=noise(38,6,.75)
    def ramp(i,a,c,p0,p1):
        r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=p0; r.color_ramp.elements[1].position=p1
        r.color_ramp.elements[0].color=(a,a,a,1); r.color_ramp.elements[1].color=(c,c,c,1); L.new(i,r.inputs[0]); return r.outputs[0]
    def mul(a,c):
        x=N.new('ShaderNodeMath'); x.operation='MULTIPLY'; L.new(a,x.inputs[0]); 
        if isinstance(c,(int,float)): x.inputs[1].default_value=c
        else: L.new(c,x.inputs[1])
        return x.outputs[0]
    v=mul(mul(ramp(big,.72,1.18,.3,.7),ramp(mid,.82,1.12,.3,.72)),mul(ramp(streak,.78,1.05,.32,.6),ramp(fine,.86,1.08,.3,.7)))
    mx=N.new('ShaderNodeVectorMath'); mx.operation='SCALE'; mx.inputs[0].default_value=col; L.new(v,mx.inputs['Scale']); L.new(mx.outputs[0],b.inputs['Base Color'])
    L.new(ramp(mid,rough-.16,rough+.1,.3,.7),b.inputs['Roughness'])
    # height: boards + pits + grain
    sep=N.new('ShaderNodeSeparateXYZ'); L.new(add.outputs[0],sep.inputs[0])
    # formwork panels: thin shadow joints and tie holes on every side
    geo=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],geo.inputs[0])
    def ma(op,a,c=None):
        x=N.new('ShaderNodeMath'); x.operation=op
        for i,q in enumerate((a,c)):
            if q is None: continue
            if isinstance(q,(int,float)): x.inputs[i].default_value=q
            else: L.new(q,x.inputs[i])
        return x.outputs[0]
    def dist(o,p,off=0): return ma('ABSOLUTE',ma('SUBTRACT',ma('FRACT',ma('ADD',ma('DIVIDE',o,p),off+100)),.5))
    jz=dist(geo.outputs[2],1.28,.5); 
    joint=ma('MINIMUM',ma('MULTIPLY',jz,1.28),1)
    boards=ramp(joint,0,1,.004,.013)
    u=ma('ADD',geo.outputs[0],geo.outputs[1])
    hx=ma('MULTIPLY',dist(u,1.0,.0),1.0); hz=ma('MULTIPLY',dist(geo.outputs[2],1.28,.72),1.28)
    hole=ramp(ma('SQRT',ma('ADD',ma('MULTIPLY',hx,hx),ma('MULTIPLY',hz,hz))),0,1,.017,.026)
    if board>.05: boards=ma('MINIMUM',boards,hole)
    dark=ramp(boards,.45 if board>.05 else 1,1,0,1)
    vor=N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value=15; L.new(add.outputs[0],vor.inputs[0])
    pits=ramp(vor.outputs[0],0,1,.02,.10)
    def bump(h,dist,st,prev=None):
        n=N.new('ShaderNodeBump'); n.inputs['Distance'].default_value=dist; n.inputs['Strength'].default_value=st; L.new(h,n.inputs['Height'])
        if prev: L.new(prev,n.inputs['Normal'])
        return n.outputs[0]
    mm=N.new('ShaderNodeVectorMath'); mm.operation='SCALE'; L.new(mx.outputs[0],mm.inputs[0]); L.new(dark,mm.inputs['Scale']); L.new(mm.outputs[0],b.inputs['Base Color'])
    n1=bump(boards,.02,.8*min(1,board)); n2=bump(pits,.02,.55,n1); n3=bump(fine,.012,.45,n2); n4=bump(mid,.03,.35,n3)
    L.new(n4,b.inputs['Normal'])
    return m
def simple(name,col,rough=.4,metal=0,emit=None,strength=0,coat=0):
    m,t,b=mat(name); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=strength
    return m
def glass():
    m,t,b=mat('glass'); N=t.nodes; L=t.links; N.remove(b)
    tr=N.new('ShaderNodeBsdfTransparent'); gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.02
    fr=N.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.5; mx=N.new('ShaderNodeMixShader')
    ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.2; bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.004; L.new(ns.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],gl.inputs['Normal'])
    L.new(fr.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(gl.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],next(n for n in N if n.type=='OUTPUT_MATERIAL').inputs[0])
    return m
def box(x0,x1,y0,y1,z0,z1,m=None,name='box',bevel=0):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    if m: me.materials.append(m)
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3; b.limit_method='ANGLE'
    return o
def look(cam,target):
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
def camera(loc,target,lens=50,fstop=None,focus=None):
    c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); bpy.context.scene.collection.objects.link(o)
    o.location=loc; look(o,target); c.lens=lens
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus or (Vector(target)-Vector(loc)).length
    bpy.context.scene.camera=o; return o
def area(loc,target,size,power,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('area','AREA'); l.energy=power; l.color=col; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('area',l); bpy.context.scene.collection.objects.link(o); o.location=loc; look(o,target); return o
def world(col,strength):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True
    bg=w.node_tree.nodes.get('Background') or next(n for n in w.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(*col,1); bg.inputs[1].default_value=strength; return bg
def render(path,w,h,spp,pct=100):
    s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=pct; s.cycles.samples=spp; s.render.filepath=path; bpy.ops.render.render(write_still=True)

def sky(top=(.020,.045,.17),mid=(.10,.19,.52),low=(.62,.42,.42),st=1.0):
    bg=world((1,1,1),st); t=bg.id_data; N=t.nodes; L=t.links
    tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sp.inputs[0])
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(*low,1); e[1].position=.62; e[1].color=(*top,1); q=e.new(.16); q.color=(*mid,1)
    L.new(sp.outputs[2],r.inputs[0]); L.new(r.outputs[0],bg.inputs[0]); return bg
