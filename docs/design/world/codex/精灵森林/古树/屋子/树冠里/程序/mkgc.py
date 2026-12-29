exec(open('/tmp/t/mkgu.py').read().split("H=[")[0].split("股=[[")[0]) if 0 else None
import json,math,random,sys
BI='闭' in sys.argv
import numpy as np
src=open('/tmp/t/mkgu.py').read();exec(src[:src.index("SP_=S;S=[]")])
S=[];SP_=S
def st(P,r):S.append([[OX+x,OY+y,Z0+z,q] for (x,y,z),q in zip(P,r)])
st([(-26,12,9),(-13,17,12),(0,21,13.6),(11,24.5,14.6),(24,30,19)],[2.2,2.0,1.6,1.15,.45])
st([(-1.5,-26,-4.4),(-.6,-14,-3.4),(0,-4,-2.75),(.6,6,-2.5),(-.4,16,-2.5),(-3.5,27,-2.2),(-6.5,42,0),(-9,60,6)],[3.2,3.0,2.7,2.45,2.3,2.0,1.5,.6])
st([(.6,8,-2.6),(6,15,-1.6),(13,22,.6),(21,30,4.6),(28,42,11)],[1.7,1.5,1.25,.9,.4])
st([(-1,17,-2.4),(-7,23,-.5),(-14,31,3),(-22,40,8)],[1.4,1.15,.8,.3])
Fr=[dict(号=158,x=-5.6,y=29.,z=.5,转=16),dict(号=174,x=10.2,y=23.5,z=5.2,转=-14),dict(号=128,x=-15,y=36,z=5.4,转=22)]
R=random.Random(8)
P0=[[-1.2,-20,-.6],[-.5,-12,-.15],[0,-4,.12],[1.0,4,.12],[.5,10,.1],[-.6,17,.12],[-2.6,23.4,.4]]
g=dict(枝=[],藤=[],团=[],粗=[],拨的人=[.12,-1.6 if BI else -.2,.12,-.05,'th3'],闭=BI,落叶=[],光=[])
g['粗']=[[[[-6.5,2.2,-2.5],[-4.0,1.2,.6],[-3.1,.9,2.6],[-1.6,.9,4.3],[1.2,1.0,5.0],[4.4,1.2,4.7]],.24],[[[5.4,2.0,-2.2],[3.9,1.3,.2],[3.3,1.1,2.0],[3.5,1.2,3.6],[2.2,1.0,4.6]],.17]]
for e in(-1,1):
    for k in range(17):
        z=R.uniform(.05,3.3);y=R.uniform(0,1.3);o=(np.interp(z,[-2.5,.6,2.6,4.3],[6.5,4.,3.1,1.8]) if e<0 else np.interp(z,[-2.2,.2,2,3.6],[5.4,3.9,3.3,3.5]))-.05;low=z<2.2
        tip=(.74+R.uniform(0,.45)+.25*y) if low else .45+R.uniform(0,.5);tip=(R.uniform(-.35,.25) if BI else tip);L=o-tip
        g['枝'].append([[e*o,y,z+L*R.uniform(.05,.4)],[-e,R.uniform(.1,.35) if low else .05,R.uniform(-.12,.1)],L,R.uniform(.1,.34),.30])
for k in range(13):
    x=R.uniform(-1.9,1.9);g['枝'].append([[x,R.uniform(.2,1.2),4.75+R.uniform(-.1,.3)],[x*.12+R.uniform(-.1,.1),.1,-1],(R.uniform(2.6,3.6) if BI else 1.5+abs(x)*.75+R.uniform(-.2,.4)),.02,.27])
for e in(-1,1):
    for k in range(26):g['团'].append([[e*R.uniform(2.3,5.6),R.uniform(.2,2.4),R.uniform(-1.6,5.2)],[.8,.6,.6],90,.27])
for k in range(20):g['团'].append([[R.uniform(-4.5,4.5),R.uniform(.4,2.0),R.uniform(4.5,6.4)],[.85,.6,.5],90,.27])
for x,y in((-.95,.5),(1.12,.7),(1.62,.4),(-1.5,.8)):
    g['藤'].append([[x*.6,y+.3,5.2],[x*.66,y+.3,3.5],[x*(.66 if BI else .9),y+.12,1.9],[x*(.66 if BI else 1.05),y,1.25],[x*(.68 if BI else 1.0),y+.08,.4]])
