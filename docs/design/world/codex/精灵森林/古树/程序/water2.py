cs_=['e9f8f5','cfeeec','b4e0e4','9ad0da','f6fcfa'];ld=[];gw=np.random.default_rng(31)
zp=float(land(*(np.array([pc.x,pc.y])+C)))
VW=8.6
def spout(f0,f1,w,k,dv):
    # 从洞里冲出来,往外飞一段再落下去;绕树的路从水后面走过去
    hl=WH-7.2+.35*np.sin(k*1.9);r0=float(np.max([env(f1+a_,hl+b_) for a_ in(-1,0,1) for b_ in(-2,0,2)]))+1.2;e=cyl(np.array([r0]),np.array([f1]),np.array([hl]))[0];n=e[:2]-axis(np.array(hl)).reshape(-1)[:2];n/=np.hypot(*n);H_=e[2]-zp-.7;T_=np.sqrt(H_/4.9);t=T_*np.linspace(0,1,42)**.75;v=VW+dv
    p=np.column_stack([e[0]+n[0]*v*t,e[1]+n[1]*v*t,e[2]-4.9*t*t]);I_=np.array([e-_out*d_+np.array([0,0,.5+.02*d_]) for d_ in(22,14,8,3)]);q=np.vstack([I_,p]);x=np.linspace(0,1,len(q));ww=w*(.7+.65*ease((x-.2)/.8))*(1+.16*np.sin(x*23+k*1.7));water(q,ww,cs_[int(gw.choice(5,p=[.27,.27,.22,.12,.12]))]);return p[-1]
# 三股:一股很宽,一股窄,一股细;每股都由很多条叠在一起
for fc,sp,n_,hw in((WF-.6,2.4,58,.8),(WF+2.9,.4,12,.7),(WF+3.9,.15,4,.5)):
    for j in range(n_):
        d=(gw.uniform(-1,1) if gw.random()<.35 else float(gw.choice([-.78,-.1,.55]))+gw.normal(0,.13))*sp;f1=fc+d;e=spout(f1,f1,hw*float(gw.choice([.35,.7,1.2,1.9],p=[.3,.35,.25,.1])),j,gw.uniform(-.9,1.7));ld.append(e)
ld=[e for e in ld if POOL.contains(sh.Point(e[0],e[1]))]
# 水落下去的地方:白色的水花和一圈圈水纹
for e in ld[::2]:
    for q in range(2):
        c_=e[:2]+gw.normal(0,3.2,2);r_=gw.uniform(1.2,3.6);a=np.linspace(0,tau,11);v=[np.r_[c_+r_*(1+.2*np.sin(3*b+q))*np.array([cos(b),sin(b)*.8]),zp+.6+.05*q]+O3 for b in a];o=np.r_[c_,zp+.65+.05*q]+O3;cc=mesh.rgb('f6fcfa' if q else 'd9f2ef');mesh.groups['Props']+=[(o,v[i],v[i+1],cc) for i in range(10)]
    a_=gw.uniform(0,tau);dv=np.array([cos(a_),sin(a_)]);hu=gw.uniform(2,8);u=np.linspace(0,1,7);b_=np.column_stack([e[0]+dv[0]*hu*.8*u,e[1]+dv[1]*hu*.8*u,zp+.5+hu*4*u*(1-u)*.7]);water(b_,.35+.3*np.sin(pi*u),'f0faf8')
m_=np.mean([e[:2] for e in ld],0)
for k in range(9):
    r0=8+k*4.4;a=np.linspace(0,tau,61);q=np.column_stack([m_[0]+r0*1.25*np.cos(a),m_[1]+r0*np.sin(a),0*a+zp+.55]);
    for s_ in range(0,60,6):
        if gw.random()<.35+.05*k:continue
        qq=q[s_:s_+6]
        if not POOL.buffer(-1).contains(sh.LineString(qq[:,:2])):continue
        o_=q[s_:s_+6].copy();dd=(qq[:,:2]-m_)/np.hypot(*(qq[:,:2]-m_).T)[:,None];oo=qq.copy();oo[:,:2]+=dd*.45;E._strip(np.stack([qq,oo],1)+O3,np.array(mesh.rgb('dff4f2'),float),'Props',False);E._strip(np.stack([oo,qq],1)+O3,np.array(mesh.rgb('dff4f2'),float),'Props',False)
print('水落进池子',len(ld),'池面',zp-F)
