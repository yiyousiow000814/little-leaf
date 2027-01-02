# platform roofs end at the building that stands over the tracks
import copy as _c
new=[];n=0
def _cut(b,ys):
    global n
    x0,y0,x1,y1=b['g'].bounds;p=b['parts'][0];xm=(x0+x1)/2;o=[]
    for a,c in ys:
        q=_c.deepcopy({k:v for k,v in b.items() if k!='g'});q['g']=box(x0,a,x1,c)
        q['parts']=[(xm,(a+c)/2,c-a,x1-x0,math.pi/2)+tuple(p[5:])] if p[2]>p[3] else [(xm,(a+c)/2,x1-x0,c-a,0)+tuple(p[5:])];o.append(q)
    n+=1;return o
import math
from shapely.geometry import box
out=set()
for b in BL:
    if b.get('use')!='站台雨棚': continue
    x0,y0,x1,y1=b['g'].bounds
    if abs(y0-10368.9)<1 and 25750<x0<25790: new+=_cut(b,[(10398.3,y1)]);out.add(id(b))
    elif abs((x0+x1)/2-9317)<1 and abs(y0-7073)<1 or abs((x0+x1)/2-9333.2)<1 and abs(y0-7073)<1: new+=_cut(b,[(y0,7101.8),(7116.2,y1)]);out.add(id(b))
BL[:]=[b for b in BL if id(b) not in out]+new
hp=[(i,t) for i,t in enumerate(PT) if t[0]=='helipad' and abs(t[1]-25780)<14 and abs(t[2]-10380)<14]
print('platform roofs cut',n,'helipad',hp)
