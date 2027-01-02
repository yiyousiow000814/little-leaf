# ================= 远处看的简单模型：洞身、洞口、盖土各一份，150 米以外换上
mk.TAG[0]='';sf=np.unique(np.round(np.r_[-TH,np.arange(2.5,LEN,5.),LEN+TH,[float(ss[ss+1e-6>=LEN/NC*k][0]) for k in range(1,NC)]],9));sf=sf[np.r_[True,np.diff(sf)>1e-6]];FB='远洞身'
strip(FB,'柏油',[(x,0) for x in(-RH,-LANE,0,LANE,RH)],sf,C['柏油'],(0,1),uvx=True,smooth=True)
for x in((0.,) if not NAR else ())+(-LANE,LANE):strip(FB,'标线',[(x-.08,.02),(x+.08,.02)],sf,C['标线'],(0,1),uvx=True)
for e in(-1,1):
    strip(FB,'铺石',[(e*RH,0),(e*RH,HK),(e*W,HK)],sf,C['走道'],[(-e,0),(0,1)],uvx=True);strip(FB,'石',[(e*W,HK),(e*W,HK+.35)],sf,C['墙脚'],(-e,0),uvx='h')
    strip(FB,'墙板',[(e*W,HK+.35),(e*W,1.5),(e*W,2.70)],sf,C['墙板'],(-e,0),uvx='h',smooth=True);strip(FB,'漆',[(e*W,2.70),(e*W,HD)],sf,C['腰线'],(-e,0),uvx='h')
    if not NAR:strip(FB,'漆',[(e*RL_,HK+.96),(e*RL_,HK+1.04)],sf,C['栏杆'],(-e,0),uvx='h')
t_f=np.linspace(0,np.pi,13);strip(FB,'拱顶',np.r_[[(W,HD)],np.c_[W*np.cos(t_f),SPR+RISE*np.sin(t_f)],[(-W,HD)]],sf,C['拱顶'],np.r_[[(-1,0)],np.c_[-np.cos((t_f[1:]+t_f[:-1])/2)/W,-np.sin((t_f[1:]+t_f[:-1])/2)/RISE],[(1,0)]],smooth=True,uv0=HD)
for s in LS_:
    for e in(-1,1):
        T_,N_=frame(s);c=X3(np.array([s]),np.array([e*LX]),np.array([LH]))[0];o=-N_*e;ax=o*.5-up*.866;sd=np.cross(T_,ax);c=c+ax*.03;V=[c+T_*a*.6+sd*b*.12 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];put(f'{FB}_{CH(s)+1}','灯罩',V,[(0,1,2),(0,2,3)],None,hexs('#ffe9c4'),ax)
SM=np.mean([hexs(c) for c in ST],0)
for p in PO:
    ob='远洞口_'+p.nm;n3=D3(p.o);u3=np.cross(up,n3);fr=Fr(W3(p.c,p.z),u3);hl=Polygon(np.r_[[(W,-2.5)],ell(np.linspace(0,np.pi,24),0.),[(-W,-2.5)]]);rg_=Polygon(np.r_[[(W+.78,-1.6)],ell(np.linspace(0,np.pi,24),.66),[(-W-.78,-1.6)]]).difference(hl);fc_=B2(-PW,-1.6,PW,COP).difference(hl).difference(rg_)
    for g_,co,d_ in((fc_,SM,.06),(rg_,hexs(CP),.09)):
        for g in sh.get_parts(g_):
            for q in sh.get_parts(sh.constrained_delaunay_triangles(g)):t=sh.get_coordinates(q)[:3];put(ob,'石',fr.p(t,d_),[(0,1,2)],t,co,n3)
    q_=ell(np.linspace(0,np.pi,24),0.);q_=np.r_[[(W,-.3)],q_,[(-W,-.3)]]          # 洞口石头的厚度
    for a_,b_ in zip(q_[:-1],q_[1:]):V=[fr.p([a_],.09)[0],fr.p([b_],.09)[0],fr.p([b_],-TH-.1)[0],fr.p([a_],-TH-.1)[0]];put(ob,'石',V,[(0,1,2),(0,2,3)],None,hexs(CP)*.95,fr.p([(0,2.)],0)[0]-np.mean(V,0))
    bx(ob,'石',fr.p([(0,COP+.12)],-.38)[0],u3,up,(PW-.45,.12,.50),hexs(CP),0.)
    for e in(-1,1):
        bx(ob,'石',fr.p([(e*PW,(COP+.55-1.6)/2)],-.30)[0],u3,up,(.46,(COP+2.15)/2,.50),SM,0.);bx(ob,'石',fr.p([(e*PW,COP+.67)],-.30)[0],u3,up,(.55,.12,.59),hexs(CP),0.)
        g=fr.p([(e*(W+1.62),3.30)],.34)[0];bx(ob,'灯罩',g,u3,up,(.09,.15,.09),hexs('#ffe0ac'),0.)
    if GEAR['名字']:bx(ob,'石',W3(p.c,p.z)+up*(CR+1.20)+n3*.1,u3,up,(1.55,.27,.075),hexs(C['石圈']),0.)
