# the big plain roofs: the department store has a garden and tables round its wheel, plant and sun panels at the edges; the cinema has plant and panels.  Paths over a reed pond get a boardwalk
_r60=random.Random(60);_a60=lambda k,x,y,t=0,s=1:PT.append((k,x,y,t,s));_h60=math.pi/2
PT[:]=[p for p in PT if not(25526<p[1]<25586 and 10149<p[2]<10221 and p[0]!='ferris')]
for x in(25533,25543,25566): _a60('roofgear',x,10154.5)
_a60('watertank',25576,10155);_a60('watertank',25581,10155)
for y in(10172,10190): _a60('solarrow',25530.5,y,_h60);_a60('solarrow',25535.5,y,_h60);_a60('solarrow',25581,y,_h60);_a60('solarrow',25576,y,_h60)
for x in(25534,25542,25550,25562,25570,25578): _a60('roofgarden',x,10216)
for i,x in enumerate((25536,25542.5,25549,25563,25569.5,25576)): _a60('umbrella' if i%2 else 'cafeset',x,10208.5,_r60.uniform(0,6));_a60('cafeset' if i%2 else 'umbrella',x+.4,10203.8,_r60.uniform(0,6))
for i in range(10):
    u=i*math.pi/5+.3;_a60('bench' if i%2 else 'pottedtree',round(25556+13.2*math.cos(u),2),round(10185+13.2*math.sin(u),2),round(u+_h60,2))
for x in(25547,25551,25561,25565): _a60('flowerbed',x,10168.5)
_b60=next(b for b in BL if b.get('n')=='末班电影院');_c60=_b60['g'].bounds;_x60=(_c60[0]+_c60[2])/2
PT[:]=[p for p in PT if not(p[0] in('roofgear','watertank','solarrow') and _b60['g'].contains(Point(p[1:3])))]
for x in(_x60-7,_x60+3): _a60('roofgear',x,_c60[1]+6)
for k in range(3): _a60('solarrow',_x60,_c60[1]+15+k*5)
_a60('watertank',_c60[2]-4,_c60[1]+6);_a60('roofgarden',_x60-6,_c60[3]-7);_a60('roofgarden',_x60+4,_c60[3]-7);_a60('cafeset',_x60-1,_c60[3]-13);_a60('cafeset',_x60-6,_c60[3]-13.5)
for q in((20981,7868),(4256,9560)):
    P=Point(q);r=min((r for r in RD if r['c'] in('path','track','trail') and r['l'].distance(P)<6),key=lambda r:r['l'].distance(P));w=[a['g'] for a in AR if a['k'] in('water','reedbed') and a['g'].distance(P)<1]
    x=r['l'].intersection(unary_union(w));s=[r['l'].project(Point(c[:2])) for g in _ls48(x) for c in g.coords];b=substring(r['l'],max(0,min(s)-1.5),min(r['l'].length,max(s)+1.5));print('boardwalk',q,r['c'],round(b.length,1));r['br']=list(r.get('br') or [])+[b]
    if r['c']=='path': r['deck']=1
