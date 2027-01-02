# 整平：每一家的院子定成一到三个平台，每个平台是一个顺的面（最多斜 1.5%，沿街窄条跟着街）
import sys,json,math
sys.argv=['x',sys.argv[1]] if len(sys.argv)>1 else ['x','麦丘村']
exec(open('/tmp/lv/count.py').read().split('def measure')[0])
if not hasattr(sh,'_ua0'):
    sh._ua0=sh.union_all
    def _ua(g,*a,**k):
        try:return sh._ua0(g,*a,**k)
        except sh.errors.GEOSException:
            g=[sh.make_valid(q).buffer(0) for q in np.ravel(np.asarray(g,object)) if q is not None]
            for e in(0,.001,.002,.005):
                try:return sh._ua0([q.buffer(e) for q in g] if e else g,grid_size=.001)
                except sh.errors.GEOSException:pass
            raise
    sh.union_all=_ua
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from shapely.geometry import Polygon,Point,LineString,box
U=np.array;B0=topo._bed.copy();SM=gaussian_filter(B0,2.2)
x0,y0,x1,y1=topo.bounds
N=lambda x,y:topo._sample(SM,np.asarray(x,float),np.asarray(y,float))
SUR=lambda x,y:topo._sample(topo._surface,np.asarray(x,float),np.asarray(y,float))
SMALL={'shed','greenhouse','coop','kiosk'}
HP={};HG={}
for p,g in R('房子'):
    if p['id'] in H:HP[p['id']]=p;HG[p['id']]=g
small=lambda i:HP[i].get('kind') in SMALL and HG[i].area<30
main=[i for i in HP if not small(i) and HP[i].get('kind') not in('footbridge','windmill','silo','canopy')]
FLOAT=[]
for i in list(main):
    c_=sh.get_coordinates(HG[i].convex_hull);
    if HP[i].get('kind') in('tree_house','pdeck') or H[i]-float(N(*c_.T).max())>3.:FLOAT.append(i);main.remove(i)
mt=sh.STRtree([HG[i] for i in main] or [Point()])
def _rd(f):
    p=D/('地图/'+f+'.geojson');return [shape(q['geometry']) for q in json.load(open(p))['features']] if p.exists() else []
WET=[g for p,g in R('地块') if p['kind'] in('water','reef','pier')]+[g.buffer(0) for g in _rd('水面') if 'Poly' in g.geom_type]+[g.buffer(1.9,cap_style='flat') for g in _rd('铁路') if 'Line' in g.geom_type]+[g.buffer(1.2) for p,g in R('线状物') if p['kind'] in('brook','canal','rill')]
WET=sh.union_all([g for g in WET if not g.is_empty]) if WET else Point()
yards=[g for p,g in R('地块') if p['kind'] in YARD]
_pf=C/f'共用/停车的地方/停车平台/{name}.json';bays=json.load(open(_pf))['平台'] if _pf.exists() else []
BP=[(sh.Polygon(b['平台']).buffer(0),b) for b in bays];bayu=sh.union_all([g for g,_ in BP]+[sh.Polygon(b['斜坡']).buffer(0) for _,b in BP if b.get('斜坡')])
def tiles(g,mx=90):      # 把大多边形切成小块，查远近才快
    o=[];st=[q for q in sh.get_parts(g) if q.geom_type=='Polygon']
    while st:
        q=st.pop()
        if sh.get_num_coordinates(q)<=mx:o.append(q);continue
        a,b,c,d=q.bounds;h=[box(a,b,(a+c)/2,d),box((a+c)/2,b,c,d)] if c-a>d-b else [box(a,b,c,(b+d)/2),box(a,(b+d)/2,c,d)]
        if max(c-a,d-b)<2:o.append(q);continue
        for k in h:st+=[t for t in sh.get_parts(sh.intersection(q,k)) if t.geom_type=='Polygon' and not t.is_empty]
    return o
_ptt=sh.STRtree(tiles(pav)) if not pav.is_empty else sh.STRtree([])
npv=lambda g:_ptt.geometries[_ptt.nearest(g)]       # 离得最近的那一小块路面
# 车道横着摆、车转不进去的，照大门的方向重新摆：门里 1.7 米给门扇，后面 4.6 米停车；院子跟街差不多高的，车位跟院子做成一样平
YU_=sh.union_all([g.buffer(.02) for g in yards]);_hs=sh.union_all(list(HG.values()));REB=[];BAD=[]
def redo():
    _ht=sh.STRtree([HG[i] for i in main]);_yp=[q for q in sh.get_parts(YU_) if q.geom_type=='Polygon'];_yt=sh.STRtree(_yp);_hh=sh.STRtree(list(HG.values()))
    for p_,g_ in R('小物件'):
        if not p_['kind'].startswith('cgate'):continue
        c=U(g_.coords[0]);k=[j for j,(g,b) in enumerate(BP) if g.distance(Point(c))<4.5 and b.get('几辆',1)==1 and '家' not in b]
        if not k:continue
        j=min(k,key=lambda j:BP[j][0].distance(Point(c)));g,b=BP[j]
        if _gwl is None:continue
        # 门的方向：两边围墙头连成的线
        e=_ge[_gk2.query_ball_point(c,3.3)];best=None
        for m in range(len(e)):
            for n in range(m):
                v=e[m]-e[n];L=np.hypot(*v)
                if 2.2<L<4.6 and abs((e[m]+e[n]-2*c)@v)/L<1.2 and abs((c-e[n])@U([-v[1],v[0]]))/L<.6:best=min(best or (9,),(abs(L-3.3),tuple((e[m]+e[n])/2),tuple(v/L),L),key=lambda t:t[0])
        if best is None:continue
        _,mid,u,L=best;mid,u=U(mid),U(u);n=U([-u[1],u[0]]);n=n if (U(g.centroid.coords[0])-mid)@n>0 else -n
        h=main[int(_ht.nearest(g))];zy=H[h]-.15
        if h in KEEP:continue
        r=sh.get_coordinates(sh.minimum_rotated_rectangle(g));d1,d2=r[1]-r[0],r[2]-r[1];lo=d1 if np.hypot(*d1)>np.hypot(*d2) else d2;al=abs(lo@n)/np.hypot(*lo)
        w=min(1.7,L/2+.02);rect=lambda a,z,w=w,s=0.:sh.Polygon([mid+u*(s+w)+n*a,mid+u*(s-w)+n*a,mid+u*(s-w)+n*z,mid+u*(s+w)+n*z])
        np_=sh.get_coordinates(sh.shortest_line(Point(mid),npv(Point(mid))))[1];zs=float(SUR([np_[0]],[np_[1]])[0]);flat=-.30<zy-zs<.22
        if al>.85:
            if flat:b=dict(b);b.update(家=h,跟院子一样平=True,街高=round(zs,2),高=zy);BP[j]=(g,b);REB.append(j)
            continue
        _bx=Point(mid).buffer(12);A_=sh.union_all([_yp[k].intersection(_bx) for k in _yt.query(_bx,'intersects')]+[g.buffer(.3)]+([sh.Polygon(b['斜坡']).buffer(.3)] if b.get('斜坡') else []))
        okr=lambda q:q.difference(A_).area<.7 and not len(_hh.query(q,'dwithin',.12))
        cand=next(((D_,w_,s_) for D_ in(6.3,6.0,5.7,5.4) for w_,s_ in((w,0),(1.5,0),(1.5,.25),(1.5,-.25),(1.4,.35),(1.4,-.35)) if okr(rect(1.7,D_,w_,s_))),None)
        if cand is None:BAD.append((h,[round(float(v),1) for v in mid]));continue
        D_,w,s_=cand;rect0=rect;rect=lambda a,z,w=w,s_=s_:rect0(a,z,w,s_)
        q=rect(1.7,D_);b=dict(b);zf=zy if flat else min(max(zy,zs-.17),zs+.17);sg=0 if flat else .02*np.sign(zy-zf);ctr=mid+n*(1.7+D_)/2
        b.update(平台=[[round(float(v),2) for v in t] for t in sh.get_coordinates(q)[:-1]],中心=[round(float(v),2) for v in ctr],高=round(float(zf+sg*(D_-1.7)/2),2),斜向东=round(float(n[0]*sg),4),斜向南=round(float(n[1]*sg),4),街高=round(zs,2),斜坡=[[round(float(v),2) for v in t] for t in sh.get_coordinates(rect0(0,1.7))[:-1]],家=h,跟院子一样平=bool(flat),车头离门=1.7,深=D_)
        BP[j]=(q,b);REB.append(j)
KEEP={11082}
_ge=[];
for p,g in R('线状物'):
    if p['kind'] in('fence','hedge','lowwall','whitewall','mudwall','wall','stonewall','adobewall','wall2'):
        for l in sh.get_parts(g):c_=sh.get_coordinates(l);_ge+=list(c_)
_ge=U(_ge) if _ge else np.zeros((1,2));_gk2=cKDTree(_ge);_gwl=1
redo();print('重新摆的车道',len(REB),'其中跟院子一样平',sum(BP[j][1]['跟院子一样平'] for j in REB),'还摆不下',BAD)
# 连在一起的车位（停车场）：整片一块平面，不一格一个高低
LOT=[];INLOT=[]
_pk=[g for p,g in R('地块') if p['kind'] in('parking','sandp','asphalt','gravelc') and g.area>60]
if BP and _pk:            # 停车场里的格子：整个停车场一块平面（外面的地那边做），不另外垫
    _u=sh.union_all(_pk);_k=[];_rb={id(BP[j][1]) for j in REB}
    for g,b in BP:
        if '车头离门' not in b and not b.get('家') and g.intersection(_u).area>.55*g.area:INLOT.append([round(float(v),2) for v in b['中心']])
        else:_k.append((g,b))
    BP=_k;REB[:]=[j for j,(g,b) in enumerate(BP) if id(b) in _rb]