for p,e,a_,b_,n2 in WG:
    ob='远洞口_'+p.nm;h0,h1=COP-.05,1.05;V=[W3(a_,p.z-1.6),W3(b_,p.z-2.3),W3(b_,p.z+h1),W3(a_,p.z+h0)];put(ob,'石',V,[(0,1,2),(0,2,3)],None,SM,D3(n2))
    dv=V[2]-V[3];LL=np.linalg.norm(dv);dv/=LL;nr=np.cross(D3(n2),dv);nr*=np.sign(nr[1]);bx(ob,'石',(V[2]+V[3])/2-D3(n2)*.20,dv,nr,(LL/2,.10,.36),hexs(CP),0.);bx(ob,'石',W3(b_-n2*.16,p.z+(h1+.3-2.3)/2),D3((b_-a_)/np.linalg.norm(b_-a_)),up,(.42,(h1+.3+2.3)/2,.46),SM,0.)
# 盖土：四边的点跟细的一样，跟外面的地接得上，里面稀一点
PV=[];sg=[];idx={}
for r_ in[sh.segmentize(PATCH.exterior,1.5)]+[sh.segmentize(g.boundary,3.) for g in sh.get_parts(SLIT)]:
    for g in sh.get_parts(r_.intersection(PATCH)):
        q=sh.get_coordinates(g)
        for a_,b_ in zip(q[:-1],q[1:]):
            i,j=vid(a_),vid(b_)
            if i!=j:sg.append((i,j))
TF=TR.triangulate(dict(vertices=np.array(PV)-[OX,OZ],segments=np.array(sg)),'pq20a9YY');V3=TF['vertices']+[OX,OZ];F3=TF['triangles'];ct3=V3[F3].mean(1);F3=F3[sh.contains_xy(reg,ct3[:,0],ct3[:,1])];g3=ground(V3[:,0],V3[:,1])
put('远盖土',GMAT,np.c_[V3[:,0]-OX,g3,V3[:,1]-OZ],F3,V3/2.4,gcol(V3[:,0],V3[:,1]),up,smooth=True);
e_=sh.get_coordinates(sh.segmentize(PATCH.exterior,1.5));h_=ground(e_[:,0],e_[:,1]);cc_=np.array(PATCH.centroid.coords[0])
for a_,b_,x_,y_ in zip(e_[:-1],e_[1:],h_[:-1],h_[1:]):
    t_=b_-a_;o_=np.array([t_[1],-t_[0]])/max(np.linalg.norm(t_),1e-6)
    if PATCH.contains(sh.Point(*((a_+b_)/2+o_*.2))):o_=-o_
    q_=[W3(a_,x_),W3(b_,y_),W3(b_+o_*.3,y_-.9),W3(a_+o_*.3,x_-.9)];put('远盖土',GMAT,np.array(q_),[(0,1,2),(0,2,3)],np.array([(p[0],p[2]) for p in q_])/2.4,gcol(np.array(q_)[:,0]+OX,np.array(q_)[:,2]+OZ),up)
print('远处',sum(sum(len(a[0]) for a in v)//3 for (o,m),v in mk.OB.items() if o.startswith('远')),'面')
