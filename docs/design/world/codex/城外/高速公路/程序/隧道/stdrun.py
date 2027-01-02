# 标准路段摆在哪里：东口外 34 到 150 米；西口外 34 米到桥头，再做 128 米桥
std_ground(-PAD,-EXT);lanes('路段',-PAD,-EXT)
if BR0:
    std_ground(LEN+EXT,BR0-.5);lanes('路段',LEN+EXT+2,LEN+PW_);_b=json.load(open('工作目录/资料/ref/高速桥.json'));_v=next(v for v in _b['高架'] if v['从']==BR0+SA);std_bridge(BR0-.5,LEN+PW_,max(q['路面到底面'] for q in _v['跨']),[q[:5] for q in _v['墩'] if sx(q[0],q[1])[0][0]<LEN+PW_-3]);abutment(BR0)
    for s_,e in((LEN+70,-1),(LEN+120,1),(LEN+145,-1),(LEN+215,1)):chute('路段',s_,e,RGS)
    for e in(-1,1):border(LEN+EXT+.3,BR0-10,e);lower(LEN+EXT+.3,BR0-12,e,.22)
    sidesign('路段',LEN+58,-1,[('限速70','圆')],1);sidesign('路段',LEN+150,1,[('隧道','三角'),('150 m','方')],-1);gantrysign('路段',LEN+227,-1,'预告',1)
    for k in(6.7,6.8,6.9,7.,7.1):
        s_=k*1000-SA
        if LEN+EXT<s_<LEN+PW_:
            for e in(-1,1):
                n=f'里程{k:g}';T_,_=frame(s_);on=s_>BR0;c=yt_(s_+.5,e*13.11,0)
                if on:bx('桥','漆',yt_(s_+.5,e*12.95,1.25),T_,up,(.02,.28,.02),hexs('#9aa19c'),.004);plate('桥',n,yt_(s_+.5,e*12.95,1.62)-T_*(-e)*.03,-T_*(-e),'方',.72)
                else:bx('路段','漆',yt_(s_+.5,e*13.11,.60),T_,up,(.03,.62,.03),hexs('#8f958f'),.005);plate('路段',n,yt_(s_+.5,e*13.11,1.32)-T_*(-e)*.05,-T_*(-e))
    for t in LTX:          # 桥上的路灯：桥边多出一块托座
        if LEN+t>BR0:
            for e in(-1,1):T_,_=frame(LEN+t);bx('桥','石',yt_(LEN+t,e*13.36,-.17),T_,up,(.34,.19,.30),hexs('#cfcabd'),.03);bx('桥','石',yt_(LEN+t,e*13.30,-.44),T_,up,(.26,.11,.20),hexs('#c6c1b4'),.03)
else:std_ground(LEN+EXT,LEN+PAD);lanes('路段',LEN+EXT+2,LEN+PAD)
for e in(-1,1):border(-PAD,-EXT-.3,e);lower(-PAD,-EXT-.3,e,.2)
PLANT=[tuple(q) for q in PLANT]+HED;PLANT=np.array(PLANT,np.float32);PLANT=np.c_[PLANT,lampE(PLANT[:,1:4].astype(float),np.tile(up,(len(PLANT),1)))].astype(np.float32);PLANT.tofile(OUT+'环境植物.bin')
# 草：路两边 26 米里密一点
_A=np.linalg.norm(np.cross(VV[F[:,1]]-VV[F[:,0]],VV[F[:,2]]-VV[F[:,0]]),axis=1)/2;ct=V[F].mean(1);s_,d_,_=sx(ct[:,0],ct[:,1]);a=np.abs(d_);dn=np.where((s_>-PAD)&(s_<LEN+PW_)&((s_<-EXT+1)|(s_>LEN+EXT-1)),np.where(a<24,6.,np.where(a<36,2.2,.5)),0);dn[(a>CU0+CB*CSL+.4)&(a<CU0+CB*CSL+1.35)]=0
for q,f in CHUTE:dn[(np.abs(s_-q)<.8)&(np.sign(d_)==f)&(a>SHB-.7)&(a<27.3)]=0
dn[:]=0 if SAND else dn
dn[(a<WLB+.1)&((s_<1)|(s_>LEN-1))]=0          # 路面、护栏脚、沟里和沟边都不长草
GI=[];dn[0]=max(dn[0],.01);_cn=rg.poisson(_A*dn)
i=np.repeat(np.arange(len(F)),_cn);u=rg.uniform(size=(len(i),2));k=u.sum(1)>1;u[k]=1-u[k];Q=VV[F[i,0]]*(1-u.sum(1))[:,None]+VV[F[i,1]]*u[:,:1]+VV[F[i,2]]*u[:,1:];tt=tint(Q[:,0]+OX,Q[:,2]+OZ);GI=np.c_[Q-[0,.01,0],rg.uniform(0,6.28,len(Q)),rg.uniform(.9,1.7,len(Q)),np.clip(hexs(C['草'])*tt*rg.uniform(.97,1.06,(len(Q),1)),0,1),lampE(Q,np.tile(up,(len(Q),1)))].astype(np.float32);_s,_d,_=sx(GI[:,0]+OX,GI[:,2]+OZ);GI=GI[~((np.abs(_d)<WLB+.06)&((_s<1)|(_s>LEN-1)))&~np.any([(np.abs(_s-q)<.95)&(np.sign(_d)==f)&(np.abs(_d)>SHB-.75)&(np.abs(_d)<27.3) for q,f in CHUTE]+[np.zeros(len(GI),bool)],axis=0)];GI.tofile(OUT+'环境草.bin');json.dump([q for q in ROADL if q['标准路段']],open(OUT+'环境路灯.json','w'),ensure_ascii=False);print('环境植物',len(PLANT),'草',len(GI),'急流槽',CHUTE)
