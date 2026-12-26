# streets the buses need: wide enough for two small buses to pass, and the way to the old town's terminal is a street
import pickle
from shapely.geometry import Point
W=pickle.load(open('/tmp/h/world.pkl','rb'));RD=W['roads'];n=0
WIDE={'纸伞巷':4.8,'灯笼巷':4.8,'东桥巷':4.8,'西竹巷':4.8,'椰子巷':4.8,'见港路':4.8,'西仓坡':4.8,'税关坡':4.8,'东坡':4.8,'站前横街':4.8}
NEAR=[(7130,14800),(6800,14980)]
for r in RD:
    if r['c']=='lane' and r.get('n') in WIDE and r['w']<4.8: r['w']=4.8;n+=1
    elif r['c']=='lane' and r['l'].length>150 and any(r['l'].distance(Point(p))<14 for p in NEAR): r['w']=max(r['w'],4.8);n+=1
    if r['c']=='lane' and 195<r['l'].length<208 and Point(r['l'].coords[0]).distance(Point(9885,10530))<3: r['c']='street';r['w']=6.;r['n']='晒盐路';n+=1
# the shelters: one on each side of the street at every stop of bus/stops.json, turned to the road, never on a house, a road or water; a pole where there is no room
import json,math
from shapely.geometry import Polygon,LineString
from shapely.strtree import STRtree
PT=W['pts'];BL=W['blds'];ST=json.load(open('/tmp/h/bus/stops.json'))['stops'];HB=[(q['x'],q['y']) for q in json.load(open('/tmp/h/hubs.json'))['巴士总站']]
STYLE={'小叶镇':'town','雪山村庄':'snow','松林牧场':'snow','雪口驿':'snow','极光湾':'snow','北角渔港':'snow','雪笠村':'snow','欧洲旧城区':'old','沙漠绿洲':'des','红岩村':'des','东望港':'des','盐湾':'des','风沙驿':'des','热带岛屿':'trop','海边小镇':'sea','西湾村':'sea','石滩':'sea','南角':'sea','盐田村':'sea','潮见村':'sea','千层湾':'sea','樱花小镇':'sak','染井村':'sak','海门村':'sea','青榄村':'des','长滩村':'sea','鹭湾村':'sea','南灯村':'sea','风渡村':'sea','长桥镇':'gas','枫脚村':'kyo','东角村':'sea','枫林城':'kyo','鹿鸣原':'kyo','白鹤城':'kyo','雾泉乡':'kyo','星川':'neo','灯河港':'gas'}
PT[:]=[p for p in PT if not p[0].startswith('bs_') or p[0]=='bs_tram'];R=[r for r in RD if r['c'] in('hw','main','street','rural','lane') and not r.get('hwy')];T=STRtree([r['l'] for r in R]);G=[b['g'] for b in BL];BT=STRtree(G);AL=[r['l'].buffer(r['w']/2+.1) for r in RD if r['c'] not in('ghost','trail')];AT=STRtree(AL);WA=[a['g'] for a in W['areas'] if a['k'] in('water','canalw','moat')];WT=STRtree(WA);new=[];m=0
for s in ST:
    p=Point(s['x'],s['y'])
    if any(math.dist((s['x'],s['y']),h)<75 for h in HB): continue
    r=R[int(T.nearest(p))];l=r['l'];a0=l.project(p)
    for sd in(1,-1):
        ok=0
        for ds in(6,10,14,2,19,-4,24):
            a=a0+ds*sd
            if not 1<a<l.length-1: continue
            q,u,v=l.interpolate(a),l.interpolate(max(0,a-2)),l.interpolate(min(l.length,a+2));t=math.atan2(v.y-u.y,v.x-u.x);d=sd*(r['w']*1.1/2+2.);x,y=q.x-math.sin(t)*d,q.y+math.cos(t)*d;c,z=math.cos(t),math.sin(t);B=Polygon([(x+c*i-z*j,y+z*i+c*j) for i,j in((-2.7,-1.1),(2.7,-1.1),(2.7,1.1),(-2.7,1.1))])
            if len(BT.query(B,predicate='intersects')) or len(AT.query(B,predicate='intersects')) or len(WT.query(B,predicate='intersects')): continue
            new.append(('bs_'+STYLE.get(s['r'],'wood'),x,y,t+(math.pi if sd>0 else 0),1));PT[:]=PT;ok=1;s.setdefault('b',[]).append(B.buffer(1.2));break
        if not ok:
            a=min(max(a0+sd*6,.5),l.length-.5);q,u,v=l.interpolate(a),l.interpolate(max(0,a-2)),l.interpolate(min(l.length,a+2));t=math.atan2(v.y-u.y,v.x-u.x);d=sd*(r['w']/2+.7);new.append(('bs_pole',q.x-math.sin(t)*d,q.y+math.cos(t)*d,t+(math.pi if sd>0 else 0),1));m+=1
