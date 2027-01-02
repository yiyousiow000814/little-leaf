# yards, their fences and what stands in them end at the bank of a river; a few leftovers of pavement and path near by. exec'd by footsync.py after plots25
import pickle as _pk26,shapely as _sh26
from shapely.geometry import Polygon,Point,box,LineString,MultiLineString
from shapely.ops import unary_union
from shapely import STRtree
def plotwet():
    C=collections.Counter();R=[g for r in _pk26.load(open('/tmp/h/coast9.pkl','rb'))['RIVS'] for g in getattr(r,'geoms',[r])];wet=unary_union([g.buffer(1.) for g in R]);_sh26.prepare(wet);pol=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>12];Z=[]
    HT=STRtree([b['g'] for b in BL])
    for a in list(AR):
        if a.get('yd') and str(a.get('t','')).endswith('院子') and wet.intersects(a['g']):
            o=a['g'];q=[p for p in pol(o.difference(wet)) if len(HT.query(p,predicate='dwithin',distance=.3))];Z.append(o.buffer(1));C['yards ended at the bank']+=1
            if q: a['g']=max(q,key=lambda p:p.area)
            else: AR.remove(a)
        elif a.get('small') and a['k']=='water' and wet.intersects(a['g']): AR.remove(a);C['ponds in a river gone']+=1
    if Z:
        z=unary_union(Z).intersection(wet);n=len(PT);PT[:]=[p for p in PT if not z.contains(Point(p[1:3]))];C['things']+=n-len(PT);n=len(BL);BL[:]=[b for b in BL if not(b['k']=='shed' and z.intersects(b['g']))];C['sheds']+=n-len(BL);o=[]
        for l in LN:
            if l['k'] in('fence','hedge','lowwall','whitewall','mudwall') and l['l'].intersects(z): o+=[dict(l,l=q) for q in getattr(l['l'].difference(z),'geoms',[l['l'].difference(z)]) if q.geom_type=='LineString' and q.length>1.2];C['fences']+=1
            else: o.append(l)
        LN[:]=o
    S=W['surf'];n=len(S['f']);S['f'][:]=[g for g in S['f'] if not(g.area<6 and g.distance(Point(3465,10318))<3)];C['shard']+=n-len(S['f'])          # what was left of an old path at 西湾村
    q=box(20712.4,13458.35,20733.5,13461.3)                     # the pavement of 潮见村 goes on where a bus stop was taken away
    q=q.difference(unary_union([g.buffer(.02) for g in S['w']+[u for v in S['m'].values() for u in v] if g.intersects(q)]));q=[u for u in getattr(q,'geoms',[q]) if u.area>.3];S['w'].extend(q);AR.extend(dict(k='walk',g=u,pri=3.4) for u in q)
    k=box(20711,13457.5,20735,13463);LN[:]=[m for l in LN for m in ([l] if not(l['k'] in('swale','ditch') and l['l'].intersects(k)) else [dict(l,l=q_) for q_ in getattr(l['l'].difference(k),'geoms',[l['l'].difference(k)]) if q_.geom_type=='LineString' and q_.length>3])]
    a=next((a for a in AR if a['k']=='pier' and a.get('dk') and len(a['dk'][2])==4 and a['g'].distance(Point(3396,10337))<1),None)      # 西湾村: the side jetty lay on the slip of the boat yard beside it
    if a:
        j=box(3398.1,10334,3411,10341);d=list(a['dk']);d[2]=[q for q in d[2] if not(abs(q[2]-10337.1)<.3 and abs(q[1]-3396.07)<.3)];p=d[4];d[4]=[v for i in range(0,len(p),2) if not j.buffer(.4).contains(Point(p[i:i+2])) for v in p[i:i+2]];a['dk']=type(a['dk'])(d);a['g']=a['g'].difference(j);a['g']=max(getattr(a['g'],'geoms',[a['g']]),key=lambda q:q.area)
        PT[:]=[p for p in PT if not(p[0] in('rowboat','bollard','lifering','lamp') and j.buffer(1.2).contains(Point(p[1:3])))];C['jetty on the slip gone']+=1
    if not any(r['l'].distance(Point(3304,10412))<1.5 for r in RD):                                                              # and its winch hut can be reached
        l=LineString([(3303.4,10412.2),(3309,10413.4),(3318,10412),(3327,10408.4),(3334.5,10404.4)]);r=next(r for r in RD if r['c']=='path' and not r.get('n') and not any(r.get(k) for k in('br','tn','ov','oa','un','deck')));RD.append(dict(r,l=l,w=2.4,**{k:[] for k in('br','tn','ov','oa','un') if k in r}));S['f'].append(l.buffer(1.2));C['way to the winch hut']+=1
    _c=Point(25840,10937);AR[:]=[a for a in AR if not(a['k']=='water' and a['g'].area<30 and a['g'].distance(_c)<3)]                    # the point of land in the bank under the railway bridge of 星川
    AR.append(dict(AR[0].__class__(k='water'),g=Polygon([(25828,10934.2),(25834,10935.4),(25840,10936.1),(25846,10936.2),(25851,10935.9),(25851,10942),(25828,10942)])));C['notch in the bank filled']+=1
    print('plotwet',dict(C))
