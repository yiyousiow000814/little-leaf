# 鹿鸣原: where one of the 84 old stone lanterns already stands within 4 m, the new low lamp is left out (asked by the 3D side, PR 765)
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_t=STRtree([Point(p[1],p[2]) for p in PT if p[0]=='toro']);_n=len(PT)
PT[:]=[p for p in PT if not(p[0]=='lowlamp' and len(_t.query(Point(p[1],p[2]),'dwithin',distance=4.05)))]
print('352 low lamps out',_n-len(PT))
# 鹿影塔, second drawing (user, 2026-12-28 17:01, card: 换成新的): a round open tower, six turns at 9%, 23.4 m wide, 33.4 m high
_J2=json.load(open('/tmp/h/tower352.json'));x,y=_J2['塔心'];_c2=Point(x,y);b=BL[336];assert b['n']=='鹿影塔'
_d2=lambda r,n=40:[[round(x+math.cos(6.28319*i/n)*r,2),round(y+math.sin(6.28319*i/n)*r,2)] for i in range(n)]
b['g']=_c2.buffer(_J2['占地']['半径'],24);b['parts']=[(x,y,16.4,16.4,0,'flat','#b98d63')];b['door']=(26320.0,9246.4);b['tall']=33.4;b['h']=6;b['use']='圆的木塔，草坡绕着往上六圈，坡度 9%，鹿也走得上去'
b['deco']=[]
for _k in range(4): _r=11.6-_k*.94;_z=6+_k*4.3;b['deco']+=[['p',_d2(_r),'绕着往上的草坡',_z,'#8fae5a'],['p',_d2(_r-.3),'坡上的横木',_z,'#d3ad80']]
b['deco']+=[['p',_d2(7.8),'顶上的草伞',33.4,'#93b85c'],['p',_d2(5.2),'草伞中间',33.4,'#a3c272'],['p',_d2(1.2,16),'草伞的顶',33.4,'#b7cf86']]
for q in _J2['院子里要挪的']:
    m=[i for i,p in enumerate(PT) if p[0]==q['东西'] and math.dist(p[1:3],q['从'])<.6];assert len(m)==1,(q,m);p=PT[m[0]];PT[m[0]]=(p[0],*q['到'],*p[3:])
_w2=[a for a in AR if a['k']=='pkwalk' and a['g'].distance(_c2)<20];assert len(_w2)==1;_w2[0]['g']=Polygon(_J2['参道新的边']).buffer(0)
_h2=_c2.buffer(12.6,24);n=0
for a in AR:
    if a['k']=='moss' and a['g'].intersects(_h2): a['g']=a['g'].difference(_h2);n+=1;assert a['g'].geom_type=='Polygon'
print('352 tower: moss cut',n,'things inside',[p[0] for p in PT if _c2.distance(Point(p[1],p[2]))<11.7])
# the two moats of 白鹤城 stand in level waters; where the ground drops a stone sill holds the water (asked by the 3D side)
import numpy as np
_G2=np.load('/tmp/h/moatground.npy').astype(float)/50-200
for a in sorted([a for a in AR if a['k']=='moat'],key=lambda a:-a['g'].area):
    g=a['g'];c=Polygon(g.exterior).centroid;band=g.buffer(9).difference(g.buffer(1));R=[]
    for d in range(0,360,2):
        t=math.radians(d);ray=LineString([c,(c.x+math.cos(t)*600,c.y+math.sin(t)*600)]);u=ray.intersection(g);v=ray.intersection(band);P=[l.interpolate(f,normalized=True) for l in getattr(v,'geoms',[v]) if l.geom_type=='LineString' and l.length for f in(.2,.5,.8)];R.append((min(_G2[int(p.y//6)-1900,int(p.x//6)-4190] for p in P),u))
    z=[min(r[0] for r in (R[i-1],R[i],R[(i+1)%180])) for i in range(180)];s=max(range(180),key=lambda i:abs(z[i]-z[i-1]));o=[(s+i)%180 for i in range(180)];S=[[o[0]]]
    for i in o[1:]:
        L=[z[j] for j in S[-1]]+[z[i]]
        if max(L)-min(L)<=3.2: S[-1].append(i)
        else: S.append([i])
    if len(S)>1 and max(z[j] for j in S[0]+S[-1])-min(z[j] for j in S[0]+S[-1])<=3.2: S[0]=S.pop()+S[0]
    a['lvm']=[]
    for q in S:
        w=round(min(z[j] for j in q)-.7,1);pts=[c,*[Point(c.x+math.cos(math.radians(2*j-1))*900,c.y+math.sin(math.radians(2*j-1))*900) for j in q],Point(c.x+math.cos(math.radians(2*q[-1]+1))*900,c.y+math.sin(math.radians(2*q[-1]+1))*900)];a['lvm'].append((w,(g.intersection(Polygon([(p.x,p.y) for p in pts]).buffer(0)) if len(S)>1 else g)))
        if len(S)>1:
            t=math.radians(2*q[0]-1);u=LineString([c,(c.x+math.cos(t)*600,c.y+math.sin(t)*600)]).intersection(g);u=max(getattr(u,'geoms',[u]),key=lambda l:l.length);LN.append({'k':'lowwall','l':u,'n':'护城河的拦水石'});print('  sill',[round(v) for v in u.centroid.coords[0]],round(u.length))
    print('352 moat levels',[(v[0],round(v[1].area)) for v in a['lvm']])
