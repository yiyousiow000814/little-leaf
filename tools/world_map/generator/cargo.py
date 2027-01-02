# cargo ships: routes on open water, clear of the passenger lines and through the high spans only (exec'd in build2.py after polish12)
from skimage.graph import route_through_array as _rta
_isl12=[g for g in getattr(LAND,'geoms',[LAND])]
def _clear_ln(l0):                                       # a line never cuts across an islet or a headland: it swings round, in one bow round islets that lie close together
    from shapely.ops import substring as _ss
    def bad(l): return [u for u in getattr(l.intersection(LAND),'geoms',[l.intersection(LAND)]) if u.length>1 and 60<l.project(u.centroid)<l.length-60]
    best=l0;bl=sum(u.length for u in bad(l0))
    if not bl: return l0
    for m in(45,28,16,9):
        l=l0
        for _ in range(8):
            x=bad(l)
            if not x: break
            c=x[0].centroid;b=LAND.intersection(c.buffer(420)).buffer(m)
            b=next((q for q in getattr(b,'geoms',[b]) if q.contains(c)),None)
            if b is None: break
            y=[u for u in getattr(l.intersection(b),'geoms',[l.intersection(b)]) if u.distance(c)<1]
            if not y: break
            d0,d1=sorted(l.project(Point(q)) for q in(y[0].coords[0],y[0].coords[-1]));R_=LineString(b.exterior.coords);a0,a1=R_.project(l.interpolate(d0)),R_.project(l.interpolate(d1));lo,hi=min(a0,a1),max(a0,a1)
            p=list(_ss(R_,lo,hi).coords);q=(list(_ss(R_,hi,R_.length).coords)+list(_ss(R_,0,lo).coords)[1:])[::-1];p,q=(p,q) if a0<=a1 else (p[::-1],q[::-1])
            w=min((p,q),key=lambda t:LineString(t).intersection(LAND).length*50+LineString(t).length);k=min(60,m*1.3)
            v=list(_ss(l,0,max(0,d0-k)).coords)+w+list(_ss(l,min(l.length,d1+k),l.length).coords);L_=LineString(v)
            if L_.length>l0.length+1500: break
            n=max(4,int(L_.length/12));P=np.array([L_.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]);G=ndi.gaussian_filter1d(P,1.8,axis=0,mode='nearest');G[0],G[-1]=P[0],P[-1];l=LineString(G).simplify(.25)
        z=sum(u.length for u in bad(l))
        if z<bl: best,bl=l,z
        if not z: break
    return best
def _seaway(a,b,cost):
    f=lambda p:(min(cost.shape[0]-1,max(0,int(p[1]/30))),min(cost.shape[1]-1,max(0,int(p[0]/30))))
    p,_=_rta(cost,f(a),f(b),fully_connected=True,geometric=True);c=np.array([(x*30+15,y*30+15) for y,x in p],float)
    g=ndi.gaussian_filter1d(c,4,axis=0,mode='nearest') if len(c)>12 else c;g[0],g[-1]=a,b;return _clear_ln(LineString([tuple(v) for v in g[::4]]+[tuple(b)]).simplify(4))
for _l in lines:
    if _l['k']=='ferry':
        _o=_l['l'];_l['l']=_clear_ln(_o)
        if _l['l'] is not _o: print('ferry swings round land',_l.get('n'),round(_o.length),round(_l['l'].length))
_sd2=Z['sd'][::5,::5];_cc=np.where(_sd2<5,9000.,1+np.clip(150-_sd2,0,150)/9)
_cf=np.where(_sd2<6,4000.,1+np.clip(90-_sd2,0,90)/12)
yy12,xx12=np.mgrid[:_cc.shape[0],:_cc.shape[1]];_gx,_gy=xx12*30+15,yy12*30+15
for r in rails+[r for r in roads if r['c']=='hw']:                # a bridge is a wall, except at the high spans
    u=r['l'].difference(LAND.buffer(4))
    for g in getattr(u,'geoms',[u]):
        if g.is_empty or g.length<50: continue
        _op=[(lambda q_:(q_.x,q_.y))(g.interpolate(g.project(Point(s_[:2])))) for s_ in SHIPWAY if g.distance(Point(s_[:2]))<700]
        for d in np.arange(0,g.length+1,12):
            q=g.interpolate(d)
            if any(math.dist((q.x,q.y),o_)<70 for o_ in _op): continue
            if any(math.dist((q.x,q.y),s[:2])<70 for s in SHIPWAY): continue
            j,i=int(q.y/30),int(q.x/30);_cc[max(0,j-1):j+2,max(0,i-1):i+2]=9000.
for l in lines:                                                   # keep off the passenger lines where there is room
    if l['k']=='ferry':
        for d in np.arange(150,l['l'].length-150,20):
            q=l['l'].interpolate(d);j,i=int(q.y/30),int(q.x/30);b=_cc[max(0,j-3):j+4,max(0,i-3):i+4];b[b<100]+=2.5
