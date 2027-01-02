# 枝下面吊着的 40 间：重量怎么传。活的粗气根从大枝底面长出来，直直往下，根尾抱住地板下的大木梁。每一根都算受力
import json,math,random,sys
import numpy as np
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
r2=lambda x:round(float(x),2);r3=lambda x:round(float(x),3)
G_=9.81;EDGE=.86;LEAN=.16;KP=dict(屋=2.6,顶=.8,台=2.6)     # kN/m2：一层楼（木头、家具、人）；屋顶（叶、苔、雨）；门前的木台（木头和站满的人）
SR,SB=2.5,9.                               # MPa：活根长年拉着只用 2.5（湿木头拉断约 40 以上）；大木梁弯曲用 9
SK=.94
J=json.load(open('位置.json'));WD=[];WN=[]
for k,w in enumerate(J['木头']):
    q=np.array(w['点']);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:3],axis=0),axis=1))];t=np.arange(0,u[-1],.5);WD.append(np.column_stack([np.interp(t,u,q[:,i]) for i in range(4)]));WN+=[k]*len(t)
WD=np.concatenate(WD);WN=np.array(WN)
PTS=np.concatenate([np.column_stack([np.array(w['中线'],float)[:,1:4],np.full(len(w['中线']),w['宽']/2)]) for w in J['走法']])
HB=[(b['编号'],b['地板中心'],b['高']) for b in J['屋']]
def under(x,y,zmin,WD=WD,WN=WN):     # 正上方大枝的底面（真的树皮，0.94 半径）
    d=np.hypot(WD[:,0]-x,WD[:,1]-y);R=WD[:,3]*SK;m=(d<R*EDGE)&(WD[:,3]>1.2)
    if not m.any():return None
    lo=WD[m,2]-np.sqrt(R[m]**2-d[m]**2);k=np.flatnonzero(m);ok=lo>zmin
    if not ok.any():return None
    j=k[ok][np.argmin(lo[ok])];z=lo[ok].min();return z,int(WN[j])
