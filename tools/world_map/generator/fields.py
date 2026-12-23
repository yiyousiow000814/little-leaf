CROP_K=('wheat','veg','green','flower','orch','fallow','terr1','terr2','terr3','paddy','paddyw','paddyg','pasture')
# farmland: every district is one even grid of blocks with farm tracks between them, long strips inside and a ditch down the middle
from skimage import measure as _ms
# (x, y, rx, ry, crops): only round the farming villages, each with its own crop
farm=[(812,1012,140,84,'wheat'),(640,955,94,68,'wheat'),(1218,712,98,54,'veg'),(728,722,60,45,'orch'),(852,545,72,50,'orch'),(478,1185,54,38,'veg'),(985,872,42,20,'veg'),(1270,1303,44,14,'veg')]
CROP=dict(wheat=[('wheat',)*4+('green',),('wheat','fallow','wheat','green','wheat')],veg=[('veg','green','veg','flower','green'),('green','veg','wheat','green')],paddy=[('paddy',)*4,('paddy',)*3+('green',)],orch=[('orch','orch','orch','veg'),('orch','green','orch')])
fg=rng_(9);_TW=unary_union([b['g'].buffer(24) for b in blds if b.get('town')]+[r['l'].buffer(r['w']/2+7) for r in roads if r.get('town') and r['c'] in('main','street')]).buffer(14).buffer(-20).simplify(4);_Lin=prep(LAND.buffer(-55));_no=prep(unary_union([p.hull.buffer(30) for p in PL.values()]+[_TW]))
_ways=[r for r in roads if r['c']!='trail' and r['c']!='ghost'];_bb=[b['g'] for b in blds];_bt=STRtree(_bb)
HU=[unary_union([b['g'] for b in blds if math.dist(b['parts'][0][:2],c)<280]).buffer(40).buffer(-28).simplify(6) for c in hc.values()]+[unary_union([b['g'] for b in blds if math.dist(b['parts'][0][:2],c)<45]).minimum_rotated_rectangle.buffer(9,join_style=2) for c in tr_]
HU+=[b['g'].buffer(11,join_style=2) for b in blds if not b.get('town')]
_ob=HU+[p.hull.buffer(24) for p in PL.values()]+[_TW]+[r['l'].buffer(r['w']/2+3.2) for r in roads if r['c']!='ghost']+[r['l'].buffer(8) for r in rails]+[a['g'].buffer(3) for a in areas if a['k'] not in('urban',)]+[g.buffer(1) for g in RES]+[g.buffer(15) for g in getattr(WATER,'geoms',[WATER])]
_ot_=STRtree(_ob);_done=Occ(300);tracks=[];nk=nb_=nt=0;BLK=[];_LL=LAND.buffer(-50);bases=[]
def _okp(x,y): 
    j,i=min(H.shape[0]-1,max(0,int(y/6))),min(H.shape[1]-1,max(0,int(x/6)));return _Lin.contains(Point(x,y)) and Z['des'][j,i]<.25 and Z['elf'][j,i]<.30 and hz(x,y)<330
def _polys(g): return [u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and not u.is_empty]
def _crop(k,g,a,**kw):
    global nk
    for u in _polys(g):
        for v in _polys(u.buffer(-4).buffer(4,join_style=2)):
            if v.area>520: area(k,v.simplify(.4),a=a,fd=1,**kw);nk+=1
def _terr(g,a,crop):               # steps along the contour lines
    x0,y0,x1,y1=[int(v) for v in g.bounds];S=5;X,Y=np.meshgrid(np.arange(x0-10,x1+15,S),np.arange(y0-10,y1+15,S));h=ndi.map_coordinates(ndi.gaussian_filter(H,2.2) if 0 else _Hs2,[Y/6-.5,X/6-.5],order=1);lo,hi=np.percentile(h,[1,99]);dz=max(1.6,(hi-lo)/max(6,min(34,(hi-lo)/max(1.6,23*float(np.mean(np.hypot(*np.gradient(h,S))))))));i=0
    for z in np.arange(math.floor(lo/dz)*dz,hi+dz,dz):
        f=np.minimum(h-z,z+dz-h);f=np.pad(f,1,constant_values=-9);ps=[Polygon([(x0-10+(c-1)*S,y0-10+(r-1)*S) for r,c in q]) for q in _ms.find_contours(f,0) if len(q)>6];i+=1
        for p in ps: _crop(['terr1','terr2','terr1','terr3'][(i+crop)%4],p.buffer(0).buffer(-1.3).intersection(g),a)
from shapely.ops import voronoi_diagram
IRQ=[];_ot_=STRtree(_ob);_rl=[r['l'] for r in _ways];exec(open('/tmp/h/zones.py').read());ZN9=ZN;exec(open('/tmp/h/farms.py').read())
print('fields',_F9,'farms',len(FARM9),'ha',round(sum(a['g'].area for a in areas if a.get('fd'))/1e4))
exec(open('/tmp/h/irrig.py').read())
for h_,t_,n_ in IRQ: supply(h_,t_,n_+'菜地')
rice('渡口村',10440,9010,520,300,seed=5)
rice('樱花岛',*SK(11600,12850),520,260,seed=7)
rice('枫林城',25500,6350,560,330,seed=12)
rice('枫林城',24060,7010,420,240,seed=15,shrub='bamboo_t')
rice('麦笛村',27200,9080,520,300,seed=18)
exec(open('/tmp/h/senmai.py').read())
rice('竹里村',22420,14420,300,190,seed=22,shrub='bamboo_t')
rice('椰风村',14925+TX,11010+TY,330,250,seed=9,shrub='palm')
_cu=[g for g in _cut if g is not None];_cq=STRtree(_cu)
for a in areas:                              # nothing grows in a channel
    if a['k'] in CROP_K:
        h=[_cu[i] for i in _cq.query(a['g']) if _cu[i].intersects(a['g'])]
        if h: g=a['g'].difference(unary_union(h));g=[u for u in _polys(g) if u.area>150];a['g']=unary_union(g) if g else Polygon()
areas[:]=[a for a in areas if not a['g'].is_empty];RES+=_cu
for l_ in [l for l in lines if l['k'] in('canal','drain')]:   # bridges where a road crosses
    for r in roads:
        if r['c'] in('trail','ghost','track','path'): continue
        x=r['l'].intersection(l_['l'].buffer(2.6))
        for u in getattr(x,'geoms',[x]):
            if u.geom_type=='LineString' and u.length>2: r['br']=list(r.get('br') or [])+[u]
print('channels km',{k:round(sum(l['l'].length for l in lines if l['k']==k)/1000,1) for k in('canal','drain','ditch','notch')},round(time.time()-t0))
