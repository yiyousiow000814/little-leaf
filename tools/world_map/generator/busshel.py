# shelters and poles where the buses of the final plan really stop (after bus/plan.py): one on each side of the street, never on a bridge
import pickle,sys
from shapely.geometry import Point
P_=sys.argv[1] if len(sys.argv)>1 else '/tmp/h/world.pkl';W=pickle.load(open(P_,'rb'));RD=W['roads']
import json,math
from shapely.geometry import Polygon,LineString
from shapely.strtree import STRtree
PT=W['pts'];BL=W['blds'];ST=json.load(open('/tmp/h/bus/stops.json'))['stops'];HB=[(q['x'],q['y']) for q in json.load(open('/tmp/h/hubs.json'))['巴士总站']]
_n1=[(round(q[1]),round(q[2])) for q in json.load(open('/tmp/h/net1.json'))['nodes'] if q[3]=='b'];_a=len(ST);ST=[s for s in ST if any(abs(s['x']-x)<1.1 and abs(s['y']-y)<1.1 for x,y in _n1)];print('stops no line calls at any more',_a-len(ST))      # the final plan leaves some of the drafted stops out
STYLE={'小叶镇':'town','雪山村庄':'snow','松林牧场':'snow','雪口驿':'snow','极光湾':'snow','北角渔港':'snow','雪笠村':'snow','欧洲旧城区':'old','沙漠绿洲':'des','红岩村':'des','东望港':'des','盐湾':'des','风沙驿':'des','热带岛屿':'trop','海边小镇':'sea','西湾村':'sea','石滩':'sea','南角':'sea','盐田村':'sea','潮见村':'sea','千层湾':'sea','樱花小镇':'sak','染井村':'sak','海门村':'sea','青榄村':'des','长滩村':'sea','鹭湾村':'sea','南灯村':'sea','风渡村':'sea','长桥镇':'gas','枫脚村':'kyo','东角村':'sea','枫林城':'kyo','鹿鸣原':'kyo','白鹤城':'kyo','雾泉乡':'kyo','星川':'neo','灯河港':'gas'}
HP=lambda p:any(math.dist(p[1:3],h)<62 for h in HB)
from shapely.ops import unary_union
import collections
NT=collections.Counter();S=W['surf'];LN=W['lines'];AR=W['areas']
PT[:]=[p for p in PT if p[0]!='busbox' and (not p[0].startswith('bs_') or p[0]=='bs_tram' or p[0]=='bs_pole' and HP(p))]
R=[r for r in RD if r['c'] in('hw','main','street','rural','lane') and not r.get('hwy')];T=STRtree([r['l'] for r in R]);BT=STRtree([b['g'] for b in BL]);RP=W['hwy']['ramps'];RPT=STRtree([r['l'].buffer(5) for r in RP]);HWB=W['hwy']['l'].buffer(15)
WA=[a['g'] for a in AR if a['k'] in('water','canalw','moat')]+[u.buffer(r['w']/2+4) for r in RD for u in list(r.get('br') or [])+list(r.get('tn') or [])]+[u['l'].buffer(7) for u in W['rails']]+[l['l'].buffer(1.4) for l in LN if l['k'] in('brook','canal','ditch','drain')];WT=STRtree(WA)
RG=[Point(q['x'],q['y']).buffer(q['半径']+12) for q in W['rbt']];RGT=STRtree(RG)
ZP=[p for p in PT if p[0].startswith('zeb')];ZT=STRtree([Point(p[1:3]) for p in ZP]);MO=S['mo'];MT_=STRtree(MO) if MO else None
SOFT=[a['g'] for a in AR if a['k'] in('yard','garden','jgarden','court','court_d','veg','vegbed','orch','parking','asphalt','schoolyard','playg','pitch','site','quay','pier','plaza')];SFT=STRtree(SOFT);WL_=[l['l'] for l in LN if l['k'] in('wall','lowwall','whitewall','stonewall','adobewall','mudwall','wall2')];WLT=STRtree(WL_)
MP=[(k,i,g) for k,v in S['m'].items() for i,g in enumerate(v)];MPT=STRtree([g for _,_,g in MP]);polys=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>.05]
def frame(q,t,sd):                                       # x along the way the bus drives, y from the kerb outwards
    c,z=math.cos(t)*(-sd),math.sin(t)*(-sd);nx,ny=-math.sin(t)*sd,math.cos(t)*sd;return (lambda a,b:(q[0]+c*a+nx*b,q[1]+z*a+ny*b)),math.atan2(z,c)
