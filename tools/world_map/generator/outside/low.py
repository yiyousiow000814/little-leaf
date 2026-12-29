exec(open('/tmp/cw/bridges.py').read())
L=json.load(open('/tmp/cw/out/城外/全图/桥下太矮_等地图改.json'))['处'];d=json.load(open('/tmp/cw/br.json'))
Z=J('高速.json');h1=Z['每100米的路面高度']
for q in L:
    x,y=q['大概在'];print('=====',q)
    P=Point(x,y)
    b=next((b for b in d['rail']+d['hwb']+d['rb'] if b['编号']==q['桥']),None);
    for e in LV['铁路和道路交叉']:
        if math.dist((e['x'],e['y']),(x,y))<70: print('  X',e)
    for i,(r,l) in enumerate(RD):
        if l.l.distance(P)<45 and ((r['名字'] or CN.get(r['种类'])) in q['下面'] or (r['名字'] or CN.get(r['种类']))==q['线']):
            j=RH.index(r);s=l.l.project(P);print('  R',j,r['名字'],r['种类'],round(l.n),'at',round(s),[(round(l.s[k]),round(l.P[k][0]),round(l.P[k][1]),round(l.P[k][2],1),round(hz(*l.P[k][:2]),1)) for k in range(len(l.s)) if abs(l.s[k]-s)<130],[g for g in r['分段'] if g['止']>s-130 and g['起']<s+130])
