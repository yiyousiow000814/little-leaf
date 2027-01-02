# 四坡瓦屋顶：底下一层木望板，瓦一片一片铺、在斜脊处切齐，脊上盖半圆瓦，四面都有水槽，烟囱脚一圈铅皮
def roof82(tf,x0,y0,x1,y1,ev,rd,axis,eo,go,tc,hip=0,slate=False,tr=None,chim=None):
    R8=np.random.default_rng(82);tc=np.array(tc,float);up_=.06;k=(rd-ev)/((y1-y0)/2);z0=ev-eo*k+up_;zr=rd+up_;m=(y0+y1)/2
    U0,U1,V0,V1=x0-go,x1+go,y0-eo,y1+eo;ra,rb=x0+hip,x1-hip;w=lambda p:tuple(tf@V(tuple(float(q) for q in p)))
    E_=[((U0,V0,z0),(U1,V0,z0),(rb,m,zr),(ra,m,zr)),((U1,V1,z0),(U0,V1,z0),(ra,m,zr),(rb,m,zr)),((U0,V1,z0),(U0,V0,z0),(ra,m,zr)),((U1,V0,z0),(U1,V1,z0),(rb,m,zr))]
    SP,EX,LAP=.19,.205,.075;nx=4;PL=[]
    def add(P,F,c,mat,name,U=None,smooth=False):
        tris(name,[w(p) for p in P],F,c,mat,U,parent=None,smooth=smooth)
    for pi_,q in enumerate(E_):
        Q=[np.array(p) for p in q];a=Q[0];u=Q[1]-a;W_=np.linalg.norm(u);u=u/W_;n=np.cross(u,Q[2]-a);n/=np.linalg.norm(n);v=np.cross(n,u);H_=(Q[2]-a)@v;poly=Polygon([((p-a)@u,(p-a)@v) for p in Q]);PL.append((a,n))
        full=poly
        if chim:
            cu,cv,cw_,cd=chim;cz=[]
            for su,sv in((-1,-1),(1,-1),(1,1),(-1,1)):
                px,py=cu+su*cw_/2,cv+sv*cd/2;pz=a[2]-((px-a[0])*n[0]+(py-a[1])*n[1])/n[2];cz.append(((np.array((px,py,pz))-a)@u,(np.array((px,py,pz))-a)@v))
            full=poly.difference(Polygon(cz).buffer(0))
        # 望板：上面涂成深瓦色，免得瓦缝发黑；下面是木板
        T3=lambda P,h:[tuple(a+u*s+v*t+n*h) for s,t in P];ps=list(poly.exterior.coords)[:-1];ps=ps if poly.exterior.is_ccw else ps[::-1];F=[(0,i,i+1) for i in range(1,len(ps)-1)]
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
                if chim:clipg=clipg.intersection(full.union(Polygon([(0,-.06),(W_,-.06),(W_,.01),(0,.01)])))
                inside=clipg.contains(sh);col=tc*(1+R8.normal(0,.042))*(1+R8.normal(0,.012,3))*(1. if R8.random()>.07 else R8.uniform(.86,.93));tl=R8.uniform(0,.004);uo,vo=R8.uniform(0,40,2)
                pw=w(a+u*cx+v*(yo+.10))
                if r==0 and globals().get('DBG'):print('PW',pi_,np.round(pw,2))
                if any(abs(pw[1]-q_[0])<.096 and abs(pw[0]-6-q_[1])<.082 for q_ in globals().get('PATCH',())):col=np.array(lin('d98a5f'))*R8.uniform(.94,1.05);tl=.006;globals()['PN']=globals().get('PN',0)+1;print('补瓦',PN)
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
    # 脊瓦：半圆，一片套一片，下面一条灰泥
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
        add(P,F,np.array(lin('cdbfa2')),'plaster','rfmort')
    n_=[q[1] for q in PL];lift=lambda p,h:tuple(np.array(p)+[0,0,h])
    caps((U0,V0,z0),(ra,m,zr),n_[0],n_[2]);caps((U1,V0,z0),(rb,m,zr),n_[3],n_[0]);caps((U0,V1,z0),(ra,m,zr),n_[2],n_[1]);caps((U1,V1,z0),(rb,m,zr),n_[1],n_[3]);caps((ra-.06,m,zr-.005),(rb+.06,m,zr-.005),n_[0],n_[1],.104)
    for x,s in((ra-.04,-1),(rb+.04,1)):dome((x,m,zr+.010),.118,(0,0,1),tc*.97,h=.75)
    part('rfknob',tf,{q:'tile' for q in('metal','stone','plaster','paint','wood','boards')})
    # 檐口四面：椽头、封檐板、水槽（四角接通）、水槽钩
    wc=np.array(lin('85705a'))
    for ax,c,lo,hi,sg in((0,V0,U0,U1,-1),(0,V1,U0,U1,1),(1,U0,V0,V1,-1),(1,U1,V0,V1,1)):
        ov=eo if ax==0 else go;sl=math.atan(k if ax==0 else (zr-z0)/(ra-U0));N=max(2,int((hi-lo)/.60));ln=(ov+.06)/math.cos(sl)
        for i in range(N+1):
            t=lo+.52+(hi-lo-1.04)*i/N;mid=c-sg*(ov+.02)/2;zc=z0+math.tan(sl)*(ov+.02)/2-.026-.055/math.cos(sl)
            if ax==0:box((.07,ln,.10),(t,mid,zc),rot=M.Rotation(-sg*sl,3,'X'),axis=1,col=wc,bev=.008,kind=1.1)
            else:box((ln,.07,.10),(mid,t,zc),rot=M.Rotation(sg*sl,3,'Y'),axis=0,col=wc,bev=.008,kind=1.1)
        L_=hi-lo;B=(L_,.026,.15) if ax==0 else (.026,L_,.15);at=((lo+hi)/2,c,z0-.055) if ax==0 else (c,(lo+hi)/2,z0-.055);box(B,at,axis=ax,col=wc*1.04,bev=.006,kind=1.)
    part('rfeave',tf)
    GZ=z0-.045;go_=.070;P=[];F=[];K=9;cor=[(U0-go_,V0-go_,-1,-1),(U1+go_,V0-go_,1,-1),(U1+go_,V1+go_,1,1),(U0-go_,V1+go_,-1,1)]
    prof=[(.056*math.cos(a_),.056*math.sin(a_)*1.05) for a_ in np.linspace(-.08,-pi+.08,K)];prof=[(.063,.006)]+prof+[(p[0]*.86,p[1]*.86+.004) for p in prof[::-1]]  # 外圈加内圈
    for cx,cy,sx,sy in cor:
        for o_,h in prof:P.append((cx+sx*o_,cy+sy*o_,GZ+h))
    kk_=len(prof)
    for i in range(4):
        j=(i+1)%4
        for e in range(kk_):f=(e+1)%kk_;F+=[(i*kk_+e,i*kk_+f,j*kk_+f),(i*kk_+e,j*kk_+f,j*kk_+e)]
    add(P,F,np.array(GUT,float)[:3],'metal','rfgut',None,False)
    for ax,c,lo,hi,sg in((0,V0-go_,U0,U1,-1),(0,V1+go_,U0,U1,1),(1,U0-go_,V0,V1,-1),(1,U1+go_,V0,V1,1)):
        N=int((hi-lo)/.9)
        for i in range(N+1):
            t=lo+.3+(hi-lo-.6)*i/N;pts=[(sg*q,h-.004) for q,h in [(-.07,.02)]+[(.062*math.cos(a_),.062*math.sin(a_)*1.05) for a_ in np.linspace(-pi+.2,0,7)]];tube([(t,c+q,GZ+h) if ax==0 else (c+q,t,GZ+h) for q,h in pts],.006,IRON,.1,6)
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