def kerb(q,t,sd):                                         # how far the carriageway reaches on this side
    nx,ny=-math.sin(t)*sd,math.cos(t)*sd;L=LineString([q,(q[0]+nx*16,q[1]+ny*16)]);o=0.
    for _ in range(4):
        for i in MPT.query(Point(q[0]+nx*(o+.05),q[1]+ny*(o+.05)),predicate='intersects'):
            for u in getattr(L.intersection(MP[int(i)][2]),'geoms',[L.intersection(MP[int(i)][2])]):
                if u.geom_type=='LineString' and len(u.coords)>1 and math.dist(u.coords[0],q)<=o+.1: o=max(o,math.dist(u.coords[-1],q))
    return o
def crossroads(r,l,a,q):                                  # metres to the nearest mouth of another street
    d=99.
    for j in T.query(Point(q),predicate='dwithin',distance=48):
        o=R[int(j)]
        if o is r: continue
        for e in(0,-1):
            p=Point(o['l'].coords[e])
            if l.distance(p)<r['w']/2+2: d=min(d,abs(l.project(p)-a)-o['w']/2)
            x=Point(l.coords[e])
            if o['l'].distance(x)<o['w']/2+2: d=min(d,abs((0 if e==0 else l.length)-a)-o['w']/2)
        if o['l'].crosses(l):
            x=o['l'].intersection(l)
            for u in getattr(x,'geoms',[x]): d=min(d,abs(l.project(u.centroid)-a)-o['w']/2)
    return d
def feas(r,a,q,t,F,k,sd):                                   # is there room for a bay beside the carriageway
    l=r['l']
    if not(r['c'] in('main','hw','rural') and r['w']>=7) or not 21<a<l.length-21: return None
    BAY=Polygon([F(-19,k),F(-8,k+3.05),F(8,k+3.05),F(19,k)]);ALL=Polygon([F(-21,k),F(-9,k+5.8),F(9,k+5.8),F(21,k)])
    if crossroads(r,l,a,q)<21 or len(BT.query(ALL,predicate='intersects')) or len(WT.query(ALL,predicate='intersects')) or len(WLT.query(ALL,predicate='intersects')) or len(SFT.query(ALL.buffer(-.4),predicate='intersects')) or len(ZT.query(ALL,predicate='dwithin',distance=3)) or MT_ is not None and len(MT_.query(ALL,predicate='intersects')): return None
    ks=[kerb((l.interpolate(b_).x,l.interpolate(b_).y),t,sd) for b_ in(a-19,a+19)]
    if max(ks+[k])-min(ks+[k])>1.2 or max(l.distance(Point(F(e*19,0))) for e in(-1,1))>1.3: return None
    return BAY,ALL
