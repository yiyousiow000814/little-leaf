# ================= 矮石墙后面的花台、山坡下半段：灌木、野花、石头。一丛一丛，隔一段空着露草；急流槽不挡
def _pl(k,s,e,a,z,rot=None):
    c,n,_=at(s);q=c[:2]+n*e*a;h=float(ground(q[0],q[1])[0]);PLANT.append((PK.index(k),q[0]-OX,h-.03-(.10 if a<17 or k[0]!='灌' else .36)*min(z,1.4),q[1]-OZ,gp_.uniform(0,6.28) if rot is None else rot,z))
def border(sa,sb,e):
    sa,sb=min(sa,sb),max(sa,sb);s=sa+gp_.uniform(0,2);free=lambda s_,r:all(abs(s_-q)>.75+r or e!=f for q,f in CHUTE)
    while s<sb:
        L=gp_.uniform(2.5,7.5);kn=gp_.choice(['灌木2','灌木3','灌木0'],p=[.45,.33,.22]);fl=f'花{gp_.choice(4,p=[.34,.24,.28,.14])}';x=s
        while x<min(s+L,sb-.4):
            z=gp_.uniform(.62,1.02)*(1.15 if kn=='灌木2' else .92);tp=float(wtop(np.array([x]),e)[0])
            if tp>1.1 and free(x,.5):
                _pl(kn if gp_.uniform()<.8 else '灌木2',x,e,gp_.uniform(15.78,16.25),z)
                for _ in range(int(gp_.integers(2,6))):
                    y=x+gp_.normal(0,.7)
                    if sa<y<sb and free(y,.2):_pl(fl,y,e,gp_.uniform(15.55,16.7),gp_.uniform(.85,1.35))
            x+=z*gp_.uniform(.75,1.15)
        for _ in range(int(gp_.integers(4,14))):          # 两丛之间只有草和几朵花
            y=s+L+gp_.uniform(0,3)
            if y<sb and free(y,.2) and wtop(np.array([y]),e)[0]>.9:_pl(fl if gp_.uniform()<.6 else '花0',y,e,gp_.uniform(15.55,17.6),gp_.uniform(.8,1.3))
        s+=L+gp_.uniform(1.2,4.5)
def lower(sa,sb,e,per=.085):          # 坡的下半段：稀稀落落几丛，越往上越多
    sa,sb=min(sa,sb),max(sa,sb)
    for _ in range(int((sb-sa)*per)+1):
        s,a=gp_.uniform(sa,sb),gp_.uniform(18.3,44);kn=gp_.choice(['灌木0','灌木1','灌木2','灌木3'],p=[.3,.16,.32,.22]);n=int(gp_.integers(2,8));w=.8+.16*n;fl=f'花{gp_.choice(4,p=[.38,.28,.20,.14])}'
        for i in range(n+14):
            y,b=s+gp_.normal(0,w),a+gp_.normal(0,w*.7);z=gp_.uniform(.65,1.25) if i else gp_.uniform(1.2,1.9)
            if not(sa<y<sb) or b<17.4 or any(abs(y-q)<1.3 and e==f for q,f in CHUTE):continue
            c,nr,_=at(y);q=c[:2]+nr*e*b;rel=float(ground(q[0],q[1])[0]-c[2])
            if rel<1.6:continue
            _pl(kn if i<n and gp_.uniform()<.75 else '灌木2' if i<n else fl,y,e,b,z if i<n else gp_.uniform(.85,1.45))
        if gp_.uniform()<.4:_pl(f'石头{gp_.integers(3)}',s,e,max(a,18),gp_.uniform(.6,1.4)) if relnat(np.array([s]),e,max(a,18))[0]>2 else 0
