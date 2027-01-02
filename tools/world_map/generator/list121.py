# ways into the fields end at a field gate a few metres in; the bamboo sea is bamboo; small mends
import math,random
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,substring
from shapely.strtree import STRtree
from shapely.affinity import rotate
_poly=lambda g,a=1:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>a]
RT=STRtree([r['l'] for r in RD]);ok_=[not r.get('gone') and r['c']!='ghost' and r['l'].length>1 for r in RD]
FI=[i for i,a in enumerate(AR) if a.get('fd') and a.get('g') is not None];FT=STRtree([AR[i]['g'] for i in FI]);SF=S['f'];n=0;m=0
LK=[(k,l) for k,l in enumerate(LN) if l['k'] in('hedge','fence')]
for ri,r in enumerate(RD):
    if not ok_[ri] or r['c'] not in('path','track') or r['l'].length>40: continue
    l=LineString([c[:2] for c in r['l'].coords])
    for e in(0,-1):
        p=Point(l.coords[e])
        if sum(ok_[int(k)] for k in RT.query(p,predicate='dwithin',distance=1.2+r['w']/2))>1: continue
        L=l if e==-1 else LineString(list(l.coords)[::-1]);q=L.interpolate(L.length-6);d=math.dist((p.x,p.y),(q.x,q.y)) or 1;u=((p.x-q.x)/d,(p.y-q.y)/d);f=[]
        for s,t in((3.2,0),(-1,3.6),(-1,-3.6)):
            k=FT.query(Point(p.x+u[0]*s-u[1]*t,p.y+u[1]*s+u[0]*t),predicate='dwithin',distance=1.2);f.append(FI[int(k[0])] if len(k) else None)
        if f[0] is None or f.count(f[0])<2: continue
        A=AR[f[0]];s0=0.                                          # where the way first has the field on both sides
        full=A['g'].buffer(7).buffer(-7).intersection(L.buffer(r['w']/2+4))
        for s in range(0,int(L.length)):
            if full.contains(L.interpolate(s)): s0=s;break
        keep=max(5.,s0+3.5)
        if keep>L.length-3: continue
        new=substring(L,0,keep);old=L.buffer(r['w']/2+4);r['l']=new if e==-1 else LineString(list(new.coords)[::-1])
        k_=new.buffer(r['w']/2+1.1,cap_style=2);end=substring(L,keep-.1,L.length).buffer(r['w']/2+4)
        g=unary_union([A['g'],A['g'].buffer(7).buffer(-7).intersection(end)]).difference(new.buffer(r['w']/2+1,cap_style=3));A['g']=max(_poly(g.buffer(.05).buffer(-.05)),key=lambda v:v.area)
        cut=new.buffer(60,cap_style=2)
        for j,sf in enumerate(SF):
            if sf.distance(p)<.6 and sf.area<220:
                far=substring(L,keep,L.length).buffer(r['w']/2+.4,cap_style=2).union(p.buffer(r['w']/2+.4));w=_poly(sf.difference(far),2)
                if w: SF[j]=max(w,key=lambda v:v.area);m+=1
        n+=1;break
