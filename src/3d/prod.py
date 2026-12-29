from props import *
import sys
# products on cast concrete at dusk. usage: prod.py id pct spp [frames]
k,pct,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fr=int(sys.argv[4]) if len(sys.argv)>4 else 0
s=reset(); s.view_settings.view_transform='AgX'
c1=concrete('slab',(.36,.37,.40),board=.4,scale=1.2); c2=concrete('wall',(.17,.185,.225),board=1,scale=.7); wet=concrete('floor',(.10,.11,.135),rough=.24,board=0,scale=.6)
box(-40,40,-20,30,-1.2,-1.0,wet); wl=box(-40,40,4.6,6,-1,12,c2)
world((.10,.17,.42),.35)
ka=area((-7,-5,7),(0,0,.5),4,420,(.62,.75,1)); ka.visible_glossy=False
if k=='cortex':
    box(-2.7,2.7,-2.6,1.0,-1.0,0,c1,'plinth',.02); g=parent(laptop(screen('s_cortex.png',1.15),3.4,106),(0,.1,0),(0,0,16)); cam0,cam1=((-4.6,-9.2,2.5),(-2.6,-9.9,1.9)); tg=(-.05,-.1,.95); lens=58; w,h=1500,1000
if k=='awy':
    box(-1.5,1.5,-1.3,1.2,-1.0,-.55,c1,'plinth',.02); box(-.75,.75,.22,.75,-.56,.62,concrete('s2',(.24,.255,.29),board=.3,scale=1.5),'back',.015); g=parent(phone(screen('s_awy.png',1.1),2.0,2.5),(0,.02,.74),(-9,0,8)); cam0,cam1=((1.9,-7.2,1.0),(-.5,-7.4,.75)); tg=(0,0,.62); lens=62; w,h=1000,1300
if k=='diavie':
    box(-2.7,2.7,-2.6,1.0,-1.0,0,c1,'plinth',.02); g=parent(laptop(screen('s_diavie.png',1.0),3.4,108),(.1,.1,0),(0,0,-15)); cam0,cam1=((4.3,-9.3,2.4),(2.0,-10,1.8)); tg=(.1,-.1,.95); lens=58; w,h=1500,1000
# the amber window light that ties every scene to the city
l=area((6.5 if k!='diavie' else -6.5,-1.5,2.6),(0,0,.6),1.4,210,(1,.52,.17),2.0); area((0,3.9,3.6),(0,4.6,1.2),3.4,46,(1,.50,.15),.3)
c=camera(cam0,tg,lens,2.2,None)
def pose(t):
    c.location=Vector(cam0).lerp(Vector(cam1),t); look(c,tg); c.data.dof.focus_distance=(Vector(tg)-c.location).length-.2
if not fr: pose(.35); render(os.path.abspath('pr_%s.png'%k),w,h,spp,pct)
else:
    os.makedirs('f_'+k,exist_ok=True)
    for i in range(fr):
        p=os.path.abspath('f_%s/%04d.png'%(k,i))
        if os.path.exists(p): continue
        t=i/(fr-1); pose(.5-.5*math.cos(math.pi*t)); render(p,w,h,spp,pct)
