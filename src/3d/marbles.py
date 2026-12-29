from props import *
import sys
# 76 requests: one gate, then three. marbles.py pct spp frames|all
pct,spp=int(sys.argv[1]),int(sys.argv[2]); s=reset(); s.render.fps=24
TOT=168; OPEN=84
con=concrete('tray',(.33,.34,.37),board=0,scale=1.4); drk=concrete('drk',(.10,.108,.13),rough=.30,board=0,scale=.6); st=simple('steel',(.86,.87,.90),.16,1); br=simple('gate',(.95,.42,.05),.32,1)
sc=s.collection
bpy.ops.rigidbody.world_add(); rw=s.rigidbody_world; rw.substeps_per_frame=20; rw.solver_iterations=30; rw.point_cache.frame_end=TOT+60
def rb(o,typ='PASSIVE',shape='BOX',kin=False,fr=.02,re=.12):
    bpy.context.view_layer.objects.active=o; 
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True); bpy.ops.rigidbody.object_add(type=typ); r=o.rigid_body; r.collision_shape=shape; r.friction=fr; r.restitution=re; r.kinematic=kin; r.use_margin=True; r.collision_margin=.0; return r
def cb(x0,x1,y0,y1,z0,z1,m,name,bev=.012):
    o=box(-(x1-x0)/2,(x1-x0)/2,-(y1-y0)/2,(y1-y0)/2,-(z1-z0)/2,(z1-z0)/2,m,name,bev); o.location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2); return o
# gravity tilted instead of the tray: same physics, simpler geometry
s.gravity=(0,-5.0,-8.6)
W=1.75
rb(cb(-W-.25,W+.25,-5.2,3.0,-.3,0,con,'bed',.02))
for a in[(-W-.25,-W,-5.2,3.0),(W,W+.25,-5.2,3.0),(-W,W,2.75,3.0)]: rb(cb(*a,0,.42,con,'wall'))
R=.125; g=.60
# partition with three openings, channels after it
xs=(-1.1,0,1.1); edges=[-W]+sum([[x-g/2,x+g/2] for x in xs],[])+[W]
for i in range(0,8,2): rb(cb(edges[i],edges[i+1],-5.2,-.55,0,.42,con,'rib'))
gates=[]
for i,x in enumerate(xs):
    o=cb(x-g/2-.05,x+g/2+.05,-.62,-.55,.0,.62,br,'gate',.01); rb(o,kin=True); gates.append(o)
    for f,z in ([(1,.31),(OPEN+i*3,.31),(OPEN+i*3+9,.92)] if i!=1 else [(1,.31),(TOT+60,.31)]): o.location.z=z; o.keyframe_insert('location',frame=f+40)
# the middle gate blinks open for one ball at a time: that is the lock
m=gates[1]; m.animation_data_clear()
f=1
seq=[(1,.31)]
for k in range(0,5): a=44+k*17; seq+= [(a,.31),(a+2,.80),(a+4,.80),(a+6,.31)]
seq+=[(40+OPEN,.31),(40+OPEN+9,.92)]
for ff,z in seq: m.location.z=z; m.keyframe_insert('location',frame=ff)
rows=0; n=0; random.seed(3)
while n<76:
    for c in range(11):
        if n>=76: break
        x=-W+.16+c*.318+(.08 if rows%2 else 0); y=-.30+rows*.30
        bpy.ops.mesh.primitive_uv_sphere_add(radius=R,segments=48,ring_count=28,location=(x+random.uniform(-.01,.01),y,R+.002)); o=bpy.context.object; o.data.materials.append(st); bpy.ops.object.shade_smooth(); q=rb(o,'ACTIVE','SPHERE',fr=0.0,re=.32); q.mass=.1; q.linear_damping=.05; q.angular_damping=.12; q.use_deactivation=False; n+=1
    rows+=1
if sys.argv[3]=='sim':
    bpy.ops.ptcache.free_bake_all()
    balls=[o for o in bpy.data.objects if o.name.startswith('Sphere')]
    for f in range(1,240):
        s.frame_set(f)
        if f%20==0: dg=bpy.context.evaluated_depsgraph_get(); ys=sorted(b.evaluated_get(dg).matrix_world.translation.y for b in balls); print('SIM',f-41,sum(y<-.7 for y in ys),sum(y<-5.2 for y in ys),[round(y,2) for y in ys[:6]],flush=True)
    sys.exit()
box(-40,40,-40,30,-1.4,-1.3,drk)
world((.10,.17,.42),.45); k=area((-6,-4,7),(0,-1,0),4,430,(.62,.76,1)); area((5.5,1.5,2.4),(0,-1,.1),1.6,620,(1,.50,.15),3.0); area((0,-8,5),(0,-2,0),5,120,(.6,.72,1),1)
c=camera((-3.0,-7.4,4.6),(.35,-1.0,0),45,2.4,8.6)
bpy.ops.ptcache.free_bake_all(); 
fr=range(TOT) if sys.argv[3]=='all' else [int(x) for x in sys.argv[3].split(',')]
os.makedirs('f_marbles',exist_ok=True)
last=0
want=set(fr)
for f in range(1,40+TOT+1):
    s.frame_set(f)
    i=f-41
    if i in want:
        p=os.path.abspath('f_marbles/%04d.png'%i)
        if not os.path.exists(p) or sys.argv[3]!='all': render(p,1280,800,spp,pct)
