# 精灵小径: its log bridge keeps clear of the railway bridge
for r in RD:
    if r.get('n')=='精灵小径' and not r.get('gone') and any(b.distance(Point(7024,6218.5))<2 for b in r['br']):
        c=[v[:2] for v in r['l'].coords];i=next(i for i,v in enumerate(c) if math.dist(v,(7052.5,6217))<.3);j=next(j for j,v in enumerate(c) if math.dist(v,(7005,6221.9))<.3)
        m=[(7052.5,6217),(7043,6217.6),(7036.5,6220.6),(7030.6,6222.4),(7018.6,6223.6),(7012.5,6224.2),(7008.2,6224.4),(7005,6221.9)]
        for _ in range(3): m=[m[0]]+[q for a,b in zip(m,m[1:]) for q in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[m[-1]]
        r['l']=LineString(c[:i]+m+c[j+1:]);l=r['l'];k=next(k for k,b in enumerate(r['br']) if b.distance(Point(7024,6218.5))<2);a,b=l.project(Point(7030.6,6222.4)),l.project(Point(7018.6,6223.6));r['br'][k]=LineString([l.interpolate(a),l.interpolate(b)])
        q=l.buffer(2.2);n0=len(PT);D=Point(7022,6222).buffer(26);PT[:]=[t for t in PT if not(D.contains(Point(t[1:3])) and q.contains(Point(t[1:3])) and t[0] not in('board',))];print('trail moved',[list(r['br'][k].coords)],'things',n0-len(PT))
