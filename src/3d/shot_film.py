# encode the shot: all frames when present, nearest ones otherwise
import os,sys,subprocess,shutil
R=sys.path[0]+'/'; O=R+'../../assets/film/'; T=R+'seq/'; shutil.rmtree(T,ignore_errors=True); os.makedirs(T)
have=[]
for f in range(1,301):
    for d in('f_shot','t_shot'):
        p=f'{R}{d}/{f:04d}.png'
        if os.path.exists(p) and os.path.getsize(p)>5000: have.append((f,p)); break
for f in range(1,301): os.symlink(min(have,key=lambda h:abs(h[0]-f))[1],f'{T}{f:04d}.png')
print(len(have)); dr='-draft' in sys.argv
def enc(n,vf,crf,g,pre='slow'):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','24','-i',T+'%04d.png','-vf',vf+',format=yuv420p','-c:v','libx264','-preset','veryfast' if dr else pre,'-crf',str(crf),'-g',str(g),'-keyint_min',str(g),'-sc_threshold','0','-bf','0','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',O+n],check=True); print(n,os.path.getsize(O+n)//1024,'KB')
H='scale=1600:900:flags=lanczos:out_color_matrix=bt709'
enc('shot.mp4',H,24,6); enc('shot-s.mp4','scale=800:450:flags=lanczos:out_color_matrix=bt709',29,6)
cx="if(lt(n,61),976-n*2.93,if(lt(n,150),800-(n-61)*.2,if(lt(n,200),760,if(lt(n,232),760+(n-200)*1.25,800))))"
enc('shot-m.mp4',f"{H},crop=620:900:'min(max(({cx})-310,0),980)':0",25,6)
from PIL import Image
for i,f in enumerate((86,134,176,284)): Image.open(f'{T}{f:04d}.png').convert('RGB').resize((1600,900),Image.LANCZOS).save(f'{O}shot-{i}.webp',quality=80,method=6)
if not dr or '-t' in sys.argv:
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','24','-start_number','100','-i',T+'%04d.png','-frames:v','170','-vf',H+',format=yuv420p','-c:v','libx264','-preset','slow','-crf','26','-movflags','+faststart',O+'talos.mp4'],check=True)
    Image.open(f'{T}0284.png').convert('RGB').resize((1600,900),Image.LANCZOS).save(O+'talos.webp',quality=80,method=6); Image.open(f'{T}0100.png').convert('RGB').resize((1600,900),Image.LANCZOS).save(O+'talos-0.webp',quality=80,method=6)
# The same camera move as twelve stills, for whoever has animations switched off
STEPS=(1,40,62,86,112,134,156,176,200,222,250,284)
for f in STEPS:
    a=Image.open(f'{T}{f:04d}.png').convert('RGB').resize((1600,900),Image.LANCZOS); a.save(f'{O}step-{f}.webp',quality=78,method=6)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',O+'shot-m.mp4','-vf',f"select=eq(n\\,{f-1})",'-frames:v','1','-c:v','libwebp','-quality','80',f'{O}step-m-{f}.webp'],check=True)
