# 从 roof82.py 拼出人字顶 roofg：瓦、脊瓦沿用，山墙头换成封檐板，旁边矮屋顶接进来的地方可以切掉
s=open('/tmp/w/roof82.py').read()
i=s.index("        P=[];F=[];C=[];UU=[];nr=");j=s.index("    zroof=");loop=s[i:j]
loop=loop.replace("                inside=clipg.contains(sh)","                clipg=clipg.difference(CUT) if CUT is not None else clipg\n                inside=clipg.contains(sh)")
loop=loop.replace("if chim:clipg","if czq:clipg")
k=s.index("    def caps(");l=s.index("    n_=[q[1]");caps=s[k:l].replace("        add(P,F,np.array(lin('cdbfa2')),'plaster'","        F=F+[f[::-1] for f in F];add(P,F,np.array(lin('cdbfa2')),'plaster'")
out='''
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
        if sd:CUT=unary_union([pr((c[0],max(c[1],m) if pi_ else c[1],c[2],c[3] if pi_ else min(c[3],m))) for c in sd]);CUT=CUT.union(unary_union([box_2(*c.bounds) for c in [CUT]])).buffer(1e-4)
        bq=full.difference(CUT) if CUT is not None else full;T3=lambda P,h:[tuple(a+u*s+v*t+n*h) for s,t in P]
        # 望板：按切口分成长方形
        xs=sorted(set([0,W_]+[x for g in(CUT,czq) if g is not None for x in(max(0,g.bounds[0]),min(W_,g.bounds[2]))]))
        for xa,xb in zip(xs,xs[1:]):
            if xb-xa<.004:continue
            g=bq.intersection(box_2(xa+1e-4,-1,xb-1e-4,99));
            for g_ in(g.geoms if hasattr(g,'geoms') else [g]):
                if g_.is_empty or g_.geom_type!='Polygon' or g_.area<1e-4:continue
                ps=list(g_.exterior.coords)[:-1];ps=ps if g_.exterior.is_ccw else ps[::-1];F=[(0,i,i+1) for i in range(1,len(ps)-1)]
                add(T3(ps,.004),F,tc*.62,'tile','rfbase',[ps[i] for f in F for i in f]);add(T3(ps,-.026),[f[::-1] for f in F],np.array(lin('8d7a62')),'wood','rfboard',[ps[i] for f in F for i in f[::-1]])
'''+loop+"    zroof=lambda x,y:min(a[2]-((x-a[0])*n[0]+(y-a[1])*n[1])/n[2] for a,n in PL)\n"+caps+'''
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
'''
t=s[s.index("    if chim: # 烟囱脚的铅皮"):];out+=t
open('/tmp/w/roofg.py','w').write(out.replace("box_2","_sbox"))