g['落叶']=[[R.uniform(-1.,1.),R.uniform(-.8,1.6),R.uniform(.2,2.2)] for _ in range(8)]
SD=(-.23,-.48,.85)
def ray(x,y,z,l,a,b,c):g['光'].append([[x+SD[0]*l,y+SD[1]*l,z+SD[2]*l],[x,y,z],a,b,c])
ray(-2.5,20,0,22,.8,1.5,.36);ray(9,22,4,20,.8,1.6,.3);ray(-8,31,1,22,1.,1.8,.3);ray(3.5,11,-2,20,.5,1.,.26)
TG=[(0,14,0),(-5,28,3),(10,23,8),(0,2,2),(-15,35,7),(4,8,0)]
def clear(x,y,h,r):
    for t in TG:
        d=(x-t[0],y-t[1],h-t[2]);k=sum(a*b for a,b in zip(d,SD))
        if k>0 and math.dist(d,[k*c for c in SD])<r*.55+2.6:return True
    return False
bu=[]
for k in range(430):
    a=R.uniform(0,math.tau);h=R.uniform(-15,24);r=R.uniform(23,34);x=r*math.cos(a)*.95;y=24+r*math.sin(a)*1.1
    if y<7 and abs(x)<14 or h>7 and math.hypot(x+4,y-50)<10:continue
    bu.append([x,y,h,R.uniform(3.4,6)])
for k in range(60):bu.append([R.uniform(-28,28),R.uniform(8,52),R.uniform(19,27),R.uniform(3.2,5.5)])
for k in range(170):bu.append([R.uniform(-28,28),R.uniform(4,54),R.uniform(-17,-8.5),R.uniform(4,6.5)])
bu=[b for b in bu if not clear(*b)]
g['枝']=[];g['藤']=[];g['粗']=[];g['团']=[t for t in g['团'] if abs(t[0][0])>3.6 or t[0][2]>5];g['门']=json.load(open('/tmp/ymo.json'))[int(next((a for a in sys.argv[1:] if a.isdigit()),0))]
W2=lambda k,u,v,dz=0:(lambda q,a:[q['x']+math.cos(a)*u-math.sin(a)*v,q['y']+math.sin(a)*u+math.cos(a)*v,q['z']+dz])(Fr[k],math.radians(Fr[k]['转']))
gt=lambda k:W2(k,*SP0[Fr[k]['号']]['外观']['门前']['门前的点'])
SP0={s['古树上']:s for s in json.load(open('/tmp/r/gu/spec.json')).values()}
P0+=[gt(0)]
D=dict(G,股=[],范围=[0,1,0,1],屋=[],自由=Fr,叶丛=[[-9,18,11.5,2.6],[6,27,17,3],[17,27,5,2.6],[-13,29,3,2.2],[7.5,14,-3.5,2],[-6.5,12,-5,2.6],[3.6,30,-4,2.4]],蕨=[],菇=[],冠=g,林=bu,叶大=1.9)
D['根路']=[dict(线=[p for p in P0 if p[1]<4.5],半宽=.75,rail=0),dict(线=[p for p in P0 if p[1]>3.5],半宽=.75)];D['木桥']=[[[.9,13.5,-.05],gt(1)],[W2(0,-4.2,-1),gt(2)]]
D['人']=[[-1.2,19.5,.1,2.6,'nor3']]
json.dump(D,open('gu_%s.json'%'cd'[BI],'w'),ensure_ascii=False);pos('c',[*S])
C=json.load(open('cams_gu.json'))
cam(C,'冠里','c',(.75,-4.7,2.35),(-.5,14,2.9),24,-30,58);cam(C,'闭里','c',(.75,-4.7,2.35),(-.5,14,2.9),24,-30,58);cam(C,'冠内','c',(2.3,3.6,3.1),(-1.4,26,4.6),21,-30,58)
json.dump(C,open('cams_gu.json','w'),ensure_ascii=False)
