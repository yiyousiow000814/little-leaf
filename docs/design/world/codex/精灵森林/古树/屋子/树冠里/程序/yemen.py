"""叶门：给每一处拨开叶子或藤的地方，写出每根细枝、每条藤的数字，再用一个走过去的人检查。
用法 yemen.py 位置.json 出.json   叶门一行 = [x, y, 高, 路的方向(弧度), 路宽, 高度, 叶 或 藤]
门的小坐标：u 往右，v 往前（顺着路），z 离路面的高。"""
import json,math,random,sys
身=.29;让=.75        # 人的半径；枝梢让到离人中心多远
def grow(R,A,B,bow,n=7):          # 从 A 到 B 的一根活枝：先慢慢弯，再有一两个小拐，不是直的
    k1,k2=R.uniform(-1,1),R.uniform(-1,1);L=math.dist(A,B);P=[]
    for j in range(n):
        t=j/(n-1);e=math.sin(math.pi*t);q=[A[i]+(B[i]-A[i])*t for i in range(3)];kn=R.uniform(-.022,.022)*L*(0<j<n-1)
        P.append([q[0]+kn*.4,q[1]+k1*.07*L*e+kn,q[2]+bow*L*e+k2*.03*L*math.sin(2*math.pi*t)+kn])
    return P
