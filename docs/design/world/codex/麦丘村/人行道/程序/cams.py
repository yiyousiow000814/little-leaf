import sys;sys.argv=['x'];sys.path.insert(0,'/tmp/pv')
from base import *
import topo;topo.setup(P.rsplit('/',2)[0])
r=lambda x,y,h:[x,y,float(topo.road(x,y))+h]
# 这条巷子的中线
best=min((h for h in H if h['人行道宽']>0),key=lambda h:LineString(np.array(h['线形'])[:,:2]).distance(Point(7281,8520)));L=LineString(np.array(best['线形'])[:,:2]);s=L.project(Point(7281,8520));print(best['宽'],best['人行道宽'],s,L.length,[L.interpolate(s+k).coords[0] for k in(-10,0,10)])
def at(ds,off):
    a,b=[np.array(L.interpolate(s+ds+e).coords[0]) for e in(-.5,.5)];t=b-a;t/=np.hypot(*t);p=(a+b)/2+np.array((-t[1],t[0]))*off;return p
C={'原点':[7280,8520],'底':[7420,0,8585]}
def cam(n,a,b,f,ha=1.6,hb=.3):C[n]=dict(e=r(*at(*a),ha),t=r(*at(*b),hb),f=f)
cam('a',(-9,1.2),(6,2.4),55);cam('b',(-3,1.3),(0,3.0),45,1.5,.1);cam('c',(12,-3.2),(-8,-2.6),55,1.6,.5);cam('d',(-22,0),(10,0),60,7,0)
json.dump(C,open('cam.json','w'))
cam('g1',(-15,-.3),(-11.5,2.7),50,1.4,.1);cam('g2',(13,.2),(8.5,-3.2),50,1.4,.1);cam('w1',(4.2,1.0),(5.2,2.6),35,1.0,.1);cam('w2',(9.5,-1.2),(8,-3),40,1.1,.1);cam('k1',(-3.2,1.2),(-1.6,2.35),40,.9,.1);cam('k2',(1.5,1.3),(4.5,2.6),40,1.1,.1);cam('k3',(3,-1.5),(-1.5,-2.8),40,1.2,.1);cam('k4',(7,-1.0),(3.5,-2.9),45,1.2,.1)
json.dump(C,open('/tmp/pv/cam.json','w'))

def far(n,x,y,h,tx,ty,f=55,o=(0,0)):
    C[n]=dict(e=r(x,y,h),t=r(tx,ty,0),f=f)
import json as _j
far('z1',7390,8577,5,7399,8588);far('z2',7402,8584,1.6,7396,8582);far('z3',7340,8676,7,7331,8662);far('z4',7597,8518,6,7589,8508);far('z5',7626,8512,6,7624,8494);far('z6',7490,8532,6,7480,8539)
json.dump(C,open('/tmp/pv/cam.json','w'))
far('y1',7334,8655,2.2,7336,8664);far('y2',7326,8659,2.2,7328,8668);far('y3',7593,8506,2.5,7588,8512);far('y4',7474,8532,2.5,7481,8538)
json.dump(C,open('/tmp/pv/cam.json','w'))

g=at(-6,2.95);h=at(-9,1.2);C['芝麻']=[*[float(v) for v in (g[0],0,g[1])],math.atan2(h[0]-g[0],h[1]-g[1])];C['芝麻'][1]=float(topo.road(*g))+.13
cam('u1',(-15.5,.2),(-6,2.2),50,1.55,.75);cam('u2',(11.5,.9),(4.5,-2.8),50,1.5,.35);cam('u3',(-4.6,1.0),(-1.2,2.7),42,1.1,.1)
far('u4',7396,8592,3.4,7404,8594,55);C['u4']=dict(e=r(7397.5,8589.2,2.3),t=r(7403.5,8593.6,.1),f=52)
json.dump(C,open('/tmp/pv/cam.json','w'))
cam('p1',(-7.9,1.6),(-6.2,3.9),45,1.3,.2);cam('p2',(-11.5,1.0),(-11.5,3.6),55,1.5,.2);cam('p3',(8.6,-1.0),(8.6,-3.6),55,1.5,.5);cam('p4',(-5,-.5),(-7,8),50,1.6,2.2)
json.dump(C,open('/tmp/pv/cam.json','w'))
cam('q1',(-3.6,1.6),(-3.9,4.2),50,2.3,.1);cam('q2',(-11.5,1.6),(-11.5,4.3),60,2.3,.1)
json.dump(C,open('/tmp/pv/cam.json','w'))
cam('q3',(-4.1,2.6),(-4.6,4.6),60,2.6,.3);cam('q4',(-3.6,3.6),(-4.4,4.9),60,2.2,.3)
json.dump(C,open('/tmp/pv/cam.json','w'))
cam('p5',(7.6,1.2),(8.8,-3.4),45,1.5,.6);cam('p6',(-6.5,-.6),(-9.4,-3.6),50,1.5,.6);cam('p7',(8.0,-6.5),(8.6,-3.2),50,1.5,.5)
json.dump(C,open('/tmp/pv/cam.json','w'))
