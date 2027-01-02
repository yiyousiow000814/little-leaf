# 木架屋、谷仓屋（折两次的铁皮屋顶）、一块块石头的矮墙
def _cut(x,w,z0,z1,ops,pad=0.):
    iv=[(z0,z1)]
    for c,b,ow,h in ops:
        if abs(x-c)<ow/2+w/2+pad-.01:iv=[q for s in iv for q in((s[0],min(s[1],b)),(max(s[0],b+h),s[1])) if q[1]-q[0]>.05]
    return iv
def timberwall(LW,zt,ev,ops,col,t,top,mids=()):
    """木架露在外面，中间是泥墙，坐在石脚上"""
    cutwall('wall',LW,-.02,zt,ops,np.array(col),'plaster',t,top);plinth(LW,-1.6,.02,ops,[lin('a9a08c'),lin('b8ae98'),lin('9c9483'),lin('b0a78f')],t,.08,.29,(.34,.80));cutwall('wallb',LW,-2.4,.02,[(c,b,w,h) for c,b,w,h in ops if b<0],lin('857d6c'),'plain',t@M.Translation((0,.06,0)))
    wd=np.array(lin('7b5d45'));tz=lambda x:top(x) if top else zt;W=lambda s,at,ax,rot=None,k=1.:box(s,at,axis=ax,col=wd*rng.uniform(.93,1.06)*k,bev=.014,kind=1.1,**({'rot':rot} if rot else {}))
    W((LW+.10,.20,.20),(0,-.03,.10),0)
    for z in list(mids)+[ev-.09]:
        for s,e in [(a,b) for a,b in _hcut(LW,z,.18,ops)]:W((e-s,.11,.18),((s+e)/2,-.012,z),0)
    n=max(2,round(LW/1.6));X=[-LW/2+.09+(LW-.18)*k/n for k in range(n+1)];lev=[.2]+[m for m in mids]+[ev-.09]
    for k,x in enumerate(X):
        for a,b in _cut(x,.16,.2,tz(x)-.04,ops,.02):W((.16,.10,b-a),(x,-.010,(a+b)/2),2)
    for c,b,w,h in ops:
        if w>1.8 and b<1.2 and b>.1:continue
        for s in(-1,1):
            x=c+s*(w/2+.065);z0=max([l for l in lev if l<b+.02] or [.2]);z1=min([l for l in lev if l>b+h-.05] or [tz(x)-.05]);W((.12,.10,z1-z0),(x,-.013,(z0+z1)/2),2)
        for z in((b-.06,) if b>.3 else ())+(b+h+.06,):W((w+.13,.105,.11),(c,-.014,z),0)
    for a,b in zip(lev[:-1],lev[1:]): # 两头的斜撑
        for s in(-1,1):
            x0,x1=s*(LW/2-.14),s*(LW/2-1.45);xm=(x0+x1)/2
            if any(abs(xm-c)<w/2+.65 and ob<b and ob+h>a for c,ob,w,h in ops) or LW<3.4:continue
            l=math.hypot(x1-x0,b-a-.2);W((l,.09,.14),(xm,-.006,(a+b)/2),0,M.Rotation(s*math.atan2(b-a-.2,abs(x1-x0)),3,'Y'))
    if top:
        zc=ev+(top(0)-ev)*.46;h2=next((x for x in np.linspace(0,LW/2,60) if top(x)<zc+.12),LW/2)
        for s,e in _hcut(2*h2,zc,.14,ops):W((e-s,.10,.14),((s+e)/2,-.012,zc),0)
def _hcut(W,z,h,ops):
    iv=[(-W/2,W/2)]
    for c,b,ow,oh in ops:
        if b<z+h/2-.02 and b+oh>z-h/2+.02:iv=[q for s in iv for q in((s[0],min(s[1],c-ow/2)),(max(s[0],c+ow/2),s[1])) if q[1]-q[0]>.04]
    return iv
brickm('brickp',.24,.085,.009,.13)
BARN=()
def vboards(LW,z0,z1,ops,col,t,top,w=.20):
    col=np.array(col);n=max(1,round(LW/w));w=LW/n;cutwall('vbb',LW,z0,z1,ops,col*.45,'plain',t@M.Translation((0,.03,0)),(lambda x:top(x)-.03) if top else None)
    for k in range(n):
        x=-LW/2+w*(k+.5);zz=(min(top(x-w/2),top(x+w/2)) if top else z1);c=col*rng.normal(1,.055)*(1+rng.normal(0,.014,3))
        for a,b in _cut(x,w*.4,z0,zz,ops):
            if b-a>.05:box((w-.008,.035,b-a),(x,.0+rng.normal(0,.002),(a+b)/2),axis=2,col=np.clip(c,0,1),bev=.006,kind=1.1)
        if k:
            x=-LW/2+w*k
            for a,b in _cut(x,.04,z0,(top(x) if top else z1)-.03,ops):
                if b-a>.05:box((.045,.022,b-a),(x,-.024,(a+b)/2),axis=2,col=np.clip(c*1.04,0,1),bev=.005,kind=1.1)