Z=[b for s in ST for b in s.get('b',[])];ZT=STRtree(Z);k0=len(PT);PT[:]=[p for p in PT if not len(ZT.query(Point(p[1],p[2]),predicate='intersects')) or p[0] in('grate','bs_tram')]+new
print('stops',len(ST),'shelters',len(new)-m,'poles',m,'things moved away',k0+len(new)-len(PT));# a bus cannot turn on the spot: sharp corners in the middle of a road that a line uses become a curve of about 20 m, where no house and no side road is in the way
from shapely.ops import substring
UL=[LineString([(p[i],p[i+1]) for i in range(0,len(p),2)]) for q in json.load(open('/tmp/h/net1.json'))['lines'] if q['m']=='bus' for p in q['p'] if len(p)>3];UT=STRtree(UL);BT=STRtree(G);sm=[]
for r in RD:
    if r['c'] not in('hw','main','street','rural') or r.get('hwy') or r['l'].length<60 or not len(UT.query(r['l'],predicate='intersects')): continue
    for _ in range(12):
        l=r['l'];n=int(l.length/4);P=[l.interpolate(i*4) for i in range(n+1)];hd=[math.atan2(b.y-a.y,b.x-a.x) for a,b in zip(P,P[1:])];best=None
        for i in range(3,len(hd)-3):
            a=abs((hd[i+2]-hd[i-2]+math.pi)%math.tau-math.pi)
            if a>.72 and(best is None or a>best[0]) and not any(math.dist((P[i].x,P[i].y),z)<14 for z in r.get('_sm',[])): best=(a,i)
        if not best: break
        q=P[best[1]];r.setdefault('_sm',[]).append((q.x,q.y));s0=best[1]*4+2
        for d in(26,20,15,11):
            if s0-d<2 or s0+d>l.length-2: continue
            A,B,M=l.interpolate(s0-d),l.interpolate(s0+d),l.interpolate(s0);c=[((1-t)**2*A.x+2*t*(1-t)*M.x+t*t*B.x,(1-t)**2*A.y+2*t*(1-t)*M.y+t*t*B.y) for t in[k/8 for k in range(9)]];old=substring(l,s0-d,s0+d)
            if any(o is not r and o['c'] in('hw','main','street','rural','lane','path','ped') and o['l'].distance(old)<o['w']/2+2 for o in(RD[int(k)] for k in RT9.query(old,predicate='dwithin',distance=12))) if (RT9:=globals().get('RT9') or STRtree([o['l'] for o in RD])) else 0: continue
            g=LineString(c)
            if len(BT.query(g.buffer(r['w']/2+1.6),predicate='intersects')) or len(WT.query(g.buffer(r['w']/2),predicate='intersects')): continue
            r['l']=LineString(list(substring(l,0,s0-d).coords)[:-1]+c+list(substring(l,s0+d,l.length).coords)[1:]);sm.append((round(q.x),round(q.y),d));break
    r.pop('_sm',None)
print('corners eased',len(sm),sm)
print('widened for buses',n);pickle.dump(W,open('/tmp/h/world.pkl','wb'))
