# One continuous shot: from the city, through the window, into the machine, down to the chip.
# python shot.py <pct> <spp> <frames: a,b,c or start-end[:step/mod]>
from city import *; from cams import *; from pc import *
import sys,time
pct,spp,sel=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; NF=300; U=.0044
t0=time.time(); s,lamps=build(); hero,w,h=setcam('d')
s.render.fps=24
BASE=dict(patron=.95,db=.5,desk=.5,documents=.85,business=.85,school=.85,studio=.85,doctor=.85)
for q,e in lamps.items(): e.inputs[1].default_value=62*BASE.get(q,0)
bg=sky(st=.62*1.35); key=area((-20,-14,16),(0,2,3),8,1100*1.35,(.70,.80,1)); rim=area((24,14,10),(2,2,4),7,2400*1.35,(1,.60,.42))
haze=[n for n in bpy.data.materials['haze'].node_tree.nodes if n.type=='EMISSION'][0]; haze.inputs[1].default_value*=1.35
for o in(key,rim): o.visible_glossy=False
# clear the toy furniture of the lit room, furnish it for a close look
X0,X1,Y0,Y1,Z0,Z1=.6-.975,.6+.975,3.4,4.55,8.65,9.8
for o in list(bpy.data.objects):
    if o.type!='MESH' or o.name.split('.')[0] not in('desk','box','shelf','book','print','screen','mull'): continue
    c=sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
    if X0-.01<c.x<X1+.01 and Y0<c.y<Y1+.01 and Z0-.01<c.z<Z1+.01: bpy.data.objects.remove(o)
rm=[]
def cm(*a,**k): o=box(*a,**k); rm.append(o); return o     # room in centimetres: x right, y deep, z up, origin = floor middle at the window
wal,t,b=mat('walnut'); N=t.nodes; L=t.links; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.012,.16,.16); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.4; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.68; n.inputs['Distortion'].default_value=.6
r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.05,.022,.010,1); r.color_ramp.elements[1].color=(.27,.125,.050,1); r.color_ramp.elements[0].position=.34; r.color_ramp.elements[1].position=.68
L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],n.inputs[0]); L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.36
blk=simple('rblk',(.02,.02,.023),.45); wall=concrete('rwall',(.42,.42,.43),board=0,scale=.02); cloth=simple('cloth',(.10,.14,.27),.9); paper=simple('paper',(.75,.72,.66),.8)
cm(-221,221,6,258,0,1.2,wal,'floor'); cm(-221,221,255,258,1,260,wall,'rback')
D0,D1,DZ=118,214,75                       # the desk
cm(-120,190,D0,D1,DZ-4,DZ,wal,'rdesk',.6)
for x in(-112,176):
    for y in(D0+6,D1-10): cm(x,x+5,y,y+5,1,DZ-4,blk,'leg')
# shelves with books on the back wall
rr=random.Random(3); cols=[blk,paper,cloth,wal,simple('ochre',(.55,.24,.05),.7),simple('sage',(.18,.24,.22),.8)]
for z in(128,168,208):
    cm(-190,-20,232,255,z,z+3,wal,'rshelf',.4); x=-186
    while x<-26:
        wd=rr.uniform(2,5.5); hh=rr.uniform(17,28)
        if rr.random()<.8: cm(x,x+wd,235,235+rr.uniform(14,19),z+3,z+3+hh,rr.choice(cols),'rbook',.15)
        x+=wd+.4+(rr.random()<.12)*14
