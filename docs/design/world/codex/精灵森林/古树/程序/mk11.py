import re
D='/mnt/project-files/story/精灵古树_树形/'
s=open(D+'第十次/gushu10.py').read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:90]);s=s.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
lib=open('/tmp/w/lib.py').read();route=open('/tmp/w/route.py').read()
R("精灵古树第十次粗样","精灵古树定稿")
# 需要早一点有的小工具
early="from types import SimpleNamespace\n_tb0=tube\ndef tube(p,r,n,ph=0,color='94805f'):p=np.asarray(p,float);_tb0(p,np.broadcast_to(np.asarray(r,float),(len(p),)),n,ph,color)\ndef sheet_(Z,col,key):\n    c=np.array(mesh.rgb(col),float) if isinstance(col,str) else col;c=np.broadcast_to(c,(Z.shape[0]-1,)+(Z.shape[1],3)) if np.ndim(c)<3 else c;E._strip(Z+O3,np.array(c),key,False);key!='ElderBark' and E._strip(Z[::-1]+O3,np.array(c)[::-1],key,False)\n"
R("# ---- 树根就是回家的路:根背磨平的走道,越靠近家灯越多\n",early+lib+"woodpts()\n# ---- 树根就是回家的路:根背磨平的走道,越靠近家灯越多\n")
R("    Q,nn,w_,u=ribbon(p,np.clip(r_*.5,1.3,4.2));WALK[i]=Q\n","    Q,nn,w_,u=strip(p,np.clip(r_*.5,1.5,4.2),'树根的路%d'%i,'树根',rail=0,lampd=0,skirt=1.2,lift=True);WALK[i]=Q\n    m=np.flatnonzero(inwood(np.vstack([Q+nn*(w_/2+1.)[:,None],Q-nn*(w_/2+1.)[:,None]])-[0,0,1.2]).reshape(2,-1).max(0)>.3);RL=m[(Q[:,2]-ground(Q[:,:2]))[m]>1.6]\n    if len(RL)>6:\n        for s2 in(-1,1):tube((Q+nn*(w_/2+.1)[:,None]*s2)[RL[0]:RL[-1]:2]+[0,0,1.1],.12,5,0,'6f8f4a')\n")
cut("    sg=1 if i%2 else -1;m=np.flatnonzero(np.interp(u,np.linspace(0,u[-1],len(r_)),r_)>3.4)","    a=3.;j_=0","    sg=1 if i%2 else -1\n")
R("round(float(np.abs(np.gradient(gaussian_filter1d(Q[:,2],6))/.75).max()*100)),'%'","'台阶',sum(k[4] for k in PATHS[-1]['segs'])")
# 台子:路面是平台和台阶
cut('_tb=tube\n','from scipy.ndimage import map_coordinates','')
R("PH=np.arange(wp[0,0],wp[-1,0],.4);n=len(PH);HH=gaussian_filter1d(np.interp(PH,wp[:,0],wp[:,1]),6,mode='nearest');","PH=np.arange(wp[0,0],wp[-1,0]+.2,.4);n=len(PH);HH=np.interp(PH,wp[:,0],wp[:,1]);")
R("WW=(w0+B)*np.minimum(1,ease(np.minimum(x,1-x)/.07)*.75+.25)","WW=(w0+B)*np.minimum(1,ease(np.minimum(x,1-x)/.07)*.3+.7)")
R("if z.any():WW[k]=min(WW[k],max(3.,hr[z].min()-RI[k]))","if z.any():WW[k]=min(WW[k],max(2.,hr[z].min()-RI[k]))")
R("RO=RI+WW;D=SimpleNamespace(name=name,","RO=RI+WW;cen=cyl(RI+np.minimum(WW*.5,2.),PH,HH);uu_=np.r_[0,np.cumsum(np.hypot(*np.diff(cen[:,:2],axis=0).T))];SG=prof(uu_,HH,tag='台 '+name);HH=zc(uu_,SG);FL=flat_(uu_,SG);cen[:,2]=HH+F;rec(name,WW.min(),uu_,cen,SG,'台');PATHS[-1]['off']=(WW-np.minimum(WW*.5,2.));PATHS[-1]['P'][:,2]=HH+F;PATHS[-1]['out']=cyl(RO-.4,PH,HH);D=SimpleNamespace(FLAT=FL,name=name,")
cut("top=np.stack([cyl(np.maximum(RI-14,20),PH,HH)","    v=np.linspace(0,1,13)","walkmesh(uu_,cyl(np.maximum(RI-14,20),PH,HH)[:,:2],cyl(RO,PH,HH)[:,:2],[[a,b,p+F,q+F,n_] for a,b,p,q,n_ in SG],'bda06b','a08a58',1.)\n    PATHS[-1]['segs']=[[a,b,p+F,q+F,n_] for a,b,p,q,n_ in SG]\n")
R("G_.append(cyl(np.maximum(r_,30),PH-.31*dp*x_,HH+z))","G_.append(cyl(np.maximum(r_,30),PH-.31*dp*x_,HH+z-.25))")
R("tube(cyl(RO-.4,PH,HH+1.05),(.15+.03*np.sin(PH)),5,0,'6f8f4a');k=2","tube(cyl(RO-.2,PH,HH+1.1),(.13+.03*np.sin(PH)),5,0,'6f8f4a')\n    for k in range(1,n,2):tube(cyl(np.full(2,RO[k]-.2),np.full(2,PH[k]),HH[k]+np.array([-.1,1.1])),.06,4,0,'7a5c3b')\n    k=2")
# 屋子:洞口够宽,后面有整块木头
cut('QC=[];QI=[]\nfor gi','def quad(ix)','CARVE=[]\n')
R("def niche(o,tn,out,w,h,fl,kind,cat,shelf=0.,cov=None):","def niche(o,tn,out,w,h,fl,kind,cat,shelf=0.,cov=None,mind=None):")
R("    B,lean=blob(w,h,kind) if cov is None else (cov[0],cov[1]);n=len(B)","""    B,lean=blob(w,h,kind) if cov is None else (cov[0],cov[1])
    if cov is None:
        B,fl=fitB(B,h,cat,fl,kind=='缝' and g.random()<.45)
        if B is None:no('不够宽');return None
        w=float(np.ptp(B[:,0]))
    LAST.clear();LAST.update(fl=fl,w=w)
    n=len(B)""")
