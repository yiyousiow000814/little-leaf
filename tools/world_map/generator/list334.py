# 沙漠绿洲, second design approved by the user (2026-12-28 09:55): one line of water beside 驼队路, the old stepped well, palm-branch roofs over 地毯市集, mats on 香料大街, a small blue dome, earth colours
import json,math,shapely.affinity
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union,nearest_points
from shapely.strtree import STRtree
from collections import Counter
_D4=json.load(open('/tmp/h/plan_沙漠绿洲.json'));_n4=Counter();S=W['surf'];_B4=box(13400,7200,14700,8500)
_road=unary_union([g for v in S['m'].values() for g in v if g.intersects(_B4)]);_walk=unary_union([g for g in S['w'] if g.intersects(_B4)]);_bl=[(i,b) for i,b in enumerate(BL) if b['g'].intersects(_B4)];_hs=unary_union([b['g'] for _,b in _bl]);_ht=STRtree([b['g'] for _,b in _bl])
def _near(p): return _bl[int(_ht.nearest(Point(p)))][1]
def _deco(p,item): _near(p).setdefault('deco',[]).append(item)
_r2=lambda P:[[round(float(a),2),round(float(b),2)] for a,b in P]
# the old drawing of the well goes, what stands in the way of the new one steps aside
for t in _D4['拿走']:
    k=min((i for i,p in enumerate(PT) if p[0]==t['种类']),key=lambda i:math.dist(PT[i][1:3],(t['x'],t['y'])));assert math.dist(PT[k][1:3],(t['x'],t['y']))<1;PT.pop(k)
for i in range(len(PT)-1,-1,-1):                          # the second old drawing too: the place has two wells, the stepped one and the small one
    if PT[i][0]=='well' and math.dist(PT[i][1:3],(14108,7690))<40: PT.pop(i);_n4['old well drawing']+=1
_F4=_D4['街上的造型'];_wells=[t for t in _F4 if '井' in t['名字'] and t['名字'][:2] in('老井','小井')]+[t for t in _F4 if '水槽' in t['名字']]
_wz=unary_union([Polygon(t['边']).buffer(.9) for t in _wells]);k0=len(PT);PT[:]=[p for p in PT if not _wz.contains(Point(p[1],p[2]))];_n4['cleared for the wells']=k0-len(PT)
# ---- the canal: half a metre wide, on the pavement, slabs over it at drives, crossings, doors and every few metres; under the road it is not seen
_L4=LineString(_D4['加线'][0]['线']);_sl=[]
for p in PT:
    if p[0] in('dropk','dropw','tactile') or p[0][:3]=='zeb':
        q=Point(p[1],p[2])
        if q.distance(_L4)<2.6: _sl.append((_L4.project(q),2.3 if p[0][:3]!='zeb' else 2.6))
for _,b in _bl:
    if b.get('door') and _L4.distance(Point(b['door'][:2]))<7: _sl.append((_L4.project(Point(b['door'][:2])),.6))
_lv=_L4.intersection(_walk.buffer(-.36));_lv=[l for l in getattr(_lv,'geoms',[_lv]) if l.geom_type=='LineString' and l.length>5]
def _side(l,a,b,w):
    m=max(1,math.ceil((b-a)/2));o=[]
    for i in range(m+1):
        s=a+(b-a)*i/m;p=l.interpolate(s);e=l.interpolate(min(l.length,s+.4));f=l.interpolate(max(0,s-.4));d=math.hypot(e.x-f.x,e.y-f.y);u=((e.x-f.x)/d,(e.y-f.y)/d);o.append(((p.x-u[1]*w,p.y+u[0]*w),(p.x+u[1]*w,p.y-u[0]*w)))
    return o
_cz=[]
for l in _lv:
    a0=_L4.project(Point(l.coords[0]));_cz.append(l.buffer(.5))
    q=_side(l,0,l.length,.29)
    for u,v in zip(q,q[1:]): c=((u[0][0]+v[1][0])/2,(u[0][1]+v[1][1])/2);_deco(c,['p',_r2([u[0],v[0],v[1],u[1]]),'石水渠',.02,'#74b9c4']);_n4['canal piece']+=1
    T=[(0,.5),(l.length,.5)]+[(s-a0,h) for s,h in _sl if 0<s-a0<l.length]+[(s,.4) for s in range(5,int(l.length)-3,6)];T.sort();M=[]
    for s,h in T:
        a,b=max(0,s-h),min(l.length,s+h)
        if M and a<M[-1][1]+.45: M[-1][1]=max(M[-1][1],b)
        else: M.append([a,b])
    for a,b in M:
        q=_side(l,a,b,.46)
        for u,v in zip(q,q[1:]): c=((u[0][0]+v[1][0])/2,(u[0][1]+v[1][1])/2);_deco(c,['p',_r2([u[0],v[0],v[1],u[1]]),'渠上的石板',.06,'#d9c6a0']);_n4['slab']+=1
_cz=unary_union(_cz)
# things that stood on the line go a step towards the houses
for i,p in enumerate(PT):
    q=Point(p[1],p[2])
    if _cz.distance(q)<.35 and p[0] not in('dropk','dropw','tactile') and p[0][:3]!='zeb':
        for d in range(1,30):
            z=[Point(q.x+math.cos(e*.393)*d*.2,q.y+math.sin(e*.393)*d*.2) for e in range(16)];z=[c for c in z if _cz.distance(c)>.5 and _walk.contains(c.buffer(.3)) and _hs.distance(c)>.6]
            if z: PT[i]=(p[0],z[0].x,z[0].y,*p[3:]);_n4['stepped aside '+p[0]]+=1;break
        else: _n4['STAYS ON THE CANAL '+p[0]]+=1