for z in(150,200): cm(60,150,232,255,z,z+3,wal,'rshelf',.4)
for i in range(9): cm(64+i*4.6,64+i*4.6+3.8,236,252,153,153+rr.uniform(18,27),rr.choice(cols),'rbook',.15)
# monitor showing the city, keyboard, lamp, notebook
b0=set(bpy.data.objects); sc=rbox(68,38,.1,.8,screen('t3d.png',.9),'mon'); sc.location.y=-1.0; bk=rbox(70,40,1.8,1.4,blk,'monb',.3); mo=group([sc,bk],'g_mon'); mo.location=(-62,176,DZ+34); mo.rotation_euler[2]=math.radians(-14); rm.append(mo)
cm(-67,-57,176,180,DZ,DZ+26,blk,'mst',.5); cm(-76,-48,168,190,DZ,DZ+1.2,blk,'mst',.4)
rm.append(many([(-84+i*2.9,-84+i*2.9+2.5,132+j*2.9,132+j*2.9+2.5,DZ+1,DZ+2.2) for i in range(15) for j in range(5)],simple('keys',(.06,.06,.068),.55),'keys',.25)); cm(-86,-39,130,148,DZ,DZ+1.2,blk,'kb',.4)
cm(112,134,136,168,DZ,DZ+2.2,paper,'nb',.2); cm(111.5,134.5,135.5,168.5,DZ+2.2,DZ+2.7,cloth,'nb',.2)
cup=cyl(4.2,9,(98,140,DZ+4.5),simple('cup',(.62,.60,.57),.35),'z',48,bev=.3); rm.append(cup)
bulb,be=glow('bulb',(1,.50,.14),16); 
for o in [cyl(8,1.6,(150,186,DZ+.8),blk,'z',bev=.3),tube([(150,186,DZ+1),(150,188,DZ+30),(142,182,DZ+46),(132,176,DZ+45)],.7,blk,'arm')]: rm.append(o)
bpy.ops.mesh.primitive_cone_add(radius1=9,radius2=3.4,depth=11,location=(130,175,DZ+41),vertices=48,end_fill_type='NOTHING'); q=bpy.context.object; q.data.materials.append(simple('shade',(.60,.25,.03),.35)); q.modifiers.new('s','SOLIDIFY').thickness=.25; [setattr(p,'use_smooth',True) for p in q.data.polygons]; rm.append(q); rm.append(cyl(3,3,(130,175,DZ+38),bulb,'z',24))
pc,G=build_pc(); pc.location=(36,170,DZ+1.6); rm.append(pc)
# lights that belong to the desk, sized for the machine
def light(loc,to,size,p,col): o=area(loc,to,size,p*U*U,col); rm.append(o); o.visible_glossy=True; return o
c0=Vector((36,170,DZ+22))
kl=light(c0+Vector((-60,-78,70)),c0,60,90000,(.55,.70,1)); kr=light(c0+Vector((85,-50,50)),c0,30,80000,(1,.62,.30)); top=light(c0+Vector((0,-6,23.4)),c0,20,9000,(1,.70,.42))
for o in(kl,kr): o.visible_camera=False
top.data.shape='RECTANGLE'; top.data.size=40; top.data.size_y=12; top.visible_camera=False
g=bpy.data.objects.new('g_room',None); s.collection.objects.link(g)
for o in rm:
    if o.parent is None: o.parent=g
g.location=(.6,3.4,8.65); g.scale=(U,U,U)
bpy.context.view_layer.update(); T=G['card'].matrix_world@Vector((0,-.05,0)); print('built',round(time.time()-t0),T,flush=True)
EL,ER,ET=kl.data.energy,kr.data.energy,top.data.energy
for o in list(bpy.data.objects):
    if o.name.split('.')[0]=='glass' and o.type=='MESH' and (o.matrix_world@Vector(o.bound_box[0])).z>8.5: bpy.data.objects.remove(o)
# camera keys: everything is relative to the chip and to the distance from it, so the speed feels constant at every scale
HL=Vector((-6.5,-27,2.9)); hd=(HL-T); hv=Vector((math.sin(math.radians(13)),math.cos(math.radians(13)),0)); d0=hd.length
off0=(HL+hv*d0-T)/d0; a0=math.degrees(math.atan2(hd.x,-hd.y)); e0=math.degrees(math.asin(hd.z/d0))
K=[ # frame, distance (cm), azimuth, elevation, look offset (x,y,z), up tilt, lens, shift x, shift y, blur circle
 (1,d0/U,a0,e0,*off0,0,34,-.115,.125,0),
 (30,4700,a0*.86,e0*.62,off0.x*.55,off0.y*.55,off0.z*.55,0,34,-.06,.066,0),
 (62,1000,-7,-1,.00,0,.02,0,34,-.01,.01,0),
 (88,285,4,7,-.10,0,.05,0,34,0,0,.2),
 (112,112,11,9,.0,0,.04,0,36,0,0,.35),
 (128,88,2,7,.0,0,.03,0,38,0,0,.35),
 (152,96,33,20,-.09,-.14,-.06,0,38,0,0,.4),
 (182,88,41,23,-.12,-.16,-.10,0,38,0,0,.4),
 (208,30,22,10,0,0,0,0,40,0,0,.5),
 (232,10.5,2,-4,0,0,0,.0,42,0,0,.45),
 (256,4.2,-10,-38,0,.0,.02,.55,40,0,0,.5),
 (278,2.0,-16,-66,.05,.0,.12,1,34,0,0,.55),
 (300,1.42,-6,-77,.10,.0,.46,1,30,0,0,.55)]