def _fl(n,a,b): lines.append(dict(k='ferry',l=_seaway(a,b,_cf),n=n));print('ferry',n,round(lines[-1]['l'].length),'over land',round(lines[-1]['l'].intersection(LAND).length))
_i3=next((l for l in lines if l['k']=='ferry' and l.get('n')=='内海线 灯河港 — 风渡村'),None)
if _i3 is not None: a,b=_i3['l'].coords[0],_i3['l'].coords[-1];lines[:]=[l for l in lines if l is not _i3];_fl('内海线 灯河港 — 海心',a,NODE12['海心码头']);_fl('内海线 海心 — 风渡村',NODE12['海心码头'],b)
_fl('海龟湾线',next(l['l'].coords[-1] for l in lines if l['k']=='ferry' and l.get('n')=='贝壳岛线'),NODE12['海龟湾码头'])
_dk12=dict(CARGO12);_pt12=dict(旧城货港=FREIGHT9['旧城货港'],灯河货港=FREIGHT9['灯河货港'],椰风=PL['热带岛屿'].ferry,星川=PL['星川'].ferry,海边=(6393,11700),**_dk12)
def _sea12(p):                                                    # nearest open water
    j,i=int(p[1]/30),int(p[0]/30);w=_cc[max(0,j-14):j+15,max(0,i-14):i+15]<60;js,is_=np.nonzero(w)
    if not len(js): return p
    k=np.argmin((js-14)**2+(is_-14)**2);return ((max(0,i-14)+is_[k])*30+15,(max(0,j-14)+js[k])*30+15)
FREIGHTLINES=[]
for no,n,a,b,ship,sz,per,load,d,av in (
 ('货1','两岸干线','旧城货港','灯河货港','cargoship',1.,'每天两班','去：面粉、玻璃、陶器、家具　回：机器、电器、纸、茶','最大的船。只有三座桥的桥洞过得去，过桥前要等信号塔的绿灯。',None),
 ('货2','热带果蔬船','椰风','旧城货港','reefer',1.,'每两天一班','去：米、药、书　回：椰子、可可、香蕉','整艘船都是冰箱。船员上岸第一件事是找热汤。',None),
 ('货3','北海鱼船','北角渔港','海边','reefer',.85,'每晚一班','去：鱼罐头、鲜鱼　回：盐、渔网、柴油','半夜出发，赶早市。冬天海雾大，要鸣笛。',None),
 ('货4','红石船','东望港','灯河货港','bulker',.95,'每周三班','去：红石、陶土　回：煤、钢材','船很慢，慢到海鸥会站在上面睡一觉。',None),
 ('货5','半岛沿岸船','旧城货港','南灯村','coaster',1.1,'每天一班','去：报纸、灯油、米　回：橄榄油、软木、无花果','停长滩、青榄和南灯。船长顺便送信。',None),
 ('货6','内海驳船','灯河货港','星川','barge',1.,'每两小时一班','去：砖、米、啤酒　回：旧报纸、空瓶','内海没有浪，驳船排成一串，像火车。',None),
 ('货7','竹排线','竹里村','灯河货港','logbarge',1.,'每周两班','去：竹子、木材　回：钉子、绳子','跟着潮水走，所以时刻表每天晚五十分钟。',None),
 ('货8','群岛杂货船','椰风','椰影岛','coaster',.8,'每天一班','去：面包、砖、自行车　回：椰干、贝壳扣子','岛上的人听马达声就知道自己的东西到了没有。',None),
 ('货9','垃圾船','椰风','海边','barge',.8,'每周两班','去：压好的垃圾　回：空箱子','热带群岛的垃圾坐船到海边小镇，再换车送去总收集站。没有人和它抢航道。',None),
 ('货10','西岸小货船','海边','石滩','lighter',1.1,'每周四班','去：麦子、砖瓦　回：石花冻、海藻','停西湾和石滩，浪大就改天。',None)):
    A,B=_pt12.get(a),_pt12.get(b)
    if A is None or B is None: print('cargo port?',a,b);continue
    l=_seaway(_sea12(A),_sea12(B),_cc);l=LineString([A]+list(l.coords)+[B]) if l.length else l;l=_clear_ln(l);lines.append(dict(k='cargo',l=l,n=n))
    FREIGHTLINES.append(dict(编号=no,名字=n,从=a,到=b,船=ship,班次=per,货物=load,说明=d,公里=round(l.length/1000,1),穿过=[s[4] for s in SHIPWAY if l.distance(Point(s[:2]))<130],线=[[round(x),round(y)] for x,y in l.coords]))
    for f in((.36,.74) if l.length>7000 else (.52,)):              # ships under way, on their route
        p,q=l.interpolate(f,normalized=True),l.interpolate(f+.004,normalized=True);pts.append((ship,p.x,p.y,math.atan2(q.y-p.y,q.x-p.x),sz))
    print('cargo',no,n,round(l.length),'land',round(l.intersection(LAND).length),FREIGHTLINES[-1]['穿过'])
json.dump({'说明':'货轮只走货运航线。大船的水面以上高度是 24 米，海上铁路桥在三处留了 28 米净空，只能从那里穿过。','航线':FREIGHTLINES},open('/tmp/h/cargo.json','w'),ensure_ascii=False,indent=1)
