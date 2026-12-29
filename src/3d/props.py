from lib import *
import bmesh
def rbox(w,h,d,r,m,name,edge=.0,seg=12):
    """rounded slab, width x, height z, depth y, centred at origin"""
    bm=bmesh.new(); vs=[]
    for cx,cz,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(seg+1):
            a=math.radians(a0+90*i/seg); vs.append(bm.verts.new((cx+r*math.cos(a),-d/2,cz+r*math.sin(a))))
    f=bm.faces.new(vs); 
    if d: 
        e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,d,0),verts=[v for v in e['geom'] if isinstance(v,bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    uv=bm.loops.layers.uv.new('UVMap')
    for fa in bm.faces:
        for l in fa.loops: l[uv].uv=((l.vert.co.x+w/2)/w,(l.vert.co.z+h/2)/h)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if edge:
        b=o.modifiers.new('b','BEVEL'); b.width=edge; b.segments=4; b.limit_method='ANGLE'; b.angle_limit=math.radians(50); 
        for p in me.polygons: p.use_smooth=True
    return o
def screen(path,strength=1.0,seq=0,name='scr'):
    m,t,b=mat(name); N=t.nodes; L=t.links; im=N.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.abspath(path)); im.extension='EXTEND'
    if seq: im.image.source='SEQUENCE'; im.image_user.frame_duration=seq; im.image_user.frame_start=1; im.image_user.frame_offset=0; im.image_user.use_auto_refresh=True
    b.inputs['Base Color'].default_value=(.005,.005,.006,1); b.inputs['Roughness'].default_value=.07; L.new(im.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=strength; return m
def parent(objs,loc,rot):
    e=bpy.data.objects.new('grp',None); bpy.context.scene.collection.objects.link(e)
    for o in objs: o.parent=e
    e.location=loc; e.rotation_euler=[math.radians(a) for a in rot]; return e
def phone(scr,ratio=2.0,h=1.5):
    w=h/ratio; al=simple('alu',(.28,.29,.31),.28,1); bk=simple('blk',(.004,.004,.005),.06,coat=1)
    body=rbox(w+.075,h+.075,.085,.135,al,'body',.018); gl=rbox(w+.045,h+.045,.006,.122,bk,'face'); gl.location.y=-.0445
    sc=rbox(w,h,.002,.10,scr,'screen'); sc.location.y=-.0485
    isl=rbox(.2,.055,.002,.027,bk,'isl'); isl.location=(0,-.0498,h/2-.065)
    b1=rbox(.012,.18,.03,.005,al,'btn'); b1.location=(w/2+.041,0,h*.2)
    return [body,gl,sc,isl,b1]
def laptop(scr,w=3.2,angle=108):
    h=w*.625; al=simple('alu2',(.30,.31,.33),.33,1); bk=simple('blk2',(.004,.004,.005),.08,coat=1); kb=simple('key',(.012,.012,.014),.55)
    lid=[rbox(w+.14,h+.16,.045,.09,al,'lid',.014),rbox(w+.12,h+.14,.004,.08,bk,'bez'),rbox(w,h,.002,.03,scr,'screen')]
    lid[1].location.y=-.024; lid[2].location.y=-.0275; lid[2].location.z=.01
    for o in lid: o.location.z+=(h+.16)/2
    L=parent(lid,(0,0,.075),(-(angle-90),0,0))
    base=rbox(w+.14,h+.02,.085,.09,al,'base',.016); base.rotation_euler=(math.radians(-90),0,0); base.location=(0,-(h+.02)/2,.045)
    obs=[L,base]
    kw=(w*.86)/14; y0=-.16
    well=box(-w*.44,w*.44,-.16-5.2*kw,-.11,.087,.0885,simple('well',(.16,.17,.18),.5,1)); obs.append(well)
    for r in range(5):
        for c in range(14):
            if r==4 and 3<=c<=8:
                if c>3: continue
                x0=-w*.43+c*kw; k=box(x0+.012,x0+6*kw-.012,y0-(r+1)*kw+.012,y0-r*kw-.012,.087,.1,kb,'k',.006)
            else: x0=-w*.43+c*kw; k=box(x0+.012,x0+kw-.012,y0-(r+1)*kw+.012,y0-r*kw-.012,.087,.1,kb,'k',.006)
            obs.append(k)
    tp=box(-w*.19,w*.19,-h+.06,y0-5*kw-.12,.0875,.0895,simple('tp',(.27,.28,.30),.25,1),'tp',.003); obs.append(tp)
    return obs
