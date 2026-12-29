from lib import *
import sys
AMB=(1.0,.50,.13)
# id, cols, agents, x centre, y front, extra height at base, cell width
SEC=[('patron',1,'1',0.6,3.4,8.2,1.9),('business',3,'111110000',-3.6,2.2,2.6,1),('school',2,'110000',-6.3,.2,1.0,1),
('studio',2,'11111',3.7,1.9,2.9,1),('documents',1,'111',-.95,.6,2.7,1.15),('arsenal',3,'000000000',7.5,3.4,3.1,1),
('tooling',2,'0000',6.6,.2,.9,1),('knowledge',1,'00',-8.6,2.6,1.5,1),('projects',1,'00',9.6,1.2,2.2,1),('operations',1,'00',1.45,-.9,.75,1),('doctor',1,'1',3.9,-1.9,.7,1.2),
('db',0,'d',-3.7,-1.5,0,1),('desk',0,'d',-1.3,-2.6,0,1)]
def build():
    s=reset()
    con=[concrete('c%d'%i,col,board=b) for i,(col,b) in enumerate([((.40,.405,.42),1),((.30,.31,.335),1),((.50,.50,.50),.5),((.22,.235,.27),1)])]
    gl=glass(); metal=simple('metal',(.03,.032,.04),.35,.9); wood=simple('wood',(.25,.12,.05),.45); 
    lamps={}
    W,H,PX,PZ=.68,.92,1.0,1.28   # opening and pitch
    for k,(id,cols,ag,cx,y,base,cw) in enumerate(SEC):
        m=con[{'patron':3,'business':0,'school':2,'studio':1,'documents':2,'arsenal':1,'tooling':0,'knowledge':0,'projects':3,'operations':2,'doctor':0,'db':1,'desk':0}[id]]
        em=bpy.data.materials.new('lamp_'+id); em.use_nodes=True; t=em.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); e.inputs[0].default_value=(*AMB,1); e.inputs[1].default_value=0; lamps[id]=e
        cuts=[]
        def opening(x,z,w,h,on,deep=1.15,desk=True):
            cuts.append(box(x-w/2,x+w/2,y-.05,y+deep,z,z+h,None,'cut'))
            r=y+.16; f=.035
            for a in [(x-w/2,x-w/2+f,z,z+h),(x+w/2-f,x+w/2,z,z+h),(x-w/2,x+w/2,z,z+f),(x-w/2,x+w/2,z+h-f,z+h)]: box(a[0],a[1],r-.03,r+.03,a[2],a[3],metal,'frame')
            if desk: box(x-w*.06,x-w*.06+.022,r-.025,r+.025,z,z+h,metal,'mull')
            box(x-w/2,x+w/2,r,r+.004,z,z+h,gl,'glass')
            if on: box(x-w*.32,x+w*.32,y+.42,y+.72,z+h-.03,z+h-.015,em,'lamp')
            if desk:
                q=random.uniform(-.06,.06)
                box(x-w*.36+q,x+w*.3+q,y+.5,y+.8,z+h*.30,z+h*.33,wood,'desk'); box(x-w*.34+q,x-w*.31+q,y+.52,y+.55,z,z+h*.3,metal); box(x+w*.25+q,x+w*.28+q,y+.52,y+.55,z,z+h*.3,metal)
                
                kind=random.random()
                if kind<.45:
                    for sh in(.18,.42,.66): 
                        box(x+w*.16,x+w*.47,y+.98,y+1.13,z+h*sh,z+h*sh+.015,wood,'shelf')
                        for bk in range(5):
                            if random.random()<.8: bx=x+w*.17+bk*w*.055; box(bx,bx+w*.04,y+1.0,y+1.1,z+h*sh+.015,z+h*sh+.015+random.uniform(.09,.16),random.choice([metal,wood,con[2]]),'book')
                elif kind<.7: box(x-w*.42,x-w*.2,y+1.12,y+1.14,z+h*.45,z+h*.82,con[2],'print')
                box(x-w*.14+q,x+w*.16+q,y+.62,y+.64,z+h*.37,z+h*.58,metal,'screen'); box(x-.01+q,x+.015+q,y+.62,y+.645,z+h*.32,z+h*.4,metal)
        if cols==0:
            w,h,d=1.9,1.75,1.9; opening(cx,.0,.72,1.15,True,1.2,False)
        elif id=='patron':
            w,h,d=2.7,base+2.2,2.6; opening(cx,base+.45,1.95,1.15,True)
        else:
            rows=-(-len(ag)//cols); w=cols*cw+.42; h=base+rows*PZ+.4; d=2.3
            for i,a in enumerate(ag):
                r,c=divmod(i,cols); opening(cx+(c-(cols-1)/2)*cw, base+.2+(rows-1-r)*PZ, W*(1.2 if cw>1 else 1), H, a=='1')
        cuts.append(box(cx-w/2+.11,cx+w/2-.11,y+.11,y+d-.11,h,h+.6,None,'cut'))
        body=box(cx-w/2,cx+w/2,y,y+d,-.02,h+.2,m,'b_'+id)
        if cuts:
            bpy.ops.object.select_all(action='DESELECT')
            for c in cuts: c.select_set(True)
            bpy.context.view_layer.objects.active=cuts[0]
            if len(cuts)>1: bpy.ops.object.join()
            cut=bpy.context.view_layer.objects.active; cut.hide_render=True
            bo=body.modifiers.new('cut','BOOLEAN'); bo.object=cut; bo.solver='EXACT'; bo.operation='DIFFERENCE'
        bv=body.modifiers.new('bev','BEVEL'); bv.width=.022; bv.segments=2; bv.limit_method='ANGLE'
        # roof: parapet, plant room, ducts
        if w>1.6: box(cx+w*.05,cx+w*.36,y+d*.4,y+d*.8,h,h+.42,m,'plant',.015); box(cx-w*.3,cx-w*.12,y+d*.35,y+d*.55,h,h+.26,metal,'ac',.01)
        if id=='patron':
            bpy.ops.mesh.primitive_cylinder_add(radius=.035,depth=2.6,location=(cx-.6,y+.7,h+1.3)); bpy.context.object.data.materials.append(metal)
            for zz in(.9,1.4,1.9): box(cx-.6-.28,cx-.6+.28,y+.69,y+.71,h+zz,h+zz+.02,metal)
        if cols>0:
            dx=cx-w*.18; box(dx-.3,dx+.3,y-.012,y+.05,.05,.92,metal,'door',.005); box(dx-.45,dx+.45,y-.5,y+.02,1.0,1.05,metal,'canopy',.008)
            bpy.ops.mesh.primitive_cylinder_add(radius=.028,depth=h-.2,location=(cx+w/2-.12,y-.04,h/2)); bpy.context.object.data.materials.append(metal)
        else: box(cx-.62,cx+.62,y-.55,y+.02,1.26,1.32,metal,'canopy',.008)
        # plinth, blind openings for the solid part of tall blocks
        box(cx-w/2-.1,cx+w/2+.1,y-.1,y+d+.1,-.02,.07,con[2],'plinth',.012)
    # surrounding blank blocks
    blk=concrete('blank',(.16,.175,.21),board=.6)
    for i in range(46):
        x=random.uniform(-34,34); yy=random.uniform(16,44); w=random.uniform(1.8,4.5); h=random.uniform(1.5,7); box(x-w/2,x+w/2,yy,yy+w,-.02,h,blk,'far',.03)
    for x,yy,w,h in [(-12.6,5.5,2.6,3.6),(12.6,3.6,2.6,5.2),(12.4,.2,1.8,2.4),(16,2,2.5,3.8)]: box(x-w/2,x+w/2,yy,yy+2.4,-.02,h,blk,'side',.03)
    # haze between the city and the distance
    hz=bpy.data.materials.new('haze'); hz.use_nodes=True; t=hz.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); tr=t.nodes.new('ShaderNodeBsdfTransparent'); em=t.nodes.new('ShaderNodeEmission'); em.name='haze'; em.inputs[0].default_value=(.20,.24,.45,1); em.inputs[1].default_value=.55; mi=t.nodes.new('ShaderNodeMixShader')
    ge=t.nodes.new('ShaderNodeNewGeometry'); sp=t.nodes.new('ShaderNodeSeparateXYZ'); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=0; mr.inputs[2].default_value=9; mr.inputs[3].default_value=.42; mr.inputs[4].default_value=0
    t.links.new(ge.outputs['Position'],sp.inputs[0]); t.links.new(sp.outputs[2],mr.inputs[0]); t.links.new(mr.outputs[0],mi.inputs[0]); t.links.new(tr.outputs[0],mi.inputs[1]); t.links.new(em.outputs[0],mi.inputs[2]); t.links.new(mi.outputs[0],o.inputs[0])
    for yy in(8.5,15,22,30): 
        q=box(-70,70,yy,yy+.001,-.02,9,hz,'haze'); q.visible_diffuse=False; q.visible_shadow=False
    # ground: polished wet slab
    g=concrete('ground',(.10,.108,.13),rough=.22,board=0,scale=.45); 
    box(-60,60,-40,80,-.4,-.02,g,'ground')
    j=simple('joint',(.02,.02,.025),.8)
    for x in range(-24,25,4): box(x-.012,x+.012,-40,60,-.03,-.0185,j)
    for yy in range(-24,41,4): box(-60,60,yy-.012,yy+.012,-.03,-.0186,j)
    return s,lamps
