"""从整平后的地算出全部围墙、挡墙、护栏、大门柱子。坐标：x 向东，y 向北（地图的 y 取负）。画图和交给游戏的数据都用这一份。"""
import sys,math,numpy as np,shapely as sh
sys.path.insert(0,'/tmp/gt');import wallkit
from shapely.geometry import LineString,Point
from scipy.spatial import cKDTree
WALL={'lowwall','whitewall','mudwall','wall','stonewall','adobewall','wall2'};SOFT={'hedge','fence'};HW=1.2;THK=.36
fl=lambda g:sh.transform(g,lambda c:np.c_[c[:,0],-c[:,1]])
def make(P):
    S=lambda c:np.c_[np.asarray(c)[:,0],-np.asarray(c)[:,1]];ho=sh.union_all(list(P['HG'].values()));ALL=P['ALL'];pav=P['pav'];bayu=P['bayu'];sh.prepare(ALL);sh.prepare(bayu)
    surf=lambda q:P['after'](q[:,0],-q[:,1]);inside=lambda q:sh.contains(ALL,sh.points(q[:,0],-q[:,1]))
    SG=[]
    for p,g in P['R']('线状物'):
        if p['kind'] in WALL|SOFT:
            for l in sh.get_parts(g):
                c=S(P['snap'](sh.get_coordinates(sh.simplify(l,.25))));c=c[np.r_[True,np.hypot(*np.diff(c,axis=0).T)>.05]]
                for a,b in zip(c,c[1:]):
                    if np.hypot(*(b-a))>=.35:SG.append([p['kind'],a,b])
    GT=[(p['kind'],np.array([g.coords[0][0],-g.coords[0][1]])) for p,g in P['R']('小物件') if p['kind'].startswith(('cgate','bgate')) and tuple(g.coords[0]) not in P.get('DROPG',[])]+[('bgate',np.array([c[0],-c[1]])) for c in P.get('XG',[])];gk=cKDTree([g[1] for g in GT]) if GT else None
    if SG:                                   # 孤零零的墙头，离别的墙不到 1.9 米：补一小段接上
        ek=cKDTree(np.array([s[k] for s in SG for k in(1,2)]));tr=sh.STRtree([LineString(s[1:]) for s in SG]);add=[]
        for n,s in enumerate(SG):
            for k in(1,2):
                q=s[k]
                if any(i//2!=n for i in ek.query_ball_point(q,.3)) or (gk and gk.query(q)[0]<2.6):continue
                c=[(tr.geometries[j].distance(Point(q)),j) for j in tr.query(Point(q),'dwithin',1.9) if j!=n]
                if c and min(c)[0]>.25:add.append([s[0],q,sh.get_coordinates(sh.shortest_line(Point(q),tr.geometries[min(c)[1]]))[1]])
        SG+=[s for s in add if np.hypot(*(s[2]-s[1]))>.2]
    # 车开出去的斜坡不能被墙挡住：墙在那里断开，单家的补一道大门，多辆车的停车场留开口
    RP=[(fl(sh.Polygon(b['斜坡']).buffer(0)),b) for _,b in P['BP'] if b.get('斜坡')];GNEW=0;GCUT=0
    if RP and SG:
        rt=sh.STRtree([r.buffer(-.12) for r,_ in RP]);gp=[Point(g[1]) for g in GT];gt_=sh.STRtree(gp) if gp else None;SG2=[]
        for s in SG:
            l=LineString(s[1:]);hit=[j for j in rt.query(l,'intersects') if l.intersection(rt.geometries[j]).length>.3 and not (gt_ is not None and len(gt_.query(l.intersection(RP[j][0]),'dwithin',1.6)))]
            if not hit:SG2.append(s);continue
            r_=l.difference(sh.union_all([RP[j][0].buffer(.1,join_style=2) for j in hit]));GCUT+=1
            for q in sh.get_parts(r_):
                if q.length>.35:c=sh.get_coordinates(q);SG2.append([s[0],c[0],c[-1]])
            for j in hit:
                c=sh.get_coordinates(l.intersection(RP[j][0].buffer(.1,join_style=2)));a_,b_=c[0],c[-1];w_=np.hypot(*(b_-a_))
                if s[0] in WALL and RP[j][1].get('几辆',1)<=2 and 2.3<w_<5.2 and min(np.hypot(*(a_-s[1])),np.hypot(*(a_-s[2])))>.35 and min(np.hypot(*(b_-s[1])),np.hypot(*(b_-s[2])))>.35:GT.append(('cgate补',(a_+b_)/2));GNEW+=1
        SG=SG2;gk=cKDTree([g[1] for g in GT]) if GT else None
    P['斜坡口']=[GCUT,GNEW]
    # 爬上没整平的陡坡的围墙不砌：山坡自己就是边界，院子到平地的边为止（那里有挡墙和护栏）
    if SG:
        ln=[];cc=[];nn_=[];uu=[]
        for s in SG:
            L=np.hypot(*(s[2]-s[1]));m=max(1,int(round(L/1.2)));u=(s[2]-s[1])/L;t=(np.arange(m)+.5)/m;ln.append(m);cc.append(s[1]+(s[2]-s[1])*t[:,None]);nn_.append(np.tile([u[1],-u[0]],(m,1)));uu.append(np.tile(u,(m,1)))
        cc,nn_,uu=map(np.concatenate,(cc,nn_,uu));sl=np.abs(surf(cc+uu*2)-surf(cc-uu*2))/4
        lv=np.zeros(len(cc),bool)
        for q in(cc+nn_*.6,cc-nn_*.6):
            pt=sh.points(q[:,0],-q[:,1]);lv|=sh.contains(ALL,pt)|sh.contains(bayu,pt)|(sh.distance(pav,pt)<.5)
        dr=(sl>.28)&~lv
        if gk:dr&=gk.query(cc)[0]>3.5
        SG2=[];o=0;DROP=0.;LV2=[];CU=[]
        for s,m in zip(SG,ln):
            d=dr[o:o+m].copy();v=lv[o:o+m];o+=m;a,b=s[1],s[2];L=np.hypot(*(b-a))
            if d.any() and d.mean()>.7:DROP+=L;CU+=[a,b];continue
            i=0
            while i<m:                          # 太短的一截跟着旁边走
                j=i
                while j<m and d[j]==d[i]:j+=1
                if (j-i)*L/m<2.6 and j-i<m:d[i:j]=(not d[i]) if d[i] or (i>0 and j<m) else d[i]
                i=j
            i=0
            while i<m:
                j=i
                while j<m and d[j]==d[i]:j+=1
                if d[i]:DROP+=(j-i)*L/m;CU+=[a+(b-a)*i/m,a+(b-a)*j/m]
                else:SG2.append([s[0],a+(b-a)*i/m,a+(b-a)*j/m]);LV2.append(bool(v[i:j].any()))
                i=j
        if CU and SG2:                          # 山坡上剩下的孤零零一小截也不要
            from scipy.sparse import coo_matrix
            from scipy.sparse.csgraph import connected_components
            n=len(SG2);pr=cKDTree(np.array([x[k] for x in SG2 for k in(1,2)])).query_pairs(.45,output_type='ndarray')//2;lab=connected_components(coo_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),shape=(n,n)))[1]
            le=np.array([np.hypot(*(x[2]-x[1])) for x in SG2]);tot=np.bincount(lab,le);lev=np.bincount(lab,LV2)>0;ck=cKDTree(np.array(CU));cut_=np.bincount(lab,[min(ck.query(x[1])[0],ck.query(x[2])[0])<.45 for x in SG2])>0
            go=(tot<14)&~lev&cut_;DROP+=float(tot[go].sum());SG2=[x for x,l in zip(SG2,lab) if not go[l]]
        P['不砌的围墙米']=round(DROP,1);SG=SG2
    # 每一段的两边各有多高，一次取完
    Q=[];ix=[];n0=0
    for k,a,b in SG:
        d=b-a;L=np.hypot(*d);n=np.array([d[1],-d[0]])/L;t=np.linspace(.05,.95,max(3,int(L*2)));t_=np.clip(t,.95/L,1-.95/L) if L>3.2 else t;q=a+d*t_[:,None];Q+=[q+n*.45,q-n*.45];ix.append((n0,len(t),t));n0+=2*len(t)
    RUN=[]
    if Q:
        Q=np.concatenate(Q);Z=surf(Q);IN=inside(Q)
        for (k,a,b),(o,m,t) in zip(SG,ix):
            zl,zr=Z[o:o+m],Z[o+m:o+2*m];il,ir=IN[o:o+m],IN[o+m:o+2*m];lo=np.minimum(zl,zr);hi=np.maximum(np.where(il,zl,zl-.3),np.where(ir,zr,zr-.3))
            if k in SOFT:hi=np.maximum(zl,zr)
            L=np.hypot(*(b-a));c=max(1,min(int(np.ceil((np.ptp(hi)-.02)/.35)),int(L/2.2)));rs=[]
            for i in range(c):
                w=(t>=i/c-1e-6)&(t<=(i+1)/c+1e-6);w=w if w.any() else np.ones(m,bool);h=float(np.percentile(hi[w],90));rs.append([a+(b-a)*i/c,a+(b-a)*(i+1)/c,h,float(lo[w].min()),h])
            RUN.append((k,rs))
        al=[r for _,rs in RUN for r in rs];pr=list({(min(i//2,j//2),max(i//2,j//2)) for i,j in cKDTree(np.array([r[e] for r in al for e in(0,1)])).query_pairs(.5) if i//2!=j//2})
        for _ in range(30):
            ch=0
            for i,j in pr:
                r,q=al[i],al[j]
                if 0<abs(r[2]-q[2])<.38 and max(r[2],q[2])-min(r[4],q[4])<.36:r[2]=q[2]=max(r[2],q[2]);ch=1
            if not ch:break
    net=wallkit.Net();HEDGE=[]
    for k,rs in RUN:
        for a,b,top,low,_ in rs:
            if k in WALL:net.wall(a,b,top+HW,low-.15,THK,0.,k)
            elif k=='hedge':
                if top-low>.28:net.wall(a,b,top+.02,low-.15,THK,0.,'树篱脚')
                HEDGE.append((a,b,top))
            else:net.wall(a,b,top+.10,low-.15,THK,1.,'围栏脚')
    # 大门：两头的墙之间，两根一样高的柱子
    GATE=[]
    if SG and GT:
        E=np.array([s[k] for s in SG for k in(1,2)]);ek=cKDTree(E);wt=np.array([r[2]+HW if k in WALL else -99 for k,rs in RUN for r in rs]);wp=np.array([(r[0]+r[1])/2 for k,rs in RUN for r in rs]);we=cKDTree(np.array([r[e] for k,rs in RUN for r in rs for e in(0,1)]))
        for kd,c in GT:
            i_=ek.query_ball_point(c,3.2);pp=[(sh.distance(Point(c),LineString([E[i],E[j]]))*3+np.hypot(*(E[i]-E[j])),i,j) for x,i in enumerate(i_) for j in i_[:x] if (E[i]-c)@(E[j]-c)<0]
            if any(np.hypot(x[0]-c[0],x[1]+c[1])<.01 for x in P.get('XG',[])):      # 新开的小院门：旁边没有围墙也立两根门柱
                v=[v for v in P['WAY'] if v.get('gate') is not None and np.hypot(v['gate'][0]-c[0],v['gate'][1]+c[1])<.01]
                if v:
                    v=v[0];u=np.array([v['u'][0],-v['u'][1]]);e_=np.array([v['p'][0],-v['p'][1]]);q,w=e_-u*.80,e_+u*.80;z0=v['bay']+.03;h=1.35;ft=min(z0,v['yard'],*[float(x) for x in surf(np.array([q,w]))])-.1
                    net.post(q,.20,math.atan2(u[1],u[0]),z0+h,ft);net.post(w,.20,math.atan2(u[1],u[0]),z0+h,ft);GATE.append(dict(kind=kd,c=c,a=q,b=w,z=z0,h=h,n=np.array([-v['n'][0],v['n'][1]]),foot=ft));continue
            if not pp:GATE.append(dict(kind=kd,c=c,bad='找不到两头的墙'));continue
            _,i,j=min(pp);q,w=E[i].copy(),E[j].copy();L=np.hypot(*(w-q))
            if L<.9:continue
            u=(w-q)/L;z=surf(q+u*np.array([[.3*L],[.5*L],[.7*L]]));z0=float(np.median(z));gw_=[v for v in P['WAY'] if v.get('gate') is not None and np.hypot(v['gate'][0]-c[0],v['gate'][1]+c[1])<.5];z0=gw_[0]['bay']+.03 if gw_ else z0;h=1.35
            for e in(q,w):
                for m in we.query_ball_point(e,.7):
                    if wt[m//2]-z0<1.9:h=max(h,wt[m//2]+.22-z0)
            ft=min(z0,*[float(v) for v in surf(np.array([q,w]))])-.1
            n=np.array([u[1],-u[0]]);m=(q+w)/2;s=(P['_PT'].query(Point(m[0]+n[0]*1.5,-(m[1]+n[1]*1.5)),'dwithin',1.2)) if P['_PT'] is not None else []
            n=n if len(s) else -n
            net.post(q,.20,math.atan2(u[1],u[0]),z0+h,ft);net.post(w,.20,math.atan2(u[1],u[0]),z0+h,ft);GATE.append(dict(kind=kd,c=c,a=q,b=w,z=z0,h=h,n=n,foot=ft))
    # 平台边的挡墙
    LW=sh.STRtree([LineString(s[1:]).buffer(.42,cap_style='flat') for s in SG]) if SG else None;ST=[Point(w['p'][0],-w['p'][1]).buffer(.57 if w['typ']=='车位' else .8) for w in P['WAY'] if w['k']>1 or w['typ']!='车位'];stt=sh.STRtree(ST) if ST else None;ne=0
    HF_=[fl(h) for h in P['HG'].values()];HB_=[fl(h).buffer(.28,join_style=2) for h in P['HG'].values()];HT_=sh.STRtree(HB_)      # 贴着房子的一段不另外砌挡墙，房子自己的墙脚接到地
    for e in P['edges']():
        a,b=S([e['a'],e['b']]);L=np.hypot(*(b-a));u=(b-a)/L;cut=[(0.,L)];ln=LineString([a,b])
        for g in [HB_[k] for k in HT_.query(ln,'intersects') if ln.intersection(HB_[k]).length>.9 and HF_[k].contains(Point(*(np.array(ln.intersection(HB_[k]).centroid.coords[0])-np.array([e['n'][0],-e['n'][1]])*.36)))]+([LW.geometries[k] for k in LW.query(ln,'intersects')] if LW else [])+([ST[k] for k in stt.query(ln,'intersects')] if stt else []):
            for q in sh.get_parts(ln.intersection(g)):
                if q.length<.05:continue
                t=sorted((np.array(p)-a)@u for p in(q.coords[0],q.coords[-1]));cut=[r for x,y in cut for r in((x,min(y,t[0])),(max(x,t[1]),y)) if r[1]-r[0]>.25]
        hi,lo=e['hi'],e['lo'];nn=np.array([e['n'][0],-e['n'][1]]);m_=max(1,int(np.ceil((np.ptp(hi)-.05)/.35)))
        for x,y in cut:
            for k in range(m_):
                x0,y0=max(x,L*k/m_),min(y,L*(k+1)/m_)
                if y0-x0<.2:continue
                f=(np.arange(len(hi))+.5)/len(hi)*L;w=(f>=x0-.3)&(f<=y0+.3);w=w if w.any() else np.ones(len(f),bool);top=float(hi[w].max());mid=(a+b)/2+nn*.6;pm=Point(mid[0],-mid[1])
                safe=bool(ALL.contains(pm) or bayu.contains(pm));dr=top-float(lo[w].min());net.wall(a+u*x0+nn*.12,a+u*y0+nn*.12,top+.08,float(lo[w].min())-.15,THK,1. if dr>.55 and safe else 0.,'挡墙');ne+=1
    net.join();W=net.w
    if W:                      # 接好以后再量一次两边的地：脚不悬空，顶不被埋
        for _ in(0,1):
            m=np.array([w['a']+(w['b']-w['a'])*f for w in W for f in(.1,.5,.9)]);n=np.array([[w['b'][1]-w['a'][1],w['a'][0]-w['b'][0]] for w in W for f in range(3)]);n/=np.hypot(*n.T)[:,None];z=np.stack([surf(m+n*.35),surf(m-n*.35)]);lo=z.min(0).reshape(-1,3).min(1);hi=z.max(0).reshape(-1,3).max(1)
            for w,l,h in zip(W,lo,hi):
                w['foot']=min(w['foot'],float(l)-.12)
                if h>w['top']-.02 and h-w['top']<1.2:w['top']=round(float(h)+.06,3)
    net.even();sol=net.solids()
    if not P['APR'].is_empty and sol:         # 门口的地只铺到墙为止，墙外面不露出一条边
        ws=sh.STRtree([o['g'] for o in sol]);o_=[]
        for q in sh.get_parts(fl(P['APR'])):
            k=ws.query(q,'intersects');d=P['_df'](q,[ws.geometries[j] for j in k]) if len(k) else q
            o_+=[s for s in sh.get_parts(d) if s.geom_type=='Polygon' and s.area>.03 and not s.buffer(-.13).is_empty]
        P['APR']=fl(sh.union_all(o_)) if o_ else sh.Polygon();sh.prepare(P['APR'])
    return dict(net=net,sol=sol,gate=GATE,hedge=HEDGE,bad=net.check(sol))
