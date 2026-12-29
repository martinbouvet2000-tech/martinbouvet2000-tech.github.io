# The machine: a generic desktop computer with a glass side, in centimetres, front facing -y.
from props import *
import bmesh
def cyl(r,d,loc,m,axis='y',n=48,name='cyl',bev=0):
    rot={'y':(math.radians(90),0,0),'x':(0,math.radians(90),0),'z':(0,0,0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=loc,rotation=rot,vertices=n); o=bpy.context.object; o.name=name; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; b.limit_method='ANGLE'
    return o
def tube(pts,r,m,name='tube'):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=5; sp=c.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for b,p in zip(sp.bezier_points,pts): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    c.materials.append(m); o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o); return o
def many(boxes,m,name,bev=0):
    """many axis-aligned boxes in one mesh"""
    v=[];f=[]
    for x0,x1,y0,y1,z0,z1 in boxes:
        k=len(v); v+=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
        f+=[tuple(k+i for i in q) for q in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; b.limit_method='ANGLE'
    return o
def glow(name,col,st):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=st; return m,e
def fan(R,x,y,z,m,hubm,n=9,depth=1.3,name='fan'):
    """rotor: swept, twisted blades"""
    bm=bmesh.new(); S=9; W=5; r0=R*.36
    for b in range(n):
        g=[]
        for i in range(S+1):
            u=i/S; r=r0*.92+(R-r0*.92)*u; a0=b*2*math.pi/n+u*.55; span=2*math.pi/n*(.80+.22*u); row=[]
            for j in range(W+1):
                w=j/W; a=a0+span*w; row.append(bm.verts.new((r*math.cos(a),(w-.5)*depth*(1-.35*u)+.18*math.sin(w*math.pi),r*math.sin(a))))
            g.append(row)
        for i in range(S):
            for j in range(W): bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1])).smooth=True
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.10
    h=cyl(r0,depth*.95,(0,0,0),hubm,name='hub',bev=.12); c=cyl(r0*.62,.05,(0,-depth*.49,0),simple('hubcap',(.10,.10,.11),.25,1),name='cap'); rg=None
    bpy.ops.mesh.primitive_torus_add(major_radius=R*.985,minor_radius=.06,rotation=(math.radians(90),0,0),major_segments=72); rg=bpy.context.object; rg.data.materials.append(m)
    e=bpy.data.objects.new('rotor',None); bpy.context.scene.collection.objects.link(e)
    for q in(o,h,c,rg): q.parent=e
    e.location=(x,y,z); return e
def group(objs,name):
    e=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(e)
    for o in objs:
        if o.parent is None: o.parent=e
    return e