def barnwall(LW,zt,ev,ops,col,t,top,i):
    """住家：下面浅黄砖，山墙上半是木板；大谷仓：红木板"""
    red=i in BARN;cw=lin('d9cdae') if not red else lin('e6dcc6');plinth(LW,-.9,.34,ops,[lin('b3a990'),lin('c0b69c'),lin('a69c85')],t,.06,.31,(.36,.85));cutwall('wallb',LW,-1.2,.36,[(c,b,w,min(h,.36-b)) for c,b,w,h in ops if b<.34],lin('8a816d'),'plain',t@M.Translation((0,.06,0)))
    if red:vboards(LW,.32,zt,ops,lin('a04a3a'),t,top,.24)
    else:
        cutwall('wall',LW,.3,ev,[q for q in ops if q[1]<ev-.3],np.array(col),'brickp',t);k=0
        if top:vboards(LW,ev-.02,zt,ops,lin('b5a488'),t,top);box((LW+.06,.10,.16),(0,-.02,ev),axis=0,col=lin('8d7a62'),bev=.012,kind=1.1)
        for s in(-1,1):
            z=.34;k=0
            while z<ev-.3:l=.36 if k%2 else .24;box((l,.09,.245),(s*(LW/2-l/2+.02),.02,z+.127),axis=0,col=np.array(lin('cdbd96'))*rng.uniform(.95,1.05),bev=.010,kind=.2);z+=.255;k+=1
    for c,b,w,h in ops:
        if w>1.85:continue
        if red or b>ev-.2:
            for s in(-1,1):box((.13,.06,h+(.26 if b>.1 else .13)),(c+s*(w/2+.055),-.03,b+h/2+(0 if b>.1 else .06)),axis=2,col=cw,bev=.008,kind=1.1)
            box((w+.24,.07,.14),(c,-.034,b+h+.06),axis=0,col=cw,bev=.008,kind=1.1)
        else:box((w+.30,.13,.20),(c,.03,b+h+.10),axis=0,col=cw,bev=.014,kind=.2)
_rf0=rf
def rf(tf,x0,y0,x1,y1,ev,rd,axis,eo,go,tc,hip=0,slate=False,tr=None):
    f=FOLD.get((round(ev,2),round(rd,2)))
    if not f:return _rf0(tf,x0,y0,x1,y1,ev,rd,axis,eo,go,tc,hip,slate,tr)
    fl=axis=='u';q=(y0,x0,y1,x1) if fl else (x0,y0,x1,y1);X0,Y0,X1,Y1=q;m=(X0+X1)/2;hw=(X1-X0)/2;ya,yb=Y0-go,Y1+go;k=(f[1]-ev)/(hw-f[0]);up=.07
    S=[(hw+eo,ev-eo*k+up),(f[0],f[1]+up),(0,rd+up)];G_=lambda s,x,y,z:(m+s*x,y,z) if not fl else (y,m+s*x,z);tc=np.array(tc);tcol=tr if tr is not None else lin('8d7a62');P=[];F=[];C=[]
    nb=max(2,round((yb-ya)/.42));bw=(yb-ya)/nb
    for s in(-1,1):
        for (xa,za),(xb,zb) in zip(S[:-1],S[1:]):
            th=math.atan2(zb-za,xa-xb);ln=math.hypot(xa-xb,zb-za);nx,nz_=math.sin(th),math.cos(th)
            for j in range(nb):
                a,b=ya+bw*j,ya+bw*(j+1);c=tc*rng.normal(1,.03)*(1+rng.normal(0,.008,3));lo=np.array(lin('9a7a63'))
                if rng.random()<.10:c=c*.75+lo*.25
                for w0,w1 in((0,.5),(.5,1)):
                    p=[G_(s,xa+(xb-xa)*u,y,za+(zb-za)*u) for u,y in((w0,a),(w0,b),(w1,b),(w1,a))];n_=np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0]));p=p if n_[2]>0 else p[::-1];i0=len(P);P+=p;F.append((i0,i0+1,i0+2,i0+3));C.append(c)
            for j in range(nb+1):
                y=ya+bw*j;c=G_(s,(xa+xb)/2+nx*.02,y,(za+zb)/2+nz_*.02);sz=(ln,.030,.05) if not fl else (.030,ln,.05);box(sz,c,rot=M.Rotation(s*th,3,'Y') if not fl else M.Rotation(-s*th,3,'X'),axis=0 if not fl else 1,col=np.clip(tc*1.05,0,1),bev=.006,kind=.1)
            for y,sg in((ya,1),(yb,-1)): # 山墙的边板
                c=G_(s,(xa+xb)/2-nx*.09,y+sg*.02,(za+zb)/2-nz_*.09);sz=(ln+.04,.045,.20) if not fl else (.045,ln+.04,.20);box(sz,c,rot=M.Rotation(s*th,3,'Y') if not fl else M.Rotation(-s*th,3,'X'),axis=0 if not fl else 1,col=np.array(tcol)*1.05,bev=.008,kind=1.1)
        c=G_(s,hw+eo-.02,(ya+yb)/2,S[0][1]-.10);box((.04,yb-ya,.17) if not fl else (yb-ya,.04,.17),c,axis=1 if not fl else 0,col=tcol,bev=.006,kind=1.1);tube([V(G_(s,hw+eo+.06,y,S[0][1]-.09)) for y in(ya,yb)],.055,GUT,.08,12)
    c=G_(1,0,(ya+yb)/2,S[2][1]+.05);box((.30,yb-ya+.02,.06) if not fl else (yb-ya+.02,.30,.06),c,axis=1 if not fl else 0,col=np.clip(tc*1.04,0,1),bev=.02,kind=.1)
    tris('metal',P,F,C,'plain',parent=tf);part('mroof',tf)
