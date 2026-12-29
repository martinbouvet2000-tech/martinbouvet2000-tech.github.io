# The last picture of the page: the same city, once night has fallen. python night.py <pct> <spp>
from city import *
pct,spp=int(sys.argv[1]),int(sys.argv[2]); s,lamps=build()
B=dict(patron=1,db=.6,desk=.6,documents=.9,business=.9,school=.9,studio=.9,doctor=.9)
for q,e in lamps.items(): e.inputs[1].default_value=30*B.get(q,0)
sky((.0025,.006,.028),(.010,.020,.075),(.060,.060,.120),1.0); k=area((-20,-14,16),(0,2,3),8,300,(.55,.70,1)); r=area((24,14,10),(2,2,4),7,420,(.75,.75,1)); k.visible_glossy=False; r.visible_glossy=False
[n for n in bpy.data.materials['haze'].node_tree.nodes if n.type=='EMISSION'][0].inputs[1].default_value=.085
c=camera((-9.5,-29,2.1),(0,0,3),33,3.2,30); c.rotation_euler=(math.radians(90),0,math.radians(-9)); c.data.shift_x=-.02; c.data.shift_y=.17
os.makedirs('towers',exist_ok=True); render(os.path.abspath(f'towers/night-{pct}.png'),1920,1080,spp,pct)
