# bits of footpath that lead nowhere go: stubs into fields, bulges and a joining piece left from an older way
def _pp(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
Z=[]
for r in RD:
    if r.get('n')=='三之丸散步道' and not r.get('gone') and r['l'].distance(Point(25386,11822.6))<.5:
        c=[v for v in r['l'].coords];i=min(range(len(c)-20,len(c)),key=lambda i:math.dist(c[i][:2],(25403.9,11804)));r['l']=LineString(c[:i]+[c[0]]);print('ring closed')
for x,y,stub in((25849,6946,1),(17356,8238,1),(8696,7996,1),(15069,11582,1),(22115,12987,0),(26207,11822,0),(21470,13153,0),(25394,11823,0)):
    p=Point(x,y);out=0
    if stub:
        for r in RD:
            if not r.get('gone') and r['c']=='path' and r['l'].length<25 and r['l'].distance(p)<12: r['gone']=1;out+=1
    near=[r for r in RD if not r.get('gone') and r['l'].distance(p)<40];keep=unary_union([r['l'].buffer(r['w']/2+.05) for r in near]);C=p.buffer(22 if stub else 14);new=[];cut=0
    for g in S['f']:
        if not g.intersects(C): new.append(g);continue
        z=g.intersection(C).difference(keep.buffer(.7)).buffer(-.45).buffer(.55).intersection(g);z=[q for q in _pp(z,4) if q.distance(p)<(9 if stub else 8 if x==25394 else 4)]
        if not z: new.append(g);continue
        d=g.difference(unary_union(z).buffer(.9).difference(keep));l=d.intersection(C.buffer(3)).buffer(-.5).buffer(.5).union(keep.intersection(C.buffer(3)).intersection(g));d=unary_union([d.difference(C),l.intersection(C).buffer(.02)]);cut+=g.area-d.area;new+=_pp(d,1.5)
    S['f'][:]=new;Z.append([x,y,8]);print('path bit out',x,y,'roads',out,'m2',round(cut,1))
for x,y in((25849,6946),(17356,8238),(8696,7996),(15069,11582)):         # the field closes over the place
    p=Point(x,y)
    for a in AR:
        if a['k'] in('green','wheat','veg','farm','terrace','flower') and a['k']!='farm' and a['g'].distance(p)<9 and a['g'].area<60000:
            g=a['g'];f=g.buffer(5,join_style=2).buffer(-5,join_style=2).difference(g).intersection(p.buffer(20));f=[q for q in _pp(f,3) if not any(b['g'].intersects(q) for b in BL if b['g'].distance(p)<40) and not any((r['l'].distance(q)<r['w']/2+.6) for r in RD if not r.get('gone') and r['l'].distance(p)<30)]
            if f: a['g']=max(_pp(unary_union([g]+[q.buffer(.05) for q in f])),key=lambda q:q.area);print('field closed',a['k'],round(sum(q.area for q in f)))
json.dump(Z+[[21478,13104,7]],open('/tmp/bt/z254.json','w'))
