# distance from the camera to the chip, frame by frame, for the counter on the page
import re,math,json,numpy as np,sys
s=open(sys.path[0]+'/shot.py').read(); K=eval(re.search(r"K=(\[.*?\])\nimport",s,re.S).group(1).replace('*off0','0,0,0'),dict(d0=math.dist((-6.5,-27,2.9),(.7628,4.1412,9.0680)),U=.0044,a0=0,e0=0,off0=type('o',(),dict(x=0,y=0,z=0))))
ns={'np':np}; exec(s[s.index("def P(x,y"):s.index("kf=np.array")],ns)
x=np.array([k[0] for k in K],float); y=np.log(np.array([[k[1]] for k in K],float)); I=ns['P'](x,y)
json.dump([float('%.2g'%math.exp(I(f)[0])) for f in range(1,301)],open(sys.path[0]+'/../content/shot.json','w'))
