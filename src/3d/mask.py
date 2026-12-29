# what stands in front of the name in the sky: alpha of the city without the distant blocks
from city import *; from cams import *
import sys
k=sys.argv[1]; s,l=build(); c,w,h=setcam(k); c.data.dof.use_dof=False
for o in bpy.data.objects:
    if o.name.split('.')[0] in('far','haze','cut'): o.hide_render=True
world((0,0,0),0); m=simple('flat',(0,0,0),1); bpy.context.view_layer.material_override=m
s.render.film_transparent=True; s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=False; s.cycles.max_bounces=0; s.render.image_settings.color_mode='RGBA'
render(os.path.abspath('mask_%s.png'%k),w,h,16)
