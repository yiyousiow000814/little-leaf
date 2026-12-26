# no road just stops: gaps are closed, lanes run on to the next way, or finish at a small turning place in front of the last houses (exec'd after crossings.py)
_R=[r for r in roads if r['c']!='ghost'];_eT=STRtree([r['l'] for r in _R]);_eB=STRtree([b['g'] for b in blds]);_eg=[b['g'] for b in blds];_eA=[a for a in areas if a['k'] not in('urban','farm','glade','pasture','meadow')];_eAT=STRtree([a['g'] for a in _eA]);_eW=STRtree(_wg)
_RANK=dict(hw=0,main=1,rural=1,street=2,lane=3,alley=3,steps=3,path=4,track=4,trail=5);_en=defaultdict(int);_dl=set()
def _clearl(s,own):
    return not any(_eg[i].intersects(s.buffer(1.6)) for i in _eB.query(s.buffer(2))) and not any(_wg[i].intersects(s) for i in _eW.query(s))
for r in _R:
    if r['c']=='trail': continue
    for e in(0,-1):
        if id(r) in _dl: break
        l=r['l'];p=Point(l.coords[e])
        if any(_R[i] is not r and id(_R[i]) not in _dl and _R[i]['l'].distance(p)<_R[i]['w']/2+1.2 for i in _eT.query(p.buffer(9))): continue
        big=r['c'] in('hw','main','rural');mx=135 if big else 60
        q=l.interpolate(min(l.length,9) if e==0 else max(0,l.length-9));u=(p.x-q.x,p.y-q.y);n=math.hypot(*u) or 1;best=None
        near=any(_eA[i]['g'].distance(p)<3 for i in _eAT.query(p.buffer(3))) or len(_eB.query(p.buffer(7),predicate='intersects'))>0
        if near and not big: continue
        for i in _eT.query(p.buffer(mx)):
            o=_R[i]
            if o is r or o['c']=='trail' or id(o) in _dl or (big and _RANK[o['c']]>2): continue
            z=o['l'].interpolate(o['l'].project(p));d=z.distance(p)
            if d<.5 or d>mx: continue
            f=((z.x-p.x)*u[0]+(z.y-p.y)*u[1])/n/d
            if f<-.15: continue
            s=LineString([p,z])
            if not _clearl(s,r): continue
            k=d*(1.6-f*.6)
            if best is None or k<best[0]: best=(k,z)
        if best:
            z=best[1];c=list(l.coords);m=(p.x+u[0]/n*best[0]*.35,p.y+u[1]/n*best[0]*.35);T_=np.linspace(0,1,8)[1:];ad=[((1-t)**2*p.x+2*t*(1-t)*m[0]+t*t*z.x,(1-t)**2*p.y+2*t*(1-t)*m[1]+t*t*z.y) for t in T_];r['l']=LineString(ad[::-1]+c if e==0 else c+ad);_en['joined']+=1;continue
        if big or r['c']=='track': continue
        def ho(s): x=l.interpolate(s);return len(_eB.query(x.buffer(19),predicate='intersects'))>0
        s=0 if e==0 else l.length;st=4 if e==0 else -4;k=0
        while 0<=s<=l.length and not ho(s) and k<200: s+=st;k+=1
        if not 0<=s<=l.length: 
            if not r['n']: _dl.add(id(r));_en['dropped']+=1
            continue
        if k: 
            r['l']=substring(l,s,l.length) if e==0 else substring(l,0,s);_en['cut']+=1
            if r['l'].geom_type!='LineString' or r['l'].length<6: _dl.add(id(r));continue
        if r['c'] in('lane','street'):
            p=Point(r['l'].coords[e]);R9=r['w']/2+2.6;g=p.buffer(R9)
            while R9>r['w']/2+.6 and any(_eg[i].intersects(g) for i in _eB.query(g)): R9-=.4;g=p.buffer(R9)
            if R9>r['w']/2+.7: area('turn',g);_en['turning place']+=1
roads[:]=[r for r in roads if id(r) not in _dl];road_index();print('road ends',dict(_en))