R("    ws=ws-.75;PB=","""    need=7.5 if cat=='公共' else 6.5 if cat=='店' or fl>1 else 5.5;dep=solid(o,tn,out,B,fw)
    if mind==4. and md<-2.2:no('离门阶太远');return None
    mind=mind or MIND[0]
    if dep<(need if mind is None else mind):no('深不够');return None
    LAST.update(dep=dep);ROOMS.append((o,tn,out,w,h,fw,min(dep,need)))
    ws=ws-.75;PB=""")
R("    # 墙:填满这个轮廓\n","    # 墙:填满这个轮廓\n    LAST['surf']=surf;LAST['fr']=fr;LAST['shelf']=shelf\n")
R("    lamp(surf(np.array([ud+sg*1.0])","    LAST['door']=surf(np.array([ud]),np.array([0.]),np.array([fr+(.9 if shelf else .8)]),True)[0]\n    lamp(surf(np.array([ud+sg*1.0])")
R("def reg(nm,cat,grp,on,o,f,w,h,fl,kind,B=None,dp=None):HOME.append({","def reg(nm,cat,grp,on,o,f,w,h,fl,kind,B=None,dp=None):HOME.append({'门前的点':(LAST['door']+O3).round(2).tolist(),**({'最多往里':round(LAST['dep'],1)} if 'dep' in LAST else {}),**LAST.get('more',{}),")
R("'深':round(float(np.clip(w*.55,3.2,5.8)),1),","")
s=s.replace("'宽':round(float(w),1),'高'","'宽':round(float(LAST.get('w',w)),1),'高'").replace("'层数':int(fl)","'层数':int(LAST.get('fl',fl))")
R("洞=(g.uniform(5,10.5),g.uniform(3.8,9)),缝=(g.uniform(4.2,5.6),g.uniform(7.5,14)),疤下=(g.uniform(8.,14),g.uniform(3.4,4.8)),夹角=(g.uniform(5.5,11),g.uniform(4.6,9.5))","洞=(g.uniform(5.4,10.5),g.uniform(3.8,9)),缝=(g.uniform(4.3,6.4),g.uniform(6.6,13)),疤下=(g.uniform(8.,13),g.uniform(3.5,4.8)),夹角=(g.uniform(5.8,11),g.uniform(4.6,9.5))")
R("for D in DECKS:\n        d=np.abs(D.PH-ph)*2.9<w*.5+1;z=D.HH[d]\n        if len(z) and ((z>h+.6)&(z<h+hh+2.5)).any():return False\n    if shelf:\n        for p_ in CLIMB:","""for D in DECKS:
        d=np.abs(D.PH-ph)*2.9<w*.5+1;z=D.HH[d]
        if len(z) and ((z>h+.4)&(z<h+hh+2.5)).any():return False
        if shelf and len(z) and ((z<=h+.4)&(z>h-3.)).any():return False
        d=np.abs(D.PH-ph)*2.9<max(w*.3,2.)
        if not shelf and d.any() and (np.abs(D.HH[d]-h)<1.5).any() and np.abs(D.HH[d]-h).max()>.02:return no('门前不平')
        if not shelf and d.any() and (np.abs(D.HH[d]-h)<.05).all() and np.abs(D.RI[d]-float(env(ph,h+1.))).min()>7:return no('离路太远')
    X=None
    if shelf:
        X=homelink(ph,h,w)
        if X is None or np.hypot(*(X.cen[-1]-o)[:2])>5.5:return no('路')
    if 1:
        for p_ in CLIMB:""")
