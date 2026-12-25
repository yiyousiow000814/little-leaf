# things that stand in or before a shelter which has been moved give way: they go along the kerb to the end of the shelter
_n64=collections.Counter() if 'collections' in globals() else __import__('collections').Counter()
_B64=[(i,p) for i,p in enumerate(PT) if p[0][:3]=='bs_' and p[0] not in('bs_pole','bs_tram')];_bt64=_T48([Point(p[1:3]) for _,p in _B64]);_k64=('lamp','gaslamp','lantern','glowlamp','leaflamp','bench','bin','table','cafeset','pottedtree','planter','pine','round','oak','palm','cherry','maple','hydrant','sospole','post','barrel','crate','basket','bike','bikes','rack2')
_bl64=_T48([b['g'] for b in BL]);_dead64=set();_all64=_T48([Point(p[1:3]) for p in PT]);_pv64=_T48(list(S['f'])) if not isinstance(S['f'],dict) else _T48([g for v in S['f'].values() for g in v]);_ca64=_T48([g for v in S['m'].values() for g in v])
for j,p in enumerate(PT):
    if p[0] not in _k64: continue
    tree=p[0] in('pine','round','oak','palm','cherry','maple')
    for h in _bt64.query(Point(p[1:3]),predicate='dwithin',distance=4):
        _,s=_B64[int(h)];co,si=math.cos(s[3]),math.sin(s[3]);dx,dy=p[1]-s[1],p[2]-s[2];u,v=dx*co+dy*si,-dx*si+dy*co
        if abs(u)>3 or abs(v)>1.75: continue
        for e in sorted((4,-4,5.5,-5.5,7,-7),key=lambda e:abs(e-u)):
            x,y=s[1]+e*co-v*si,s[2]+e*si+v*co;q=Point(x,y)
            if len(_bl64.query(q,predicate='dwithin',distance=.7)) or len(_ca64.query(q,predicate='dwithin',distance=.35)) or any(int(k)!=j for k in _all64.query(q,predicate='dwithin',distance=1.5)): continue
            PT[j]=(p[0],round(x,2),round(y,2),*p[3:]);_n64[p[0]+' moved']+=1;break
        else: _dead64.add(j);_n64[p[0]+' gone']+=1
        break
PT[:]=[p for j,p in enumerate(PT) if j not in _dead64]
print('room round the shelters',dict(_n64))
