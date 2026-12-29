# label anchors for both views, straight from the 3D scene
from city import *; from cams import *
from bpy_extras.object_utils import world_to_camera_view as w2c
s,l=build(); R={}
for k,fx in(('d',.8),('m',.5)):
    c,w,h=setcam(k); s.render.resolution_x=w; s.render.resolution_y=h; bpy.context.view_layer.update(); P={}
    for S in SEC:
        b=bpy.data.objects['b_'+S[0]]; q=[w2c(s,c,b.matrix_world@Vector(v)) for v in b.bound_box]
        P[S[0]]=[round(min(p.x for p in q),4),round(1-max(p.y for p in q),4),round(max(p.x for p in q),4),round(1-min(p.y for p in q),4)]
    R[k]=dict(w=w,h=h,fx=fx,fy=1,pos=P)
json.dump(R,open('../../src/content/scene.json','w'),indent=1); print(R)