if BP:
    _t=sh.STRtree([g for g,_ in BP]);_i,_j=_t.query(_t.geometries,'dwithin',.9);_p=list(range(len(BP)))
    def _f(i):
        while _p[i]!=i:i=_p[i]
        return i
    for i,j in zip(_i,_j):
        if i<j and '车头离门' not in BP[i][1] and '车头离门' not in BP[j][1]:
            hi_=abs(BP[i][1]['高']-BP[j][1]['高'])
            if hi_<1.2 or BP[i][0].intersection(BP[j][0]).area>.3:_p[max(_f(i),_f(j))]=min(_f(i),_f(j))
    _c={}
    for i in range(len(BP)):_c.setdefault(_f(i),[]).append(i)
    for k,v in _c.items():
        if len(v)<2:continue
        if len(v)==2 and BP[v[0]][0].intersection(BP[v[1]][0]).area<.3 and BP[v[0]][1].get('家')!=BP[v[1]][1].get('家'):continue
        P_=U([BP[i][1]['中心'] for i in v],float);z_=U([BP[i][1]['高'] for i in v],float);m=P_.mean(0);A=np.c_[P_-m,np.ones(len(v))]
        s_=np.linalg.solve(A.T@A+np.diag([8.,8.,1e-6]),A.T@z_);g_=float(np.hypot(*s_[:2]));f_=min(1,.025/max(g_,1e-9));d_=sh.Point()
        LOT.append((len(v),round(float(np.abs(s_[2]+(P_-m)@s_[:2]*f_-z_).max()),2),[round(float(q)) for q in m]))
        for i in v:
            b=BP[i][1];b['高']=round(float(s_[2]+(U(b['中心'])-m)@s_[:2]*f_),3);b['斜向东']=round(float(s_[0]*f_),4);b['斜向南']=round(float(s_[1]*f_),4);g=BP[i][0].difference(d_);d_=d_.union(BP[i][0].buffer(.002));g=max((q for q in sh.get_parts(g) if q.geom_type=='Polygon'),key=lambda q:q.area,default=None);BP[i]=(g if g is not None else Point(),b)
    _rb={id(BP[j][1]) for j in REB};BP=[(g,b) for g,b in BP if g.geom_type=='Polygon' and g.area>.5];REB[:]=[j for j,(g,b) in enumerate(BP) if id(b) in _rb]
OLDR=[]                     # 大门就开在车位前面，旧的斜坡却从旁边的院子绕：斜坡不要了，还给院子
_gc=[Point(g.coords[0]) for p,g in R('小物件') if p['kind'].startswith('cgate')];_gct=sh.STRtree(_gc) if _gc else None
for g,b in BP:
    if b.get('斜坡') and '车头离门' not in b and _gct is not None:
        r_=sh.Polygon(b['斜坡']).buffer(0).difference(g.buffer(.3));k_=[j for j in _gct.query(g,'dwithin',2.6) if _gc[j].distance(npv(_gc[j]))<2.2]
        if k_ and min(r_.distance(_gc[j]) for j in k_)>1.2 and not pav.is_empty:
            far_=min(_gc[j].distance(g) for j in k_);o_=[j for j in _gct.query(r_,'dwithin',1.2) if _gc[j].distance(g)>far_+1.]
            if not o_:OLDR.append(b['中心']);b['斜坡']=None
NOCAR=[];DROPG=[];NEWB=[];MOVED=[]
def digin(h,g,b):            # 车位挖进院子里：地面照路的高度，三面挡土墙；先试车头朝里，再试顺着路停
    d=U(HP[h]['door'],float);_bx=Point(d).buffer(26);A_=YU_.intersection(_bx).buffer(.05);oth=sh.union_all([q for q,_ in [t for t in BP if t is not None] if q is not g and q.distance(_bx)<1]+[Point(1e9,1e9)]);H_=sh.union_all([HG[k] for k in HG if HG[k].distance(_bx)<1]);best=None
    for q in sh.get_parts(A_):
        if q.geom_type!='Polygon' or q.distance(HG[h])>1.5:continue
        r=sh.get_coordinates(sh.simplify(sh.orient_polygons(q),.15).exterior)
        for a_,c_ in zip(r,r[1:]):
            L=float(np.hypot(*(c_-a_)));m_=(a_+c_)/2
            if L<3.4 or Point(m_).distance(npv(Point(m_)))>1.2:continue
            u=(c_-a_)/L;n=U([-u[1],u[0]])
            for kind,w,D0,Ds in(('直',1.45,1.7,(6.3,6.0,5.7,5.4)),('顺',3.1,0.,(2.75,2.6))):
                for s in np.arange(w+.25,L-w-.2,.35):
                    o_=a_+u*s;rc=lambda z0,z1,w=w:sh.Polygon([o_+u*w+n*z0,o_-u*w+n*z0,o_-u*w+n*z1,o_+u*w+n*z1])
                    for D_ in Ds:
                        R_=rc(0,D_)
                        if R_.difference(A_).area>.15 or R_.distance(H_)<.25 or R_.intersects(oth) or Point(d).distance(R_)<1.5 or R_.distance(HG[h])>min([R_.distance(HG[k]) for k in main if k!=h and HG[k].distance(_bx)<1],default=99):continue
                        e_=U(sh.shortest_line(Point(o_),npv(Point(o_))).coords[-1]);zs=float(SUR([e_[0]],[e_[1]])[0]);z2=[float(SUR([x[0]],[x[1]])[0]) for x in(e_+u*w,e_-u*w)];k_=(z2[0]-z2[1])/(2*w)
                        if abs(k_)>.09:continue
                        sc=abs(H[h]-.15-zs)*2+(0 if kind=='直' else 3)+(6.3-D_)*.5*(kind=='直')+Point(o_).distance(g)*.05
                        if best is None or sc<best[0]:best=(sc,kind,o_,u,n,w,D0,D_,zs,k_)
                        break
    if best is None:return None
    _,kind,o_,u,n,w,D0,D_,zs,k_=best;rc=lambda z0,z1,x=w:[[round(float(v),2) for v in t] for t in(o_+u*x+n*z0,o_-u*x+n*z0,o_-u*x+n*z1,o_+u*x+n*z1)]
    k2=float(np.clip(k_,-.05,.05))*(kind=='顺');ctr=o_+n*(D0+D_)/2;s_=n*.015+u*k2;nb=dict(b);nb.update(平台=rc(D0,D_),中心=[round(float(v),2) for v in ctr],高=round(zs+.05+.015*(D_-D0)/2,3),斜向东=round(float(s_[0]),4),斜向南=round(float(s_[1]),4),街高=round(zs,2),离街=0.,斜坡=rc(-.9,D0),家=int(h),跟院子一样平=False,车头离门=D0,深=D_,几辆=1,怎么停='车头朝里' if kind=='直' else '顺着路停')
    return sh.Polygon(rc(D0,D_)),nb
GFIT=[]                     # 大门外面就是路的车位：高度照门口的路，车才开得进去
if BP and _gct is not None and not pav.is_empty:
    _t=sh.STRtree([g for g,_ in BP])
    for j,(g,b) in enumerate(list(BP)):
        if b.get('斜坡') and '车头离门' not in b or len(_t.query(g,'dwithin',.9))>1:continue
        k_=[i for i in _gct.query(g,'dwithin',1.9) if _gc[i].distance(npv(_gc[i]))<1.3]
        if not k_:continue
        i=min(k_,key=lambda i:_gc[i].distance(g));e_=U(sh.shortest_line(_gc[i],npv(_gc[i])).coords[-1]);zs=float(SUR([e_[0]],[e_[1]])[0]);q_=U(sh.shortest_line(Point(e_),g).coords[-1]);d_=float(np.hypot(*(q_-e_)));zb=b['高']+(q_[0]-b['中心'][0])*b['斜向东']+(q_[1]-b['中心'][1])*b['斜向南'];al_=.03+.12*d_;dz=zb-zs
        if abs(dz)>1. and any(HP[h].get('door') and g.distance(Point(HP[h]['door']))<3.2 for h in main if HG[h].distance(g)<4):      # 门就在车位后面，路却差一米多：车开不进去，不做车位，改成小院门和台阶
            DROPG.append(tuple(_gc[i].coords[0]));BP[j]=None;h=min((h for h in main if HP[h].get('door') and HG[h].distance(g)<4),key=lambda h:g.distance(Point(HP[h]['door'])));nb_=digin(h,g,b)
            if nb_:NEWB.append(nb_);MOVED.append([int(h),nb_[1]['中心']])
            else:NOCAR.append([int(h)]+[round(float(v),2) for v in b['中心']])
            continue
        if abs(dz)>al_+.03:
            n_=dict(b);n_['高']=round(float(b['高']-(dz-np.sign(dz)*al_)),3);n_['街高']=round(zs,2);n_['离街']=round(d_,1);n_['跟院子一样平']=False;BP[j]=(g,n_);GFIT.append([b.get('家'),[round(float(v),1) for v in _gc[i].coords[0]],round(float(dz),2)])
            if j not in REB:REB.append(j)
