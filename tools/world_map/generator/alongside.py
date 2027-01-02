# a road that runs beside another for a long way before it joins: the double part goes, and it joins in one clean turn. exec'd in joints.py before square.py
_C=('main','street','lane','rural','hw');_n=0
for r in RD:                                             # 城前大街 ends at 登城道, not in a hook over it
    if r['n']=='城前大街' and Point(r['l'].coords[-1]).distance(Point(25680,12074))<4:
        c=[p for p in r['l'].coords if p[0]>25690 or p[1]<12000];r['l']=LineString(c+[(25682.7,12049.8)]);NT['hook over the castle road gone']+=1
for _ in range(2):
    R_=[r for r in RD if r['c'] in _C and r['l'].length>12 and not r.get('tn') and not r.get('ov')];T_=STRtree([r['l'] for r in R_])
    for i,r in enumerate(R_):
        if r.get('_gone'): continue
        for e in(0,-1):
            l=r['l'];L=l.length;P=lambda s:l.interpolate(s if e==0 else L-s);p=P(0);best=None
            for j in T_.query(p.buffer(2.3)):
                o=R_[j]
                if j==i or o.get('_gone') or o['l'].distance(p)>2.3: continue
                h=(r['w']+o['w'])/2;s=0;m=0
                while s<L and o['l'].distance(P(s))<h*.95: m=max(m,o['l'].distance(P(s)));s+=1
                if best is None or s>best[0]: best=(s,o,h,m)
            if best is None: continue
            s,o,h,m=best
            if s>=L-3 and m<1.6 and L>20: r['_gone']=1;NT['road laid twice gone']+=1;print('laid twice',r['c'],r['n'],[round(v) for v in p.coords[0]],round(L));break
            if s<30 and not(m<1.2 and s>h*2.5) or s>L-14: continue
            if any(b.distance(P(t))<8 for b in r.get('br') or [] for t in(0,s)): continue
            a=P(min(L-3,s+7));q=o['l'].interpolate(o['l'].project(P(s+1)));ln=LineString([a,q])
            if len(_ht0.query(ln.buffer(r['w']/2+.3),predicate='intersects')): continue
            u=substring(l,min(L-3,s+7),L) if e==0 else substring(l,0,L-min(L-3,s+7));c=list(u.coords);r['l']=LineString([(q.x,q.y)]+c if e==0 else c+[(q.x,q.y)]);_n+=1;print('joins sooner',r['c'],r['n'],'|',o['n'],[round(v) for v in p.coords[0]],s)
RD[:]=[r for r in RD if not r.pop('_gone',0)];NT['long double joins made one']=_n
