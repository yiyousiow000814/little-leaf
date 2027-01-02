# where the rain goes: grates along the kerbs of streets with pavements, open grass ditches beside rural roads
_t0=len(PT);_wk=[a['g'] for a in AR if a['k']=='walk'];_wt=STRtree(_wk) if _wk else None
_cw=[(r['l'].buffer(r['w']/2-.02,cap_style=2),r) for r in RD if r['c'] in CAR and not r.get('tn')];_ct=STRtree([c[0] for c in _cw]);NT['grates']=NT['ditches']=0
def _offs(r):
    q=[];
    for k in('br','tn','ov'):
        q+=list(r.get(k) or [])
    return q
for r in RD:
    if r['c'] not in('main','street') or r.get('tn') or r['l'].length<20 or _wt is None: continue
    l=r['l'];n=int((l.length-12)//18);bb=_offs(r)
    for i in range(n+1):
        s=6+i*18
        if s>l.length-6: break
        a=dirat(l,s);p=l.interpolate(s)
        for d in(-1,1):
            u=r['w']/2-.24;x,y=p.x-math.sin(a)*u*d,p.y+math.cos(a)*u*d;q=Point(x,y)
            if not len(_wt.query(Point(p.x-math.sin(a)*(u+.8)*d,p.y+math.cos(a)*(u+.8)*d),predicate='intersects')): continue
            if any(_cw[j][1] is not r for j in _ct.query(q,predicate='intersects')): continue
            if any(b.distance(q)<2 for b in bb): continue
            PT.append(('grate',x,y,a,1));NT['grates']+=1
_yk=('platform','parking','sandp','asphalt','gravelc','site','yard','court','court_d','plaza','plaza_d','quay','deck','pier','slab','sandlot','snowlot','schoolyard','garden','jgarden','apron','forecourt','grass_p')
_ob=[b['g'] for b in BL]+(UP if 'UP' in globals() else [c[0] for c in _cw])+WG+[r['l'].buffer(max(1,r['w']/2),cap_style=2) for r in RD if r['c'] in FOOT]+[r['l'].buffer(4) for r in W['rails']]+[u for a in AR if a['k'] in _yk or a['k']=='walk' for u in poly(a['g'])]
_ob=[g for g in _ob if not g.is_empty];_ot=STRtree(_ob);_ld=C9['LAND'];from shapely.prepared import prep as _prp;_ld=_prp(_ld.buffer(-3))
for r in RD:                                             # both ditches stop at the same place, a little before whatever comes next; each end goes into a pipe
    if r['c']!='rural' or r.get('tn') or r['l'].length<40: continue
    l=softl(r['l']) if 'softl' in globals() else r['l'];n=int(l.length/2);h=r['w']/2+.95;fl={}
    if n<8: continue
    for d in(-1,1):
        f=np.zeros(n+1,bool)
        for i in range(n+1):
            p=l.interpolate(i*2);a=dirat(l,i*2);q=Point(p.x-math.sin(a)*h*d,p.y+math.cos(a)*h*d);f[i]=not len(_ot.query(q.buffer(.7),predicate='intersects')) and _ld.contains(q)
        f&=np.array([f[max(0,i-2):i+3].all() for i in range(n+1)]);f[:3]=False;f[-3:]=False;fl[d]=f
    for _ in range(2):
        for d in(-1,1):
            f,g=fl[d],fl[-d]
            for i in range(1,n):
                if f[i] and not f[i-1]:                  # a run begins: the other side, if it begins up to 14 m further on, gives the common start
                    j=next((j for j in range(i,min(n,i+8)) if g[j]),None)
                    if j and not g[max(0,i-1):j].any(): f[i:j]=False
                if f[i] and not f[i+1]:
                    j=next((j for j in range(i,max(0,i-8),-1) if g[j]),None)
                    if j and not g[j+1:i+2].any(): f[j+1:i+1]=False
    for d in(-1,1):
        f=fl[d];i=0
        while i<=n:
            if not f[i]: i+=1;continue
            j=i
            while j<n and f[j+1]: j+=1
            if j-i>=6:
                c=[]
                for k in range(i,j+1): p=l.interpolate(k*2);a=dirat(l,k*2);c.append((p.x-math.sin(a)*h*d,p.y+math.cos(a)*h*d))
                LN.append(dict(l=LineString(c),k='swale',pr=1.));NT['ditches']+=1
            i=j+1