new=[];bays=[];keep=[];boxes=[]
for s in ST:
    p=Point(s['x'],s['y']);s.pop('b',None)
    if any(math.dist((s['x'],s['y']),h)<48 for h in HB): continue
    r=R[int(T.nearest(p))];l=r['l'];a0=l.project(p)
    for sd in(1,-1):
        best=None
        for ds in range(-100,101,4):
            a=a0+ds
            if not 9<a<l.length-9: continue
            q,u,v=l.interpolate(a),l.interpolate(a-6),l.interpolate(a+6);t=math.atan2(v.y-u.y,v.x-u.x);q=(q.x,q.y);F,th=frame(q,t,sd);bend=abs(math.remainder(math.atan2(v.y-q[1],v.x-q[0])-math.atan2(q[1]-u.y,q[0]-u.x),2*math.pi));k=kerb(q,t,sd)
            if k<2 or k>13: continue
            box_=Polygon([F(-7,k-3.2),F(7,k-3.2),F(7,k+.2),F(-7,k+.2)]);cost=abs(ds)*.05+(6 if abs(ds)>48 else 0)+bend*9
            z=[(ZP[int(i)][1]-q[0],ZP[int(i)][2]-q[1]) for i in ZT.query(Point(q),predicate='dwithin',distance=40)];c,n_=math.cos(th),math.sin(th);zz=[x*c+y*n_ for x,y in z if abs(-x*n_+y*c)<15]
            zf=min([x for x in zz if x>=0],default=99);zb=min([-x for x in zz if x<0],default=99)     # ahead of the bus, and behind it
            cost+=(30 if zf<12 or zb<11 else 5 if zf<18 else 0)-(1 if zb<26 else 0)
            x=crossroads(r,l,a,q);cost+=30 if x<11 else 6 if x<16 else 0
            if MT_ is not None and len(MT_.query(box_,predicate='dwithin',distance=1.2)): cost+=7
            if len(RGT.query(Point(q),predicate='intersects')) or len(RPT.query(box_,predicate='intersects')) or HWB.intersects(box_): cost+=25
            back=Polygon([F(-5,k+.2),F(5,k+.2),F(5,k+3),F(-5,k+3)])
            if len(BT.query(back,predicate='intersects')) or len(WT.query(back,predicate='intersects')): cost+=12
            elif len(WLT.query(back,predicate='intersects')): cost+=4
            if any(b.intersects(box_) for b in boxes[-60:]): cost+=40
            if (best is None or cost-3.2<best[0]) and cost<12 and feas(r,a,q,t,F,k,sd): cost-=3.2
            if best is None or cost<best[0]: best=(cost,a,q,t,F,th,k,box_,r)
        if best is None or best[0]>24: NT['no place on this side']+=1;continue
        cost,a,q,t,F,th,k,box_,r=best;boxes.append(box_);s.setdefault('_a',[]).append(a);NT['clear' if cost<12 else 'tight']+=1
        fe=feas(r,a,q,t,F,k,sd) if cost<12 else None
        if fe:
            BAY,ALL=fe
            dy=3.05;bays.append((BAY,Polygon([F(-19,k-.6),F(-8,k+3.05),F(8,k+3.05),F(19,k-.6)]),Polygon([F(-21,k+.1),F(-9,k+5.95),F(9,k+5.95),F(21,k+.1)]),LineString([F(-19,k),F(-8,k+3.05),F(8,k+3.05),F(19,k)]),r));NT['bays']+=1;new.append(('busbox',*F(0,k+1.5),th,1))
        else: NT['no bay: bend or street']+=1;dy=0;new.append(('busbox',*F(0,k-1.55),th,1));NT['marked at the kerb']+=1;keep.append(Polygon([F(-7.5,k),F(7.5,k),F(7.5,k+2.9),F(-7.5,k+2.9)]))
        B=lambda y:Polygon([F(-3,y-.95),F(3,y-.95),F(3,y+.95),F(-3,y+.95)]);y=k+dy+1.95;sh=B(y)
        if len(BT.query(sh,predicate='intersects')) or len(WT.query(sh,predicate='intersects')) or len(WLT.query(sh,predicate='intersects')): new.append(('bs_pole',*F(6,k+dy+.45),th,1));NT['pole only']+=1;s.setdefault('b',[]).append(Point(F(6,k+dy+.45)).buffer(1))
        else: new.append(('bs_'+STYLE.get(s['r'],'wood'),*F(1.5,y),th if False else t+(math.pi if sd>0 else 0),1));s.setdefault('b',[]).append(Polygon([F(-6.5,k+dy+.05),F(6.5,k+dy+.05),F(6.5,k+dy+3),F(-6.5,k+dy+3)]));NT['shelters']+=1
        s.setdefault('b',[]).append(Polygon([F(-6.8,k+dy-3.1),F(6.8,k+dy-3.1),F(6.8,k+dy),F(-6.8,k+dy)]))
# ---- the pin of a stop stands between its two bays
mv={};RLT_=STRtree([r['l'] for r in W['rails']])
for s in ST:
    A=s.pop('_a',None)
    if not A: continue
    l=R[int(T.nearest(Point(s['x'],s['y'])))]['l'];q=l.interpolate(sum(A)/len(A))
    if len(RLT_.query(q,predicate='dwithin',distance=16)): q=l.interpolate(min(A,key=lambda a:-l.interpolate(a).distance(q)))      # never on the level crossing between the two
    if math.dist((q.x,q.y),(s['x'],s['y']))>9: mv[(s['n'],round(s['x']),round(s['y']))]=(round(q.x),round(q.y))
if P_.endswith('/h/world.pkl') or P_=='world.pkl':
    n1=json.load(open('/tmp/h/net1.json'))
    for v in n1['nodes']:
        k_=(v[0],v[1],v[2])
        if 'b' in v[3] and k_ in mv: v[1],v[2]=mv[k_];NT['pins moved']+=1
    json.dump(n1,open('/tmp/h/net1.json','w'),ensure_ascii=False)
# ---- the bays belong to the carriageway: surface, kerb and pavement change together
walks=[a for a in AR if a['k']=='walk'];sw=S['w'];swt=STRtree(sw);wat=STRtree([a['g'] for a in walks]);edt=STRtree(S['ed']);edc={}
def putwalk(lst,tr,strip,cut):
    done=0
    for i in tr.query(strip.union(cut),predicate='intersects'):
        i=int(i);g=lst(i)
        if g is None or g.is_empty: continue
        g=g.buffer(0).difference(cut)
        if not done and g.intersects(strip): g=g.union(strip.difference(cut));done=1
        lst(i,g)
    return done
def gs(i,g=None):
    if g is None: return sw[i]
    sw[i]=g
def ga(i,g=None):
    if g is None: return walks[i]['g']
    walks[i]['g']=g
