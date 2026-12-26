# drawing of the joints: rounded corners where roadways meet, turning places, mouths into yards, tapers between widths (exec'd in export.py before the roads are written)
import collections as _co18
_cars=('hw','ramp','main','street','rural','lane');_rk={c:i for i,c in enumerate(('trail','track','path','ped','alley','lane','steps','rural','street','ramp','main','hw'))};_rn={k:r for k,r in enumerate(roads) if r['c'] in _rk and r['c'] not in('trail','steps','track')}
def _softl(l):                                           # the same curve the page draws
    c=list(l.coords)
    if len(c)<5: return l
    c=[(round(x,1),round(y,1)) for x,y in c];o=[c[0]];m=[((a[0]+b[0])/2,(a[1]+b[1])/2) for a,b in zip(c,c[1:])];p=c[0]
    for i in range(1,len(c)-1):
        q=m[i] if i<len(c)-2 else c[-1]
        for t in(.25,.5,.75,1.): o.append(((1-t)**2*p[0]+2*t*(1-t)*c[i][0]+t*t*q[0],(1-t)**2*p[1]+2*t*(1-t)*c[i][1]+t*t*q[1]))
        p=q
    return LineString(o)
_sl={k:_softl(r['l']) for k,r in _rn.items()};_kk=list(_rn);_st18=STRtree([_sl[k] for k in _kk]);_bt18=STRtree([b['g'] for b in blds]);_wg18=[u for a in areas if a['k'] in('water','canalw','moat','pool') for u in getattr(a['g'],'geoms',[a['g']])]+[u for g in RIVS for u in getattr(g,'geoms',[g])];_wt18=STRtree(_wg18)
_ya=[a for a in areas if a['k'] in('plaza','parking','asphalt','court','yard','quay','plaza_d','court_d','gravelc','snowlot','schoolyard','sandlot','site','solarfield','grass_p','lawn') and not a.get('us')];_yt=STRtree([a['g'] for a in _ya])
def _off18(r,p): return any(b.distance(p)<1.5 for k in('br','tn','ov') for b in(r.get(k) or []))
_nd={}                                                   # where ways meet: every end, and every crossing on the level
def _node(p,ks):
    q=(round(p.x/2.5),round(p.y/2.5))
    for a in(-1,0,1):
        for b in(-1,0,1):
            if (q[0]+a,q[1]+b) in _nd: _nd[(q[0]+a,q[1]+b)][1].update(ks);return
    _nd[q]=[p,set(ks)]
_open=[]
for k in _kk:
    r=_rn[k];l=_sl[k]
    for e in(0,-1):
        p=Point(l.coords[e]);o={_kk[i] for i in _st18.query(p.buffer(2.4)) if _kk[i]!=k and _sl[_kk[i]].distance(p)<2.2}
        if o: _node(p,o|{k})
        else: _open.append((k,e,p))
    for i in _st18.query(l,predicate='intersects'):
        j=_kk[i]
        if j<=k: continue
        x=l.intersection(_sl[j])
        for p in getattr(x,'geoms',[x]):
            p=p if p.geom_type=='Point' else p.centroid
            if not p.is_empty and not _off18(r,p) and not _off18(_rn[j],p): _node(p,{k,j})
JK=[];_c18=_co18.Counter()
def _free18(g,own=None):
    for i in _bt18.query(g,predicate='intersects'): g=g.difference(blds[i]['g'].buffer(.25))
    for i in _wt18.query(g,predicate='intersects'): g=g.difference(_wg18[i].buffer(.2))
    return g
def _patch(c,g,big=0):
    for u in _pl(g):
        if u.area>.12: JK.append(dict(c=c,g=penc(u.simplify(.03))));_c18[c]+=1
for (p,ks) in _nd.values():
    ks=[k for k in ks if _sl[k].distance(p)<2.8]
    if len(ks)<2: continue
    car=[k for k in ks if _rn[k]['c'] in _cars];w=max(_rn[k]['w'] for k in ks);D=p.buffer(34)
    foot=[k for k in ks if k not in car]
    def corner(ss,R,c,lim):
        G=[_sl[k].intersection(D).buffer(_rn[k]['w']/2,cap_style=2,quad_segs=6) for k in ss];u=unary_union(G+[p.buffer(min(_rn[k]['w'] for k in ss)/2)]);v=u.buffer(R,quad_segs=8).buffer(-R,quad_segs=8).difference(u.buffer(-.12)).intersection(p.buffer(lim))
        v=unary_union([q for q in _pl(v.buffer(-.13).buffer(.13)) if q.area>.15])
        if not v.is_empty: _patch(c,_free18(v))
    if len(car)>1:
        hv=any(_rn[k].get('bus') or _rn[k].get('trk') for k in car);lo=min(car,key=lambda k:_rk[_rn[k]['c']]);hi=max(_rk[_rn[k]['c']] for k in car)
        R=8 if hi>=_rk['hw'] else 6.5 if hv else 4.5 if _rn[lo]['c']!='lane' else 3.
        corner(car,R,_rn[lo]['c'],w/2+R*2.2+3)
    if foot:                                             # a footpath opens a little where it meets a road or another path
        lo=min(foot,key=lambda k:_rk[_rn[k]['c']]);corner(ks,1.5,_rn[lo]['c'],w/2+4)
