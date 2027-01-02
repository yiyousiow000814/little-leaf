
def prism(P,x0,x1,col,kind=1.1,ax=0,va=.03):
    """(y,z) 平面上的多边形，沿 x 拉开"""
    a=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)));P=P if a>0 else P[::-1];n=len(P)
    v=[(x0,*p) for p in P]+[(x1,*p) for p in P];f=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    U=[[(q[1],q[2]) for q in(v[e] for e in g)] for g in f[:2]]+[[(0,k*.07),(.07*3,k*.07),(.07*3,k*.07+x1-x0),(0,k*.07+x1-x0)] for k in range(n)]
    for k in range(2):U[k]=[(math.hypot(*np.subtract(p,P[0])),p[1]*.5) for p in(P[::-1] if k==0 else P)]
    H.add(v,f,vary(col,va),[(0,0,0)]*len(v),kind,U)
def roofg(tf,x0,y0,x1,y1,ev,rd,axis,eo,go,tc,hip=0,slate=False,tr=None,chim=None,cuts=(),eos=None):
    """axis v：屋脊往屋里走。eos=(u 大那边的出檐, u 小那边的出檐)。cuts：平面上要切掉的长方形 (u0,v0,u1,v1)"""
    eos=eos or (eo,eo)
    if axis=='v':
        tf=tf@M.Rotation(pi/2,4,'Z');x0,y0,x1,y1=y0,-x1,y1,-x0;chim=(chim[1],-chim[0],chim[3],chim[2]) if chim else None;cuts=[(b,-c,d,-a) for a,b,c,d in cuts]
    else:eos=eos[::-1]
    R8=np.random.default_rng(int(abs(x1*100+y1*10)));tc=np.array(tc,float);up_=.06;k=(rd-ev)/((y1-y0)/2);zr=rd+up_;m=(y0+y1)/2;zf=lambda y:zr-k*abs(y-m)
    U0,U1,V0,V1=x0-go,x1+go,y0-eos[0],y1+eos[1];w=lambda p:tuple(tf@V(tuple(float(q) for q in p)))
    E_=[((U0,V0,zf(V0)),(U1,V0,zf(V0)),(U1,m,zr),(U0,m,zr)),((U1,V1,zf(V1)),(U0,V1,zf(V1)),(U0,m,zr),(U1,m,zr))]
    SP,EX,LAP=.19,.205,.075;nx=4;PL=[]
    def add(P,F,c,mat,name,U=None,smooth=False):tris(name,[w(p) for p in P],F,c,mat,U,parent=None,smooth=smooth)
    for pi_,q in enumerate(E_):
        Q=[np.array(p) for p in q];a=Q[0];u=Q[1]-a;W_=np.linalg.norm(u);u=u/W_;n=np.cross(u,Q[2]-a);n/=np.linalg.norm(n);v=np.cross(n,u);H_=(Q[2]-a)@v;poly=Polygon([((p-a)@u,(p-a)@v) for p in Q]);PL.append((a,n));full=poly
        def pr(r_):
            R_=[]
            for px,py in((r_[0],r_[1]),(r_[2],r_[1]),(r_[2],r_[3]),(r_[0],r_[3])):d=np.array((px,py,a[2]-((px-a[0])*n[0]+(py-a[1])*n[1])/n[2]))-a;R_.append((d@u,d@v))
            return Polygon(R_).buffer(0)
        czq=None;CUT=None
        if chim:
            cu,cv,cw_,cd=chim;zc=pr((cu-cw_/2,cv-cd/2,cu+cw_/2,cv+cd/2))
            if zc.intersects(poly):czq=zc;full=poly.difference(zc)
        sd=[c for c in cuts if ((c[1]+c[3])/2<m)==(pi_==0)]
        if sd:CUT=unary_union([pr((c[0],max(c[1],m) if pi_ else c[1],c[2],c[3] if pi_ else min(c[3],m))) for c in sd]);CUT=CUT.union(unary_union([_sbox(*c.bounds) for c in [CUT]])).buffer(1e-4)
        bq=full.difference(CUT) if CUT is not None else full;T3=lambda P,h:[tuple(a+u*s+v*t+n*h) for s,t in P]
        # 望板：按切口分成长方形
        xs=sorted(set([0,W_]+[x for g in(CUT,czq) if g is not None for x in(max(0,g.bounds[0]),min(W_,g.bounds[2]))]))
        for xa,xb in zip(xs,xs[1:]):
            if xb-xa<.004:continue
            g=bq.intersection(_sbox(xa+1e-4,-1,xb-1e-4,99));
            for g_ in(g.geoms if hasattr(g,'geoms') else [g]):
                if g_.is_empty or g_.geom_type!='Polygon' or g_.area<1e-4:continue
                ps=list(g_.exterior.coords)[:-1];ps=ps if g_.exterior.is_ccw else ps[::-1];F=[(0,i,i+1) for i in range(1,len(ps)-1)]
                add(T3(ps,.004),F,tc*.62,'tile','rfbase',[ps[i] for f in F for i in f]);add(T3(ps,-.026),[f[::-1] for f in F],np.array(lin('8d7a62')),'wood','rfboard',[ps[i] for f in F for i in f[::-1]])
        P=[];F=[];C=[];UU=[];nr=int(H_/EX)+1
        for r in range(nr):
            y=r*EX-.035;y2=y+EX+LAP;off=SP*(.5 if r%2 else 0)+R8.uniform(-.004,.004);c0=off-SP
            while c0<W_+SP:
                cx=c0+SP/2;c0+=SP;g=SP/2-.0022;yo=y+R8.normal(0,.004);rc=.022
                # 下边两个角稍微磨圆
                sh=Polygon([(cx-g,yo+rc),(cx-g+rc*.3,yo+rc*.3),(cx-g+rc,yo),(cx+g-rc,yo),(cx+g-rc*.3,yo+rc*.3),(cx+g,yo+rc),(cx+g,y2),(cx-g,y2)])
                if y<0:clipg=poly.union(Polygon([(0,-.06),(W_,-.06),(W_,.01),(0,.01)])) if r==0 else poly
                else:clipg=poly
                if czq:clipg=clipg.intersection(full.union(Polygon([(0,-.06),(W_,-.06),(W_,.01),(0,.01)])))
                clipg=clipg.difference(CUT) if CUT is not None else clipg
                inside=clipg.contains(sh);col=tc*(1+R8.normal(0,.042))*(1+R8.normal(0,.012,3))*(1. if R8.random()>.07 else R8.uniform(.86,.93));tl=R8.uniform(0,.004);uo,vo=R8.uniform(0,40,2)
                hgt=lambda s,t:.012+tl+.034*(1-(t-yo)/(y2-yo))+.009*(1-((s-cx)/g)**2)
                if inside:
                    b=len(P);X=np.linspace(-1,1,nx)
                    for t_,cut in((0,1),(1,0),(2,0)):
                        for i,s_ in enumerate(X):
                            s=cx+s_*g;t=(yo+(rc*.75 if abs(s_)>.99 else 0)) if t_==0 else (yo+.05 if t_==1 else y2);P.append(tuple(a+u*s+v*t+n*hgt(s,t)));UU.append((s+uo,t+vo))
                    for rr_ in(0,1):
                        for i in range(nx-1):o=b+rr_*nx+i;F+=[(o,o+1,o+nx+1),(o,o+nx+1,o+nx)];C+=[col*(1.03 if rr_==0 else 1)]*2
                    b2=len(P)
                    for i,s_ in enumerate(X):
                        s=cx+s_*g;t=yo+(rc*.75 if abs(s_)>.99 else 0);h=hgt(s,t);P.append(tuple(a+u*s+v*t+n*h));P.append(tuple(a+u*s+v*(t+.002)+n*(h-.016)));UU+=[(s+uo,vo),(s+uo,vo+.016)]
                    for i in range(nx-1):o=b2+2*i;F+=[(o,o+1,o+3),(o,o+3,o+2)];C+=[col*.66]*2
                else:
                    gq=sh.intersection(clipg)
                    for g_ in (gq.geoms if hasattr(gq,'geoms') else [gq]):
                        if g_.geom_type!='Polygon' or g_.area<2e-5:continue
                        pc=list(g_.exterior.coords)[:-1];pc=pc if g_.exterior.is_ccw else pc[::-1];b=len(P);cen=g_.representative_point();pc2=[(cen.x,cen.y)]+pc
                        for s,t in pc2:P.append(tuple(a+u*s+v*t+n*hgt(s,t)));UU.append((s+uo,t+vo))
                        m_=len(pc);F+=[(b,b+1+i,b+1+(i+1)%m_) for i in range(m_)];C+=[col]*m_
                        b2=len(P)
                        for i in range(m_):
                            (s,t),(s2,t2)=pc[i],pc[(i+1)%m_]
                            if max(t,t2)<yo+.03 and abs(s2-s)>.01:
                                o=len(P)
                                for ss,tt in((s,t),(s2,t2)):h=hgt(ss,tt);P.append(tuple(a+u*ss+v*tt+n*h));P.append(tuple(a+u*ss+v*(tt+.002)+n*(h-.016)));UU+=[(ss+uo,vo),(ss+uo,vo+.016)]
                                F+=[(o,o+1,o+3),(o,o+3,o+2)];C+=[col*.66]*2
        add(P,F,np.array(C),'tile','rftiles',[UU[i] for f in F for i in f])
    zroof=lambda x,y:min(a[2]-((x-a[0])*n[0]+(y-a[1])*n[1])/n[2] for a,n in PL)
    def caps(p,q,n1,n2,r=.098,Ln=.34,cap0=True,cap1=False):
        p,q=np.array(p,float),np.array(q,float);d=q-p;L=np.linalg.norm(d);d/=L;up=n1+n2;up/=np.linalg.norm(up);s=np.cross(d,up);s/=np.linalg.norm(s);N=max(1,round(L/Ln));l=L/N;P=[];F=[];C=[];UU=[]
        for i in range(N):
            c=tc*(1+R8.normal(0,.05))*(1+R8.normal(0,.012,3));t0=i*l-.045 if i else -.03;t1=(i+1)*l;K=9;j=R8.normal(0,.003);vo=R8.uniform(0,40)
            rings=[(t0,r+.006,.018),(t0+.012,r+.010,.020),(t1,r-.008,.004)];b=len(P)
            for t,rr_,h in rings:
                for a_ in np.linspace(-.25,pi+.25,K):P.append(tuple(p+d*t+s*(rr_*math.cos(a_)+j)+up*(rr_*math.sin(a_)*.80+h)));UU.append((a_*r,t+vo))
            for g in(0,1):
                for e in range(K-1):o=b+g*K+e;F+=[(o,o+K,o+K+1),(o,o+K+1,o+1)];C+=[c]*2
            # 开口的厚边
            b=len(P)
            for rr_ in(r+.006,r-.010):
                for a_ in np.linspace(-.25,pi+.25,K):P.append(tuple(p+d*t0+s*(rr_*math.cos(a_)+j)+up*(rr_*math.sin(a_)*.80+.018)));UU.append((a_*r,rr_))
            for e in range(K-1):o=b+e;F+=[(o,o+1,o+K+1),(o,o+K+1,o+K)];C+=[c*.7]*2
        # 灰泥：填在脊瓦底下
        add(P,F,np.array(C),'tile','rfcap',[UU[i] for f in F for i in f],True);P=[];F=[]
        for t in(-.027 if cap0 else 0,L):
            for a_ in np.linspace(-.1,pi+.1,7):P.append(tuple(p+d*t+s*(r-.012)*math.cos(a_)+up*((r-.012)*math.sin(a_)*.78+.004)))
        for e in range(6):F+=[(e,e+7,e+8),(e,e+8,e+1)]
        for e in range(1,6):F+=[(0,e,e+1),(7,7+e+1,7+e)]
        F=F+[f[::-1] for f in F];add(P,F,np.array(lin('cdbfa2')),'plaster','rfmort')

    caps((U0+.0,m,zr-.005),(U1-.0,m,zr-.005),PL[0][1],PL[1][1],.104)
    # 山墙头：封檐板（中间竖着对接，没有洞）、瓦下面一条灰泥、檩条头
    wc=np.array(lin('85705a'));cs=math.cos(math.atan(k));dh=.20/cs
    def inc(x,y):return any(c[0]<x<c[2] and c[1]<y<c[3] for c in cuts)
    for xg,sg in((U0,-1),(U1,1)):
        for s in(-1,1):
            ye=V0+.0 if s<0 else V1-.0
            if inc(xg,ye-s*.05):
                c=[c for c in cuts if c[0]<xg<c[2]][0];ye=c[3] if s<0 else c[1]
            a_,b_=(xg-.030,xg+.004) if sg<0 else (xg-.004,xg+.030)
            prism([(m,zr-.030),(ye,zf(ye)-.030),(ye,zf(ye)-.030-dh*.86),(m,zr-.030-dh)],a_,b_,wc*1.04,1.1)
            prism([(m,zr+.050),(ye,zf(ye)+.050),(ye,zf(ye)-.034),(m,zr-.034)],*((xg-.014,xg+.035) if sg<0 else (xg-.035,xg+.014)),lin('cdbfa2'),.3)
    part('rfbarge',tf)
    for xg,xw,sg in((U0,x0,-1),(U1,x1,1)):
        L_=abs(xg-xw)-.02
        if L_<.08:continue
        for y in(m,(y0+m)/2,(y1+m)/2):box((L_,.13,.17),((xg+sg*-.02+xw)/2,y,zf(y)-.030-dh*.5-.06),axis=0,col=wc*.96,bev=.010,kind=1.1)
    part('rfpurlin',tf)
    # 两边屋檐：椽头、封檐板、水槽
    th=math.atan(k);GZo=-.045;go_=.070;K=9
    for c,sg,ov,yw in((V0,-1,eos[0],y0),(V1,1,eos[1],y1)):
        if ov<.10:continue
        z0=zf(c);seg=[(U0,U1)]
        for q in cuts:
            if q[1]<c-sg*.05<q[3]:seg=[g for s in seg for g in((s[0],min(s[1],q[0])),(max(s[0],q[2]),s[1])) if g[1]-g[0]>.05]
        for lo,hi in seg:
            ln=(ov+.02)/cs;N=max(1,int((hi-lo-.5)/.60))
            if hi-lo>.7:
                for i in range(N+1):
                    t=lo+.30+(hi-lo-.60)*i/N;box((.07,ln,.10),(t,c-sg*(ov+.0)/2,z0+k*ov/2-.026-.055/cs),rot=M.Rotation(-sg*th,3,'X'),axis=1,col=wc,bev=.008,kind=1.1)
            box((hi-lo,.026,.15),((lo+hi)/2,c,z0-.055),axis=0,col=wc*1.04,bev=.006,kind=1.);part('rfeave',tf)
            BK=globals().get('GUTBREAK');gs=[(lo,hi)] if not(BK and BK[0]==sg and lo<BK[1]<hi) else [(lo,BK[1]),(BK[2],hi)]
            for lo,hi in gs:
                prof=[(.056*math.cos(q),.056*math.sin(q)*1.05) for q in np.linspace(-.08,-pi+.08,K)];prof=[(.063,.006)]+prof+[(p[0]*.86,p[1]*.86+.004) for p in prof[::-1]];P=[];F=[];kk_=len(prof);cy=c+sg*go_
                for x in(lo-.01,hi+.01):P+=[(x,cy+o_*sg,z0+GZo+h) for o_,h in prof]
                for e in range(kk_):f=(e+1)%kk_;q=[(e,f,kk_+f),(e,kk_+f,kk_+e)];F+=q if sg>0 else [g[::-1] for g in q]
                add(P,F,np.array(GUT,float)[:3],'metal','rfgut',None,False)
                for x,sx in((lo-.01,-1),(hi+.01,1)): # 水槽两头的堵头
                    P=[(x,cy,z0+GZo)]+[(x,cy+.058*math.cos(q),z0+GZo+.060*math.sin(q)) for q in np.linspace(0,-pi,10)];F=[(0,i,i+1) for i in range(1,10)];F=F+[g[::-1] for g in F];P2=P;add(P2,F,np.array(GUT,float)[:3]*.95,'metal','rfgut',None,False)
                N=max(1,int((hi-lo)/.9))
                for i in range(N+1):
                    t=lo+.12+(hi-lo-.24)*i/N;pts=[(sg*q,h-.004) for q,h in [(-.07,.02)]+[(.062*math.cos(a_),.062*math.sin(a_)*1.05) for a_ in np.linspace(-pi+.2,0,7)]];tube([(t,cy+q,z0+GZo+h) for q,h in pts],.006,IRON,.1,6)
            part('rfhook',tf)
    if chim: # 烟囱脚的铅皮：贴着瓦面一圈，再往石头上翻起来 10 厘米
        cu,cv,cw_,cd=chim;b=.11;lead=np.array(lin('7d858c'));ring=[]
        co=[(cu-cw_/2,cv-cd/2),(cu+cw_/2,cv-cd/2),(cu+cw_/2,cv+cd/2),(cu-cw_/2,cv+cd/2)];ou=[(cu-cw_/2-b,cv-cd/2-b),(cu+cw_/2+b,cv-cd/2-b),(cu+cw_/2+b,cv+cd/2+b),(cu-cw_/2-b,cv+cd/2+b)];P=[];F=[];S=10
        for i in range(4):
            j=(i+1)%4;b0=len(P)
            for s in range(S+1):
                t=s/S;I=np.array(co[i])*(1-t)+np.array(co[j])*t;O=np.array(ou[i])*(1-t)+np.array(ou[j])*t;no=(O-I)/np.linalg.norm(O-I);nd={0:(0,-1),1:(1,0),2:(0,1),3:(-1,0)}[i];I2=I+np.array(nd)*.012
                P+=[(*O,zroof(*O)+.040),(*O,zroof(*O)+.062),(*I2,zroof(*I2)+.066),(*I2,zroof(*I2)+.17)]
            for s in range(S):
                for e in range(3):o=b0+4*s+e;F+=[(o,o+4,o+5),(o,o+5,o+1)]
        add(P,F,lead,'metal','rflead')