print('ways into fields shortened',n,'surfaces',m)
# the orchard by the motorway is reached from its own side, not from the motorway
r=RD[1235];print('orchard track',r['c'],round(r['l'].length),[(round(c[0]),round(c[1])) for c in r['l'].coords][::3])
hw=unary_union([q['l'].buffer(q['w']/2+7) for q in RD if not q.get('gone') and q['l'].distance(Point(25796,12868))<200 and q['w']>9 and q is not r]);x=r['l'].difference(hw);x=[v for v in getattr(x,'geoms',[x]) if v.geom_type=='LineString'];print('  outside the motorway',[(round(v.length),[(round(c[0]),round(c[1])) for c in(v.coords[0],v.coords[-1])]) for v in x])
# park of 长桥镇: the brown path meets the paved one
r=RD[3302];p=Point(r['l'].coords[0][:2]);C=[(q['l'].distance(p),i,q['c'],q['w']) for i,q in enumerate(RD) if ok_[i] and i!=3302 and q['l'].distance(p)<45];print('park',sorted(C)[:4],[(round(g.distance(p),1),round(g.area)) for g in SF if g.distance(p)<40][:6])
# 竹海
rnd=random.Random(121);B=[i for i in FI if AR[i]['k'] in('veg','green') and AR[i]['g'].centroid.x<22016 and AR[i]['g'].distance(Point(21950,14500))<130];print('bamboo on',B,round(sum(AR[i]['g'].area for i in B)));U=unary_union([AR[i]['g'].buffer(2.2) for i in B]).buffer(-1.6)
_nr=lambda l,w,**k:RD.append({**dict(c='path',w=w,l=l,n=None,br=[],bt=[],tn=[],ov=[],oa=[],un=[]),**k})
def _soft(p,n=3):
    for _ in range(n): p=[p[0]]+[q for a,b in zip(p,p[1:]) for q in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[p[-1]]
    return p
def _clearpts(z,keep=('lamp','bench')): 
    c=len(PT);PT[:]=[p for p in PT if p[0] in keep or not z.contains(Point(p[1:3]))];return c-len(PT)
# park of 长桥镇
near=[(g.distance(Point(21125,7586.5)),j,round(g.area)) for j,g in enumerate(SF)];print('paved path of the park',sorted(near)[:2],[(i,q['c'],q['w'],round(q['l'].distance(Point(21125,7586.5)),1)) for i,q in enumerate(RD) if not q.get('gone') and q['c']!='ghost' and q['l'].distance(Point(21125,7586.5))<4][:3])
q0=[tuple(c[:2]) for c in RD[3302]['l'].coords];nl=LineString(_soft([(21124.2,7586.6),(21134,7585),(21146,7583.4),(21157,7584.4),(21166,7587)])+q0[1:]);RD[3302]['l']=nl
j=min(range(len(SF)),key=lambda j:SF[j].distance(Point(21180,7588.2)));SF[j]=unary_union([SF[j],LineString([c for c in nl.coords if c[0]<21170]).buffer(1.3)]);print('park path',round(nl.length),'things moved',_clearpts(nl.buffer(2.2)))
# orchard: a track from the ring road, along the foot of the motorway bank
o=RD[1235];ring=min((q for q in RD if not q.get('gone') and q.get('n')=='眠风环路' and q['l'].distance(Point(25838,12850))<40),key=lambda q:q['l'].distance(Point(25838,12850)));e=ring['l'].interpolate(ring['l'].project(Point(25838,12848)));o['l']=LineString(_soft([(25793,12863),(25805,12858),(25820,12850),(e.x-6,e.y-1.5),(e.x,e.y)]));[o.pop(k,None) for k in('vs','vz','vg','vk')];print('orchard track now',round(o['l'].length),'to',round(e.x),round(e.y),'over',[q['c'] for i,q in enumerate(RD) if i!=1235 and not q.get('gone') and q['c']!='ghost' and q is not ring and q['l'].intersects(o['l'])],_clearpts(o['l'].buffer(3)))
# 竹海: the fields below the pavilion are a grove, with a path through it
A0=[AR[i] for i in B];trk=next(q for q in RD if not q.get('gone') and q['c']=='track' and q['l'].distance(Point(22011,14516))<2);lane=RD[2493]
way=LineString(_soft([(21771,14522.2),(21792,14522.5),(21818,14531),(21846,14519),(21872,14524),(21897,14508),(21925,14516),(21950,14530),(21978,14519),(21998,14527),(trk['l'].interpolate(trk['l'].project(Point(22014,14526))).coords[0])]))
RD[1485]['gone']=1;RD[1485]['l']=LineString([(1,1),(2,1)]);SF[:]=[g for g in SF if not(g.distance(Point(21780,14522.3))<1 and g.area<220)];SF.append(way.buffer(1.1));_nr(way,2.2,n='竹海小径')
keepf=unary_union([q['l'].buffer(q['w']/2+1.4) for i,q in enumerate(RD) if not q.get('gone') and q['c']!='ghost' and q['l'].distance(U)<4]+[b['g'].buffer(2.4) for b in BL if b['g'].distance(U)<4]+[l['l'].buffer(1.2) for l in LN if l['l'].distance(U)<3 and l['k'] in('whitewall','brook','stonewall','lowwall')])
G=[g for g in _poly(U.difference(unary_union([q['l'].buffer(q['w']/2+1.4) for q in RD if not q.get('gone') and q['c'] in('track','lane','rural') and q['l'].distance(U)<4])),200)]
for i in B: AR[i]['g']=Polygon()
AR[:]=[a for i,a in enumerate(AR) if i not in set(B)]
for g in G: AR.append({'k':'mossbed','g':g,'t':'竹海','d':'风一来，整片竹子朝一个方向倒，又一起站回来。'})
hd=[l for l in LN if l['k']=='hedge' and l['l'].intersection(U.buffer(3)).length>.7*l['l'].length and l['l'].distance(Point(21950,14460))<200];ids={id(l) for l in hd};LN[:]=[l for l in LN if id(l) not in ids]
_clearpts(U,());area=unary_union(G);nb=0;cell={};x0,y0,x1,y1=[int(v) for v in area.bounds]
from shapely.prepared import prep
pr=prep(area.buffer(-1.2));pk=prep(keepf);spots=[Point(21872,14527.4),Point(21950,14533.4)]
for _ in range(60000):
    x,y=rnd.uniform(x0,x1),rnd.uniform(y0,y1);c=(int(x//3),int(y//3));p=Point(x,y)
    if not pr.contains(p) or pk.contains(p) or any(s.distance(p)<4 for s in spots): continue
    d=2.5+.9*math.sin(x/23)*math.cos(y/17)
    if any(math.dist((x,y),q)<d for a in(-1,0,1) for b in(-1,0,1) for q in cell.get((c[0]+a,c[1]+b),())): continue
    cell.setdefault(c,[]).append((x,y));PT.append(('bamboo_t',x,y,rnd.uniform(-3.1,3.1),rnd.uniform(.72,1.12)));nb+=1
for s,(tx,ty) in zip(spots,((21872,14524),(21950,14530))): PT.append(('bench',s.x,s.y,math.atan2(ty-s.y,tx-s.x)+math.pi/2,1))
print('bamboo planted',nb,'hedges out',len(hd),'ground',[round(g.area) for g in G],'path',round(way.length))
# 北角冷库: the yard has no bite out of its side
a=min((a for a in AR if a['k']=='yard' and a['g'].distance(Point(5142,1608))<1),key=lambda a:a['g'].area);b=box(5112,1580,5150,1640);g=a['g'];f=g.buffer(16).buffer(-16).difference(g).intersection(b);f=unary_union([v for v in _poly(f,20)]);bad=[l['k'] for l in LN if l['l'].intersects(f)];print('yard filled',round(f.area),'in the way',bad);a['g']=unary_union([g,f.buffer(.1)]).buffer(0);_clearpts(f.buffer(1),('lamp','crate','box'))