REB+=[len(BP)+k for k in range(len(NEWB))];BP+=NEWB;_rb={id(BP[j][1]) for j in REB if BP[j] is not None};BP=[q for q in BP if q is not None];REB[:]=[j for j,(g,b) in enumerate(BP) if id(b) in _rb]
print('照门口的路改高度的车位',len(GFIT),GFIT[:8],'挖进院子的车位',MOVED,'不做的车位',NOCAR)
bayu=sh.union_all([g for g,_ in BP]+[sh.Polygon(b['斜坡']).buffer(0) for _,b in BP if b.get('斜坡')])
bayt=sh.STRtree([g for g,_ in BP]) if BP else None
def bayz(b,x,y):return b['高']+(x-b['中心'][0])*b['斜向东']+(y-b['中心'][1])*b['斜向南']
FL=[l for p,g in R('线状物') if p['kind'] in('fence','hedge','lowwall','whitewall','mudwall','wall','stonewall','adobewall','wall2') for l in sh.get_parts(g)]
# 0. 墙角：围墙上不到 1.8 米的小弯、小错位收成一个角，院子的边跟着走；大门两边不动
_gt=[g.coords[0] for p,g in R('小物件') if p['kind'].startswith(('cgate','bgate'))];_gk=cKDTree(U(_gt)) if _gt else None
_v=[];_e=[]
for l in FL:
    c=sh.get_coordinates(sh.simplify(l,.25))
    for p,q in zip(c,c[1:]):_v+=[p,q];_e.append(float(np.hypot(*(q-p))))
_v=U(_v) if _v else np.zeros((1,2));_r=list(range(len(_v)))
def _f(i):
    while _r[i]!=i:i=_r[i]
    return i
_ok=(_gk.query(_v)[0]>3.7) if _gk else np.ones(len(_v),bool);_hk=sh.distance(sh.union_all(list(HG.values())),sh.points(_v))>.5;_ok&=_hk
for i,j in cKDTree(_v).query_pairs(.3):_r[_f(i)]=_f(j)
for k,d in enumerate(_e):
    if d<1.8 and _ok[2*k] and _ok[2*k+1]:_r[_f(2*k)]=_f(2*k+1)
for i,j in cKDTree(_v).query_pairs(1.5):
    if _ok[i] and _ok[j] and len(_e)>max(i,j)//2 and min(_e[i//2],_e[j//2])>=1.8 and i//2!=j//2:_r[_f(i)]=_f(j)
