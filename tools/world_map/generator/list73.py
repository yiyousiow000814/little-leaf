# two pieces of the same ground that overlap or touch become one, so that no edge line runs across the join; gates for the last two emergency yards
import collections
_n73=collections.Counter();_by=collections.defaultdict(list)
for a in AR:
    if a['k'] in('asphalt','gravelc','walk','yard','slab','tarmac','court','deck','plaza') and not a.get('us'): _by[a['k'],a.get('pri')].append(a)
_dead73=set()
for (k,_),L in _by.items():
    T=_T48([a['g'] for a in L]);seen=set()
    for i in range(len(L)):
        if i in seen: continue
        st=[i];C=[]
        while st:
            q=st.pop()
            if q in seen: continue
            seen.add(q);C.append(q)
            for j in T.query(L[q]['g'],predicate='intersects'):
                j=int(j)
                if j in seen: continue
                if L[q].get('n') and L[j].get('n') and L[q]['n']!=L[j]['n']: continue
                x=L[q]['g'].intersection(L[j]['g'])
                if x.area<.4: continue
                if k!='asphalt' and abs(math.sin(2*((L[q].get('a') or 0)-(L[j].get('a') or 0))))>.12: continue      # patterns must run the same way
                st.append(j)
        if len(C)<2: continue
        u=unary_union([L[c]['g'] for c in C]).buffer(.05).buffer(-.05)
        if u.geom_type!='Polygon': continue
        m=max(C,key=lambda c:(bool(L[c].get('n')),L[c]['g'].area));L[m]['g']=u;_dead73|={id(L[c]) for c in C if c!=m};_n73[k]+=len(C)-1
AR[:]=[a for a in AR if id(a) not in _dead73]
print('ground pieces joined',dict(_n73))
_a73=[a for a in AR if a['k']=='asphalt' and a.get('pri')==2.9]
if len(_a73)>1:                                                   # the drives of the sewage works: a halo had been cut round the side drive
    _u=unary_union([a['g'].buffer(.75,join_style=2) for a in _a73]).buffer(-.75,join_style=2)
    if _u.geom_type=='Polygon': _a73[0]['g']=_u;AR[:]=[a for a in AR if a is _a73[0] or not any(a is b for b in _a73)];print('drives of the works joined',len(_a73))