DBG=len(sys.argv)>1;BAD=[]
def one(s,say=False):
    i=s['古树上'];W=s['外观'];P=s['位置'];og=P['门面正中'];cc=P['往右'];iv=P['往屋里'];z0=P['一楼地板海拔'];wo=lambda u,v:(og[0]+cc[0]*u+iv[0]*v,og[1]+cc[1]*u+iv[1]*v);loc=lambda x,y:((x-og[0])*cc[0]+(y-og[1])*cc[1],(x-og[0])*iv[0]+(y-og[1])*iv[1])
    R=random.Random(i*17+3);O=[Polygon(b['边']) for b in W['屋身']];U=unary_union(O);B0=O[0];n=len(O);G=W['门前'];D=Polygon(G['边']).buffer(0);FL=unary_union([U,D]).buffer(.03);top=max(p[2] for p in W['屋身'][-1]['屋脊']);wt=W['屋身'][-1]['底']+2.45
    dm=next(d for d in s['里面'][0]['门'] if d['种']=='大门')['中'];gp=G['门前的点'];ends=[e[:2] for e in G.get('桥头',[])]
    way=unary_union([LineString([(dm[0],dm[1]-.1),(dm[0],dm[1]-.8),e]).buffer(.5) for e in [gp]+ends]+[Point(dm).buffer(.95)]+[Point(e).buffer(.75) for e in ends])
    win=[(l,v['中'],v['宽']) for l,Q in enumerate(s['里面']) for v in Q['窗']]
    shw=unary_union([Point()]+[LineString([v['中'],(v['中'][0],v['中'][1]-3)]).buffer(v['宽']/2+.35,cap_style=2) for v in s['里面'][0]['窗'] if v['样']=='店窗'])
    put=unary_union([Point(m['心']).buffer(max(m['宽'],m['深'])*.5) for m in G['摆']]) if G['摆'] else Polygon()
    # 重量：每 0.25 米一格
    x0,y0,x1,y1=FL.bounds;g=np.array([(a,b) for a in np.arange(x0,x1,.25) for b in np.arange(y0,y1,.25)]);import shapely
    pt=shapely.points(g);q=sum(shapely.contains(o,pt)*KP['屋'] for o in O)+shapely.contains(O[-1],pt)*KP['顶']+(shapely.contains(D,pt)&~shapely.contains(B0,pt))*KP['台'];m=q>0;g=g[m];q=q[m]*.0625;T=q.sum()+4.*len(ends);c=(g*q[:,None]).sum(0)/q.sum()
    near=[h for h in HB if h[0]!=i and math.dist(h[1][:2],wo(*c))<16 and h[1][2]>z0-3]
    cw=wo(*c);sel=(np.hypot(WD[:,0]-cw[0],WD[:,1]-cw[1])<WD[:,3]+16)&(WD[:,2]>z0-5)&(WD[:,2]<z0+75);wd,wn=WD[sel],WN[sel];PN=PTS[(np.hypot(PTS[:,0]-cw[0],PTS[:,1]-cw[1])<20)&(PTS[:,2]>z0+1.2)&(PTS[:,2]<z0+60)];memo={}
    def root(p,r,why=None):      # 这一点能不能有一根：往上直不直、碰不碰到屋子、窗、路
        pp=Point(p)
        if way.distance(pp)<r+.02 or put.distance(pp)<r or B0.distance(pp)<r+.03:return why.append('路') if why is not None else None
        for l,v,w in win:
            if math.dist(p,v)<w/2+r+.15:return why.append('窗') if why is not None else None
        if shw.distance(pp)<r:return why.append('店窗') if why is not None else None
        x,y=wo(*p);best=None
        for a in range(0,17,2):
            for f in ([0] if a==0 else np.linspace(0,2*math.pi,10,endpoint=False)):
                dx=a*.25;X,Y=x+dx*math.cos(f),y+dx*math.sin(f);t=under(X,Y,z0+top+.8,wd,wn)
                if t is None:continue
                h=t[0]-z0;ln=dx/h
                if ln>LEAN:continue
                L=lambda z_:loc(x+(X-x)*z_/h,y+(Y-y)*z_/h)
                if any(O[l].distance(Point(L(b['底']+e)))<r+.02 for l,b in enumerate(W['屋身']) for e in(0,b['墙高'])):continue
                zz=np.arange(1.,h-.5,1.);A=np.column_stack([x+(X-x)*zz/h,y+(Y-y)*zz/h,z0+zz])
                near_p=PN[np.hypot(PN[:,0]-x,PN[:,1]-y)<6]
                if len(near_p):
                    d=np.hypot(A[:,None,0]-near_p[None,:,0],A[:,None,1]-near_p[None,:,1]);v=A[:,None,2]-near_p[None,:,2]
                    if ((d<near_p[None,:,3]+r+.1)&(v>-.6)&(v<2.3)).any():continue
                if any(((np.hypot(A[:,0]-o[0],A[:,1]-o[1])<5.2)&(A[:,2]>o[2]-1.)&(A[:,2]<o[2]+H+.5)).any() for _,o,H in near):continue
                if best is None or ln<best[0]:best=(ln,(X,Y,t[0]),t[1],h)
            if best:break
        return best
    ob0=[]
    for m_ in G['摆']:
        e=math.radians(m_['朝'])+math.pi/2;W1,H1=m_['宽']/2,m_['深']/2;ob0.append(Polygon([(m_['心'][0]+math.cos(e)*W1*i_-math.sin(e)*H1*j_,m_['心'][1]+math.sin(e)*W1*i_+math.cos(e)*H1*j_) for i_,j_ in((1,1),(-1,1),(-1,-1),(1,-1))]))
    A0=unary_union([D.buffer(.05).difference(B0),LineString([dm,(dm[0],dm[1]-.4)]).buffer(.5)]).difference(unary_union(ob0))
    def walk(ps,r=.32):          # 0.58 米宽的身体从每个桥头走到门
        A=A0.difference(unary_union([Point(p).buffer(r) for p in ps])).buffer(-.29)
        return all(any(q_.distance(Point(dm[0],dm[1]-.45))<.15 and q_.distance(Point(e))<.95 for q_ in getattr(A,'geoms',[A])) for e in [gp]+ends)
    rr=.26 if n==1 else .3;res=[];ring={}
    for th in np.arange(0,math.pi,math.pi/15):
        e=np.array([math.cos(th),math.sin(th)]);N=np.array([-e[1],e[0]]);o0=c@N;cand=[]
        for off in np.arange(-5.5,5.6,.5):
            jt=R.uniform(-.09,.09);e_=np.array([math.cos(th+jt),math.sin(th+jt)]);p0=c+N*off;l=LineString([p0-e_*12,p0+e_*12]);x_=l.intersection(B0)
            if x_.is_empty or x_.length<1.6:
                if x_.is_empty:continue
            xs=[np.array(k)@e_ for k in LineString(x_.envelope.exterior.coords).coords] if 0 else [np.dot(np.array(k)-p0,e_) for ge in getattr(x_,'geoms',[x_]) for k in ge.coords];a,b=min(xs),max(xs);E=[]
            for sg,t in((-1,a),(1,b)):
                got=None
                if len(E)==1 and not E[0]:E.append(None);continue
                for ex in np.arange(rr+.05,2.1,.15):
                    p=p0+e_*(t+sg*ex);k=root(tuple(p),rr)
                    if k:got=(p,k,ex);break
                E.append(got)
            if all(E):cand.append((off,E,e_))
        import itertools
        for nb in((2,) if n==1 else (2,3)):
            for S in itertools.combinations(cand,nb):
                of=[k[0] for k in S]
                if min(np.diff(of))<1.7 or of[0]>-.5 or of[-1]<.5:continue
                pr=(g-c)@N;ov=max(of[0]-pr.min(),pr.max()-of[-1]);al=np.zeros((len(g),nb))
                a=np.clip(np.searchsorted(of,pr)-1,0,nb-2);o_=np.array(of);f=(pr-o_[a])/(o_[a+1]-o_[a]);jj=np.arange(len(g));al[jj,a]+=1-f;al[jj,a+1]+=f
                F=[];M=[];Le=[]
                for k,(off,E,e_) in enumerate(S):
                    a,b=[E[z][0]@e_ for z in(0,1)];L=b-a;w=q*al[:,k];x=g@e_-a;fb=(w*x).sum()/L;fa=w.sum()-fb;F+=[fa,fb];Le.append(L);M.append(max(abs(fa*X-(w*np.maximum(X-x,0)).sum()) for X in np.linspace(.1*L,.9*L,9)))
                if min(F)<.05*T:continue
                ln=[E[z][1][0] for _,E,_ in S for z in(0,1)];ex=[E[z][2] for _,E,_ in S for z in(0,1)]
                db=[(32*x*1e3/(math.pi*SB*1e6))**(1/3) for x in M]
                res.append((max(0,max(db)-.5)*30+max(0,ov-1.8)*3+sum(ln)*6+sum(ex)*.8+max(F)/T*6+(nb-2)*(.9 if T<30 else .3 if T<36 else -1.2)+R.random()*.9,S,F,db,Le,ov))
    if not res:return None
    res.sort(key=lambda k:k[0]);got=next((k for k in res if walk([E[z][0] for _,E,_ in k[1] for z in(0,1)])),None)
    if got is None:return None
    co,S,F,db,Le,ov=got;nb=len(S);RT=[];BM=[];f_=T/sum(F)
    jo=.11                                         # 横着的小木梁，半径
    for k,(off,E,e_) in enumerate(S):
        rb=max(.2,db[k]/2*1.04);zb=-.14-2*jo-rb;ids=[]
        for z in(0,1):
            p,b,ex=E[z];fk=F[2*k+z]*f_;need=math.sqrt(fk*1e3/(SR*1e6)/math.pi);h=b[3];r=min(rr,max(need*1.05,R.choice([.15,.18,.22,.26,.3])));up=loc(*b[1][:2]);sw=math.pi*r*r*1.35*h*9.   # 自己的重量
            top_r=min(.62,max(r*R.uniform(1.25,1.6),math.sqrt((fk+sw)*1e3/(SR*1e6)/math.pi)))
            ids.append(len(RT)+1);RT.append(dict(号=len(RT)+1,上=[r2(up[0]),r2(up[1]),r2(h)],下=[r2(p[0]),r2(p[1]),r2(zb)],粗=r2(r),上头粗=r2(top_r),几股=R.choice([2,3,3,4]),绕一圈=r2(R.uniform(7,13)),长在=J['木头'][b[2]]['名'],受力吨=r2(fk/G_),拉应力=r2((fk+sw)*1e3/(math.pi*top_r**2)/1e6),斜=r2(math.degrees(math.atan(b[0])))))
        a,b=[E[z][0] for z in(0,1)];oh=[R.uniform(.45,.85) for _ in'12'];BM.append(dict(从=[r2(v) for v in a-e_*oh[0]]+[r2(zb)],到=[r2(v) for v in b+e_*oh[1]]+[r2(zb)],粗=r2(rb),挂在=ids,弯应力=r2(max(0,db[k]**3*SB/(2*rb)**3))))
    # 伸得太远的桥头：两边各一条细一点的气根，提着一根短横木
    N0=np.array([-S[0][2][1],S[0][2][0]]);of=[(np.array(E[0][0])-c)@N0 for _,E,_ in S]+[(np.array(E[1][0])-c)@N0 for _,E,_ in S]
    global EDGE;ED0=EDGE;EDGE=.975;DN=[]
    for e_ in ends:
        v=(np.array(e_)-c)@N0;x=max(v-max(of),min(of)-v)
        if x<2.3:continue
        if any(Point(e_).distance(l)<1.9 for l in DN):continue
        EX=D.buffer(.13).exterior;Cn=[]
        for t_ in np.arange(0,EX.length,.25):
            p_=EX.interpolate(t_)
            if p_.distance(Point(e_))<4.5 and ((np.array([p_.x,p_.y])-c)@N0)*np.sign(v)>abs(max(of) if v>0 else min(of))+1.2:
                k_=root((p_.x,p_.y),.1)
                if k_:Cn.append((np.array([p_.x,p_.y]),k_))
        best=None
        for q1,q2 in __import__('itertools').combinations(Cn,2):
            l_=math.dist(q1[0],q2[0])
            if not 1.8<l_<5.2:continue
            g_=LineString([q1[0],q2[0]]);co_=g_.distance(Point(e_))+.25*l_+(0 if D.buffer(.05).intersection(g_).length>l_*.55 else 9)
            if g_.distance(Point(e_))<1.9 and co_<9 and (best is None or co_<best[0]):best=(co_,q1,q2)
        if best is None:BAD.append((i,'桥头太远又没地方加根',r2(x),len(Cn)));continue
        (a,ka),(b,kb)=best[1:];l_=math.dist(a,b);w=(b-a)/l_;DN.append(LineString([a,b]));rb=max(.1,(32*l_*1e3*(x*1.7*KP['台']*.6+4)/4/(math.pi*SB*1e6))**(1/3)/2)
        fk=(x*1.7*KP['台']*.6+4)/2;ids=[]
        for t_,k_ in((a,ka),(b,kb)):
            up=loc(*k_[1][:2]);h=k_[3];ids.append(len(RT)+1);RT.append(dict(号=len(RT)+1,上=[r2(up[0]),r2(up[1]),r2(h)],下=[r2(t_[0]),r2(t_[1]),r2(-.15-rb)],粗=.1,上头粗=.14,几股=2,绕一圈=r2(R.uniform(5,8)),长在=J['木头'][k_[2]]['名'],受力吨=r2(fk/G_),拉应力=r2((fk+math.pi*.0135*h*9)*1e3/(math.pi*.14**2)/1e6),斜=r2(math.degrees(math.atan(k_[0]))),桥头的=True))
        BM.append(dict(从=[r2(v) for v in a-w*.25]+[r2(-.15-rb)],到=[r2(v) for v in b+w*.25]+[r2(-.15-rb)],粗=r2(rb),挂在=ids,弯应力=r2(fk*2e3*l_/4/(math.pi*(2*rb)**3/32)/1e6)))
    EDGE=ED0
    # 横梁：搁在大梁上面，托住整块地板
    e=S[0][2];N=np.array([-e[1],e[0]]);JO=[];v0=(g@e).min();v1=(g@e).max();m=max(3,round((v1-v0)/1.25))
    for j in range(m):
        t=v0+.25+(v1-v0-.5)*j/(m-1)+R.uniform(-.12,.12);l=LineString([e*t-N*20,e*t+N*20]).intersection(FL.buffer(-.08))
        for l_ in getattr(l,'geoms',[l]):
            if l_.length>.9:JO.append([[r2(x),r2(y),r2(-.14-jo)] for x,y in l_.coords])
    LO=[]
    for t in R.sample(RT,min(len(RT),R.choice([2,2,3]))):     # 不受力的细藤：松松垂着
        a=R.uniform(0,6.28);d=R.uniform(.5,1.1);pu=[t['上'][0]+d*math.cos(a),t['上'][1]+d*math.sin(a)];l=R.uniform(.25,.7)*(t['上'][2]-top)
        LO.append(dict(上=[r2(pu[0]),r2(pu[1]),t['上'][2]],长=r2(l),粗=r2(R.uniform(.015,.03)),叶=True))
    W['托']=dict(种='活的粗气根从大枝底面长出来，直直往下，根尾抱住地板下的大木梁',总重吨=r2(T/G_),气根=RT,大梁=BM,小梁=JO,小梁粗=jo,细藤=LO)
    if BAD:print(BAD,flush=True);BAD.clear()
    return dict(i=i,n=n,T=T/G_,nb=nb,粗=[t['粗'] for t in RT],斜=max(t['斜'] for t in RT),梁=[b['粗'] for b in BM],跨=max(Le),挑=ov,离墙=[r2(E[z][2]) for _,E,_ in S for z in(0,1)],高=[t['上'][2] for t in RT])
if __name__=='__main__':
    from multiprocessing import Pool
    S=json.load(open('spec.json'));K=[k for k,s in S.items() if s['凹处']=='枝下面' and (len(sys.argv)<2 or str(s['古树上']) in sys.argv[1:])]
    def f(k):
        global EDGE
        s=S[k];r=None
        for EDGE in(.86,.93,.975):
            r=r or one(s)
        return k,s['外观']['托'],r,s['古树上']
    with Pool(4) as p:
        for k,t,r,i in p.imap_unordered(f,K):
            print(i,'没有办法' if r is None else {a:(round(b,2) if isinstance(b,float) else b) for a,b in r.items() if a!='i'},flush=True)
            if r:S[k]['外观']['托']=t
    json.dump(S,open('spec.json','w'),ensure_ascii=False)
