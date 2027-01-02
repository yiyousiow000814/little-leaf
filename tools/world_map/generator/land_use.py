# what fills the country between the farms: hedged pastures, marsh pools, boardwalks, wild herds (exec'd after fields.py)
from shapely.ops import voronoi_diagram,linemerge as _lm9
exec(open('/tmp/h/zones.py').read());_zr=rng_(303)
_zo=[b['g'].buffer(12) for b in blds]+[r['l'].buffer(r['w']/2+4) for r in roads if r['c']!='ghost']+[r['l'].buffer(9) for r in rails]+[a['g'].buffer(4) for a in areas if a['k']!='urban']+[p.hull.buffer(30) for p in PL.values()]+[_TW]+_cu+RICE+[g.buffer(16) for g in getattr(WATER,'geoms',[WATER])];_zt=STRtree(_zo)
def _free(g): c=[_zo[i] for i in _zt.query(g) if _zo[i].intersects(g)];return g.difference(unary_union(c)) if c else g
def _zp(z,m=1.): _,x,y,rx,ry=z;return Polygon([(x*9+rx*9*m*(1+.12*math.sin(3*t+x)+.08*math.sin(5*t+y))*math.cos(t),y*9+ry*9*m*(1+.12*math.sin(2*t+y)+.08*math.sin(4*t+x))*math.sin(t)) for t in np.linspace(0,6.283,70)[:-1]])
new_=[];np_=0
for zi,z in enumerate(ZN):
    if z[0]=='marsh':                       # winding pools and channels between the reeds
        A=_zp(z,.9);k=0;ps=[];x0,y0,x1,y1=A.bounds
        for _ in range(900):
            if k>=int(A.area/26000): break
            q=(_zr.uniform(x0,x1),_zr.uniform(y0,y1));r=_zr.uniform(14,46);t0_=_zr.uniform(0,3)
            if not A.contains(Point(q)) or slp(*q)>.12 or any(math.dist(q,p[:2])<r+p[2]+12 for p in ps): continue
            g=affinity.translate(ell(0,0,r*_zr.uniform(1,1.9),r*.7,16,t0_,.24,_zr.randrange(999)),*q)
            if _free(g).area<g.area*.995 or not LAND.buffer(-30).contains(g): continue
            area('water',g);ps.append((*q,r*1.5));k+=1;[pt('duck',q[0]+_zr.uniform(-r*.5,r*.5),q[1]+_zr.uniform(-r*.3,r*.3),_zr.uniform(0,6),1) for _ in range(_zr.randint(0,5))]
        if len(ps)>5:                       # a boardwalk from pool to pool with a hide at the end
            c=min(ps,key=lambda p:min(r['l'].distance(Point(p[:2])) for r in roads if r['c'] in('hw','rural','lane','street','trail','track')));w=[c]
            while len(w)<6:
                n_=[p for p in ps if p not in w and 40<math.dist(p[:2],w[-1][:2])<330]
                if not n_: break
                w.append(min(n_,key=lambda p:math.dist(p[:2],w[-1][:2])))
            l=LineString(smooth([(p[0]+p[2]*.75,p[1]+p[2]*.62) for p in w],7)) if len(w)>2 else None
            if l is not None and LAND.contains(l) and not any(b['g'].intersects(l) for b in blds): area('deck',l.buffer(1.1,cap_style=2));roads.append(dict(c='path',n='芦苇栈道',l=l,w=1.4,isl=2,br=[],tn=[]));yardroad(*l.coords[0],1200);e=l.coords[-1];bld([(e[0]+4,e[1]+2,6,5,.3,'thatch','#a57c55')],'cabin')['use']='看鸟的小屋'
        print('marsh',z[1:3],k)
exec(open('/tmp/h/ranch.py').read())
_zc=STRtree(_zo+[a['g'].buffer(2) for a in areas if a['k'] in('pasture','water')]);_zg=_zc.geometries
def _ok1(x,y,r): g=Point(x,y).buffer(r);return LP.contains(g) and not any(_zg[i].intersects(g) for i in _zc.query(g))
HERD=dict(gold=('horse',9,24),heath=('sheep',8,16),maple=('deer',7,14),birch=('deer',6,12),marsh=('egret',12,40),bloom=('deer',3,10))
for z in ZN:                                # wild and roaming animals, bee-hives on the heath, flowering trees on the meadows
    if z[0] not in HERD: continue
    kd,n_,s_=HERD[z[0]];A=_zp(z,.9);x0,y0,x1,y1=A.bounds
    for _ in range(max(2,int(A.area/420000))):
        for _t in range(30):
            q=(_zr.uniform(x0,x1),_zr.uniform(y0,y1))
            if A.contains(Point(q)) and _ok1(*q,30): break
        else: continue
        for _k in range(n_):
            a=(q[0]+_zr.gauss(0,s_),q[1]+_zr.gauss(0,s_*.7))
            if _ok1(*a,3): pt(kd,*a,_zr.uniform(0,6),1)
        if z[0]=='heath': 
            for i in range(6): 
                a=(q[0]+60+i*3.4,q[1]+8)
                if _ok1(*a,3): pt('hive',*a,0,1)
print('pastures',sum(a['k']=='pasture' for a in areas),round(sum(a['g'].area for a in areas if a['k']=='pasture')/1e6,2),'km2; farm',round(sum(a['g'].area for a in areas if a['k']=='farm')/1e6,2),'km2',round(time.time()-t0))
for t_,x_,y_ in(('芦苇滩',478,1052),('石楠坡',1260,1056),('紫潮坡',1390,1002),('红叶林',742,455),('野花坡',1015,640),('白桦林',560,1022),('竹海',21980/9,14560/9)): labels.append(dict(t=t_,x=x_*9,y=y_*9,c='land',rot=0,z=30))
