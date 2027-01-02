# the moss garden: moss that flows round old trees and stones instead of four equal blobs; the pin of the turtle bay stands on the beach where they lay their eggs
_r59=random.Random(59);_p59=next(a for a in AR if a['k']=='park' and abs(a['g'].area-5160)<30 and a['g'].distance(Point(2094,6320))<1);_G59=_p59['g'].buffer(-1.2)
AR[:]=[a for a in AR if not(a['k']=='moss' and a['g'].distance(Point(2094,6320))<30 and a['g'].within(_p59['g'].buffer(1)))]
_w59=unary_union([r['l'].buffer(r['w']/2+.5) for r in RD if r['l'].distance(Point(2094,6320))<60]+[b['g'].buffer(1.2) for b in BL if b['g'].distance(_p59['g'])<2])
def _blob59(x,y,a,b,t):
    f=[(_r59.uniform(.05,.13),_r59.uniform(0,6.28),k) for k in(2,3,5)];q=[]
    for i in range(60):
        u=i*math.pi/30;m=1+sum(A*math.sin(k*u+o) for A,o,k in f);X,Y=a*m*math.cos(u),b*m*math.sin(u);q.append((x+X*math.cos(t)-Y*math.sin(t),y+X*math.sin(t)+Y*math.cos(t)))
    return Polygon(q).buffer(0)
_b59=[(2066,6310,15,9,.7),(2079,6321,12,7,-.3),(2098,6300,13,8,.5),(2112,6306,8,5,1.2),(2086,6338,14,8,-.6),(2103,6348,11,7,.4),(2117,6331,13,8,.9),(2106,6327,7,4.5,-.4),(2082,6300,7,5,.2),(2128,6320,6,4,.8),(2099,6285,6,4,.3)]
_m59=unary_union([_blob59(*z) for z in _b59]).buffer(1.4).buffer(-1.4).intersection(_G59).difference(_w59).buffer(-.4).buffer(.4)
# a walk of stepping stones round the garden
_s59=LineString(_smooth49([(2105,6306),(2113,6314),(2121,6323),(2120,6338),(2108,6340),(2098,6334),(2084,6330),(2071,6322),(2070,6307),(2084,6309),(2091,6315)],3));_m59=_m59.difference(_s59.buffer(.9))
AR.extend(dict(k='moss',g=g,pri=1.3) for g in _pg(_m59,6));_l59=unary_union([_blob59(x+_r59.uniform(-2,2),y+_r59.uniform(-2,2),a*.42,b*.42,t) for x,y,a,b,t in _b59]).intersection(_m59.buffer(-.7));AR.extend(dict(k='mossbed',g=g,pri=1.4) for g in _pg(_l59,2))
_o59=[p[1:3] for p in PT if _p59['g'].contains(Point(p[1:3]))];s=.7
while s<_s59.length-1:
    p=_s59.interpolate(s);s+=_r59.uniform(.95,1.2)
    if _G59.contains(p) and _w59.distance(p)>.2: PT.append(('stone',round(p.x+_r59.uniform(-.12,.12),2),round(p.y+_r59.uniform(-.12,.12),2),round(_r59.uniform(0,6),2),round(_r59.uniform(.42,.55),2)))
_q59=[]
def _put59(kinds,n,gap,cl,sc,inside):
    k=0
    for _ in range(4000):
        if k>=n: break
        b=_G59.bounds;p=Point(_r59.uniform(b[0],b[2]),_r59.uniform(b[1],b[3]))
        if not _G59.buffer(-cl*.6).contains(p) or _w59.distance(p)<cl or _s59.distance(p)<cl or (inside and not _m59.contains(p)) or any(math.dist((p.x,p.y),z[:2])<gap+z[2] for z in _q59): continue
        _q59.append((p.x,p.y,gap*.5));PT.append((_r59.choice(kinds),round(p.x,2),round(p.y,2),round(_r59.uniform(0,6),2),round(_r59.uniform(*sc),2)));k+=1
    return k
print('moss garden m2',round(_m59.area),_put59(('redmaple','tree','jpine','tree'),15,5.2,2.4,(.6,1.0),False),_put59(('rock','menhir','stone'),16,1.6,1.1,(.8,1.3),True),_put59(('fern',),34,1.1,1.0,(.7,1.1),False),_put59(('bench','lantern'),6,3,.7,(1,1),False))
_k59=Point(7498,16770).buffer(75);_c59=unary_union([g for g in _pg(pickle.load(open('/tmp/h/coast9.pkl','rb'))['LAND'].intersection(_k59.buffer(30)),1)]);_sh59=_c59.intersection(_k59);_bd59=_c59.boundary.intersection(_k59);_n59=[]
for _ in range(6000):
    p=Point(_r59.uniform(7470,7530),_r59.uniform(16730,16815))
    if len(_n59)<9 and _sh59.contains(p) and 6<_bd59.distance(p)<13 and all(p.distance(z)>8 for z in _n59) and p.x>7475: _n59.append(p)
for p in _n59:                                   # a nest: a ring of stakes with a rope, a number board
    o=_r59.uniform(0,6);R=[(p.x+1.5*math.cos(o+i*math.pi/3),p.y+1.5*math.sin(o+i*math.pi/3)) for i in range(6)];PT.extend(('woodpost',round(x,2),round(y,2),0,.8) for x,y in R)
_v59=min(_n59,key=lambda p:abs(p.y-16770));_h59=next(p for p in W['pois'] if p['n']=='海龟湾');print('turtle bay',_h59['x'],_h59['y'],'->',round(_v59.x,1),round(_v59.y,1),len(_n59),'nests');_h59['x'],_h59['y']=round(_v59.x+4,1),round(_v59.y,1)
