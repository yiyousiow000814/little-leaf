# brooks that a smoothing made worse go back to their old edge there
import pickle as _pk
_o=_pk.load(open('/tmp/bt/w177.pkl','rb'));_wa=[a for a in AR if a['k']=='water'];_oa=[a['g'].buffer(0) for a in _o['areas'] if a['k']=='water'];_wt=STRtree([a['g'] for a in _wa]);_ot=STRtree(_oa);_o=None
for x,y in((10007,7489),(9591,11070),(1891,2454),(6048,3300),(6147,5628)):
    z=Point(x,y).buffer(70);nw=[_wa[int(j)] for j in _wt.query(z,predicate='intersects')];N_=unary_union([a['g'].buffer(0) for a in nw]).intersection(z);O_=unary_union([_oa[int(j)] for j in _ot.query(z,predicate='intersects')]).intersection(z)
    pc=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>.01 and q.distance(Point(x,y))<16]
    ad,rm=pc(O_.difference(N_)),pc(N_.difference(O_));A_,R_=unary_union(ad).buffer(.02),unary_union(rm);b=min((a for a in nw if a.get('brook') or 1),key=lambda a:(a['g'].distance(Point(x,y)),a['g'].area));own=max(nw,key=lambda a:a['g'].boundary.intersection(A_.buffer(.1)).length) if ad else b
    for a in nw:
        if rm and a['g'].intersects(R_): a['g']=a['g'].buffer(0).difference(R_.buffer(.01))
    if ad: own['g']=unary_union([own['g'].buffer(0),A_])
    for a in nw:
        g=a['g'].buffer(.04).buffer(-.04)
        if g.geom_type=='MultiPolygon': g=max(g.geoms,key=lambda u:u.area) if max(u.area for u in g.geoms)>.99*g.area else g
        a['g']=g
    print('brook back',x,y,round(sum(q.area for q in ad),1),round(sum(q.area for q in rm),1),[a['g'].geom_type for a in nw])
# nothing loose stands on a drive or against a car; hedges, fences and walls open at a drive; six places that do not work go away
from shapely import affinity as _af
from shapely.geometry import box as _bx
_dv=[a for a in AR if a['k'][:2]=='dv'];_iscar=lambda k:k in('car','car2','van','taxi') or k[:4]=='car_'
def _rm(x,y,r=9,car=True,path=False):
    gg=[a for a in AR if a['k'][:2]=='dv' and a['g'].distance(Point(x,y))<1.5];n=0
    U=unary_union([a['g'] for a in gg]);AR[:]=[a for a in AR if all(a is not b for b in gg)]
    if path and gg: S['f'].append(U.buffer(.05))
    PT[:]=[t for t in PT if not(_iscar(t[0]) and Point(t[1:3]).distance(U if gg else Point(x,y))<1.6)];print(' place gone',x,y,[a['k'] for a in gg])
_rm(13991,7871);_rm(13725,6494);_rm(5857,15909);_rm(8574,15695,path=True)
_dv=[a for a in AR if a['k'][:2]=='dv'];_dt=STRtree([a['g'] for a in _dv]);_cars=[_af.translate(_af.rotate(_bx(-2.35,-1.05,2.35,1.05),t[3],origin=(0,0),use_radians=True),t[1],t[2]) for t in PT if _iscar(t[0])];_ct=STRtree(_cars)
for i,t in enumerate(PT):
    if abs(t[1]-5861)<4 and abs(t[2]-5573)<3 and (_iscar(t[0]) or t[0]=='cport_v'): PT[i]=(t[0],t[1]-.28,t[2]+.85,*t[3:])
RAD={'hedge':2,'handcart':1.4,'barrow':1.3,'hay':.8,'hen':.3,'crate':.5,'tiller':1,'watertank':1.6,'well':1.5,'basket':.4,'cart':2.1,'barrel':.45,'woodpile':1,'pottedtree':.5,'pot':.3,'bench':.8,'bush':.9,'shrub':.7,'laundry':1.6,'ladder':.8,'umbrella':1,'table':.8,'taps':.8,'tuft':.2,'stone':.4,'rock':.5}
_k=[];_go={}
for t in PT:
    r=RAD.get(t[0])
    if r and (len(_ct.query(Point(t[1:3]).buffer(r*(t[4] or 1) if len(t)>4 else r),predicate='intersects')) or len(_dt.query(Point(t[1:3]).buffer(r*.6),predicate='intersects'))): _go.setdefault(t[0],[]).append((round(t[1]),round(t[2])));continue
    _k.append(t)
PT[:]=_k;print('off the drives',{k:len(v) for k,v in _go.items()},[v[0] for v in _go.values()])
_n=[];_o=[]
for l in LN:
    if l['k'] in('hedge','fence','lowwall','whitewall','mudwall','stonewall','adobewall','rope','moorl'):
        h=[_dv[int(j)]['g'] for j in _dt.query(l['l'],predicate='intersects')]
        h=[g for g in h if l['l'].intersection(g.buffer(-.25)).length>1.2]
        if h:
            c=l['l'].difference(unary_union(h).buffer(.35,cap_style=2,join_style=2));_o.append((round(h[0].centroid.x),round(h[0].centroid.y),l['k']))
            _n+=[{**l,'l':q} for q in getattr(c,'geoms',[c]) if q.geom_type=='LineString' and q.length>.6];continue
    _n.append(l)
LN[:]=_n;print('fences opened',len(_o),_o[:50])
_wu=[a['g'] for a in AR if a['k']=='water']+[a['g'] for a in AR if a['k'] in('lake','pond')];_wT=STRtree(_wu);_c=0
for a in _dv:
    h=[_wu[int(j)] for j in _wT.query(a['g'].buffer(.5),predicate='intersects')]
    if h:
        g=a['g'].difference(unary_union(h).buffer(.9));g=max(getattr(g,'geoms',[g]),key=lambda u:u.area);
        if g.area<a['g'].area-.05: a['g']=g;_c+=1
print('kept from the water',_c)
