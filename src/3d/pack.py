import bpy, numpy as np, sys, json
from PIL import Image, ImageFilter
k=sys.argv[1]; D='p_%s/'%k; OUT='../../assets/scene/'
import os; os.makedirs(OUT,exist_ok=True)
def rd(n):
    i=bpy.data.images.load(os.path.abspath(D+n+'.exr')); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); return np.clip(a.reshape(h,w,4)[::-1,:,:3],-1e4,1e4)
def blur(a,r):
    out=np.empty_like(a); h,w=a.shape[:2]; f=max(1,int(r/3)); 
    for c in range(a.shape[2] if a.ndim==3 else 1):
        ch=a[...,c] if a.ndim==3 else a
        im=Image.fromarray(ch.astype(np.float32),'F').resize((w//f,h//f),Image.BOX)
        x=np.asarray(im); g=np.exp(-.5*(np.arange(-12,13)/3.5)**2); g/=g.sum()
        x=np.apply_along_axis(lambda v:np.convolve(np.pad(v,12,mode='edge'),g,'valid'),0,x); x=np.apply_along_axis(lambda v:np.convolve(np.pad(v,12,mode='edge'),g,'valid'),1,x)
        y=np.asarray(Image.fromarray(x.astype(np.float32),'F').resize((w,h),Image.BICUBIC))
        if a.ndim==3: out[...,c]=y
        else: out=y
    return out
def glow(a): a=np.clip(a,0,14); W=a.shape[1]; return a+.055*blur(a,W*.006)+.05*blur(a,W*.022)
AMB={'dusk':1.4,'day':2.6}; S=9.0; IDS=['patron','db','desk','documents','business','school','studio','doctor']
lum=np.array([.2126,.7152,.0722],np.float32)
def save(a,n,q=90,ss=0): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(OUT+k+'-'+n+'.jpg',quality=q,subsampling=ss,optimize=True,progressive=True)
enc=lambda x,m: np.sqrt(np.clip(x/m,0,1))
dusk=np.maximum(rd('dusk'),0); day=np.maximum(rd('day'),0)
save(enc(dusk,AMB['dusk']),'dusk',95); save(enc(day,AMB['day']),'day',88)
L=[glow(np.maximum(rd('l_'+i),0)) for i in IDS]; tot=sum(L)
ch=tot/np.maximum(tot.max(2,keepdims=True),1e-4); fade=np.clip(tot.max(2,keepdims=True)/.004,0,1); ch=ch*fade+np.array([1,.52,.15])*(1-fade); 
save(ch,'tint',80,2)
M=[np.cbrt(np.clip(l.max(2)/S,0,1)) for l in L]+[np.asarray(Image.open('mask_%s.png'%k).resize((L[0].shape[1],L[0].shape[0])))[...,3]/255.]  # last channel: what hides the name
for j in range(3): save(np.stack(M[j*3:j*3+3],2),'l%d'%j,92)
p=rd('pos'); far=(np.abs(p).sum(2)<1e-6)|(p[...,1]>15); d=np.where(far,0,1/(np.maximum(np.where(p[...,1]>-3,0,p[...,1]+3),-24)+32)); d=np.clip((d-1/47)/(1/24-1/47),0,1); d[far]=0
gm=((p[...,2]<.01)&~far).astype(np.float32)
im=np.stack([d,gm,np.zeros_like(d)],2); im=Image.fromarray((im*255).astype(np.uint8)); im=im.resize((im.width//4,im.height//4),Image.BOX); dd,gg,_=im.split(); dd=dd.filter(ImageFilter.MaxFilter(27)).filter(ImageFilter.GaussianBlur(9)); im=Image.merge('RGB',(dd,gg.filter(ImageFilter.GaussianBlur(1.2)),_));  # wide, soft depth: edges never bend
im.save(OUT+k+'-geo.jpg',quality=88,subsampling=0)
def agx(c):
    A=np.array([[.6274,.3293,.0433],[.0691,.9195,.0113],[.0164,.0880,.8956]]); I=np.array([[.856627153315983,.0951212405381588,.0482516061458583],[.137318972929847,.761241990602591,.101439036467562],[.11189821299995,.0767994186031903,.811302368396859]])
    O=np.array([[1.1271005818144368,-.11060664309660323,-.016493938717834573],[-.1413297634984383,1.157823702216272,-.016493938717834257],[-.14132976349843826,-.11060664309660294,1.2519364065950405]]); B=np.array([[1.6605,-.5876,-.0728],[-.1246,1.1329,-.0083],[-.0182,-.1006,1.1187]])
    x=c@A.T@I.T; x=np.clip((np.log2(np.maximum(x,1e-10))+12.47393)/(4.026069+12.47393),0,1); x2=x*x;x4=x2*x2
    x=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232
    x=x@O.T; x=np.maximum(x,0)**2.2; x=np.clip(x@B.T,0,1); return np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)
im=Image.fromarray((agx(dusk*1.0+tot*.85)*255+.5).astype(np.uint8)); im.save(OUT+k+'.webp',quality=84,method=6); im.save('final_%s.png'%k)
print(os.popen('ls -la '+OUT).read())