exS=[];exA=[]
for bay,sur,strip,kl,r in bays:
    road=unary_union([MP[int(i)][2] for i in MPT.query(strip,predicate='intersects')]);strip=strip.difference(sur).difference(road);hit=0
    for i in MPT.query(sur,predicate='intersects'):
        m,j,_=MP[int(i)];g=S['m'][m][j]
        if g.intersection(sur).area>4 and not hit: S['m'][m][j]=g.buffer(0).union(sur);hit=1
    if not hit: NT['bay without road']+=1;continue
    if not putwalk(gs,swt,strip,sur): exS.append(strip)
    if not putwalk(ga,wat,strip,sur): exA.append(strip)
    for i in edt.query(bay.buffer(.4),predicate='intersects'): edc.setdefault(int(i),[]).append(bay.buffer(.45))
    S.setdefault('_ed',[]).append(kl)
for x in keep:                                            # a street without a pavement gets a place to stand on
    w=unary_union([sw[int(i)] for i in swt.query(x,predicate='intersects')]+[MP[int(i)][2] for i in MPT.query(x,predicate='intersects')]);y=x.difference(w.buffer(.02));bad=unary_union([BL[int(i)]['g'].buffer(.3) for i in BT.query(x,predicate='intersects')]+[WA[int(i)] for i in WT.query(x,predicate='intersects')]);y=y.difference(bad)
    for u in polys(y):
        if u.area>3: exS.append(u);exA.append(u);NT['places to stand']+=1
sw+=[u for g in exS for u in polys(g)];AR+=[dict(k='walk',g=u) for g in exA for u in polys(g)]
for l_ in(sw,):
    o=[u for g in l_ for u in polys(g)];l_[:]=o
for a in walks:
    u=polys(a['g'])
    if not u: a['_x']=1
    elif len(u)>1:
        a['g']=u[0];AR+=[dict(a,g=v) for v in u[1:]]
    else: a['g']=u[0]
AR[:]=[a for a in AR if not a.pop('_x',0)]
ed=[]
for i,g in enumerate(S['ed']):
    if i in edc: d=g.difference(unary_union(edc[i]));ed+=[u for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>.3]
    else: ed.append(g)
S['ed']=ed+S.pop('_ed',[])
for m in S['m']: S['m'][m]=[u for g in S['m'][m] for u in polys(g)]
WLK=[b[2] for b in bays]
for a in AR:                                              # lawn does not lie on the bay
    if a['k'] in('green','moss','grass_p','meadow','park') and a['g'].area<60000:
        for w in WLK:
            if a['g'].intersects(w): a['g']=a['g'].buffer(0).difference(w)
AR[:]=[a for a in AR if not a['g'].is_empty]
Z=[b for s in ST for b in s.pop('b',[])]+[b[2] for b in bays];ZT_=STRtree(Z);k0=len(PT);FLAT=('grate','bs_tram','tactile','lamp','gaslamp','arrow','stopline','drain','bench','bin');PT[:]=[p for p in PT if p[0] in('grate','bs_tram','tactile') or p[0].startswith('zeb') or not len(ZT_.query(Point(p[1],p[2]),predicate='dwithin',distance=0 if p[0] in FLAT else 2.4))]+new
for l in [l for l in LN if l['k'] in('fence','hedge') and any(b[2].intersects(l['l']) for b in bays)]:
    d=l['l'].difference(unary_union([b[2] for b in bays if b[2].intersects(l['l'])]).buffer(.3));LN.remove(l);LN.extend(dict(l,l=u) for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>1)
# ---- tactile paving at both ends of every zebra, where there is a pavement
tt=STRtree([Point(p[1:3]) for p in PT if p[0]=='tactile']);rf=[Point(p[1:3]) for p in PT if p[0]=='refuge'];rt=STRtree(rf) if rf else None;swt=STRtree(sw);mpt=STRtree([g for v in S['m'].values() for g in v]);add=[]
for p in [p for p in PT if p[0].startswith('zeb')]:
    n=float(p[0][3:])*(p[4] if len(p)>4 else 1);c,z=math.cos(p[3]),math.sin(p[3])
    for e in(-1,1):
        for d in(.75,1.2,1.7,2.3):
            x,y=p[1]+c*e*(n/2+d),p[2]+z*e*(n/2+d);P=Point(x,y)
            if rt is not None and len(rt.query(P,predicate='dwithin',distance=2.6)): break
            if len(tt.query(P,predicate='dwithin',distance=2)): break
            if len(mpt.query(P,predicate='intersects')): continue
            if len(swt.query(P,predicate='intersects')): add.append(('tactile',x,y,p[3],1));break
PT+=add
print('stops',len(ST),dict(NT),'tactile paving added',len(add),'things moved away',k0+len(new)-(len(PT)-len(add)));pickle.dump(W,open(P_,'wb'))
