from PIL import Image, ImageDraw, ImageFilter
import math, os, random
os.makedirs('w',exist_ok=True); W,H=390,844; random.seed(4)
ph=[random.random()*6 for _ in range(23)]
for f in range(1,121):
    t=f/24; im=Image.new('RGB',(W*2,H*2),(4,6,16)); d=ImageDraw.Draw(im)
    talk=1 if t>2.5 else 0; col=(255,181,39) if talk else (150,175,255)
    amp=(0.12+.88*max(0,math.sin((t-.4)/1.6*math.pi))) if t<2.0 else .06 if t<2.5 else min(1,(t-2.5)*3)*(.75 if t<4.6 else max(.08,.75-(t-4.6)*2))
    for i in range(23):
        x=(i-11)*26+W; env=math.exp(-((i-11)/7)**2); h=12+env*amp*420*(.35+.65*abs(math.sin(t*7+ph[i])*math.cos(t*4.1+ph[i]*2)))
        d.rounded_rectangle((x-7,H-h/2,x+7,H+h/2),7,fill=col)
    g=im.filter(ImageFilter.GaussianBlur(26)); im=Image.blend(im,Image.eval(g,lambda v:min(255,int(v*1.6))),.35) if False else __import__('PIL.ImageChops',fromlist=['x']).add(im,g)
    im.save('w/%04d.png'%f)