def lowwall(pts,h=.95,cols=('b9ad92','c6ba9e','a99e85','beb193'),near=45,th=.30):
    """一块块石头砌的矮墙，上面一条压顶"""
    C=[lin(c) for c in cols];p=np.array(pts,float)
    for a,b in zip(p[:-1],p[1:]):
        L_=np.linalg.norm(b-a)
        if L_<.15:continue
        n=max(1,round(L_/2.5));an=math.atan2(*(b-a)[::-1])
        for k in range(n):
            u,v=a+(b-a)*k/n,a+(b-a)*(k+1)/n;c=(u+v)/2;zu,zv=float(hland(u)[0]),float(hland(v)[0]);z=min(zu,zv);l=L_/n;hh=h+(max(zu,zv)-z)*.5;t=M.Translation((*c,z-.12))@M.Rotation(an,4,'Z');det=math.hypot(*c)<near
            box((l,th-.05,hh+.08),(0,0,(hh+.08)/2),axis=0,col=C[0]*np.array(.62) if False else np.array(C[0])*.6,bev=.004,kind=.2,tf=t);rows=4 if det else 3;rh=(hh+.08)/rows
            for r in range(rows):
                x=-l/2
                while x<l/2-.01:
                    w=min(rng.uniform(.28,.62),l/2-x);w=l/2-x if l/2-x-w<.16 else w
                    box((w-.014,th+rng.normal(0,.010),rh-.014),(x+w/2,0,rh*(r+.5)),axis=0,col=pk(C),bev=.022,kind=.2,va=.05,tf=t);x+=w
            x=-l/2
            while x<l/2-.01:
                w=min(rng.uniform(.45,.8),l/2-x);w=l/2-x if l/2-x-w<.2 else w;box((w-.010,th+.10,.10),(x+w/2,0,hh+.13),axis=0,col=np.array(pk(C))*1.06,bev=.024,kind=.2,tf=t);x+=w
    part('lowwall')

_hl1=hland
def flatpath(P0,P1,w=1.2,b=2.2):
    """小路两头接平，中间慢慢下去，旁边的草地跟着"""
    global hland
    a,c=np.array(P0,float),np.array(P1,float);l=c-a;L2=l@l;za,zc=float(hland(a)[0]),float(hwalk(c)[0])-.03;h0=hland
    def f(xy):
        p=np.atleast_2d(np.asarray(xy,float));z=np.asarray(h0(p),float).copy();u=np.clip(((p-a)@l)/L2,0,1);d=np.linalg.norm(p-(a+u[:,None]*l),axis=1);k=np.clip(1-(d-w)/b,0,1);k=k*k*(3-2*k);return z*(1-k)+(za+(zc-za)*(u*u*(3-2*u)*.5+u*.5))*k
    hland=f
