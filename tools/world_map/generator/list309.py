# 309: things that stood in the wrong place: roof machines beside the roofs, panels lying in the grass, water butts under the eaves, benches on a landing place
from shapely import affinity
from collections import Counter as _C
_N,_q=json.load(open('/tmp/h/place308.json')) if 'json' in globals() else __import__('json').load(open('/tmp/h/place308.json'));_pl=[_N[k] if k>=0 else None for k in _q]
_BP=[unary_union([affinity.translate(affinity.rotate(box(-p[2]/2,-p[3]/2,p[2]/2,p[3]/2),p[4],origin=(0,0),use_radians=True),p[0],p[1]) for p in b['parts']]) for b in BL];_bt=STRtree(_BP);_n=_C();_gone=set();_mv=[]
_pt=STRtree([Point(p[1:3]) for p in PT])
for j,p in enumerate(PT):
    if p[0] not in('roofgear','roofsun','watertank','roofgarden'): continue
    c=Point(p[1:3]);i=int(_bt.nearest(c));d=_BP[i].distance(c)
    if p[0]!='watertank':
        if d>0: _gone.add(j);_n[p[0]+' off']+=1
        continue
    if _pl[i]=='星川' and d>0: _gone.add(j);_n['tank off']+=1;continue
    if max(b_[2]*b_[3] for b_ in BL[i]['parts']) and max(BL[i]['parts'],key=lambda r:r[2]*r[3])[5]=='flat' and d==0 and math.hypot(p[1]-26430,p[2]-9308)>3: continue
    r=1.7*p[4]
    if d<r+.25 or math.hypot(p[1]-26430,p[2]-9308)<3: _mv.append((j,i,r))
_done=[]
for j,i,r in _mv:
    p=PT[j];hit=None
    for t in sorted(((u*.5,v*.5) for u in range(-24,25) for v in range(-24,25)),key=lambda t:math.hypot(*t)):
        x,y=p[1]+t[0],p[2]+t[1];c=Point(x,y)
        if len(_bt.query(c.buffer(r+.3),predicate='intersects')) or any(math.hypot(x-a,y-b)<r+s+.3 for a,b,s in _done): continue
        if any(int(k)!=j and int(k) not in [m[0] for m in _mv] and k not in _gone for k in _pt.query(c.buffer(r+1.6),predicate='intersects')): continue
        if any(l['l'].distance(c)<r+1.1 for l in LN if l['k'] not in('pipe','cable')): continue
        if any(q['l'].distance(c)<q['w']/2+r+.3 for q in RD): continue
        hit=(x,y);break
    if hit:
        PT[j]=(p[0],round(hit[0],2),round(hit[1],2),*p[3:]);_done.append((*hit,r));_n['butt moved']+=1;print('butt',p[1:3],'->',PT[j][1:3])
    else: _gone.add(j);_n['butt no room']+=1;print('no room',p)
for j,p in enumerate(PT):
    if p[0]=='watertank' and math.hypot(p[1]-21293.2,p[2]-7654)<1: PT[j]=('lorry',21293.2,7653.2,1.58,1)      # its label says rescue lorry of the railway
    elif p[0]=='bench' and math.hypot(p[1]-20168.9,p[2]-7650.5)<6: _gone.add(j);PT.append(('bench',20177.6,7649.4,1.57,1))
    elif p[0]=='logs' and _pl[int(_bt.nearest(Point(p[1:3])))]=='雪山村庄': PT[j]=('logs_s',*p[1:]);_n['logs']+=1
for l in W['labels']:
    if l['t']=='蓄水桶' and abs(l['x']-3510.7)<1: l['x'],l['y']=3507.7,7650.
    if l['t']=='雨水池' and abs(l['x']-14216)<1: l['x'],l['y']=14216.5,3171.
print(dict(_n));print([ (p[0],p[1:4]) for p in PT if math.hypot(p[1]-21290,p[2]-7652)<18])
print('labels',str(W['labels'][0])[:200],[l for l in W['labels'] if '蓄水桶' in str(l) or '雨水池' in str(l) or '铁路救援车' in str(l)][:8])
PT[:]=[p for j,p in enumerate(PT) if j not in _gone]
_hp=[p for p in PT if p[0]=='helipad'];_k=0
for h in _hp:
    R=6*(h[4] if len(h)>4 else 1)
    for j,p in enumerate(PT):
        if p[0]=='helipad' or p[0] in('heli','helicopter'): continue
        d=math.hypot(p[1]-h[1],p[2]-h[2])
        if d<R+.8:
            print('on pad',h[1:3],p[:4]);a=-.9 if p[0]!='bench' else .3;hit=None
            for t in range(24):
                a+=.26*t*(-1)**t;x,y=h[1]+(R+2.6)*math.cos(a),h[2]+(R+2.6)*math.sin(a);c=Point(x,y)
                if len(_bt.query(c.buffer(1),predicate='intersects')) or any(q['l'].distance(c)<q['w']/2+1 for q in RD) or any(l['l'].distance(c)<1.2 for l in LN) or any(math.hypot(q[1]-x,q[2]-y)<2 for q in PT): continue
                hit=(x,y);break
            print('  ->',hit)
            if hit: PT[j]=(p[0],round(hit[0],2),round(hit[1],2),*p[3:]);_k+=1
print('pads',len(_hp),'moved',_k)
# three water butts whose roofs are drawn wider than the walls: set by hand on free ground
_hand={(26430.1,9308.0):(26432.8,9310.8),(14214,3173.3):(14217.8,3172.5),(14218,3173.5):(14221.7,3177.1)}
for (a,b),(c,d) in _hand.items():
    js=[j for j,p in enumerate(PT) if p[0]=='watertank' and math.hypot(p[1]-c,p[2]-d)<14];j=min(js,key=lambda j:math.hypot(PT[j][1]-a,PT[j][2]-b)) if js else None
    if j is not None: print('by hand',PT[j][1:3],'->',(c,d));PT[j]=(PT[j][0],c,d,*PT[j][3:])
for l in W['labels']:
    if l['t']=='雨水池' and math.hypot(l['x']-14216,l['y']-3172)<5: l['x'],l['y']=14213.2,3172.