# ---- palms and bushes: the plan had them just over the kerb, they stand on the pavement between kerb and water
_kb=_road.boundary;_sm=[Point(p[1],p[2]) for p in PT if p[0] in('dropk','dropw','tactile','signal','walksig','busstop','busflag','shelter','grate','lamp','bench','bin') or p[0][:3] in('zeb','bs_')];_st=STRtree(_sm)
for t in _D4['加东西']:
    q=Point(t['x'],t['y']);z=q
    if _road.contains(q) or _walk.contains(q) or q.distance(_L4)<3:
        ok=None
        for d in range(0,40):
            for e in(1,-1):
                s=_L4.project(q)+e*d*.4;c=_L4.interpolate(min(max(s,0),_L4.length));k=nearest_points(c,_kb)[1];f=c.distance(k)
                if f<.75 or not _walk.contains(c): continue
                r=(f-.36)*.5;v=Point(k.x+(c.x-k.x)/f*r,k.y+(c.y-k.y)/f*r)
                if len(_st.query(v,'dwithin',distance=1.7)): continue
                ok=v;break
            if ok: break
        if not ok: _n4['NO PLACE '+t['种类']]+=1;continue
        z=ok;_n4['moved onto the pavement']+=1
    elif _wz.contains(q): _n4['IN THE WELL']+=1
    PT.append((t['种类'],z.x,z.y,(z.x*7)%6.28,(.55+.25*((z.x*3.7+z.y)%1)) if t['种类']=='palm' else .42));_n4[t['种类']]+=1
# ---- figures
_pt=STRtree([Point(p[1],p[2]) for p in PT]);_ok=_walk.buffer(-.12).difference(_hs.buffer(.1)).difference(_cz.buffer(.3));_FL={'dropk','dropw','tactile','grate','palm','lamp','bench','bin','round','signal','walksig','busstop','busflag','treepit','planter'};_done=[]
for t in _F4:
    P=Polygon(t['边']);c=P.centroid;nm=t['名字'];E=_r2(t['边'][:-1] if t['边'][0]==t['边'][-1] else t['边'])
    if nm.startswith('老井'): _deco((c.x,c.y),['p',E,'老井',.05,'#d3bd94'])
    elif nm.startswith('小井'): _deco((c.x,c.y),['p',E,'小井',2.2,'#c9b48c'])
    elif '水槽' in nm: _deco((c.x,c.y),['p',E,'旧石水槽',.55,'#bfae8c'])
    elif '枝棚' in nm: _deco((c.x,c.y),['p',E,'棕榈枝棚',4.9,'#a8854f']);_n4['shed']+=1
    elif '席子' in nm:
        z=None
        for d in range(0,13):
            for e in range(16 if d else 1):
                q=(math.cos(e*.393)*d*.25,math.sin(e*.393)*d*.25);R=shapely.affinity.translate(P,*q)
                if not _ok.contains(R) or any(R.intersects(o) for o in _done): continue
                if any(PT[int(i)][0] in _FL or PT[int(i)][0][:3]in('zeb','bs_') for i in _pt.query(R.buffer(.4),predicate='intersects')): continue
                z=(R,q);break
            if z: break
        if not z: _n4['mat left out']+=1;continue
        if z[1]!=(1.0,0.0) and math.hypot(*z[1])>0: _n4['mat moved']+=1
        _done.append(z[0].buffer(.1));i=len(_done);_deco((z[0].centroid.x,z[0].centroid.y),['p',[[round(a+z[1][0],2),round(b+z[1][1],2)] for a,b in E],'香料席子',.08,['#c9a567','#bd9458','#d3b47a'][i*7%3]]);_n4['mat']+=1
    else: print('  unknown figure',nm)
# ---- 蓝顶集会堂: white-washed walls, a small dome of its own on top
b=BL[107];q=b['parts'][0];b['parts']=[(*q[:5],'flat','#efe6d2')];x,y=q[0],q[1];b['plain']=1
b.setdefault('deco',[]).append(['p',[[x-4,y-4],[x+4,y-4],[x+4,y+4],[x-4,y+4]],'集会堂的蓝顶',9,'#5f9ea8'])
# ---- the houses: one family of earth colours, a white-washed one now and then
_hx=lambda c:[int(c[i:i+2],16) for i in(1,3,5)]
for i,b in _bl:
    if b.get('n') or not b['parts'] or b['g'].distance(Point(14000,7750))>620: continue
    s=(i*7919)%100;t='#ece2cb' if s<11 else ['#d2b182','#cba876','#dcc093','#c6a16c','#d6ba8d','#ceab79','#e0c79d'][s%7];o=[]
    for q in b['parts']:
        c=_hx(q[6]) if isinstance(q[6],str) and len(q[6])==7 else _hx(t);v=_hx(t);w=.25;c='#%02x%02x%02x'%tuple(round(a*w+e*(1-w)) for a,e in zip(c,v));o.append((*q[:6],c,*q[7:]))
    b['parts']=o;_n4['earth colour']+=1
# ---- 风草村: no coconut palms on a windy grass hill
_g=[m for m in W['labels'] if m.get('t')=='风草村']
for m in _g[:1]:
    for i,p in enumerate(PT):
        if p[0]=='palm' and math.dist(p[1:3],(m['x'],m['y']))<450: PT[i]=('bush' if i%3 else 'orange_t',*p[1:4],.75 if i%3 else .5);_n4['风草村 palm changed']+=1
if not _g: _n4['风草村 NOT FOUND']+=1
print('334',dict(_n4))