R("    SPOT.append((ph,h,w,hh));BODY.append((o,w*.6));reg(nm,cat,grp,'树干表面',o,out,w,hh,fl,kd,Bq[0],Bq[2]);return True","    SPOT.append((ph,h,w,hh));BODY.append((o,w*.6));reg(nm,cat,grp,'树干表面',o,out,w,hh,fl,kd,Bq[0],Bq[2])\n    if X is not None:drawroute(X,'到%d'%len(HOME),'家路')\n    joinup(np.array(HOME[-1]['门前的点'])-O3,None,1.8,9.,('台','家路'),'门前')\n    return True")
# 主路
cut("def climb(pts,w=2.2,say=True):","for p in([(12,104),(2,118)",route+"NC=10**6\n")
0 and s.replace("WQ=np.vstack([np.column_stack([D_.PH,D_.HH]) for D_ in DECKS]+CQ)","NC=len(CQ);WQ=np.vstack([np.column_stack([D_.PH,D_.HH,D_.FLAT]) for D_ in DECKS]+CQ);WQ=WQ[WQ[:,2]>.5]")
# 背面也有一条从树脚上去的路
R("[(12,104),(30,106),(47,108)]","[(12,104),(30,106),(47,105)]")
R("('背面上',[(264,182)","('背面上',[(262,181)")
R("for p in([(12,104),(2,118),(24,131)],","for p in([(50,103),(47,105)],[(12,104),(2,118),(24,131)],")
R("('背风',[(226,168)","('背面低',[(234,66),(258,70),(284,75)],[(262,6,6)],3.),('背风',[(226,168)")
R("[(318,222),(326,236)],","[(284,75),(300,88),(246,125),(292,155),(262,181)],[(318,222),(326,236)],")
R("[(326,236),(313,254),(327,272),(312,291),(326,309),(312,327),(322,345)]","[(357,250),(369,265),(352,280),(367,296),(350,312),(362,326),(322,346)]")
R("[(33,11,6)],3.)","[(33,11,6),(51,2.8,3)],3.)")
R("(149,417),(132,437)]","(149,417),(128,436)]")
# 每条根的顶上都接到主路,接不到台子的,先接到旁边已经接上的根
cut("WQ=np.vstack([np.column_stack([D_.PH,D_.HH]) for D_ in DECKS]+CQ)\n","def cover(",open('/tmp/w/vox.py').read()+"""NC=len(CQ)
def decksrc(names,st=6):
    r=[]
    for n_ in names:
        D=DK[n_]
        for k in range(2,D.n-2,st):
            if D.FLAT[k] and D.FLAT[k-1:k+2].all():p=cyl(np.array([D.RO[k]-.5]),D.PH[k:k+1],D.HH[k:k+1])[0];c=p[:2]-axis(np.array(D.HH[k]));r.append((p,np.r_[c/np.hypot(*c),0]))
    return r
_m=voxroute((-330,330,-330,330,F-8,F+112),decksrc(['二段','木湾','背面低']),{i:Q[0] for i,Q in WALK.items()},'树根到主路');print('没接上的根',_m)
""")
# 盖住凹陷的大屋
R("cover(float(DK[dn].PH[k]),float(DK[dn].HH[k])+.2,","DK[dn].FLAT[max(k-1,0):k+2].all() and cover(float(DK[dn].PH[k]),float(DK[dn].HH[k]),")
R("and fw>float(env(ph,h))+2:break","and fw>float(env(ph,h))+1:break")
R("w=float((r-l).max());o=o0+out*fw","w=float((r-l).max());o=o0+out*fw;fl=1+sum(wat(B,3.1*i)>=3.5 and wat(B,3.1*i+2)>=2.5 and 3.1*i+2.4<H_ for i in range(1,fl))\n    dep=solid(o,tn,out,B,0.)\n    print('凹陷',round(ph),round(h),'深',dep,'宽',[round(wat(B,v),1) for v in(.02,1.,2.1)])\n    if dep<4 or min(wat(B,v) for v in(.02,1.,2.1))<9:return")
R("Bq=niche(o,tn,out,w,H_,fl,'整片凹陷',cat,3.4,(B,.0));","Bq=niche(o,tn,out,w,H_,fl,'整片凹陷',cat,3.4,(B,.0));LAST['dep']=dep;ROOMS.append((o,tn,out,w,H_,0.,min(dep,7.5)));")
R("sorted(cc_,reverse=True)[:40]","sorted(cc_,reverse=True)[:120]")
# 沿路的店
R("h=float(D.HH[k])+.15+lv","h=float(D.HH[k])+lv\n            if not lv and not D.FLAT[k]:continue")
i=s.index("            if lv and abs(lv)<15:\n                a0,b0=");j=s.index("        elif nm:",i);s=s[:i]+s[j:]
R("float(D2.HH[k])+.15+lv","float(D2.HH[k])+lv")
R("        for q in range(700 if nm else 260):\n","        for q in range(1100 if nm else 260):\n            MIND[0]=None if q<500 else 4.5\n")
R("            for q in range(1500):\n                D2","            for q in range(2500):\n                MIND[0]=None if q<1000 else 4.5;D2")
R("    print(dn,ok,'/',len(L))","    MIND[0]=None;print(dn,ok,'/',len(L),dict(WHY));WHY.clear()")
R("if len(best)>26:break","if len(best)>44:break")
R("for q in range(900):\n            f=g.uniform(0,360)","for q in range(1700):\n            f=g.uniform(0,360)")
R("            wide=float(np.mean(env(f+np.array","            if (np.abs(dh)<2.6).any() and np.abs(du[np.abs(dh)<2.6]).min()<dm[0]*.5+1.5:continue\n            wide=float(np.mean(env(f+np.array")
R("WP=np.vstack([np.column_stack([D.PH,D.HH]) for D in DECKS]+CQ[:NC]);","WP=WPTS();")
R("np.abs(dh)<=.62*np.abs(du)+.5)|(d<5)","np.abs(dh)<=.34*np.abs(du)-2)&(WP[:,2]>.5)&(np.abs(du)<64)")
R("if not(dm[0]*.5+3<d[k]<48):continue","if not(dm[0]*.5+3<d[k]<64):continue")
i=s.index("                f1=f-((f-wp[0]+180)");j=s.index("ok+=1;break",i);s=s[:i]+"                "+s[j:]
R("NC=len(CQ);scatter(66)","scatter(86)")
exec(open('/tmp/w/mk11b.py').read())
import os;os.makedirs(D+'定稿/程序',exist_ok=True);open(D+'定稿/gushu11.py','w').write(s)

s=open(D+'定稿/gushu11.py').read()
a="views['PathNight']"
i=s.index("vf=views['FootMorn']")
s=s[:i]+"""for nm_,Yn,off,up_ in(('GateMorn','接到大枝',110,50),('GateBMorn','枝路G',130,50)):
    Y=[y for y in PATHS if y['nm']==Yn][-1]['P'];m_=Y[len(Y)*2//3];o_=m_[:2]/np.hypot(*m_[:2]);e_=m_+np.r_[o_*off,up_*.0+20];views[nm_]=[[float(e_[0]+C[0]),float(e_[2]),float(e_[1]+C[1])],[float(m_[0]+C[0]),float(m_[2]),float(m_[1]+C[1])]]
"""+s[i:]
open(D+'定稿/gushu11.py','w').write(s)