def new_since(before): return [o for o in bpy.data.objects if o not in before]
def pcb(name,col,scale=1.0):
    """solder mask with procedural copper traces"""
    m,t,b=mat(name); N=t.nodes; L=t.links; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; mp.inputs['Rotation'].default_value=(math.radians(90),0,0); L.new(tc.outputs['Object'],mp.inputs[0])
    br=N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=1.0; br.inputs['Mortar Size'].default_value=.035; br.inputs['Brick Width'].default_value=1.7; br.inputs['Row Height'].default_value=.17; br.inputs['Color1'].default_value=(0,0,0,1); br.inputs['Color2'].default_value=(0,0,0,1); br.inputs['Mortar'].default_value=(1,1,1,1); L.new(mp.outputs[0],br.inputs[0])
    vo=N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=2.1; L.new(mp.outputs[0],vo.inputs[0]); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.055; r.color_ramp.elements[0].color=(1,1,1,1); r.color_ramp.elements[1].position=.075; r.color_ramp.elements[1].color=(0,0,0,1); L.new(vo.outputs[0],r.inputs[0])
    ad=N.new('ShaderNodeMath'); ad.operation='MAXIMUM'; L.new(br.outputs[0],ad.inputs[0]); L.new(r.outputs[0],ad.inputs[1])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(ad.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(*col,1); mx.inputs[7].default_value=(*[c*2.6+.006 for c in col],1); L.new(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.38; b.inputs['Coat Weight'].default_value=.4
    bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.012; bp.inputs['Strength'].default_value=.6; L.new(ad.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def pulses(name,axis,col=(1,.38,.05)):
    """light running along the streets of the die"""
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes; L=t.links
    g=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Object'],sp.inputs[0])
    a,c=(sp.outputs[0],sp.outputs[2]) if axis=='x' else (sp.outputs[2],sp.outputs[0])
    def ma(op,p,q=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((p,q)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    ph=N.new('ShaderNodeValue'); ph.name='phase'; w=N.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions='1D'; L.new(ma('FLOOR',ma('MULTIPLY',c,9.7)),w.inputs['W'])
    f=ma('FRACT',ma('ADD',ma('MULTIPLY',a,1.1),ma('ADD',ma('MULTIPLY',w.outputs[0],7.3),ma('MULTIPLY',ph.outputs[0],ma('ADD',w.outputs[0],.5)))))
    k=ma('POWER',f,11); e=N.new('ShaderNodeEmission'); e.name='pulse'; e.inputs[0].default_value=(*col,1); st=N.new('ShaderNodeValue'); st.name='gain'; st.outputs[0].default_value=1; L.new(ma('MULTIPLY',ma('ADD',ma('MULTIPLY',k,7),.16),st.outputs[0]),e.inputs[1]); o=N.new('ShaderNodeOutputMaterial'); L.new(e.outputs[0],o.inputs[0]); return m
def build_pc():
    rnd=random.Random(5); G={}
    blk=simple('pcblk',(.022,.022,.026),.40); blk2=simple('pcgrey',(.10,.105,.115),.34,.7); al=simple('pcalu',(.42,.43,.45),.28,1); fin=simple('fin',(.62,.63,.66),.24,1); cu=simple('copper',(.80,.36,.18),.20,1); rub=simple('rub',(.008,.008,.009),.6); gold=simple('gold',(.85,.56,.20),.25,1)
    amb,ae=glow('strip',(1,.40,.06),3.2); G['strip']=ae; gl=bpy.data.materials['glass'].copy(); [l_ for l_ in [gl.node_tree.links.remove(k) for k in list(gl.node_tree.links) if k.to_socket.name=='Normal']]
    L,D,H=46,22,46
    b=set(bpy.data.objects)
    e=1.0
    for x in(-L/2,L/2-e):
        for y in(-D/2,D/2-e): box(x,x+e,y,y+e,0,H,blk2,'post',.18)
    for z in(0,H-e):
        for y in(-D/2,D/2-e): box(-L/2,L/2,y,y+e,z,z+e,blk2,'rail',.18)
        for x in(-L/2,L/2-e): box(x,x+e,-D/2,D/2,z,z+e,blk2,'rail',.18)
    box(-L/2+.5,L/2-.5,D/2-.6,D/2-.3,.5,H-.5,blk,'back'); many([(-L/2+1+i*.8,-L/2+1.45+i*.8,-D/2+1,D/2-1,H-.7,H-.5) for i in range(55)],blk2,'grille'); box(-L/2+1,L/2-1,-D/2+.4,D/2-1,1,9.2,blk,'psu',.25)
    box(-L/2+1.2,L/2-1.2,-D/2+.3,-D/2+.5,9.0,9.18,amb,'ledline'); box(-L/2+.9,L/2-.9,-D/2+.8,-D/2+1.0,H-1.25,H-1.1,amb,'ledtop'); box(L/2-1.1,L/2-.6,-D/2+1,D/2-1,1,H-1,blk,'rear')
    for x in(-L/2+3,L/2-3):
        for y in(-D/2+3,D/2-3): cyl(1.2,1.6,(x,y,-.8),rub,'z')
    # motherboard
    pm=pcb('mobo',(.012,.014,.018),.8); y=D/2-1.6
    box(-9,18,y-.16,y,12,H-3,pm,'mobo')
    many([(x,x+w,y-.16-h,y-.16,z,z+q) for x,z,w,q,h in [(rnd.uniform(-8.5,17),rnd.uniform(13,41),rnd.uniform(.2,.9),rnd.uniform(.2,.7),rnd.uniform(.1,.5)) for _ in range(170)]],blk,'smd',.03)
    for i in range(16): cyl(.35,1.0,(-7.5+rnd.random()*24,y-.66,rnd.uniform(26,41)),al,n=24)
    many([(-8.6,-6.2,y-2.2,y-.16,27,41),(-6,13.5-9,y-2.2,y-.16,40.6,42.6)],blk2,'vrm',.2)
    for i in range(4):
        x=10.2+i*1.15; box(x,x+.55,y-4.3,y-.2,27.5,41,blk,'ram',.08); box(x+.04,x+.51,y-4.55,y-4.3,27.6,40.9,amb,'ramled')
    # processor cooler: fins, pipes, fan
    many([(-4.6,7.6,y-10.6,y-4.5,28.2+i*.33,28.2+i*.33+.05) for i in range(38)],fin,'fins'); 
    for x in(-2.6,-.6,3.4,5.4): cyl(.34,14,(x,y-7.4,34.6),cu,'z',20)
    for x,z in((-4.7,28),(7.4,28)): box(x,x+.3,y-11.4,y-4.4,27.9,41,blk,'clip')
    # case fans on the side, seen edge on, and one facing us behind
    fs=[]
    for z in(17.5,30.5,40.0)[:2]: 
        box(-L/2+1.1,-L/2+3.6,-6.2,6.2,z-6,z+6,blk,'fanframe',.3)
    # cables
    for i in range(6): tube([(12.5,y-2,20.5),(15.5+i*.3,y-7-i*.2,20+i*.45),(19.4,y-6,14+i*.4),(19.6,y-3,9)],.21,rub,'cable')
    for i in range(8): tube([(17.8,y-.6,30+i*.55),(19.5,y-3.5,29+i*.5),(20.3,y-3.6,20+i*.4),(20.0,y-3,9)],.2,rub,'cable')
    G['case']=group(new_since(b),'g_case'); b=set(bpy.data.objects)
    g=box(-L/2+.2,L/2-.2,-D/2-.45,-D/2-.05,.3,H-.3,gl,'panel'); G['panel']=group([g],'g_panel'); b=set(bpy.data.objects)
    # graphics card, upright, fans towards the glass. Origin = middle of the die face.
    PW,PH=31,13.2
    pg=pcb('gpcb',(.010,.012,.016),1.15); sub=simple('substrate',(.020,.045,.040),.35,coat=.3); chipm=simple('memchip',(.016,.016,.018),.33)
    box(-PW/2+1,PW/2-2,.30,.47,-PH/2+.7,PH/2-.7,pg,'gpcb')
    box(-3.1,3.1,.13,.30,-3.1,3.1,sub,'sub',.03); many([(-3.3,3.3,.10,.30,s*3.3-.12,s*3.3+.12) for s in(-1,1)]+[(s*3.3-.12,s*3.3+.12,.10,.30,-3.3,3.3) for s in(-1,1)],al,'stiff',.03)
    # little capacitors around the die
    q=[]
    for i in range(26):
        u=-2.7+i*.216; q+=[(u,u+.12,.06,.13,2.35,2.6),(u,u+.12,.06,.13,-2.6,-2.35)]
        if abs(u)<2.2: q+=[(2.45,2.7,.06,.13,u,u+.12),(-2.7,-2.45,.06,.13,u,u+.12)]
    many(q,gold,'caps0',.01)
    mem=[(x,z) for x in(-5.0,5.0) for z in(-3.4,-1.15,1.1,3.35)]+[(x,z) for x in(-2.0,.5) for z in(4.7,)]+[(-.75,-4.75)]
    for x,z in mem: box(x-.72,x+.72,.12,.30,z-.95 if abs(x)>4 else z-.72,z+.95 if abs(x)>4 else z+.72,chipm,'mem',.04)
    many([(x-.55,x+.55,-.25,.30,z-.55,z+.55) for x in(-8.2,-9.6,8.0,9.4) for z in(-4,-2.6,-1.2,.2,1.6,3,4.4)],blk2,'choke',.09)
    many([(x-.28,x+.28,.10,.30,z-.38,z+.38) for x in(-6.9,-10.9,6.7,10.7) for z in(-4,-2.6,-1.2,.2,1.6,3,4.4)],blk,'mos',.04)
    for x in(-12.2,11.6):
        for z in(-3.6,-2.2,-.8,.6,2,3.4): cyl(.42,.75,(x,-.08,z),al,n=28,bev=.05)
    many([(a,a+rnd.uniform(.08,.2),.2,.3,c,c+rnd.uniform(.05,.12)) for a,c in [(rnd.uniform(-13.5,12),rnd.uniform(-5.4,5.4)) for _ in range(420)] if abs(a)>3.5 or abs(c)>3.5],gold,'smd2')
    # die: a grid of blocks, streets between them
    dw,dh=2.05,1.85; dm=simple('die0',(.014,.016,.024),.12,.7,coat=.6); box(-dw,dw,.05,.13,-dh,dh,dm,'die',.02)
    dA=simple('dieA',(.055,.062,.085),.25,.85); dB=simple('dieB',(.16,.17,.20),.22,.9); dC=simple('dieC',(.30,.20,.13),.24,.9); bl={0:[],1:[],2:[]}; p=.103; nx,nz=int(2*dw/p)-1,int(2*dh/p)-1
    big=set(); occ=set()
    for (bx,bz,w,h,ht) in [(4,4,7,5,.06),(26,5,8,4,.05),(15,14,8,7,.12),(4,24,6,7,.09),(27,22,7,8,.105),(14,28,9,4,.07),(3,14,5,5,.06),(30,13,5,5,.08)]:
        for i in range(w):
            for j in range(h): occ.add((bx+i,bz+j))
        x0=-dw+p*.7+bx*p; z0=-dh+p*.7+bz*p; bl[1].append((x0,x0+w*p-.03,.05-ht,.05,z0,z0+h*p-.03))
        for i in range(w*2-1):
            for j in range(h*2-1):
                if rnd.random()<.72: a=x0+.012+i*p/2; c=z0+.012+j*p/2; t=.05-ht; bl[rnd.choice((0,1,1,2))].append((a,a+.036,t-rnd.uniform(.003,.022)*(3.2 if rnd.random()<.12 else 1),t,c,c+.036))
    for i in range(nx):
        for j in range(nz):
            if (i,j) in occ: continue
            x0=-dw+p*.7+i*p; z0=-dh+p*.7+j*p; d=math.hypot(x0/dw,z0/dh); r=rnd.random()
            if i%9==8 or j%8==7: continue
            if r<.55: ht=rnd.uniform(.008,.045)*(1.25-d*.5); bl[rnd.choice((0,0,1,2))].append((x0,x0+p-.026,.05-ht,.05,z0,z0+p-.026))
            else:
                for u in(0,1):
                    for v in(0,1): ht=rnd.uniform(.005,.06)*(1.25-d*.5)*(1.7 if rnd.random()<.1 else 1); a=x0+u*p/2; c=z0+v*p/2; bl[rnd.choice((0,1,2))].append((a,a+p/2-.018,.05-ht,.05,c,c+p/2-.018))
    for k,m in((0,dA),(1,dB),(2,dC)): many(bl[k],m,'dieblocks')
    px,pz=pulses('px','x'),pulses('pz','z'); G['pulse']=[px,pz]
    many([(-dw+.03,dw-.03,.046,.05,-dh+p*.7+j*p-.018,-dh+p*.7+j*p-.008) for j in range(0,nz+1)]+[(-dw+.03,dw-.03,.044,.05,-dh+p*.7+(j+.32)*p,-dh+p*.7+(j+.48)*p) for j in range(7,nz,8)],px,'streetx')
    many([(-dw+p*.7+i*p-.018,-dw+p*.7+i*p-.008,.046,.05,-dh+.03,dh-.03) for i in range(0,nx+1)]+[(-dw+p*.7+(i+.32)*p,-dw+p*.7+(i+.48)*p,.044,.05,-dh+.03,dh-.03) for i in range(8,nx,9)],pz,'streetz')
    G['board']=group(new_since(b),'g_board'); b=set(bpy.data.objects)
    # cooler: base plate, pipes, fins
    box(-3.6,3.6,-.35,-.02,-3.4,3.4,cu,'plate',.06)
    many([(-PW/2+1.2+i*.36,-PW/2+1.2+i*.36+.055,-3.1,-.55,-PH/2+.9,PH/2-.9) for i in range(79)],fin,'gfins')
    for z in(-4.3,-2.6,-.9,.9,2.6,4.3): cyl(.33,PW-3,(0,-1.2,z),cu,'x',22); 
    for z in(-4.3,-.9,2.6): tube([(-PW/2+1.5,-1.2,z),(-PW/2+.5,-1.2,z+.85),(-PW/2+1.5,-1.2,z+1.7)],.33,cu,'bend'); tube([(PW/2-1.5,-1.2,z),(PW/2-.5,-1.2,z+.85),(PW/2-1.5,-1.2,z+1.7)],.33,cu,'bend')
    G['cooler']=group(new_since(b),'g_cooler'); b=set(bpy.data.objects)
    # shroud with three openings and rotors
    sh=simple('shroud',(.13,.135,.15),.34,.75); s=rbox(PW,PH,2.4,1.5,sh,'shroud',.22); s.location.y=-4.0
    cut=[cyl(4.55,6,(x,-4,0),blk,n=96) for x in(-10.1,0,10.1)]
    bpy.ops.object.select_all(action='DESELECT'); [c.select_set(True) for c in cut]; bpy.context.view_layer.objects.active=cut[0]; bpy.ops.object.join(); c=bpy.context.object; c.hide_render=True; c.name='cutf'
    bo=s.modifiers.new('cut','BOOLEAN'); bo.object=c; bo.solver='EXACT'; bo.operation='DIFFERENCE'; s.modifiers.move(1,0)
    for x in(-10.1,0,10.1):
        bpy.ops.mesh.primitive_torus_add(major_radius=4.62,minor_radius=.09,location=(x,-5.2,0),rotation=(math.radians(90),0,0),major_segments=96); bpy.context.object.data.materials.append(al)
        bpy.ops.mesh.primitive_torus_add(major_radius=4.50,minor_radius=.05,location=(x,-3.0,0),rotation=(math.radians(90),0,0),major_segments=96); bpy.context.object.data.materials.append(amb)
        many([(x-.12,x+.12,-3.0,-2.86,-4.6,4.6),(x-4.6,x+4.6,-3.0,-2.86,-.12,.12)],blk,'spider')
    many([(-5.4,-4.72,-5.24,-5.15,-5.2+i*.5,-5.0+i*.5) for i in range(5)]+[(4.72,5.4,-5.24,-5.15,3.1+i*.5,3.3+i*.5) for i in range(5)],al,'accent')
    fb=simple('blade',(.022,.023,.027),.33,coat=.5); G['rotors']=[fan(4.35,x,-4.1,0,fb,fb) for x in(-10.1,0,10.1)]
    G['shroud']=group(new_since(b),'g_shroud'); b=set(bpy.data.objects)
    # bracket under the card
    for x in(-12,9): many([(x,x+1.4,.6,1.4,-PH/2-2.2,PH/2-1)],blk2,'bracket',.1)
    G['brack']=group(new_since(b),'g_brack')
    card=group([G['board'],G['cooler'],G['shroud'],G['brack']],'g_card'); card.location=(1.0,-1.5,18.4); G['card']=card
    return group([G['case'],G['panel'],card],'g_pc'),G
