# frames -> mp4 + posters. film.py name
import sys, os, glob, subprocess, shutil
from PIL import Image
OUT='../../assets/film/'
n=sys.argv[1]
C={'founder-os':('f_marbles',(1280,800),24,150),'voice':('f_talos',(1280,800),24,74),'nightshift':('f_nights',(1440,900),24,-1),'cortex':('f_cortex',(1200,800),12,0),'nous-deux':('f_awy',(800,1040),12,0),'diavie':('f_diavie',(1200,800),12,0)}
d,size,fps,rep=C[n]; F=sorted(glob.glob(d+'/*.png')); t='enc_'+n; os.makedirs(t,exist_ok=True)
I=[Image.open(f).convert('RGB').resize(size,Image.LANCZOS) for f in F]; vf=[]
if n=='nightshift':
    seq=[I[0]]*14
    for a,b in zip(I,I[1:]): seq+=[Image.blend(a,b,k) for k in(.15,.55,.85,1)]
    seq+=[I[-1]]*24
else: seq=I
if fps==12: vf=['minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1']
for i,x in enumerate(seq): x.save(f'{t}/{i:04d}.png',compress_level=1)
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(fps),'-i',t+'/%04d.png']+(['-vf',vf[0]] if vf else [])+['-c:v','libx264','-preset','slow','-crf','24','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',OUT+n+'.mp4'],check=True)
I[rep].save(OUT+n+'.webp',quality=80,method=6)
if rep: I[0].save(OUT+n+'-0.webp',quality=78,method=6)
print(n,len(seq),os.path.getsize(OUT+n+'.mp4')//1024,'KB')
