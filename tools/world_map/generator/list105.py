# the big wheel of 星川 stands upright beside its boarding house; the spring with three jets gets its water
n=[]
for p in PT:
    if p[0]=='ferris' and Point(p[1],p[2]).distance(Point(24950,10490))<3: p=('ferris',24944,10480.4,0,1.3)
    elif p[0]=='ferris': p=(p[0],p[1],p[2],0,p[4])
    elif p[0]=='st_hot' and Point(p[1],p[2]).distance(Point(24930,10478))<3: p=(p[0],p[1],10497.5,*p[3:])
    n.append(p)
PT[:]=n
PT.append(('trispring',25653,6486,0,1.15))
for a in range(3): t=-0.52+a*2.0944;PT.append(('bench',round(25653+6.6*math.cos(t),1),round(6486+6.6*math.sin(t),1),round(t+1.5708,2),1))
for p in W['pois']:
    if p['n']=='海边的摩天轮': p['x'],p['y']=24944,10480
    if p['n']=='三愿泉': p['x'],p['y']=25653,6486
_c5={}
for q in((20472,11160),(1161,11498),(12856,13053)):
    from collections import Counter as _C5
    print(q,_C5(p[0] for p in PT if Point(p[1],p[2]).distance(Point(q))<140))
# the drivers' hut stood on the test track
_tk=[a['g'] for a in AR if a['k']=='testtrack' and a['g'].distance(Point(11988,6425))<12][0]
for b in BL:
    if b.get('n')=='试车员小屋':
        for d in range(0,30):
            q=translate(b['g'],d*.7,d*.7) if 'translate' in globals() else __import__('shapely.affinity',fromlist=['x']).translate(b['g'],d*.7,d*.7)
            if q.distance(_tk)>1.6 and not q.intersects(Polygon(_tk.exterior).difference(Polygon(_tk.exterior))): break
        p=b['parts'][0];b['parts'][0]=(p[0]+d*.7,p[1]+d*.7,*p[2:]);b['g']=q;print('hut moved',round(d*.99,1),'gap',round(q.distance(_tk),1),'in the middle',Polygon(_tk.exterior).contains(q))
# the mown rings of the flower slope cross the brook on stepping stones
_mw=[a for a in AR if a['k']=='mown' and a['g'].distance(Point(9020,5790))<120];_br=[l['l'] for l in LN if l['k']=='brook' and l['l'].distance(Point(9012,5790))<30];_wt=[a['g'] for a in AR if a['k']=='water' and a['g'].distance(Point(9012,5790))<30]
for a in _mw:
    for l in _br:
        x=a['g'].buffer(.2).intersection(l)
        for u in getattr(x,'geoms',[x]):
            if u.geom_type!='LineString' or u.length<1: continue
            c=u.interpolate(.5,normalized=True);W_=next((w for w in _wt if w.contains(c)),None)
            band=a['g'].buffer(1.2).buffer(-1.2).intersection(c.buffer(9));e=band.minimum_rotated_rectangle.exterior.coords;i=max(range(2),key=lambda j:Point(e[j]).distance(Point(e[j+1])));dx,dy=e[i+1][0]-e[i][0],e[i+1][1]-e[i][1];k=math.hypot(dx,dy);dx,dy=dx/k,dy/k
            L=LineString([(c.x-dx*8,c.y-dy*8),(c.x+dx*8,c.y+dy*8)]);z=L.intersection(W_) if W_ is not None else L.intersection(c.buffer(2.6))
            z=max(getattr(z,'geoms',[z]),key=lambda q:q.length);A,B=Point(z.coords[0]),Point(z.coords[-1]);z=LineString([(A.x-dx*.6,A.y-dy*.6),(B.x+dx*.6,B.y+dy*.6)])
            RD.append(dict(c='path',w=1.8,l=z,n=None,br=[z],bt=[1],tn=[],ov=[],oa=[],un=[]));print('stones',round(c.x),round(c.y),round(z.length,1))
