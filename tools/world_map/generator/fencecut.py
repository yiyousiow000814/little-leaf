# yards do not overlap, no fence stands inside a neighbour's yard, in a house or across a way. exec'd by footsync.py after plots26
def fencecut():
    n=collections.Counter();new=[a for a in AR if a.get('yd') and str(a.get('t','')).endswith(('院子','装卸场'))];allY=[a for a in AR if a.get('yd') and a['k']!='park'];big=lambda g:max([q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon'] or [None],key=lambda q:q.area if q is not None else 0);T=STRtree([a['g'] for a in allY]);at={id(a):i for i,a in enumerate(allY)}
    HT=STRtree([b['g'] for b in BL]);newid={id(a) for a in new};gone=set()
    for a in new:
        i=at[id(a)]
        for j in sorted(int(j) for j in T.query(a['g'],predicate='intersects')):
            b=allY[j]
            if j==i or id(b) in gone or (id(b) in newid and j>i): continue
            if a['g'].intersection(b['g']).area>.4:
                g=big(a['g'].difference(b['g'].buffer(.12,join_style=2)));n['overlaps settled']+=1
                if g is None or g.area<12: gone.add(id(a));break
                a['g']=g
    AR[:]=[a for a in AR if id(a) not in gone];n['yards dropped']=len(gone)
    IN=[a['g'].buffer(-.35) for a in AR if id(a) in newid]+[b['g'].buffer(-.15) for b in BL if b['k'] not in('canopy',)];IN=[g for g in IN if not g.is_empty];IT=STRtree(IN);WY=[r['l'].buffer(r['w']/2+.25,cap_style=2) for r in RD if not r.get('tn') and r['c']!='hw'];WT=STRtree(WY);o=[]
    for l in LN:
        if l['k'] not in('fence','hedge','lowwall','whitewall','mudwall'): o.append(l);continue
        c=[IN[int(j)] for j in IT.query(l['l'],predicate='intersects')]+[WY[int(j)] for j in WT.query(l['l'],predicate='crosses')]
        if not c: o.append(l);continue
        g=l['l'].difference(unary_union(c));n['fences cut']+=1;n['m of fence gone']+=round(l['l'].length-g.length);o+=[dict(l,l=q) for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>1.]
    LN[:]=o;print('fencecut',dict(n))
