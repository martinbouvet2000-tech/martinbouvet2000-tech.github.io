from lib import *
def setcam(k):
    if k=='d': loc,yaw,lens,sx,sy=(-6.5,-27,2.9),-13.0,34,-.115,.125; w,h=2240,1260
    else: loc,yaw,lens,sx,sy=(-4.2,-31,3.0),-9.5,47,-.0,.13; w,h=960,1560
    c=camera(loc,(0,0,3),lens,3.2,28); c.rotation_euler=(math.radians(90),0,math.radians(yaw)); c.data.shift_x=sx; c.data.shift_y=sy
    if k=='m': c.data.sensor_fit='HORIZONTAL'
    return c,w,h