_g={}
for i in range(len(_v)):_g.setdefault(_f(i),[]).append(i)
SA=[];SB=[]
for m in _g.values():
    q=_v[m]
    if np.ptp(q,0).max()<.05 or not _ok[m].all() or np.hypot(*np.ptp(q,0))>3.2:continue
    w=U([min(_e[i//2],8)**2 for i in m]);SA+=list(q);SB+=[(q*w[:,None]).sum(0)/w.sum()]*len(m)
_sk=cKDTree(U(SA)) if SA else None;SB=U(SB)
def snap(c,r=.05):
    c=U(c,float)
    if _sk is None or not len(c):return c
    d,i=_sk.query(c);d=np.where(_gk.query(c)[0]<3.6,9,d) if _gk else d;return np.where((d<r)[:,None],SB[np.minimum(i,len(SB)-1)],c)
def _sg(l):
    c=snap(sh.get_coordinates(l));c=c[np.r_[True,np.hypot(*np.diff(c,axis=0).T)>.05]];return LineString(c) if len(c)>1 else None
FL=[q for q in map(_sg,FL) if q is not None]
yards=[q for g in yards for q in [sh.transform(g,lambda c:snap(c,.6)).buffer(0)] if not q.is_empty]
print('收成一个角的地方',len(set(map(tuple,np.round(SB,2)))))
# 1. 每家的院子：跟房子相连的院子合起来；两家共用的照中间的围栏分，没有围栏就照谁近
yu=sh.union_all([g.buffer(.02) for g in yards]+[HG[i].buffer(.02) for i in main])
_h=sh.union_all([pav,bayu]).buffer(.02);_w=yu.buffer(1.0,join_style=2).buffer(-1.0,join_style=2).difference(_h);yu=sh.union_all([yu,_w])          # 两道围栏中间不到 2 米的缝也算院子，一起整平
_gw=sh.union_all([pav,bayu]).buffer(2.5,join_style=2).buffer(-2.5,join_style=2).intersection(sh.union_all([Point(q).buffer(2.2) for q in _gt])).buffer(.02) if _gt else Point()      # 大门口不算院子
own={i:[] for i in main};_fx=[]
for l in FL:              # 围栏每一段两头都伸长一点，保证真的把两家分开
    if not sh.intersects(l,yu):continue
    c=sh.get_coordinates(l)
    for n_,(a,b) in enumerate(zip(c,c[1:])):
        L=np.hypot(*(b-a))
        if L<.02:continue
        u=(b-a)/L;_fx.append(LineString([a-u*(.9 if n_==0 else .3),b+u*(.9 if n_==len(c)-2 else .3)]))
_yb=yu.boundary.buffer(.03)
for comp in sh.get_parts(sh.polygonize([sh.node(sh.union_all([yu.boundary]+_fx))])):
    if not yu.contains(comp.representative_point()) or comp.buffer(-.35).is_empty:continue
    hs=[main[k] for k in mt.query(comp,'intersects') if HG[main[k]].intersection(comp).area>HG[main[k]].area*.3]
    if not hs:
        if comp.buffer(-1.1).is_empty and (len(_ptt.query(comp,'dwithin',.5)) or comp.boundary.intersection(_yb).length>.3*comp.length):continue      # 围墙外面、贴着路的窄条不算院子
        k=mt.query_nearest(comp,max_distance=6)
        if len(k):own[main[int(k[0])]].append(comp)
    elif len(hs)==1:own[hs[0]].append(comp)
    else:
        pts=[];lab=[]
        for h in hs:
            c=sh.get_coordinates(sh.segmentize(HG[h].exterior if HG[h].geom_type=='Polygon' else HG[h].convex_hull.exterior,1.));pts+=list(c);lab+=[h]*len(c)
        cells=sh.get_parts(sh.voronoi_polygons(sh.multipoints(pts),extend_to=comp));PT_=U(pts);_,k0=cKDTree(PT_).query(sh.get_coordinates(sh.centroid(cells)));k0=k0.copy()
        pi,ci_=sh.STRtree(cells).query(sh.points(PT_),'covered_by');k0[ci_[::-1]]=pi[::-1];lb=U(lab)[k0]
        for h in hs:
            m=lb==h
            if m.any():own[h].append(sh.union_all(cells[m]).intersection(comp))
def front(i):
    p=HP[i];q=p['parts'][0];a=q['angle'];ax=U([math.cos(a),math.sin(a)]);ay=U([-ax[1],ax[0]]);c=U([q['x'],q['y']]);d=U(p['door'])-c if p.get('door') else U([0,1.])
    best=max(((d@s)/(h/2),tuple(s)) for s,h in((ax,q['w']),(-ax,q['w']),(ay,q['d']),(-ay,q['d'])))[1]
    inn=-U(best);rt=U([inn[1],-inn[0]]);rt=-rt;v=sh.get_coordinates(HG[i])@inn;u=sh.get_coordinates(HG[i])@rt;return inn,rt,v.min(),v.max(),u.min(),u.max()
half=lambda n,t:(lambda a,b:Polygon([a*t+b*6e4,a*t-b*6e4,a*(t+6e4)-b*6e4,a*(t+6e4)+b*6e4]))(U(n,float),U([-n[1],n[0]],float))
OUT=[]
_fxb=list(sh.buffer(_fx,.01,quad_segs=1)) if _fx else [];_fxt=sh.STRtree(_fxb)
def _py(g):
    g=sh.make_valid(g);return sh.union_all([t for t in sh.get_parts(sh.get_parts(g)) if t.geom_type in('Polygon','MultiPolygon')])
def _uu(L):
    try:return sh.union_all(L)
    except Exception:
        g=sh.Polygon()
        for q in L:g=sh.union_all([t for t in sh.get_parts(sh.union(g,_py(q),grid_size=.002)) if t.geom_type=='Polygon'])
        return g
def _df(g,L):
    try:return g.difference(sh.union_all(L))
    except Exception:
        for q in L:g=_py(sh.difference(_py(g),_py(q),grid_size=.002))
        return g
def trim(i,g):           # 平台伸到围墙外面的窄条去掉，院子只到围墙为止
    k=_fxt.query(g,'intersects')
    if not len(k):return g
    q=[t for t in sh.get_parts(_df(g,[_fxb[j] for j in k])) if t.geom_type=='Polygon'];hb=HG[i].buffer(.3);o=[t for t in q if t.intersects(hb) or not t.buffer(-.55).is_empty]
    return g if len(o)==len(q) or not o else _uu([t.buffer(.02,join_style=2) for t in o]).intersection(g)
NAT=[];SMALL=[]
def clipz(i,g,z,slope,c):    # 填高或者挖深超过 3 米的部分不整平，留给原来的山坡；房子四周 1.6 米一定整平
    global NAT
    if g.is_empty:return g
    a,b,e,d=g.bounds;st=.5 if g.area<4000 else 1.;X,Y=np.meshgrid(np.arange(a-st,e+2*st,st),np.arange(b-st,d+2*st,st));cc=U(g.centroid.coords[0]) if c is None else U(c);D=z+(X-cc[0])*slope[0]+(Y-cc[1])*slope[1]-N(X.ravel(),Y.ravel()).reshape(X.shape);bad=(np.abs(D)>3.)&sh.contains_xy(g,X,Y)
    if bad.sum()*st*st<6:return g
    import scipy.ndimage as nd_
    bad=nd_.binary_opening(np.pad(bad,2),np.ones((3,3)))[2:-2,2:-2];B_=sh.union_all(sh.box(X[bad]-st/2-.01,Y[bad]-st/2-.01,X[bad]+st/2+.01,Y[bad]+st/2+.01)) if bad.any() else None
    if B_ is None:return g
    B_=sh.simplify(B_.buffer(1.2).buffer(-1.2),.45);hb=HG[i].buffer(1.6,join_style=2);k=g.difference(B_.difference(hb));k=sh.union_all([q for q in sh.get_parts(k.buffer(-.7,join_style=2).buffer(.7,join_style=2).intersection(k)) if q.geom_type=='Polygon' and (q.intersects(hb) or q.area>25)]) if not k.is_empty else k
    if k.is_empty:return k
    NAT.append(g.difference(k));return k
def put(i,g,z,slope=(0,0),c=None,lv=0,note=''):
    g=clipz(i,trim(i,g),z,slope,c)
    if g.is_empty:return
    for q in sh.get_parts(g.buffer(-.15,join_style=2).buffer(.15,join_style=2)):
        if q.geom_type!='Polygon' or q.area<1.5:continue
        if q.area<7 and note!='主院' and not pav.is_empty and q.intersection(HG[i].buffer(-.1)).area<.05:      # 贴着人行道的小块前院：跟人行道铺成一样平
            k_=_ptt.query(q,'dwithin',.12);e_=q.exterior.intersection(sh.union_all([_ptt.geometries[j] for j in k_]).buffer(.15)).length if len(k_) else 0
            if e_>.28*q.length:SMALL.append(q);continue
        cc=U(q.centroid.coords[0]) if c is None else c;zz=z+(U(q.centroid.coords[0])-cc)@U(slope)
        OUT.append(dict(house=i,g=q,c=[round(v,2) for v in q.centroid.coords[0]],z=round(float(zz),2),sx=round(float(slope[0]),4),sy=round(float(slope[1]),4),lv=lv,note=note))
for i in main:
    hg=HG[i];fl=H[i];g=sh.union_all([q.buffer(.03) for q in own[i]]+[hg.buffer(1.5,join_style=2).difference(sh.union_all([HG[main[k]] for k in mt.query(hg,'dwithin',4) if main[k]!=i]))]).buffer(-.03);_nb=box(*g.bounds).buffer(1);g=g.difference(sh.union_all([_ptt.geometries[k_].intersection(_nb) for k_ in _ptt.query(_nb,'intersects')]+[bayu.intersection(_nb),_gw.intersection(_nb),WET.intersection(_nb)]))
    others=[q for k_ in mt.query(hg,'dwithin',4) if main[k_]!=i for q in own[main[k_]]]
    if others:g=g.difference(sh.union_all(others).difference(hg))
    if g.area<4:continue
    inn,rt,v0,v1,u0,u1=front(i);ctr=U(hg.centroid.coords[0]);zm=fl-.15
    F=g.difference(half(inn,v0));zf=zm;sf=(0.,0.)
    near=sh.shortest_line(hg,npv(hg)) if not pav.is_empty else None
    bi=[BP[k] for k in (bayt.query(g,'dwithin',.6) if bayt else []) if BP[k][0].centroid.coords[0]@inn<v0+2]
    fs=half(-inn,-v0);edge=None
    if F.area>2 and not pav.is_empty:
        bd=sh.segmentize(F.boundary,.5);pt=sh.get_coordinates(bd);pt=pt[np.unique(_ptt.query(sh.points(pt),'dwithin',.4)[0])]
        if len(pt)>3:
            edge=pt;ze=SUR(*(pt+0).T)
            if bi and .25<zm-bayz(bi[0][1],*bi[0][0].centroid.coords[0])<1.4:
                b=bi[0][1];zf=b['高'];sf=(b['斜向东'],b['斜向南']);cf=U(b['中心'])
            elif near.length<3.2:
                t=pt@rt;k=np.polyfit(t,ze,1) if np.ptp(t)>3 else [0,ze.mean()];k0=float(np.clip(k[0],-.05,.05));cf=pt.mean(0);zf=float(ze.mean())+.03;sf=tuple(rt*k0)
                zf=max(zf,fl-8*.17)
                if zf>zm:zf=zm
    if abs(zf-zm)<.35:zf=zm
    rem=g
    if zf!=zm:put(i,F,zf,sf,cf,1,'前院');rem=rem.difference(half(-inn,-v0))
    # 后面和两边：离房子 4 米以外，跟外面差太多的，再分一级
    cuts=[]
    for nm,n,t in(('后院',inn,v1),('侧院',rt,u1),('侧院',-rt,-u0)):
        Q=rem.intersection(half(n,t+3.0))
        if Q.area<20:continue
        co=sh.get_coordinates(Q);dep=(co@n).max()-t-3.0
        if dep<2.8:continue
        eg=sh.get_coordinates(sh.segmentize(Q.boundary,1.));eg=eg[(eg@n)>t+3.0+dep*.5];d=float(N(*eg.T).mean())-zm
        if not abs(d)>=2.2:continue
        k=2 if abs(d)>2.4 and dep>7 else 1;cuts.append([nm,n,t,dep,d,k,math.copysign(min(1.2,abs(d)/(k+.35)),d)])
    for sg in(-1,1):                       # 同一家往同一头的几边，做成一样高，连成一片
        sm=[c for c in cuts if c[4]*sg>0]
        if len(sm)>1:
            k=min(c[5] for c in sm);st=sum(c[6] for c in sm)/len(sm);ok=all(c[3]/k>=2*abs(st)+1.7 for c in sm)
            for c in sm:c[5],c[6]=k,st;c.append(ok)
    for c in cuts:
        nm,n,t,dep,d,k,st=c[:7];Q=rem.intersection(half(n,t+3.0));bw=2*abs(st);bank=False
        if Q.area<8:continue
        rem=rem.difference(Q)
        for m in range(k):
            ta,tb=t+3.0+dep*m/k,t+3.0+dep*(m+1)/k;S_=Q.intersection(half(n,ta))
            if m<k-1:S_=S_.difference(half(n,tb))
            if bank:                       # 够深就用一道整齐的草坡，1 比 2，不砌墙
                bk=S_.difference(half(n,ta+bw));S_=S_.intersection(half(n,ta+bw));put(i,bk,zm+st*m+st/2,tuple(n*(st/bw)),n*(ta+bw/2)+U([-n[1],n[0]])*(U(S_.centroid.coords[0])@U([-n[1],n[0]])),m+2,'草坡')
            put(i,S_,zm+st*(m+1),lv=m+2,note=nm)
    # 排水：整块往外面最低的一边斜 1%
    rem=sh.union_all([t for t in sh.get_parts(rem) if t.geom_type=='Polygon'])
    bc=sh.get_coordinates(sh.segmentize(rem.boundary,1.)) if rem.area>1 else None
    if bc is None or not len(bc):continue
    dn=max((inn,rt,-rt,-inn),key=lambda n:-float(N(*(bc[(bc@n)>=(bc@n).max()-2]+n*1.5).T).mean()) if len(bc) else 0);sl=-dn*.01
    put(i,rem,zm,tuple(sl),ctr,0,'主院')
if name=='麦丘村':            # 11082 照样板：前后一样平，64.05
    q=[o for o in OUT if o['house']==11082]
    if q:
        for o in q:OUT.remove(o)
        put(11082,sh.union_all([o['g'].buffer(.03) for o in q]).buffer(-.03),64.05,lv=0,note='主院（照 11082 样板）')
_m={}
for o in OUT:
    if o['note'] in('后院','侧院'):_m.setdefault((o['house'],o['z']),[]).append(o)
for k_,L_ in _m.items():
    if len(L_)>1:
        u_=sh.union_all([o['g'].buffer(.02) for o in L_]).buffer(-.02)
        if u_.geom_type=='Polygon':
            for o in L_[1:]:OUT.remove(o)
            L_[0]['g']=u_;L_[0]['c']=[round(v,2) for v in u_.centroid.coords[0]]
# 两家的平台叠在一起的地方，归离得近的那一家
_t=sh.STRtree([o['g'] for o in OUT]) if OUT else None
if OUT:
    for a_,b_ in _t.query(_t.geometries,'intersects').T:
        if a_>=b_:continue
        o,q=OUT[a_],OUT[b_];I=o['g'].intersection(q['g'])
        if I.area<.05:continue
        for p_ in [t for t in sh.get_parts(I) if t.geom_type=='Polygon']:
            if o['house']==q['house']:l=q if o['lv']<=q['lv'] else o
            else:l=q if p_.distance(HG[o['house']])<=p_.distance(HG[q['house']]) else o
            d=[t for t in sh.get_parts(l['g'].difference(p_.buffer(.003))) if t.geom_type=='Polygon'];d=max(d,key=lambda t:t.area) if d else None
            if d is not None and d.area>1:l['g']=d
for j in REB:
    b=BP[j][1]
    if b['跟院子一样平']:
        o=next((o for o in sorted((o for o in OUT if o['house']==b['家'] and o['lv']==0),key=lambda o:o['g'].distance(BP[j][0]))),None)
        if o:b['斜向东'],b['斜向南']=o['sx'],o['sy'];b['高']=round(float(o['z']+(b['中心'][0]-o['c'][0])*o['sx']+(b['中心'][1]-o['c'][1])*o['sy']),3)
T=sh.STRtree([o['g'] for o in OUT]);zat=lambda o,x,y:o['z']+(x-o['c'][0])*o['sx']+(y-o['c'][1])*o['sy']
# 小棚子跟着它站的平台
SH=[]
for i in HP:
    if small(i):
        k=[int(q) for q in T.query(HG[i].centroid,'dwithin',1.)]
        if k:z=zat(OUT[k[0]],*HG[i].centroid.coords[0])+.05;SH.append([i,H[i],round(float(z),2)]) if abs(z-H[i])>.1 else None
# 2. 整平以后的地，0.25 米一格取样的函数
ALL=sh.union_all([o['g'] for o in OUT]);sh.prepare(ALL);EP=[];EZ=[];EH=[]
for o in OUT:
    for r in [o['g'].exterior]:
        c=sh.get_coordinates(sh.segmentize(r,.5))[:-1];z=zat(o,*c.T);EP.append(c);EZ.append(z)
EP=np.concatenate(EP) if EP else np.zeros((1,2));EZ=np.concatenate(EZ) if EZ else np.zeros(1);KT=cKDTree(EP if len(EP)>=6 else np.r_[EP,np.full((6,2),1e9)]);EZ=np.r_[EZ,np.zeros(8)]
_PT=sh.STRtree(tiles(pav)) if not pav.is_empty else None
def onpav(P):
    o=np.zeros(len(P),bool)
    if _PT is not None:o[np.unique(_PT.query(P,'intersects')[0])]=True
    return o
def _dp(P):
    o=np.full(len(P),99.)
    if _PT is None:return o
    a,b=_PT.query(P,'dwithin',3.2);d=sh.distance(P[a],_PT.geometries[b]);np.minimum.at(o,a,d);return o
def _raw(x,y):
    x=np.asarray(x,float).ravel();y=np.asarray(y,float).ravel();P=sh.points(x,y);zn=N(x,y);zr=SUR(x,y);dp=_dp(P)
    w=np.clip(dp/3,0,1);z=zn*w+topo._sample(B0,x,y)*(1-w)
    dd,ii=KT.query(np.c_[x,y],k=6);we=1/np.maximum(dd,.05)**3;ze=(EZ[ii]*we).sum(1)/we.sum(1);d=dd[:,0];e=z-ze;hw=np.where(np.abs(e)>1.2,np.minimum(np.abs(e)-.8,1.5),0)*np.sign(e);r=e-hw;L=np.minimum(4*np.abs(r)+1.5,20);t=np.clip(d/L,0,1);t=t*t*(3-2*t);z=ze+hw+r*t
    near=np.clip(dp/1.2,0,1);z=z*near+(zr-.05)*(1-near)
    on=dp<=0;z[on]=zr[on]
    return z
def pavz(P):
    l=sh.shortest_line(P,_PT.geometries[_PT.nearest(P)]);e=sh.get_coordinates(l)[1::2];return SUR(e[:,0],e[:,1])
# 外面的地放在 0.5 米一格的高度图上，只跟外面和路面一起抹顺，不会越过围墙混到院子里
import scipy.ndimage as nd
CE=.5;_b=sh.union_all([ALL]+([bayu] if bays else [])+[g for p,g in R('地块') if p['kind'] in YARD or p['kind'] in('parking','sandp','asphalt','gravelc','plaza','plaza_d','schoolyard','playground','sandcourt','turf','track','sunk')]).buffer(25).bounds;GX=np.arange(_b[0],_b[2]+CE,CE);GY=np.arange(_b[1],_b[3]+CE,CE)
PK={'parking':.03,'sandp':.03,'asphalt':.03,'gravelc':.03,'plaza':.02,'plaza_d':.02,'schoolyard':.02,'playground':.02,'sandcourt':.01,'turf':.01,'track':.01,'sunk':.02}
PL=[];_ct=sh.STRtree(tiles(allh)+tiles(pav)+tiles(ALL)+tiles(bayu)+tiles(WET)+[t for q in NAT for t in tiles(q)])
for p,g in R('地块'):
    k_=p['kind'];cap=PK.get(k_,.03 if k_ in YARD else None)
    if cap is None or g.is_empty:continue
    for q in sh.get_parts(g.difference(sh.union_all([_ct.geometries[j_] for j_ in _ct.query(g,'intersects')])).buffer(-.05).buffer(.05)):
        if q.geom_type=='Polygon' and q.area>20:PL.append([p['kind'],q,cap])
def planes():           # 停车场、广场、空院子：一块顺的面，路边接路
    for L in PL:
        k_,q,cap=L;a,b,c,d=q.bounds;st=max(.6,(q.area/900)**.5);X,Y=np.meshgrid(np.arange(a+st/2,c,st),np.arange(b+st/2,d,st));P=sh.points(X.ravel(),Y.ravel());P=P[sh.contains(q,P)];P=P if len(P)>5 else sh.points(sh.get_coordinates(q.segmentize(1.)));co=sh.get_coordinates(P);z=N(*co.T);w=np.ones(len(z))*(1.)
        e=sh.get_coordinates(sh.segmentize(q.exterior,.8));e=e[_dp(sh.points(e))<.5]
        if len(e)>2:co=np.r_[co,e];z=np.r_[z,pavz(sh.points(e))];w=np.r_[w*(.15 if len(e)>6 else .5),np.full(len(e),3.*len(w)/len(e))]
        m=(co*w[:,None]).sum(0)/w.sum();A=np.c_[co-m,np.ones(len(co))]*w[:,None]**.5;s_=np.linalg.lstsq(A,z*w**.5,rcond=None)[0];g_=float(np.hypot(*s_[:2]));f_=min(1,cap/max(g_,1e-9));L+=[m,s_[:2]*f_,float(((z-(co-m)@(s_[:2]*f_))*w).sum()/w.sum())]
        L.append(float(np.abs((L[5]+(co-m)@L[4])-z)[:len(P)].max()))
    PL[:]=[L[:6] for L in PL if L[6]<1.2 or L[0] not in YARD]          # 山坡上没有房子的空院子，离原来的地超过 1.2 米的不整平
def _desp(z,free,ok,nz,pv,M):      # 墙和墙中间的土、崖边：相邻两格跳得比天然的坡还多，就只在外面的地里摊开，不越过墙
    from scipy.sparse import coo_matrix,diags
    from scipy.sparse.linalg import spsolve,cg
    free=free&nd.binary_erosion(M,iterations=2,border_value=1)
    for it in range(3):
        bad=np.zeros(z.shape,bool)
        for ax in(0,1):
            a=[slice(None)]*2;b=[slice(None)]*2;a[ax]=slice(1,None);b[ax]=slice(None,-1);a,b=tuple(a),tuple(b)
            j=(np.abs(z[a]-z[b])>np.maximum(.6,np.abs(nz[a]-nz[b])*1.25+.1))&ok[a]&ok[b];bad[a]|=j;bad[b]|=j
        if not (bad&free).any():break
        S=nd.binary_dilation(bad,iterations=9+4*it)&free;ix=np.full(z.shape,-1);n=int(S.sum());ix[S]=np.arange(n);lam=1/(4.+2*it)**2;dg=np.full(n,lam);rhs=lam*z[S];I=[];J=[]
        for ax in(0,1):
            for sg in(1,-1):
                zn=np.roll(z,-sg,ax);on=np.roll(ok,-sg,ax);xn=np.roll(ix,-sg,ax)
                e=on[S];k=xn[S];dg+=e;q=e&(k>=0);I.append(np.where(q)[0]);J.append(k[q]);f=e&(k<0);rhs+=np.where(f,np.where(np.isfinite(zn[S]),zn[S],0),0)
        I=np.concatenate(I);J=np.concatenate(J);A=(diags(dg)-coo_matrix((np.ones(len(I)),(I,J)),shape=(n,n))).tocsr();x,_=cg(A,rhs,x0=z[S],rtol=1e-7,maxiter=400);z=z.copy();z[S]=x
    return z
def _mk():
    global KT,EP,EZ
    planes();e_=[];z_=[]
    for k_,q,cap,m_,s_,h_ in PL:
        c=sh.get_coordinates(sh.segmentize(q.exterior,.7))[:-1];dp=_dp(sh.points(c));c=c[dp>1.2];dp=dp[dp>1.2];t=np.clip(dp/3.,0,1);t=t*t*(3-2*t)
        if len(c):e_.append(c);z_.append((h_+(c-m_)@s_)*t+(pavz(sh.points(c))*(1-t) if not pav.is_empty else 0))
    if e_:EP=np.concatenate([EP]+e_);EZ=np.concatenate([EZ[:len(EP)-sum(map(len,e_))]]+z_);KT=cKDTree(EP if len(EP)>=6 else np.r_[EP,np.full((6,2),1e9)]);EZ=np.r_[EZ,np.zeros(8)]
    Cs=8.;cx=np.arange(GX[0]+Cs/2,GX[-1]+Cs,Cs);cy=np.arange(GY[0]+Cs/2,GY[-1]+Cs,Cs);CX,CY=np.meshgrid(cx,cy);_A=sh.union_all([ALL]+[q[1] for q in PL]);ta=sh.STRtree(tiles(_A));cn=np.zeros(CX.size,bool);cn[np.unique(ta.query(sh.points(CX.ravel(),CY.ravel()),'dwithin',29.)[0])]=True;cn=cn.reshape(CX.shape)
    X,Y=np.meshgrid(GX,GY);ci=((GX-GX[0])//Cs).astype(int).clip(0,len(cx)-1);cj=((GY-GY[0])//Cs).astype(int).clip(0,len(cy)-1);M=cn[np.ix_(cj,ci)];z=np.empty(X.shape);z[:]=np.nan
    x,y=X[M],Y[M];z[M]=_raw(x,y);P=sh.points(x,y);t2=sh.STRtree(tiles(ALL));h=np.zeros(len(x),bool);h[np.unique(t2.query(P,'intersects')[0])]=True;hd=np.zeros(X.shape,bool);hd[M]=h;pv=np.zeros(X.shape,bool);pv[M]=onpav(P);bad=~np.isfinite(z);z[bad]=0.
    zz=z;pm=np.zeros(X.shape,bool)
    for k_,q,cap,m_,s_,z_ in PL:
        a,b,c,d=q.bounds;i0,i1=np.searchsorted(GX,(a-.6,c+.6));j0,j1=np.searchsorted(GY,(b-.6,d+.6));x_,y_=X[j0:j1,i0:i1],Y[j0:j1,i0:i1];P=sh.points(x_,y_);n_=sh.dwithin(q,P,.4)
        if not n_.any():continue
        v=z_+(x_-m_[0])*s_[0]+(y_-m_[1])*s_[1];dp=_dp(P[n_]);e_=pavz(P[n_]) if not pav.is_empty else 0;t=np.clip(dp/3.,0,1);t=t*t*(3-2*t);v=v[n_]*t+e_*(1-t) if not pav.is_empty else v[n_];zz[j0:j1,i0:i1][n_]=v;pm[j0:j1,i0:i1]|=n_
    free=~hd&~pv&M&~pm;ok=M if bad.any() else np.ones(X.shape,bool)
    # 离开房子和路远的地方、天然的崖壁：照原来的地，不抹平，不挪动
    nz_=np.zeros(X.shape);nz_[M]=N(x,y);ns=nd.gaussian_filter(np.where(M,np.hypot(*np.gradient(nz_,CE)),0),2.)/np.maximum(nd.gaussian_filter(M.astype('f8'),2.),1e-3)
    ds=nd.distance_transform_edt(~(hd|pv|pm))*CE;ss_=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));op_=nd.maximum_filter(ds,size=25);A_=(1-ss_((ds-6)/8))*(1-ss_((ns-.6)/.4)*ss_((ds-1.)/2)*ss_((op_-4.5)/3.5));A_=np.where(ds<1.5,np.maximum(A_,.6),A_);z0_=zz.copy()
    for sg in(3.,2.4,1.6):
        m=(~hd&ok).astype('f4');w=nd.gaussian_filter(m,sg);g=nd.gaussian_filter(np.where(m>0,zz,0).astype('f8'),sg)/np.maximum(w,1e-6);zz=np.where(free,g,zz)
    for _k in range(6):         # 比 1:1.4 还陡的土坡再摊开一点
        gy=np.abs(np.diff(zz,axis=0,prepend=zz[:1]));gx=np.abs(np.diff(zz,axis=1,prepend=zz[:,:1]));st=(np.maximum(gx,gy)>np.maximum(.36,ns*CE*1.1))&free
        if not st.any():break
        a_=np.clip(nd.gaussian_filter(nd.binary_dilation(st,iterations=5).astype('f4'),2.)*1.3,0,1);m=(~hd&ok).astype('f4');w=nd.gaussian_filter(m,4.);g=nd.gaussian_filter(np.where(m>0,zz,0).astype('f8'),4.)/np.maximum(w,1e-6);zz=np.where(free,zz*(1-a_)+g*a_,zz)
    zz=np.where(free,zz*A_+z0_*(1-A_),zz)
    zz=_desp(zz,free,ok&~hd,nz_,pv,M)
    i=nd.distance_transform_edt(hd,return_distances=False,return_indices=True);zz=np.where(hd,zz[tuple(i)],zz);zz[~M]=np.nan if bad.any() else zz[~M];return zz
_f=f'/tmp/lv/out/GZ_{name}.npy'
if os.path.exists(_f) and os.path.getmtime(_f)>os.path.getmtime('/tmp/lv/plan.py'):GZ=np.load(_f);planes()
else:GZ=_mk();np.save(_f,GZ)
_bu=sh.union_all([g for g,_ in BP]) if BP else Point()
APR=sh.union_all([_gw.difference(pav)]+[sh.Polygon(b['斜坡']).buffer(.02).difference(pav) for _,b in BP if b.get('斜坡')]).difference(_bu) if BP else Point()
if BP:                 # 车位跟院子中间不到 1 米的缝，跟车位铺成一片
    _v=sh.union_all([ALL,_bu,APR,pav]);_s=_v.buffer(.5,join_style=2).buffer(-.505,join_style=2).difference(_v).difference(sh.union_all(list(HG.values())));APR=sh.union_all([APR]+[q.buffer(.012,join_style=2) for q in sh.get_parts(_s) if q.geom_type=='Polygon' and q.area>.04 and q.distance(_bu)<.03]).difference(sh.union_all([_bu,ALL,pav]))
APR=sh.union_all([q for q in sh.get_parts(APR) if q.geom_type=='Polygon' and q.area>.05]) if not APR.is_empty else APR;sh.prepare(APR)
# 路和院墙之间不到 1.3 米的窄条：人行道直接铺到墙脚，跟路边一样高
_u=sh.union_all([pav,ALL,bayu]);VRG=sh.union_all([q for q in sh.get_parts(_u.buffer(.65,join_style=2).buffer(-.66,join_style=2).difference(_u.buffer(.005)).difference(sh.union_all(list(HG.values())))) if q.geom_type=='Polygon' and q.area>.06 and len(_ptt.query(q,'dwithin',.05)) and q.distance(ALL)<1.]) if not pav.is_empty else Point()
if not pav.is_empty:          # 人行道、墙和房子围住的小角落（不到 4 平方米）也铺石板，不留一小撮草
    _w=sh.union_all([_u,VRG]+list(HG.values()));_x=[];_wt=sh.STRtree(tiles(_w));_wb=lambda q:sh.union_all([_wt.geometries[j] for j in _wt.query(q,'dwithin',.1)]).buffer(.06)
    for q in sh.get_parts(_w.buffer(1.4,join_style=2).buffer(-1.41,join_style=2).difference(_w.buffer(.004))):
        if q.geom_type=='Polygon' and q.area>=4 and len(_ptt.query(q,'dwithin',.05)):      # 两家中间的窄巷：巷口铺 1.3 米石板
            _n=sh.union_all([_ptt.geometries[j] for j in _ptt.query(q,'dwithin',1.3)]).buffer(1.3)
            _x+=[t.buffer(.004,join_style=2).difference(_w) for t in sh.get_parts(q.intersection(_n)) if t.geom_type=='Polygon' and .1<t.area<7 and t.exterior.intersection(_wb(t)).length>.45*t.length];continue
        if q.geom_type=='Polygon' and .05<q.area<4 and len(_ptt.query(q,'dwithin',.05)) and q.exterior.intersection(_wb(q)).length>.72*q.length:_x.append(q.buffer(.004,join_style=2).difference(_w))
    if _x:VRG=sh.union_all([VRG]+_x);VRG=sh.union_all([q for q in sh.get_parts(VRG) if q.geom_type=='Polygon' and q.area>.06])
if SMALL:VRG=sh.union_all([VRG]+[q.buffer(.03,join_style=2) for q in SMALL]).difference(sh.union_all([ALL,bayu,pav]+[HG[i] for i in HG if HG[i].distance(SMALL[0])<1e9]));VRG=sh.union_all([q for q in sh.get_parts(VRG) if q.geom_type=='Polygon' and q.area>.06])
if name=='麦丘村':            # 11059 门前旧人行道自己裂开的一段，整片换成新石板（旧的那一片要拿掉）
    _o=U([7405.775,8596.355]);_u1=U([-.8428,.5383]);_v1=U([.5383,.8428]);REPAVE=sh.Polygon([_o+_u1*a_+_v1*b_ for a_,b_ in((-7.2,-3.3),(-3.2,-3.3),(-3.2,0.),(-7.2,0.))]).difference(sh.union_all([ALL,bayu]+[HG[i] for i in HG if HG[i].distance(Point(_o))<30]))
    REPAVE=None      # 人行道那边整片重铺
    _S0=SUR
    def SUR(x,y):
        x=np.asarray(x,float);y=np.asarray(y,float);z=np.array(_S0(x,y),float);X=np.c_[x.ravel(),y.ravel()]-_o;a_=X@_u1;b_=X@_v1;m=(a_>-7.2)&(a_<-2.6)&(b_>-3.4)&(b_<.3)
        if m.any():
            bb=np.clip(b_[m],-3.4,-.3);f=lambda A:np.asarray(_S0((_o+_u1*A+_v1*bb[:,None])[:,0],(_o+_u1*A+_v1*bb[:,None])[:,1]),float);zl=70.52+.02*np.clip((bb+3.4)/3,0,1);zr=f(-2.6);t_=(a_[m]+7.2)/4.6;q=z.ravel();q[m]=zl*(1-t_)+zr*t_;z=q.reshape(z.shape)
        return z
else:REPAVE=None
VRG=sh.union_all([q for q in sh.get_parts(VRG.buffer(-.06,join_style=2).buffer(.06,join_style=2).intersection(VRG)) if q.geom_type=='Polygon' and q.area>.06]) if not VRG.is_empty else VRG      # 细条不铺
sh.prepare(VRG)
def aprz(x,y):
    x=np.atleast_1d(np.asarray(x,float)).ravel();y=np.atleast_1d(np.asarray(y,float)).ravel();P=sh.points(x,y);z=np.zeros(len(x));k=bayt.nearest(P)
    for j in set(k.tolist()):
        m=k==j;g,b=BP[j];a_=sh.distance(g,P[m]);ln=sh.shortest_line(P[m],npv(P[m]));e_=U([l.coords[-1] for l in ln]);c_=sh.length(ln);gq=U([l.coords[-1] for l in sh.shortest_line(P[m],g)]);h1=bayz(b,gq[:,0],gq[:,1]);h2=SUR(e_[:,0],e_[:,1])-.02;t=c_/np.maximum(a_+c_,1e-6);z[m]=h1*t+h2*(1-t)
    return z
_RC=[];_RB=[]
def after(x,y,wall=False):
    x=np.asarray(x,float).ravel();y=np.asarray(y,float).ravel();P=sh.points(x,y);zr=SUR(x,y);dp=_dp(P)
    fx,fy=(x-GX[0])/CE,(y-GY[0])/CE;z=nd.map_coordinates(GZ,[fy,fx],order=1,mode='nearest');o_=(fx<0)|(fy<0)|(fx>len(GX)-1)|(fy>len(GY)-1)|~np.isfinite(z)
    if o_.any():z[o_]=_raw(x[o_],y[o_])
    near=np.clip(dp/1.5,0,1);near=near*near*(3-2*near);z=z*near+(zr+.06)*(1-near);on=dp<=0;z[on]=zr[on]
    if wall:return z            # 只要外面的地，不管平台和车位（剪边用）
    if not VRG.is_empty:
        m=sh.contains(VRG,P)
        if m.any():z[m]=pavz(P[m])
    a,b=T.query(P,'intersects')
    for q,k in zip(a,b):z[q]=zat(OUT[k],x[q],y[q])
    if bayt:
        a,b=bayt.query(P,'intersects')
        for q,k in zip(a,b):z[q]=bayz(BP[k][1],x[q],y[q])
        if len(_RC)!=len(BP):_RC[:]=[sh.Polygon(b['斜坡']).buffer(0).difference(g) if b.get('斜坡') else None for g,b in BP];_RB[:]=[r.bounds if r is not None and not r.is_empty else (9e9,9e9,-9e9,-9e9) for r in _RC]
        if len(x):
            B_=np.array(_RB);near_=np.where((B_[:,0]<=x.max())&(B_[:,2]>=x.min())&(B_[:,1]<=y.max())&(B_[:,3]>=y.min()))[0]
        else:near_=[]
        for j_ in near_:
            g,b=BP[j_]
            if b.get('斜坡'):
                r_=_RC[j_];m=sh.intersects(r_,P)
                if m.any():
                    a_=sh.distance(g,P[m]);c_=np.maximum(dp[m],0);h1=bayz(b,x[m],y[m]);h2=b['街高'] if b.get('街高') is not None else pavz(P[m]);z[m]=(h1*c_+h2*a_)/np.maximum(a_+c_,1e-6)
    if BP and not APR.is_empty:
        m=sh.contains(APR,P)
        if m.any():z[m]=aprz(x[m],y[m])
    return z
# 2b. 从车位走到院子：高低差大过 12 厘米就开台阶，再铺一条石板小路到前门
WAY=[]
_ab=[g.buffer(.1) for _,g,_ in ho];_abt=sh.STRtree(_ab)
def frpt(i,d):               # 门前站人的地方：离门 1.5 米，院子浅的就近一点
    inn=front(i)[0];L=[o['g'] for o in OUT if o['house']==i and o['g'].distance(Point(d-inn*.8))<.6]
    for t in(1.5,1.25,1.,.8):
        p=Point(d-inn*t)
        if any(g.contains(p) and g.exterior.distance(p)>.55 or g.distance(p)<.01 and g.exterior.distance(p)>.55 for g in L):return d-inn*t
    return d-inn*1.5
def route(i,a,b,Lu):          # 从 a 走到 b，绕开房子，不出院子；走不通给 None
    h_=HG[i].buffer(.68,join_style=2);al=Lu.buffer(.02);a=U(a,float);b=U(b,float)
    def ok(p,q):
        l=LineString([p,q]);return l.length<.05 or (l.intersection(h_).length<.06 and l.difference(al).length<.12)
    if ok(a,b):return [a,b]
    c=sh.get_coordinates(sh.simplify(HG[i].buffer(.95,join_style=2),.25).exterior)[:-1];c=[q for q in c if al.contains(Point(q))]
    c+=[q for g_ in sh.get_parts(Lu.buffer(-.9,join_style=2).simplify(.3)) if g_.geom_type=='Polygon' for q in sh.get_coordinates(g_.exterior)[:-1]][:24]
    V=[a,b]+[U(q) for q in c];n=len(V);D=np.full(n,1e9);D[0]=0;pr=[-1]*n;dn=[False]*n
    while True:
        k=min((D[j],j) for j in range(n) if not dn[j])[1] if not all(dn) else -1
        if k<0 or D[k]>1e8:return None
        if k==1:break
        dn[k]=True
        for j in range(n):
            if not dn[j]:
                w=D[k]+float(np.hypot(*(V[j]-V[k])))+.3
                if w<D[j] and ok(V[k],V[j]):D[j]=w;pr[j]=k
    o=[];k=1
    while k>=0:o.append(V[k]);k=pr[k]
    return o[::-1] if sum(np.hypot(*(p-q)) for p,q in zip(o,o[1:]))<3.2*np.hypot(*(a-b))+14 else None
NOGW=[]
def gateways():               # 人走的院门：路面到院子做成缓坡（不到 30 厘米）或者台阶，石板路铺到家门口
    if not OUT or pav.is_empty:return
    T_=sh.STRtree([o['g'] for o in OUT]);Lc={}
    for p_,g_ in R('小物件'):
        if not p_['kind'].startswith('bgate'):continue
        c=U(g_.coords[0]);P_=Point(c)
        if P_.distance(npv(P_))>1.6:continue
        onegate(c,T_)
    hv={v['house'] for v in WAY}|{OUT[j]['house'] for c in Lc_ for j in T_.query(Point(c),'dwithin',.9)}
    for i in sorted({o['house'] for o in OUT}):          # 没有车位也没有小院门的家：在靠路的一边开一道小院门，石板路铺到屋门
        d=HP[i].get('door') if i in HP else None
        if i in hv or not d or i not in H or name=='麦丘村' and i in(11051,11084,11082):continue
        d=U(d,float);e_=Point(d).distance(npv(Point(d)))
        if e_<2.2 or e_>45:continue
        fr=frpt(i,d);C=[]
        for o in OUT:
            if o['house']!=i or o['g'].distance(Point(fr))>.3:continue
            r=sh.get_coordinates(sh.simplify(sh.orient_polygons(o['g']),.12).exterior)
            for a,b in zip(r,r[1:]):
                L=float(np.hypot(*(b-a)))
                if L<2.3:continue
                for s in np.arange(1.1,L-1.05,.5):
                    q=a+(b-a)/L*s
                    if Point(q).distance(npv(Point(q)))<.8:C.append((float(np.hypot(*(q-fr))),q))
        k0=len(NOGW);ok_=False
        for _,q in sorted(C,key=lambda t:t[0])[:40]:
            if onegate(q,T_,i):ok_=True;XG.append(q);break
        del NOGW[k0:]
        if not ok_:NOST.append([int(i),'试过都不行' if C else '院子不靠路'])
Lc_=[];XG=[];NOST=[]
def onegate(c,T_,only=None):
        P_=Point(c)
        if only is None:Lc_.append(c)
        k_=[j for j in T_.query(P_,'dwithin',.9) if only is None or OUT[j]['house']==only]
        if not k_:return False
        o=OUT[min(k_,key=lambda j:OUT[j]['g'].distance(P_))];i=o['house'];d=HP[i].get('door') if i in HP else None
        ring=sh.get_coordinates(sh.simplify(sh.orient_polygons(o['g']),.12).exterior);best=min(((LineString([a,b]).distance(P_),tuple(a),tuple(b)) for a,b in zip(ring,ring[1:]) if np.hypot(*(b-a))>.6),default=None)
        if best is None:return False
        a,b=U(best[1]),U(best[2]);u=(b-a)/np.hypot(*(b-a));n=U([-u[1],u[0]]);e=a+u*float((c-a)@u)          # 逆时针的环，里面在左边
        if not o['g'].contains(Point(e+n*.4)):n=-n
        if not o['g'].contains(Point(e+n*.4)):return False
        zs=float(pavz(U([Point(e-n*.5)]))[0]);zy=float(zat(o,*(e+n*.8)));dz=zy-zs;same=[q for q in OUT if q['house']==i and abs(float(zat(q,*(e+n*.8)))-zy)<.06];Lu=sh.union_all([q['g'] for q in same]).buffer(.03);free=lambda L,w=.62:not len(_abt.query(LineString([e+n*.05,e+n*L]).buffer(w,cap_style='flat'),'intersects')) and LineString([e+n*.05,e+n*L]).buffer(w-.1,cap_style='flat').difference(Lu).area<.1
        if abs(dz)<=.03:typ,Lr,k='平',.3,0
        else:
            typ=None;Lr=max(.5,abs(dz)/.08)
            if abs(dz)<=.30 and free(Lr+.2):typ,k='坡',0
            elif abs(dz)<=.20 and free(max(.5,abs(dz)/.125)+.2):typ,k,Lr='坡',0,max(.5,abs(dz)/.125)
            else:
                k=max(1,math.ceil((abs(dz)-.02)/.165))
                for ld in(1.15,.5,.1):
                    Lr=ld+.3*(k-1)+.02
                    if free(Lr+.1):typ='阶';break
            if typ is None:NOGW.append([int(i),[round(float(v),1) for v in c],round(dz,2)]);return False
        if only is not None and k>1 and d and LineString([e,e+n*(Lr+.3)]).buffer(.8,cap_style='flat').intersection(LineString([U(d,float),U(d,float)-front(i)[0]*1.25]).buffer(.65,cap_style='flat')).area>.05:return False      # 小院门的石阶不横在屋门口
        w=dict(house=i,p=e,n=n,u=u,bay=zs,yard=float(zat(o,*(e+n*Lr))),k=k,foot=e+n*(Lr+.05),door=e+n*(Lr+.1),front=e+n*(Lr+.1),inn=n,typ=typ,Lr=Lr,ld=Lr-.02-.3*(k-1) if typ=='阶' else 0,gate=c)
        w['path']=[w['foot'],w['front']]
        if d:
            d=U(d,float);fr=frpt(i,d);zf=[q for q in same if q['g'].distance(Point(fr))<.3]
            r=route(i,w['foot'],fr,Lu) if zf else None
            if r is not None:w['path']=r+[d]
            else:
                NOGW.append([int(i),[round(float(v),1) for v in c],'走不到前门'])
                if only is not None:return False
        elif only is not None:return False
        WAY.append(w);return True
def ways():
    for i in main:
        d=HP[i].get('door')
        if not d or i not in H:continue
        d=U(d,float);inn=front(i)[0];fr=frpt(i,d);L_=[o for o in OUT if o['house']==i and o['g'].distance(Point(fr))<.3] or [o for o in OUT if o['house']==i and o['lv']==0]
        if not L_:continue
        best=None;Lu=sh.union_all([x['g'] for x in L_]).buffer(.35);LZ=LineString([d-inn*.05,d-inn*1.25]).buffer(.65,cap_style='flat')      # 门前留 1.2 米平地，石阶不横在门口
        for tight in (0,1,2):       # 先找宽的走法，没有再找窄一点的
          if best:break
          cand=[];tr_=[]
          for g,b in ([BP[k_] for k_ in bayt.query(Point(d),'dwithin',16)] if bayt else []):
              if g.distance(Point(d))>16 or not any(o['g'].distance(g)<.5 for o in L_):continue
              c=sh.get_coordinates(sh.orient_polygons(g).exterior);sl=sh.Polygon(b['斜坡']).buffer(.3) if b.get('斜坡') else Point()
              for p,q in zip(c,c[1:]):
                  L=np.hypot(*(q-p));u=(q-p)/max(L,1e-9);n=U([u[1],-u[0]]);ts=np.arange(.55 if tight else .8,L-(.5 if tight else .75),.25)
                  if not len(ts):continue
                  E=p+u*ts[:,None];w_=np.full(len(E),-1);far=(sh.distance(sl,sh.points(E))>=(.45 if tight else .9)) if not sl.is_empty else np.ones(len(E),bool)
                  for j_,o in enumerate(L_):w_[(w_<0)&far&sh.dwithin(o['g'],sh.points(E+n*.5),.25)&sh.dwithin(o['g'],sh.points(E+n*(.7 if tight else 1.)),.1)]=j_
                  cand+=[(float(np.hypot(*(e+n*.6-fr))),len(cand)+m_,e,n,u,L_[k_],b) for m_,(e,k_) in enumerate(zip(E,w_)) if k_>=0]
          for d0,_,e,n,u,o,b in sorted(cand,key=lambda t:t[:2]):
              if best is not None and d0-.5>best[0]:break
              zb=float(bayz(b,*e));zy=float(zat(o,*(e+n*.5)));k=max(1,math.ceil((abs(zb-zy)-.02)/.17)) if abs(zb-zy)>.05 else 0;ln=.3*max(0,k-1)+.05
              if tight<2 and k>1 and LineString([e,e+n*(ln+.3)]).buffer(.98 if abs(zb-zy)>.35 else .7,cap_style='flat').intersection(LZ).area>.03:continue
              f=e+n*(ln+.55);ln2=LineString([f,fr]);s_=ln2.length
              if best is not None and s_>=best[0]:continue
              hit_=ln2.intersection(HG[i].buffer(.68,join_style=2)).length>.06 or ln2.difference(Lu).length>.12;s_+=8 if hit_ else 0
              if best is not None and s_>=best[0]:continue
              R_=LineString([e,e+n*(ln+.9)]).buffer(.62,cap_style='flat')
              R_=LineString([e,e+n*(ln+.55)]).buffer(.45,cap_style='flat') if tight else R_
              if len(_abt.query(R_,'intersects')) or R_.difference(Lu).area>(.4 if tight else .25):continue
              if hit_:              # 直走会撞到房子：真的绕一遍，绕不过去就换一个出口
                  if len(tr_)>7 or any(np.hypot(*(f-q))<1.2 for q in tr_):continue
                  tr_.append(f);rr=route(i,f,fr,Lu)
                  if rr is None:continue
                  s_=sum(float(np.hypot(*(p_-q_))) for p_,q_ in zip(rr,rr[1:]))
                  if best is not None and s_>=best[0]:continue
              best=(s_,dict(house=i,p=e,n=n,u=u,bay=zb,yard=zy,k=k,foot=f,door=d,front=fr,inn=inn))
        if best is None and bayt:          # 车位就在门前：从车位边直直走到门
            k_=[j for j in bayt.query(Point(d),'dwithin',3.6)]
            if k_:
                g,b=min((BP[j] for j in k_),key=lambda t:t[0].distance(Point(fr)));e=U(sh.get_coordinates(sh.shortest_line(Point(fr),g))[1]);dd_=float(np.hypot(*(fr-e)));o=min(L_,key=lambda o:o['g'].distance(Point(fr)))
                if g.distance(Point(d))<1.3:WAY.append(dict(house=i,p=e,n=-inn,u=U([-inn[1],inn[0]]),bay=float(bayz(b,*e)),yard=float(bayz(b,*e)),k=0,foot=e,door=d,front=e,inn=inn,typ='车位',Lr=0.,path=[e,d],通=True));continue
                if dd_>.25:
                    n=(fr-e)/dd_;zb=float(bayz(b,*e));zy=float(zat(o,*fr));k=max(1,math.ceil((abs(zb-zy)-.02)/.17)) if abs(zb-zy)>.05 else 0;Le=.3*max(0,k-1)+.05
                    if Le<dd_+.5:WAY.append(dict(house=i,p=e,n=n,u=U([-n[1],n[0]]),bay=zb,yard=zy,k=k,foot=e+n*Le,door=d,front=fr,inn=inn,typ='车位',Lr=Le,path=[e+n*Le,fr+n*.01 if Le<dd_ else e+n*(Le+.02),d],通=True));continue
        if best:
            w=best[1];w['typ']='车位';Le=.3*max(0,w['k']-1)+.05;w['Lr']=Le;Lw=sh.union_all([o['g'] for o in OUT if o['house']==i and abs(float(zat(o,*w['front']))-float(zat(L_[0],*w['front'])))<.06]).buffer(.35);r=route(i,w['foot'],w['front'],Lw)
            w['path']=[w['p']+w['n']*Le]+((r+[w['door']]) if r is not None else [w['foot']]);w['通']=r is not None;WAY.append(w)
allh_=None
# 3. 每一道高低差：哪一边高、高多少、从哪里到哪里。一条直边一段，差 25 厘米以上才算
ways();gateways()
def edges():
    E_=[];K=[(o['g'],lambda x,y,o=o:zat(o,x,y),o['house'],o['note']) for o in OUT]+[(g,lambda x,y,b=b:bayz(b,x,y),None,'车位') for g,b in BP]+([(g,aprz,None,'门口') for g in sh.get_parts(APR) if g.geom_type=='Polygon' and g.area>.3] if BP and not APR.is_empty else [])
    for g,fz_,hid,nt in K:
        c=sh.get_coordinates(sh.simplify(sh.orient_polygons(g),.12).exterior)
        for a,b in zip(c,c[1:]):
            d=b-a;L=float(np.hypot(*d))
            if L<.5:continue
            u=d/L;n=U([u[1],-u[0]]);t=np.arange(.2,L-.05,.4) if L>.8 else U([L/2]);q=a+u*t[:,None];i_=q-n*.05;o_=q+n*.3
            zi=np.asarray(fz_(*i_.T),float);zo=after(*o_.T);inb=sh.contains(allh,sh.points(o_));dd=zi-zo
            wild=~(sh.intersects(ALL,sh.points(o_))|(sh.intersects(bayu,sh.points(o_)) if bays else False))
            w=(~inb)&((dd>.25)|((dd<-.25)&wild));k=0
            while k<len(t):
                if not w[k]:k+=1;continue
                j=k
                while j+1<len(t) and w[j+1] and (dd[j+1]>0)==(dd[k]>0):j+=1
                s0,s1=max(0,t[k]-.2),min(L,t[j]+.2)
                if s0<.45:s0=0
                if L-s1<.45:s1=L
                hi=np.maximum(zi,zo)[k:j+1];lo=np.minimum(zi,zo)[k:j+1]
                if s1-s0>.35:E_.append(dict(a=a+u*s0,b=a+u*s1,hi=hi,lo=lo,n=n if dd[k]>0 else -n,house=hid,note=nt))
                k=j+1
    return E_
if __name__=='__main__':
    print(name,'平台',len(OUT),'家',len({o['house'] for o in OUT}),'小棚',SH)
    for o in OUT:
        if o['house'] in(11061,11062,11063,11064,11089,11090,11082,11083):print({k:v for k,v in o.items() if k!='g'},round(o['g'].area),'一楼',H[o['house']])
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP
    for nm,(a,b,c,d) in dict(A=(7340,7425,8600,8685),B=(7235,7320,8490,8560)).items():
        fig,ax=plt.subplots(1,2,figsize=(22,22*(d-c)/(b-a)/2));X,Y=np.meshgrid(np.arange(a,b,.25),np.arange(c,d,.25))
        for x_,Z in zip(ax,(topo._sample(topo._surface,X.ravel(),Y.ravel()).reshape(X.shape),after(X,Y).reshape(X.shape))):
            x_.contour(X,Y,Z,np.arange(np.floor(Z.min()),Z.max(),.2),colors='#a40',linewidths=.5)
            for i in HG:x_.add_patch(MP(HG[i].exterior.coords,fc='#d98',ec='k'));p_=HG[i].centroid;(a<p_.x<b and c<p_.y<d) and x_.text(p_.x,p_.y,f'{i}\n{H[i]}',fontsize=8,ha='center')
            for o in OUT:
                x_.add_patch(MP(o['g'].exterior.coords,fc='none',ec='g',lw=1.2))
                if a<o['c'][0]<b and c<o['c'][1]<d:x_.text(*o['g'].representative_point().coords[0],f"{o['z']:.2f}",fontsize=8,color='b')
            for g,b_ in BP:x_.add_patch(MP(g.exterior.coords,fc='#fc8',ec='k',lw=.5));a<b_['中心'][0]<b and c<b_['中心'][1]<d and x_.text(*b_['中心'],b_['高'],fontsize=8)
            for g in sh.get_parts(pav):x_.plot(*g.exterior.xy,'k',lw=.6);[x_.plot(*q.xy,'k',lw=.6) for q in g.interiors]
            x_.set_xlim(a,b);x_.set_ylim(d,c);x_.set_aspect('equal')
        fig.tight_layout();fig.savefig(f'/tmp/lv/p{nm}.png',dpi=75)