# driving school: the short road joins the ring, the hill for starting lies under it; no railway crossing without a railway
from shapely.affinity import translate as _t5,scale as _s5
for a in AR:
    if a['k']=='testtrack' and a['g'].distance(Point(8200,8204))<3:
        s=LineString([(8194,8206.4),(8181.5,8212.5)]).buffer(2.6,cap_style=2);a['g']=_u4([a['g'],s]).buffer(1.2).buffer(-1.2) if '_u4' in globals() else __import__('shapely.ops',fromlist=['x']).unary_union([a['g'],s]).buffer(1.2).buffer(-1.2);print('ring',a['g'].geom_type,len(a['g'].interiors))
    if a['k']=='knoll9' and a['g'].distance(Point(8190,8197))<3: a['g']=_t5(a['g'],9,6);a['pri']=2.1
for l in W['labels']:
    if l['t']=='起步坡': l['x'],l['y']=8201,8213.5
    if l['t']=='平交道' and abs(l['x']-8209)<3: l['t']='路口';l['x'],l['y']=8216,8199
# 樱花小学: the running track lay under the pool and the gym
_c=None
for a in AR:
    if a['k']=='run' and a['g'].distance(Point(20991,12768))<25:
        c=a['g'].centroid;_c=(c.x+25*.857,c.y-25*.515)
if _c:
    f=.84;mv=lambda x,y:(_c[0]+(x-_c[0])*f,_c[1]+(y-_c[1])*f)
    for a in AR:
        if (a['k'] in('run','sandlot')) and a.get('pri')==3 and a['g'].distance(Point(20991,12768))<20 and a['g'].area<1400: a['g']=_s5(a['g'],f,f,origin=_c);print(a['k'],[round(a['g'].distance(b['g']),1) for b in AR if b['k'] in('pool','step') and b['g'].distance(a['g'])<20][:3])
    PT[:]=[(p[0],*mv(p[1],p[2]),*p[3:]) if p[0]=='goal' and Point(p[1],p[2]).distance(Point(20991,12768))<25 else p for p in PT]
print([(p[0],round(p[1]),round(p[2]),p[4]) for p in PT if Point(p[1],p[2]).distance(Point(10131,10169))<8])
print([(l['k'],round(l['l'].length)) for l in LN if l['l'].distance(Point(20991,12768))<14],[(a['k'],a.get('t')) for a in AR if a.get('g') is not None and a['g'].area<500 and a['g'].distance(Point(10131,10169))<4])
# two more school tracks that ran under the wings of the school house: they lie between the wings now
def _trk(cx,cy,name):
    b=max((b for b in BL if b.get('n')==name),key=lambda b:b['g'].area)['g'].buffer(1.8);g=next(a for a in AR if a['k']=='run' and a['g'].distance(Point(cx,cy))<30);h=Polygon(g['g'].convex_hull)
    grp=[a for a in AR if a.get('g') is not None and a['k'] in('run','turf') and h.buffer(.5).contains(a['g'].centroid)];x0,y0,x1,y1=h.bounds;best=None
    for f in [1-.01*i for i in range(45)]:
        for t in range(0,21):
            o=y0+(y1-y0)*t/20;q=_s5(h,1,f,origin=(0,o))
            if not q.intersects(b): best=(f,o);break
        if best: break
    f,o=best
    for a in grp: a['g']=_s5(a['g'],1,f,origin=(0,o))
    PT[:]=[(p[0],p[1],o+(p[2]-o)*f,*p[3:]) if p[0]=='goal' and h.contains(Point(p[1],p[2])) else p for p in PT]
    for l in W['labels']:
        if l['t'] in('跑道','操场','球场') and h.contains(Point(l['x'],l['y'])): l['y']=o+(l['y']-o)*f
    print('track',name,'scaled',round(f,2),[a['k'] for a in grp])
_trk(25185,6715,'枫林中学');_trk(25650,11015,'星川学园')
PT[:]=[('well',10124.5,10178,*p[3:]) if p[0]=='well' and Point(p[1],p[2]).distance(Point(10128,10174))<2 else p for p in PT]
