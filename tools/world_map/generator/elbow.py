# foot ways of different kinds that meet end to end are one way with one surface; a short path that leaves a farm track is track as well; bends are walked round, never turned on a point
_FW=('path','track','trail');_eb=collections.Counter()
def _ends():
    P=[];O=[]
    for i,r in enumerate(RD):
        if r['c']=='ghost' or r.get('tn'): continue
        for e in(0,-1): P.append(Point(r['l'].coords[e]));O.append((i,e))
    return P,O,STRtree(P)
for _round in range(6):
    P_,O_,T_=_ends();RT_=STRtree([r['l'] for r in RD]);done=set();ch=0
    for n_,(i,e) in enumerate(O_):
        r=RD[i]
        if r['c'] not in _FW or i in done: continue
        js=[O_[k] for k in T_.query(P_[n_],predicate='dwithin',distance=1.3) if O_[k]!=(i,e)]
        oth=[k for k in RT_.query(P_[n_],predicate='dwithin',distance=1.3) if k!=i and RD[k]['c']!='ghost']
        if len(js)==1 and len(set(oth))==1 and js[0][0]!=i:
            j,f=js[0];o=RD[j]
            if o['c'] in _FW and j not in done and (o['c']!=r['c'] or abs(o['w']-r['w'])>.15) and not o.get('br') and not r.get('br'):
                a,b=(r,o) if r['l'].length>=o['l'].length else (o,r);ea,eb=(e,f) if a is r else (f,e)
                A=list(a['l'].coords) if ea==-1 else list(a['l'].coords)[::-1];B=list(b['l'].coords) if eb==0 else list(b['l'].coords)[::-1]
                a['l']=LineString(A+B[1:] if math.dist(A[-1],B[0])<1.4 else A+B);b['c']='ghost';done|={i,j};ch+=1;_eb['two kinds made one']+=1;continue
        if r['c']!='track':
            k=next((k for k in oth if RD[k]['c']=='track'),None)
            if k is not None and r['l'].length<140 and not r.get('br'): r['c'],r['w']='track',RD[k]['w'];done.add(i);ch+=1;_eb['short path is track']+=1
    if not ch: break
def _easy(l,R=7.):
    c=[l.coords[0]]+[q for p,q in zip(l.coords,l.coords[1:]) if math.dist(p,q)>.4]
    if len(c)<3: return l,0
    o=[c[0]];n=0
    for a,b,d in zip(c,c[1:],c[2:]):
        u,v=math.dist(a,b),math.dist(b,d);t=abs(math.remainder(math.atan2(d[1]-b[1],d[0]-b[0])-math.atan2(b[1]-a[1],b[0]-a[0]),2*math.pi))
        if t<.6: o.append(b);continue
        q=min(R,u*.46,v*.46);p0=(b[0]+(a[0]-b[0])*q/u,b[1]+(a[1]-b[1])*q/u);p1=(b[0]+(d[0]-b[0])*q/v,b[1]+(d[1]-b[1])*q/v);n+=1
        o+=[((1-s)**2*p0[0]+2*s*(1-s)*b[0]+s*s*p1[0],(1-s)**2*p0[1]+2*s*(1-s)*b[1]+s*s*p1[1]) for s in(0,.25,.5,.75,1)]
    o.append(c[-1]);return LineString(o),n
_ebt=STRtree([b['g'] for b in BL]);_oth=STRtree([r['l'] for r in RD])
for i,r in enumerate(RD):
    if r['c'] not in _FW or r.get('br') or r.get('tn') or r['l'].length<8: continue
    l,n=_easy(r['l'])
    if not n: continue
    z=l.buffer(r['w']/2);y=r['l'].buffer(r['w']/2)
    if any(BL[k]['g'].intersection(z).area>BL[k]['g'].intersection(y).area+.3 for k in _ebt.query(z,predicate='intersects')): continue
    # an end of another way must still touch it
    if any(k!=i and RD[k]['c']!='ghost' and any(Point(RD[k]['l'].coords[e]).distance(r['l'])<.8<Point(RD[k]['l'].coords[e]).distance(l) for e in(0,-1)) for k in _oth.query(r['l'],predicate='dwithin',distance=1)): continue
    r['l']=l;_eb['bends eased']+=n
print('ELBOW',dict(_eb))