# where a wide road becomes a narrow one, or changes its kind, it does so over a stretch
for (p,ks) in _nd.values():
    ends=[(k,0 if Point(_sl[k].coords[0]).distance(p)<Point(_sl[k].coords[-1]).distance(p) else -1) for k in ks if _rn[k]['c'] in _cars and min(Point(_sl[k].coords[0]).distance(p),Point(_sl[k].coords[-1]).distance(p))<2.8 and _sl[k].length>8]
    thru=[k for k in ks if _rn[k]['c'] in _cars and k not in [q[0] for q in ends] and _sl[k].distance(p)<2.8]
    if thru:
        for k,e in ends:                                 # the big road that ends on a smaller one stops at its edge
            t=max(thru,key=lambda q:_rk[_rn[q]['c']])
            if _rk[_rn[k]['c']]>=_rk[_rn[t]['c']] and _rn[k]['w']>_rn[t]['w']-.3: _rn[k].setdefault('cap',{})[e]=_rn[t]['w']/2-.6;_c18['flush']+=1
        continue
    if len(ends)<2: continue
    def _dir(k,e): l=_sl[k];q=l.interpolate(9 if e==0 else l.length-9);z=Point(l.coords[e]);return math.atan2(q.y-z.y,q.x-z.x)
    top=max(ends,key=lambda q:(_rk[_rn[q[0]]['c']],_rn[q[0]]['w']));a=_dir(*top);r=_rn[top[0]]
    same=[q for q in ends if q!=top and _rn[q[0]]['c']==r['c'] and abs(_rn[q[0]]['w']-r['w'])<.4]
    if same: continue
    o=max((q for q in ends if q!=top),key=lambda q:-math.cos(_dir(*q)-a));q=_rn[o[0]]
    if -math.cos(_dir(*o)-a)<.5: r.setdefault('cap',{})[top[1]]=0;_c18['corner cap']+=1;continue
    if q['c']==r['c'] and abs(q['w']-r['w'])<.4: continue
    l=_sl[o[0]];L=min(l.length*.7,26 if r['c']=='hw' else 9+5*abs(q['w']-r['w']));g=_sst(l,0,L) if o[1]==0 else _sst(l,l.length-L,l.length);c=list(g.coords);c=c if o[1]==0 else c[::-1]
    q.setdefault('tp2',[]).append((c,r['w'],r['c']));r.setdefault('cap',{})[top[1]]=0;_c18['taper']+=1
# loose ends: into a yard with a wide mouth, or round a small turning place
for k,e,p in _open:
    r=_rn[k];l=_sl[k];w=r['w']
    if r['c'] not in _cars:
        continue
    ys=[_ya[i]['g'] for i in _yt.query(p.buffer(2.5),predicate='intersects')]
    q=l.interpolate(6 if e==0 else l.length-6);t=math.atan2(p.y-q.y,p.x-q.x)
    if ys:
        r.setdefault('cap',{})[e]=0;Y=unary_union(ys).intersection(p.buffer(30));a=LineString([(q.x,q.y),(p.x+math.cos(t)*1.6,p.y+math.sin(t)*1.6)]).buffer(w/2,cap_style=2);u=unary_union([a,Y]);v=u.buffer(2.6).buffer(-2.6).difference(u.buffer(-.1)).intersection(p.buffer(w/2+6));_patch(r['c'],_free18(unary_union([v,a.difference(l.buffer(w/2-.2,cap_style=2))])));_c18['yard mouth']+=1;continue
    R=min(6.2,max(w*.95,4.2)) if r['c']!='lane' else max(3.4,w*.85);n=0
    if l.length<22: continue
    while R>w/2+.5 and len(_bt18.query(p.buffer(R+.3),predicate='intersects')): R-=.3
    if R<=w/2+.5: continue
    c=Point(p.x-math.cos(t)*R*.35,p.y-math.sin(t)*R*.35);a=l.buffer(w/2,cap_style=2).intersection(p.buffer(24));u=unary_union([a,c.buffer(R)]);v=u.buffer(4).buffer(-4).difference(a.buffer(-.12));_patch(r['c'],_free18(v));r.setdefault('cap',{})[e]=0;_c18['turning place']+=1