def door(i,g):
    x,y,h,a,w,H,k=g;R=random.Random(i*101+7);hw=w/2;厚=R.uniform(.7,1.8) if k=='叶' else R.uniform(.3,.7);M=[];T=[];V=[];C=[]
    r=lambda v:round(v,3);rr=lambda P:[[r(c) for c in p] for p in P]
    if k=='叶':
        # 先有两到四根母枝从叶团里长出来，细枝成簇长在母枝上，近梢处再分小杈
        side=R.choice((-1,1));ms=[side,-side]+[R.choice((-1,1)) for _ in range(R.randint(0,2))]
        for m_,e in enumerate(ms):
            o=hw+R.uniform(1.5,2.6);A=[e*(o+R.uniform(.6,1.4)),R.uniform(-厚/2,厚/2),R.uniform(-1.4,.4)];B=[e*(hw+R.uniform(.1,.9)),A[1]+R.uniform(-.5,.5),R.uniform(2.6,H+1.4)]
            P=grow(R,A,B,0,9);[p.__setitem__(0,p[0]+e*.7*math.sin(math.pi*j/8)) for j,p in enumerate(P)];M.append(dict(线=rr(P),根粗=r(R.uniform(.07,.13)),梢粗=.02))
            for c in [.97]+[R.uniform(.15,.93) for _ in range(R.randint(4,6))]:          # 一簇
                for _ in range(R.choice((1,2,2,3,4))):
                    t=min(.99,max(.08,c+R.gauss(0,.05)))*8;j=min(7,int(t));S=[P[j][q]+(P[j+1][q]-P[j][q])*(t-j) for q in range(3)]
                    long=R.random()<.74;tip=e*(R.uniform(-.38,.3) if long else R.uniform(.3,1.));z=max(.12,S[2]+R.uniform(-1.0,.8)+(.25 if S[2]<.5 else 0));Bp=[tip,S[1]+R.uniform(-.55,.55),z]
                    if math.dist(S,Bp)<.5:continue
                    L=grow(R,S,Bp,R.uniform(-.04,.16));T.append(dict(线=rr(L),边=e,根粗=r(.008+.007*math.dist(S,Bp)),叶长=r(R.uniform(.15,.28))))
                    for _ in range(R.choice((0,1,1,2))):
                        q=R.uniform(.35,.8);jj=int(q*6);D=L[jj];l=math.dist(S,Bp)*(1-q)*R.uniform(.5,.95)+.12
                        th=R.uniform(.45,1.05)*R.choice((-1,1));dx=-e*l*math.cos(th);T.append(dict(线=rr(grow(R,D,[D[0]+dx,D[1]+R.uniform(-.3,.3)*l,max(.1,D[2]+l*math.sin(th))],.03,5)),边=e,根粗=r(.006+.006*l),叶长=r(R.uniform(.11,.2)),接在=len(T)-1,接处=r(jj/6)))
                        if T[-1]['接在']!=len(T)-2:T[-1]['接在']=next(q_ for q_ in range(len(T)-2,-1,-1) if '接在' not in T[q_])
        for c in [R.uniform(-hw-.8,hw+.8) for _ in range(R.randint(3,5))]:      # 上面垂下来的也成簇，长短差很多
            for _ in range(R.randint(1,4)):
                u=c+R.gauss(0,.16);zt=H+R.uniform(1.3,2.3);l=R.uniform(.7,zt-1.0);v=R.uniform(-厚/2,厚/2)
                T.append(dict(线=rr(grow(R,[u,v,zt],[u+R.uniform(-.3,.3),v+R.uniform(-.2,.2),zt-l],0)),边=1 if u>0 else -1,根粗=r(.008+.006*l),叶长=r(R.uniform(.12,.24)),垂下=True))
        n=R.randint(1,4)
    else:n=R.randint(9,16)
    cs=[R.uniform(-hw-.5,hw+.5) for _ in range(max(1,n//3))]+[R.uniform(-.35,.35)]*(2 if k=='藤' else 1)
    for _ in range(n):
        u=R.choice(cs)+R.gauss(0,.17);zt=H+R.uniform(1.6,3.2);zb=R.choice((R.uniform(.2,.9),R.uniform(.9,2.),R.uniform(1.6,2.6)));v=R.uniform(-厚/2,厚/2)
        V.append(dict(线=rr(grow(R,[u,v,zt],[u+R.uniform(-.12,.12),v,zb],0,8)),粗=r(R.choice((.009,.012,.016,.028))),叶长=r(R.uniform(.09,.18)),叶密=r(R.choice((.3,.6,1.))),边=1 if u>0 else -1))
    for e in(-1,1):
        for _ in range(R.randint(14,26) if k=='叶' else R.randint(5,10)):q=R.uniform(.45,1.15);C.append(dict(心=[r(e*(hw+R.uniform(1.3,4.2))),r(R.uniform(-厚,厚)),r(R.uniform(-1.4,H+2.4))],半径=[r(q),r(q*.7),r(q*.65)],叶数=int(110*q*q+20)))
    return dict(号=i+1,心=[x,y],路面高=h,朝=a,路宽=w,高=H,种=k,厚=r(厚),母枝=M,细枝=T,藤=V,两边不动的叶团=C)
def spring(s,vs,to,f,z,dt):w=math.tau*f;vs+=(w*w*(to-s)-2*z*w*vs)*dt;return s+vs*dt,vs
def need(d,q,cross):       # 这根枝整根要让多少：身体高度里每一点都让到
    P=q['线'];e=q['边'];n=0
    for j,p in enumerate(P):
        t=j/(len(P)-1);g=t*t if '根粗' in q and '垂下' not in q else hang(P,p)
        if p[2]<1.85 and g>.12:n=max(n,(让 - e*(p[0]-cross))/g if e*(p[0]-cross)<让*(.6+.4*t) else 0)
    return min(n,1.9)
def hang(P,p):zt=P[0][2];return min(1,max(0,(zt-p[2])/(zt-1.2))**1.5)
def check(d,speed,cross=0.):       # 人从 v=-6 走到 v=6；看人身边有没有枝还没让开
    bad=0;worst=9;dt=1/120
    for q in d['细枝']+d['藤']:
        if '接在' in q:continue          # 小杈跟着它的细枝走，下面一起查
        P=q['线'];e=q['边'];fam=[(q,None,0)]+[(k,k['接在'],k['接处']) for k in d['细枝'] if '接在' in k and d['细枝'][k['接在']] is q]
        N=max(need(d,q,cross),0)
        for k,_,at in fam[1:]:
            for p in k['线']:
                if p[2]<1.85 and e*(p[0]-cross)<.6:N=max(N,(.6-e*(p[0]-cross))/max(at*at,.2))
        N=min(N,2.6);s=vs=0;y=-6.;vm=P[-1][1];vine='粗' in q;fb=(.6,.2) if vine else (1.1,.35);sp=max(abs(p[1]-vm) for f in fam for p in f[0]['线'] if p[2]<1.85) if any(p[2]<1.85 for f in fam for p in f[0]['线']) else 0
        q['让多少']=max(q.get('让多少',0),round(N,2));q['v范围']=round(sp,2)
        while y<6:
            on=abs(y-vm)<.55+sp or (y<vm and vm-y<.55+sp+.38*speed);s,vs=spring(s,vs,1 if on else 0,*((3.2,.95) if on else fb),dt);y+=speed*dt
            if abs(y-vm)>sp+.35:continue
            for k,par,at in fam:
                K=k['线']
                for j in range(len(K)-1):
                    for f in(0,.5,1):
                        p=[K[j][c]+(K[j+1][c]-K[j][c])*f for c in range(3)]
                        if p[2]>1.72 or abs(p[1]-y)>身:continue
                        t=(j+f)/(len(K)-1);g=at*at if par is not None else hang(P,p) if vine or '垂下' in q else t*t
                        if par is not None:g=max(g,.2)
                        x=p[0]+e*N*g*s-cross;c=x*e;worst=min(worst,c);bad+=c<身
    return bad,round(worst,2)
if __name__=='__main__':
    G=json.load(open(sys.argv[1]))['叶门'];o=[door(i,g) for i,g in enumerate(G)];B=0
    for d in o:
        for sp in(1.4,3.,5.):
            for c in(-.2,0,.2):
                b,wo=check(d,sp,c);B+=b>0
                if b:print(d['号'],d['种'],sp,c,b,wo)
    print('叶门',len(o),'没让开的',B);json.dump(o,open(sys.argv[2],'w'),ensure_ascii=False)
