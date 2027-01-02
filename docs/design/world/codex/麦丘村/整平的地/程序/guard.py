import sys;sys.path.insert(0,"/tmp/lv");import safe
# 院子和车位的边上，落差超过 55 厘米又没有高墙、树篱、栏杆、房子挡着的地方，补木栏杆
import json,sys,numpy as np,shapely as sh,shapely.geometry as s
from scipy.spatial import cKDTree
DB=0;_G={}
exec(compile('\n'.join(open('/tmp/lv/plan.py').read().split('U=np.array;')[0].split('\n')+['U=np.array;'+open('/tmp/lv/plan.py').read().split('U=np.array;')[1].split('\nSMALL=')[0]]),'top','exec'),_G)
SUR=_G['SUR']
def run(nm,write=True):
    f=f'/tmp/lv/data/{nm}/整平.json';J=json.load(open(f));H=json.load(open(f'/tmp/lv/data/{nm}/房子轮廓.json'));J['护栏横杆']=[q for q in J['护栏横杆'] if not q.get('补')];J['护栏柱子']=[q for q in J['护栏柱子'] if len(q)==3];J['树篱']=[h for h in J['树篱'] if not h.get('补')]
    po=lambda r:s.Polygon(r['外圈'],r.get('洞',[])).buffer(0);hs=[s.Polygon(x).buffer(0) for v in H.values() for x in (v if isinstance(v[0][0],list) else [v])]
    pl=[(po(o),o) for o in J['平台']+J['车位']];T=sh.STRtree([g for g,_ in pl]);WG=[(po(c),o['顶']) for o in J['墙'] for c in o['轮廓']];WT=sh.STRtree([g for g,_ in WG])
    LN=[l for o in J['墙'] for l in o['中线'] if len(l)>1];LT=sh.STRtree([s.LineString(l) for l in LN]) if LN else None
    way=[s.LineString([w['起点'],list(np.array(w['起点'])+np.array(w['朝院子'])*(w['长']+.3))]).buffer(.72) for w in J['台阶和小路']]+[s.LineString(w['柱子']).buffer(.35) for w in J['大门']]
    for w in J['门前台阶']:
        d=np.array(w['门'],float);o=np.array(w['朝外'],float);way.append(s.LineString([d,d+o*1.1]).buffer(.8))
        if '第一级' in w:a=np.array(w['第一级'],float);way.append(s.LineString([a,a+np.array(w['朝下走'])*.3*w['级数']]).buffer(.8))
    ok=hs+way+[s.LineString(h['两头']).buffer(.3) for h in J['树篱']]+[s.LineString(h['两头']).buffer(.12) for h in J['护栏横杆'] if h['两头'][0]!=h['两头'][1]];B=sh.STRtree(ok);NB=[];HD=[h['两头'] for h in J['树篱']];HE=np.array([e for h in HD for e in h]).reshape(-1,2);HZ=np.array([h['脚'] for h in J['树篱'] for _ in (0,1)]);RL=[s.LineString(h['两头']) for h in J['护栏横杆'] if h['两头'][0]!=h['两头'][1]];RT=sh.STRtree(RL) if RL else None
    holes=[s.Polygon(h).buffer(.3) for g,_ in pl for q in sh.get_parts(g) for h in q.interiors];HO=sh.STRtree(holes) if holes else None;ST=[po(o) for k in('门口的地','人行道铺到墙脚') for o in J[k]];SS=sh.STRtree(ST) if ST else None
    Z=[p for k in('门口的地','人行道铺到墙脚') for o in J[k] for p in o.get('点高',[])];q=np.load(f'/tmp/lv/data/{nm}/外面的地面.npz');A=np.r_[np.array(Z).reshape(-1,3),np.c_[q['V'],q['Z']]];K=cKDTree(A[:,:2])
    pz=lambda o,c:o['高']+(c[:,0]-o['中心'][0])*o['斜向东']+(c[:,1]-o['中心'][1])*o['斜向南'];P=[list(p) for p in J['护栏柱子']];new=0;nh=0;tot=0;where=[]
    tv,tz=q['V'][q['F']],q['Z'][q['F']];TT=sh.STRtree(sh.polygons(tv))
    def low(e):               # 外面整平过的地，量在三角形上
        z=np.full(len(e),np.nan);x_,y_=TT.query(sh.points(e),'intersects');a,b,c=(tv[y_,k] for k in range(3));d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]);d=np.where(abs(d)<1e-9,1e-9,d);p_=e[x_];s_=((p_[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(p_[:,1]-a[:,1]))/d;t_=((b[:,0]-a[:,0])*(p_[:,1]-a[:,1])-(p_[:,0]-a[:,0])*(b[:,1]-a[:,1]))/d
        z[x_]=tz[y_,0]+(tz[y_,1]-tz[y_,0])*s_+(tz[y_,2]-tz[y_,0])*t_;return z,np.isfinite(z)
    def out(c,n,i,d_):
        e=c+n*d_;dd,ix=K.query(e);z1,inl=low(e);z1=np.where(np.isfinite(z1),z1,np.where(dd<.5,A[ix,2],SUR(e[:,0],e[:,1])));x_,y_=T.query(sh.points(e),'intersects')
        for x,y in zip(x_,y_):
            if y!=i:z1[x]=pz(pl[y][1],c[x:x+1])[0]
        return z1,e,dd,inl
    def post(c,z):
        for p in P:
            if np.hypot(p[0]-c[0],p[1]-c[1])<.3:return np.array(p[:2])
        P.append([round(float(c[0]),3),round(float(c[1]),3),round(z,2),1]);return c
    for i,(g,o) in enumerate(pl):
        for p in sh.get_parts(g):
            if p.geom_type!='Polygon':continue
            for ring in [p.exterior]:
                r=sh.get_coordinates(ring.simplify(.06))
                ccw=ring.is_ccw
                for a,b in zip(r,r[1:]):
                    L=np.hypot(*(b-a))
                    if L<.3:continue
                    u=(b-a)/L;n=np.array([u[1],-u[0]])*(1 if ccw else -1)
                    if ring is not p.exterior:n=np.array([u[1],-u[0]])*(1 if ccw else -1)*-1
                    m=int(np.ceil(L/.2));t=(np.arange(m)+.5)*L/m;c=a+u*t[:,None];z0=pz(o,c);z1,e,dd,inl=out(c,n,i,.5);z9=out(c,n,i,1.1)[0];z1=np.fmax(z1,z9)      # 一条窄缝后面又是一样高的地，不算落差
                    bad=np.isfinite(z1)&(z0-z1>.55)&(z1>-50);free=np.isfinite(z1)&(z0-z1>.25)&(z1>-50)|~np.isfinite(z1);x_,_=B.query(sh.points(c),'dwithin',.3);bad[x_]=False;free[x_]=False
                    x_,y_=WT.query(sh.points(c+n*.1),'dwithin',.3);top=np.full(m,-99.)
                    for x,y in zip(x_,y_):top[x]=max(top[x],WG[y][1])
                    bad&=top<z0+.7
                    if HO is not None:x_,_=HO.query(sh.points(e),'intersects');bad[x_]=False
                    st=np.zeros(m,bool)            # 外面是山坡的：只在有挡土墙、落差超过 0.9 米的地方
                    if SS is not None:x_,_=SS.query(sh.points(e),'dwithin',.5);st[x_]=True
                    x_,y_=T.query(sh.points(e),'intersects');st[x_[y_!=i]]=True
                    st|=~inl&(dd>=.5);bad&=st|((top>-50)&(z0-z1>.9))
                    free&=top<z0+.7
                    if HO is not None:x_,_=HO.query(sh.points(e),'intersects');free[x_]=False
                    for _ in range(9):bad[1:]|=bad[:-1]&free[1:];bad[:-1]|=bad[1:]&free[:-1]
                    if DB and o.get('家')==DB:print(np.round(a,1),np.round(b,1),round(L,1),''.join('#' if q else '.' for q in bad),''.join('#' if q else '.' for q in free),np.round(z0-z1,1)[::4],np.round(top,1)[::4])
                    k=0
                    while k<m:
                        if not bad[k]:k+=1;continue
                        j=k
                        while j<m and bad[j]:j+=1
                        t0,t1=t[k]-L/m/2,t[j-1]+L/m/2
                        dbl=np.zeros(j-k,bool)
                        if RT is not None:x_,_=RT.query(sh.points(c[k:j]),'dwithin',.95);dbl[x_]=True
                        md=a+u*(t0+t1)/2;ml=s.LineString([a+u*t0,a+u*t1]).buffer(.05)
                        if any(l_.intersection(ml).length>.5*(t1-t0) for l_ in NB):k=j;continue
                        hd=[]
                        if len(HE):
                            for q_ in(a+u*t0,a+u*t1):w_=np.hypot(*(HE-q_).T);i_=int(w_.argmin());hd.append((HE[i_],HZ[i_]) if w_[i_]<1.7 and abs(HZ[i_]-z0[k])<.9 else None)
                        else:hd=[None,None]
                        if hd[0] and hd[1] and np.hypot(*(hd[0][0]-hd[1][0]))<.5*(t1-t0):hd=[None,None] if t1-t0>1.5 else hd
                        if hd[0] and hd[1] and np.hypot(*(hd[0][0]-hd[1][0]))<.3:k=j;continue
                        if t1-t0>.2 and any(hd) and not dbl.mean()>.5:       # 两边是树篱的，接着种树篱
                            on=(top[k:j]>-50).mean()>.5;off=.1 if on else -.2;z=float(max(z0[k:j].max(),top[k:j].max() if on else -99))
                            A_=hd[0][0] if hd[0] else a+u*t0+n*off;B_=hd[1][0] if hd[1] else a+u*t1+n*off;z=min([z]+[v[1]+.25 for v in hd if v])
                            J['树篱'].append(dict(两头=[np.round(A_,2).tolist(),np.round(B_,2).tolist()],脚=round(z,2),补=True));NB.append(s.LineString([A_,B_]).buffer(.6));nh+=1;k=j;continue
                        if t1-t0>.5 and not dbl.mean()>.6:
                            on=(top[k:j]>-50).mean()>.5;off=.1 if on else -.12;z=float(max(z0[k:j].max(),top[k:j].max() if on else -99));A_=post(a+u*t0+n*off,z);B_=post(a+u*t1+n*off,z);l=np.hypot(*(B_-A_))
                            if l>.25:
                                N=max(1,round(l/1.35))
                                for h in range(1,N):P.append([*np.round(A_+(B_-A_)*h/N,3).tolist(),round(z,2),1])
                                J['护栏横杆'].append(dict(两头=[np.round(A_,3).tolist(),np.round(B_,3).tolist()],脚=round(z,2),高=1.0,补=True));NB.append(s.LineString([A_,B_]).buffer(.6));new+=1;tot+=l;where.append((round(l,1),o.get('家'),*np.round((A_+B_)/2,1).tolist(),round(float(np.nanmax(z0[k:j]-z1[k:j])),1)))
                        k=j
    HL=[(s.LineString(h['两头']),h) for h in J['树篱'] if h['两头'][0]!=h['两头'][1]];bad_=set()           # 矮一截的短树篱头不要；埋在树篱里的短栏杆不要
    HT_=sh.STRtree([q for q,_ in HL]) if HL else None;HE_=cKDTree(np.array([e for _,g_ in HL for e in g_['两头']],float)) if HL else None
    for i,(l_,h) in enumerate(HL):
        if l_.length<.95 and any(j!=i and HL[j][0].distance(l_)<.25 and HL[j][1]['脚']-h['脚']>.3 for j in HT_.query(l_,'dwithin',.25)):bad_.add(id(h))
    for h in J['护栏横杆']:            # 两头都是树篱的一小段栏杆：接着种树篱
        if h['两头'][0]==h['两头'][1] or s.LineString(h['两头']).length>2.6:continue
        m_=[[HL[j][1] for j in sorted({k//2 for k in HE_.query_ball_point(v,.3)}) if id(HL[j][1]) not in bad_ and abs(HL[j][1]['脚']-h['脚'])<.45] for v in map(np.array,h['两头'])] if HL else [[],[]]
        if m_[0] and m_[1] and m_[0][0] is not m_[1][0]:J['树篱'].append(dict(两头=h['两头'],脚=max(m_[0][0]['脚'],m_[1][0]['脚']),补=True))
    J['树篱']=[h for h in J['树篱'] if id(h) not in bad_];HU=sh.STRtree([s.LineString(h['两头']).buffer(.38) for h in J['树篱'] if h['两头'][0]!=h['两头'][1]]);cutr=[]
    for h in J['护栏横杆']:
        l_=s.LineString(h['两头'])
        if .05<l_.length<2.6 and l_.intersection(sh.union_all([HU.geometries[j] for j in HU.query(l_,'intersects')])).length>.55*l_.length:cutr.append(h)
    if cutr:
        keep=[h for h in J['护栏横杆'] if not any(h is c for c in cutr)];KR=sh.STRtree([s.LineString(h['两头']) for h in keep]);CR=sh.union_all([s.LineString(h['两头']).buffer(.1) for h in cutr]);J['护栏横杆']=keep;P=[q for q in P if not (CR.contains(s.Point(q[:2])) and not len(KR.query(s.Point(q[:2]),'dwithin',.1)))]
    RQ=[h for h in J['护栏横杆'] if np.hypot(h['两头'][0][0]-h['两头'][1][0],h['两头'][0][1]-h['两头'][1][1])>.7];EN=[(h,k) for h in RQ for k in(0,1)];js=0      # 两段栏杆的头隔着几十厘米、一样高：接成一根柱子
    if EN:
        XY=np.array([h['两头'][k] for h,k in EN],float);ET=cKDTree(XY);used=set();PX=np.array([q[:2] for q in P],float);PK=cKDTree(PX);gone=set();add=[]
        for x,y in sorted(ET.query_pairs(.42),key=lambda t:np.hypot(*(XY[t[0]]-XY[t[1]]))):
            if x in used or y in used or EN[x][0] is EN[y][0] or abs(EN[x][0]['脚']-EN[y][0]['脚'])>.08 or np.hypot(*(XY[x]-XY[y]))<.02:continue
            used|={x,y};m=(XY[x]+XY[y])/2
            for v in(x,y):
                gone|={j for j in PK.query_ball_point(XY[v],.12)};EN[v][0]['两头'][EN[v][1]]=np.round(m,3).tolist()
            add.append([*np.round(m,3).tolist(),max(EN[x][0]['脚'],EN[y][0]['脚']),1]);js+=1
        P=[q for j,q in enumerate(P) if j not in gone]+add
    ne=0;PT=cKDTree(np.array([q[:2] for q in P])) if P else None       # 横木的两头都要有柱子、墙或者房子
    st_=hs+[g for g,_ in WG]+[s.Point(q).buffer(.25) for w in J['大门'] for q in w['柱子']];STT=sh.STRtree(st_);tp=[9e9]*len(hs)+[t for _,t in WG]+[w['地高']+1.4 for w in J['大门'] for q in w['柱子']]
    for h in J['护栏横杆']:
        for q in h['两头']:
            if min((np.hypot(a[0]-q[0],a[1]-q[1]) for a in P[-400:]),default=9)<.14 or PT is not None and PT.query(q)[0]<.14:continue
            if any(tp[j]>h['脚']+.85 for j in STT.query(s.Point(q),'dwithin',.06)):continue
            P.append([q[0],q[1],h['脚'],1]);ne+=1
    print(nm,'栏杆头补柱子',ne,'接起来',js)
    J['护栏柱子']=P
    if write:json.dump(J,open(f,'w'),ensure_ascii=False,separators=(',',':'))
    print(nm,'补的栏杆',new,'段',round(tot),'米 树篱',nh,sorted(where,key=lambda t:-t[0])[:14])
if __name__=='__main__':
    for nm in sys.argv[1:]:run(nm)
