from core import *
import ctx,clash,line as Lx,triangle as TR,colorsys
GD=ctx.GD
def grand_():
    sys.path.insert(0,W+'765');import roadbridges as rb,motorgrade as mg;mg.configure(W+'rb');o={}
    for b in BR['大桥']:
        m=rb.Mesh();rb.grand(m,b);o[b['名']]=m.batch
    return o
_gr=None
def cut(v,F,G):
    """地面三角形准准地切掉 G（旧路、高速让位的洞），不整块整块地丢"""
    F=np.asarray(F);sh.prepare(G);t=sh.polygons(v[np.c_[F,F[:,:1]]]);i=sh.intersects(t,G);w=sh.contains(G,t);o=[v[F[~i]].reshape(-1,2)]
    for p in t[i&~w]:
        for q in sh.get_parts(sh.difference(p,G)):
            if q.geom_type=='Polygon' and q.area>1e-4:
                for x in sh.get_parts(sh.constrained_delaunay_triangles(q)):o.append(sh.get_coordinates(x)[:3])
    u=np.concatenate(o);return u,np.arange(len(u)).reshape(-1,3)
def place(a,HO):
    global _gr
    n,s=a.split(':');s=float(s);c=cs(s);R=650.;bx=sh.box(c[0]-R,c[1]-R,c[0]+R,c[1]+R);H_=HO.intersection(bx);T=Lx.Tile();Lx.T_[:]=[T]*len(Lx.T_)
    near=su(*np.array([c]).T)
    G_=np.arange(-R,R+.1,8.);X,Y=np.meshgrid(c[0]+G_,c[1]+G_);p=np.c_[X.ravel(),Y.ravel()];k=~sh.contains_xy(H_.buffer(2.),p[:,0],p[:,1]);p=p[k];rp=[];ra=[]
    for i in clash.TR.query(bx,'intersects'):          # 旧路边上加密，地面才跟路贴得住
        if clash.RD[i]['种类'] not in('hw','main','rural','street','lane','ramp','track'):continue
        l=clash.ln[i];q=np.array([l.interpolate(v).coords[0] for v in np.arange(0,l.length+.1,3.)]);d=np.gradient(q,axis=0) if len(q)>2 else np.tile(q[-1:]-q[:1],(len(q),1));d/=np.maximum(np.hypot(*d.T),1e-9)[:,None];nn=np.c_[-d[:,1],d[:,0]];w=clash.wd[i];ra.append(l.buffer(w+5.5))
        rp+=[q+nn*u for u in(-w-3.5,-w-.65,0,w+.65,w+3.5)]
    if rp:
        ra=sh.union_all(ra);sh.prepare(ra);p=p[~sh.contains_xy(ra,p[:,0],p[:,1])];rp=np.concatenate(rp);rp=rp[sh.contains_xy(bx,rp[:,0],rp[:,1])&~sh.contains_xy(H_.buffer(.8),rp[:,0],rp[:,1])];rp=np.unique((rp/1.2).round(),axis=0)*1.2+.013;p=np.r_[p,rp]
    V=[tuple(q) for q in p];idx={};sg=[]
    def vid(q):
        q=(round(q[0],2),round(q[1],2))
        if q not in idx:idx[q]=len(V);V.append(q)
        return idx[q]
    for l in sh.get_parts(sh.union_all([sh.segmentize(q.boundary,1.5) for q in sh.get_parts(H_) if q.geom_type=='Polygon'],grid_size=.01)):
        z=sh.get_coordinates(l)
        for a_,b_ in zip(z[:-1],z[1:]):
            i,j=vid(a_),vid(b_)
            if i!=j:sg.append((i,j))
    d=dict(vertices=np.array(V)-c);
    if sg:d['segments']=np.array(sg)
    r=TR.triangulate(d,'pcYY' if sg else '');v=r['vertices']+c;F=r['triangles'];m=v[F].mean(1);F=F[~sh.contains_xy(H_,m[:,0],m[:,1])]
    if len(rp):rk=sh.union_all([clash.ln[i].buffer(clash.wd[i]-.05,cap_style='flat') for i in clash.TR.query(bx,'intersects') if clash.RD[i]['种类'] in('hw','main','rural','street','lane','ramp','track')]);v,F=cut(v,F,rk.buffer(-.22))
    def ground(v,F,dz=0.):
        z=hm(v[:,0],v[:,1])+dz;P=np.c_[v[:,0],z,v[:,1]];x=P[F];nr=np.cross(x[:,2]-x[:,0],x[:,1]-x[:,0]);b=nr[:,1]<0;F=F.copy();F[b]=F[b][:,::-1];nr[b]*=-1;vn=np.zeros_like(P)
        for j in range(3):np.add.at(vn,F[:,j],nr)
        vn/=np.maximum(np.linalg.norm(vn,axis=1),1e-9)[:,None];w,c3=Lx.sand(v[:,0],v[:,1]);de=(v[:,0]>12500)&(v[:,0]<16800);w=np.where(de,w,0)[:,None];tc=Lx.tint(v[:,0],v[:,1]);ly=(.5+.5*np.sin(z*1.1))[:,None];cv=Lx.hx('#83aa58')*tc*(1-w)+(Lx.hx('#dcb98a')*(1-.35*ly)+Lx.hx('#c9875a')*.35*ly)*(1+(tc-1)*.5)*w;f=F.ravel();Fw=F[:,[0,2,1]].ravel()
        q=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])[:,1]<0;F=F.copy();F[q]=F[q][:,[0,2,1]];f=F.ravel();Lx.soup(0,'草地',P[f],vn[f],v[f]/2.4,cv[f],np.ones(len(f)))
    ground(v,F)
    G2=np.arange(-3000,3000.1,24.);X,Y=np.meshgrid(c[0]+G2,c[1]+G2);X=np.clip(X,10,27990);Y=np.clip(Y,10,17590);i,j=np.meshgrid(np.arange(len(G2)-1),np.arange(len(G2)-1),indexing='ij');q=(i*len(G2)+j).ravel();n2=len(G2);F2=np.r_[np.c_[q,q+1,q+n2+1],np.c_[q,q+n2+1,q+n2]];v2=np.c_[X.ravel(),Y.ravel()];m=v2[F2].mean(1);k=(np.abs(m-c).max(1)>R-20);ground(*cut(v2,F2[k],HO.buffer(-.1)))
    # 水
    Wz=ctx.water(X,Y);Gz=hm(X,Y);w=(Wz>Gz+.05)&(Wz>-50);wf=w.ravel()[F2].any(1)
    if wf.any():
        z=np.where(w,Wz,np.nan).ravel();Z3=np.nanmedian(z[F2[wf]],axis=1);x=v2[F2[wf]];P=np.stack([x[...,0],np.repeat(Z3[:,None],3,1),x[...,1]],-1);b=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])[:,1]<0;P[b]=P[b][:,[0,2,1]];P=P.reshape(-1,3);Lx.soup(0,'漆',P,np.tile([0,1.,0],(len(P),1)),P[:,[0,2]],np.tile(Lx.hx('#5f9fb6'),(len(P),1)),np.ones(len(P)))
    # 旧路
    for i in clash.TR.query(bx,'intersects'):
        l=clash.ln[i];a3=np.array(clash.RD[i]['线形'],float)
        if len(a3)<2:continue
        st=np.r_[0,np.cumsum(np.hypot(*np.diff(a3[:,:2],axis=0).T))];t=np.unique(np.r_[np.arange(0,st[-1],2.),st[-1]]);P=np.stack([np.interp(t,st,a3[:,k]) for k in range(3)],1);d=np.gradient(P[:,:2],axis=0);d/=np.maximum(np.hypot(*d.T),1e-9)[:,None];nr=np.c_[-d[:,1],d[:,0]];hw=clash.wd[i];A=P[:,:2]-nr*hw;B=P[:,:2]+nr*hw;za=np.maximum(P[:,2]+.06,0);V3=lambda q,i_:np.c_[q[i_,0],za[i_],q[i_,1]];I=np.arange(len(t)-1);Q=np.stack([V3(A,I),V3(A,I+1),V3(B,I+1),V3(A,I),V3(B,I+1),V3(B,I)],1);b=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0])[:,1]<0;Q[b]=Q[b][:,[0,2,1,3,5,4]];Q=Q.reshape(-1,3);Lx.soup(0,'柏油',Q,np.tile([0,1.,0],(len(Q),1)),Q[:,[0,2]],np.tile(Lx.hx('#8f8d88' if hw>2.5 else '#c9bfa8'),(len(Q),1)),np.ones(len(Q)))
    for x,y,nm,_ in GRAND:
        if x-1500<s<y+1500:
            _gr=_gr or grand_()
            for q,col in _gr[nm]:
                f=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);q=q[:,:,[0,2,1]];Q=q[:,[0,1,2,0,2,3]];N=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);ok=np.linalg.norm(N,axis=1)>1e-6;Q,N=Q[ok],N[ok];N/=np.linalg.norm(N,axis=1)[:,None]
                for sg_ in(1,-1):Q2=Q if sg_>0 else Q[:,[0,2,1,3,5,4]];Lx.soup(0,'漆',Q2.reshape(-1,3)-np.repeat(N,6,0)*0,np.repeat(N*sg_,6,0),np.zeros((len(Q)*6,2)),np.tile(Lx.hx(col),(len(Q)*6,1)),np.ones(len(Q)*6))
    o=np.array([round(c[0]),0,round(c[1])],float);nt=Lx.savetile(GD+n+'.glb',T.M,o)
    # 树
    ctx.TREEF[:]=[f'docs/design/world/codex/城外/格子/{k}/野树.csv' for k,q in ctx.CELL['格子'].items() if sh.box(*q['范围']).intersects(sh.box(c[0]-900,c[1]-900,c[0]+900,c[1]+900))]
    t=ctx.trees(c[0]-900,c[1]-900,c[0]+900,c[1]+900);rg=np.random.default_rng(1);ot=[]
    if t:
        t=np.array(t);k=~sh.contains_xy(HO.buffer(2),t[:,0],t[:,1]);s_,u_=su(t[:,0],t[:,1]);k&=~((np.abs(u_)<19)&(hm(t[:,0],t[:,1])+9>cz(s_)-2));ok=t[k]
        for x,y,r in ok:dm=math.hypot(x-c[0],y-c[1]);ot.append((int(rg.integers(3)),0 if dm<60 else 1 if dm<200 else 2,x-o[0],float(hm(x,y)),y-o[2],rg.uniform(0,6.28),np.clip(r/4.6,.6,1.4)*rg.uniform(.9,1.1)))
    np.array(ot,np.float32).tofile(GD+n+'.树');json.dump(dict(原点=o.tolist()),open(GD+n+'.json','w'));print(n,'面',nt,'树',len(ot),'高',round(float(cz(s)),1))
