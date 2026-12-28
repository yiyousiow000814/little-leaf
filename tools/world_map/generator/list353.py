# the last 14 small villages (user, 2026-12-28 17:13: 没有 开始做就是了): roofs in the colours of their new house designs, one shed with a fallen roof in each of the eight on 眠风
import sys,random,re;sys.path.insert(0,'/tmp/h');from four339 import *
_n3=Counter();_V3=json.load(open('/tmp/h/villages353.json'))
for v,t in _V3.items():
    roofs(BL,t['房子'],t['屋顶'],n=_n3)
    i=t.get('塌了')
    if not i: continue
    b=BL[i];assert b['k']=='shed' and math.dist(b['g'].centroid.coords[0],t['在'])<6,(v,i,b['k'])
    R=random.Random(i);x,y,w,d,a=b['parts'][0][:5];A=lambda u,s:(x+u*w/2*math.cos(a)-s*d/2*math.sin(a),y+u*w/2*math.sin(a)+s*d/2*math.cos(a));D=b.setdefault('deco',[])
    cu,cv=R.choice((-.42,.42)),R.choice((-.4,.4));D.append(['p',r2([A(cu+math.cos(e*.785)*.36*R.uniform(.7,1.15),cv+math.sin(e*.785)*.4*R.uniform(.7,1.15)) for e in range(8)]),'塌掉的屋顶',.1,'#3d3540'])
    for e in range(2):
        s=R.uniform(.35,.7);c=A(R.uniform(-.7,.7),R.uniform(-.7,.7));D.append(['p',r2([(c[0]+math.cos(f*1.047)*s*R.uniform(.7,1.2),c[1]+math.sin(f*1.047)*s*R.uniform(.7,1.2)) for f in range(6)]),'屋顶上的草',.1,['#6f9a4e','#83ab58','#5f8a48'][(i+e)%3]])
    _n3['roofs fallen in']+=1
print('353',dict(_n3))
b=BL[336];assert b['n']=='鹿影塔';p=b['parts'][0];b['parts']=[(p[0],p[1],23.2,23.2,0,'round',p[6])]  # round, so that its shadow is round too