for r in roads:
    for g in r.get('bay',[]): u=unary_union([g,r['l'].buffer(r['w']/2,cap_style=2).intersection(g.buffer(14))]);v=u.buffer(9).buffer(-9);v=v.difference(r['l'].buffer(r['w']/2-.15,cap_style=2));_patch(r['c'],_free18(v))
# where two roads meet on a bridge they share one deck: rounded inner corners, one parapet round the whole
_B9=[(k,i,b) for k in _kk if _rn[k]['c'] not in('trail','ghost') for i,b in enumerate(_rn[k].get('br') or []) if b.length<90 and (list(_rn[k].get('pr') or [])+[0]*99)[i]!=2]
_g9=[b.buffer(_rn[k]['w']/2,cap_style=2) for k,i,b in _B9];_t9=STRtree(_g9);_p9=list(range(len(_B9)))
def _f9(i):
    while _p9[i]!=i: i=_p9[i]
    return i
for i,(k,_,b) in enumerate(_B9):
    for j in _t9.query(_g9[i],predicate='intersects'):
        if j!=i and _B9[j][0]!=k and _g9[i].intersection(_g9[j]).area>1: _p9[_f9(i)]=_f9(j)
_cl9={}
for i in range(len(_B9)): _cl9.setdefault(_f9(i),[]).append(i)
_drop9={}
for m in _cl9.values():
    if len({_B9[i][0] for i in m})<2: continue
    ks={_B9[i][0] for i in m};u0=unary_union([_g9[i] for i in m]);zone=u0.buffer(7);rb=unary_union([_sl[k].intersection(zone).buffer(_rn[k]['w']/2,cap_style=2) for k in ks])
    c=min((_rn[k]['c'] for k in ks),key=lambda z:_rk[z]);v=rb.buffer(3.2).buffer(-3.2);d=v.intersection(unary_union([_B9[i][2].buffer(_rn[_B9[i][0]]['w']/2+2.5,cap_style=2) for i in m])).buffer(.7,join_style=2)
    for g in getattr(d,'geoms',[d]):
        if g.geom_type=='Polygon' and g.area>4: areas.append(dict(k='jdeck',g=g,pri=9))
    for g in _pl(v.difference(rb.buffer(-.05)).buffer(-.02)):
        if g.area>.3: JK.append(dict(c=c,g=penc(g.buffer(.06).simplify(.03))))
    for i in m: _drop9.setdefault(_B9[i][0],set()).add(_B9[i][1])
for k,q in _drop9.items():
    r=_rn[k];n=len(r['br'])
    for f in('bt','pr'):
        if r.get(f): r[f]=[x for i,x in enumerate((list(r[f])+[0]*99)[:n]) if i not in q]
    r['br']=[b for i,b in enumerate(r['br']) if i not in q]
print('bridges sharing one deck',sum(len(q) for q in _drop9.values()))
for k in _kk:                                            # the rails of a bridge stop where another road joins it
    r=_rn[k]
    if not r.get('br'): continue
    b2,t2,p2=[],[],[];bt=list(r.get('bt') or [])+[0]*99;pr=list(r.get('pr') or [])+[0]*99
    for i,b in enumerate(r['br']):
        z=[_sl[_kk[j]].buffer(_rn[_kk[j]]['w']/2+.5) for j in _st18.query(b.buffer(1),predicate='intersects') if _kk[j]!=k and _rn[_kk[j]]['c'] in _cars and not any(q.distance(b)<1 and Point(q.interpolate(.5,normalized=True)).distance(b)<3 and q.length>.9*b.length for q in(_rn[_kk[j]].get('br') or []))] if not pr[i] and not bt[i] else []
        x=b.difference(unary_union(z)) if z else b
        for u in getattr(x,'geoms',[x]):
            if u.geom_type=='LineString' and u.length>1.5: b2.append(u);t2.append(bt[i]);p2.append(pr[i])
    r['br'],r['bt']=b2,t2
    if r.get('pr'): r['pr']=p2
J['jk']=JK;print('joints drawn',dict(_c18),'nodes',len(_nd),'open',len(_open))