import numpy as np
def P(x,y,axis=0):
    h=np.diff(x)[:,None]; dl=np.diff(y,axis=0)/h; m=np.zeros_like(y); m[0]=dl[0]*0; m[-1]=dl[-1]*.35
    w1=2*h[1:]+h[:-1]; w2=h[1:]+2*h[:-1]; ok=dl[:-1]*dl[1:]>0
    with np.errstate(all='ignore'): m[1:-1]=np.where(ok,(w1+w2)/(w1/dl[:-1]+w2/dl[1:]),0)
    def ev(f):
        i=int(np.clip(np.searchsorted(x,f)-1,0,len(x)-2)); H=x[i+1]-x[i]; u=(f-x[i])/H; u2,u3=u*u,u*u*u
        return (2*u3-3*u2+1)*y[i]+(u3-2*u2+u)*H*m[i]+(3*u2-2*u3)*y[i+1]+(u3-u2)*H*m[i+1]
    return ev
kf=np.array([k[0] for k in K],float); A=np.array([k[1:] for k in K],float); A[:,0]=np.log(A[:,0]); I=P(kf,A,axis=0)
def smooth(f,a,b): x=min(max((f-a)/(b-a),0),1); return x*x*x*(x*(6*x-15)+10)
def pose(f):
    ld,az,el,ox,oy,oz,up,lens,sx,sy,bl=[float(v) for v in I(f)]; d=math.exp(ld)*U; az,el=math.radians(az),math.radians(el)
    p=T+d*Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el))); t=T+d*Vector((ox,oy,oz))
    z=(p-t).normalized(); upv=Vector((0,0,1)).lerp(Vector((0,-1,.0)),up).normalized(); x=upv.cross(z).normalized(); y=z.cross(x)
    from mathutils import Matrix
    hero.matrix_world=Matrix.Translation(p)@Matrix((x,y,z)).transposed().to_4x4(); c=hero.data; c.lens=lens; c.shift_x=sx; c.shift_y=sy; c.clip_start=min(.1,d*.02); c.clip_end=400
    if f<62: c.dof.focus_distance=28 if f<20 else max(d,1); c.dof.aperture_fstop=3.2
    else:
        c.dof.focus_distance=(p-T).length if f<256 else (p-T).length*(1+.25*smooth(f,256,300)); rad=bl*.0105*d*2   # blur circle grows with the subject, like a macro lens
        c.dof.aperture_fstop=c.lens/1000/max(rad,1e-9)*1.0
    # exposure settles as we step inside
    k=smooth(f,48,96); lamps['patron'].inputs[1].default_value=59*(1-k)+1.35*k
    nt=smooth(f,236,272); pl=lamps['patron'].inputs; pl[1].default_value*=1-.62*nt; pl[0].default_value=(1-.80*nt,.50-.12*nt,.13+.75*nt,1); kl.data.energy=EL*(1.9-.7*nt); kr.data.energy=ER*(1-.93*nt); top.data.energy=ET*(1-.95*nt); top.data.color=(1-.45*nt,.70,.42+.58*nt); G['strip'].inputs[1].default_value=3.2-2.7*nt; be.inputs[1].default_value=16-10*nt
    G['panel'].location.z=62*smooth(f,110,134)
    ex=smooth(f,134,162); o1=smooth(f,186,212); o2=smooth(f,190,216)
    G['shroud'].location=(0,-23*ex-6*o1,46*o1); G['shroud'].rotation_euler[0]=math.radians(-24*o1); G['cooler'].location=(0,-11.5*ex-10*o2,-44*o2)
    for i,rt in enumerate(G['rotors']): rt.rotation_euler[1]=-(f*.31+i*.4)
    for m in G['pulse']: m.node_tree.nodes['phase'].outputs[0].default_value=f*.022; m.node_tree.nodes['gain'].outputs[0].default_value=.25+.75*smooth(f,205,245)
if '-' in sel: a,b=sel.split(':')[0].split('-'); st=int(sel.split(':')[1]) if ':' in sel else 1; fr=list(range(int(a),int(b)+1,st))
elif sel=='all': fr=list(range(1,301,4))+list(range(3,301,4))+list(range(2,301,2))
else: fr=[int(x) for x in sel.split(',')]
out='f_shot' if pct==100 else 't_shot'; os.makedirs(out,exist_ok=True)
if __name__=='__main__':
    for f in fr:
        p=os.path.abspath(f'{out}/%04d.png'%f)
        if pct==100 and os.path.exists(p): continue
        t=time.time(); pose(f); render(p,1600,900,spp,pct); print(f,round(time.time()-t,1),flush=True)
