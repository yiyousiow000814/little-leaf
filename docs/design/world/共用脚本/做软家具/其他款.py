# OLD=旧款的家具夹 python3 其他款.py 出的夹 名单.txt [名字的正则]   照点头的六款，做完其他沙发、软椅和坐榻。只印：型号、面数、远看面数、大小
import sys,re,copy;from 换垫 import *
import 样品 as Y
OUT=sys.argv[1];Y.OUT=OUT;SRC=Y.SRC;os.makedirs(OUT,exist_ok=True)
def ren(ps,sfx):
    L=[]
    def w(x):
        for p in x: w(p) if isinstance(p,(list,tuple)) else L.append(p)
    w(copy.deepcopy(ps))
    for p in L: p.m+=sfx
    return L
def col(m,i): return next(e['col'] for e in m.soft if e['i']==i)
def skirt(w,d,r,z,m,pipe,flare=.016,pleat=.007):
    "布裙：从坐垫下面垂到地，四角和中间有褶"
    O=rrect(w,d,r,4,9);L=arclen(O);n=np.roll(O,-1,0)-np.roll(O,1,0);n=np.c_[n[:,1],-n[:,0]];n/=np.linalg.norm(n,axis=1)[:,None];R=[];U=[]
    for t in(0,.45,1): q=O+n*(flare*t+pleat*t*np.sin(L[:-1]*2*pi/(L[-1]/26)))[:,None];R.append(np.c_[q,np.full(len(O),z*(1-t))]);U.append(np.c_[L,np.full(len(L),z*(1-t))])
    return [fixout(clean(Part(*grid(R,U),m,60)),np.array([0,0,z/2])),tube(np.c_[O+n*.002,np.full(len(O),z)],.0055,pipe)]
def qing():
    "初晴的村子：套着布套的椅子，方一点、靠背平，布裙垂到地，脏了可以拆下来洗"
    S=Shell(.765,.765,-.275,lambda t:.590+.270*float(ss(.58,.34,abs(t))),lambda t:.135+.015*float(ss(.5,.2,abs(t))),'布',z0=.10,p=4.6,nt=38,pad=.026,rc=.070);L=[S.part]
    for sg in(0,-1): L.append(tube(S.R[sg]+[0,-.010,0],.0055,'边',True,4,up=(0,1,0)))
    L+=[p.at((0,-.035,.10)) for p in cushion(.60,.65,.195,'布',None,crown=0,r=.05,bulge=.006,rings=(1,0),n=3,e=3,wr=0)]
    L+=[p.at((0,-.060,.285)) for p in cushion(.515,.620,.110,'布','边',crown=.038,r=.075,bulge=.020,seed=2,wallk=4)]
    L+=[p.at((0,.005,0)) for p in skirt(.755,.755,.10,.185,'布','边')]
    L+=[p.at((-.03,.120,.560),rot('y',-6),rot('x',-15)) for p in pillow(.37,.35,.19,'枕','枕边',seed=14)];return L
def qiao():
    "长桥镇：皮的俱乐部椅，扶手又厚又圆，靠背不高，前面一排铜钉"
    S=Shell(.782,.79,-.265,lambda t:.585+.225*float(ss(.62,.22,abs(t))),lambda t:.150+.010*float(ss(.5,.2,abs(t))),'布',z0=.115,p=3.3,nt=38,pad=.022,rc=.085);L=[S.part]
    for sg in(0,-1):
        q=S.R[sg]+[0,-.016,0];L.append(tube(q,.0055,'边',True,4,up=(0,1,0)))
        o=q[[0]+list(range(5,len(q)))];o=S.R[sg][4:13];d=arclen(o,False)
        for s_ in np.linspace(.02,d[-1],11): p=np.array([np.interp(s_,d,o[:,k]) for k in range(3)]);c=np.r_[S.C[sg],.40];v=(c-p)*[1,0,1];p=p+v/np.linalg.norm(v)*.026;L.append(knob((p[0],-.265-.050,p[2]),.0075,'铜',k=5,flat=.7))
    L+=[p.at((0,-.045,.115)) for p in cushion(.50,.62,.160,'布',None,crown=0,r=.05,bulge=.012,rings=(1,0),n=3,e=3,wr=0)]
    L+=[p.at((0,-.070,.272)) for p in cushion(.465,.615,.120,'布二','边',crown=.040,r=.070,bulge=.022,seed=2,wallk=4)]
    for x in(-1,1):
        for y in(-1,1): L.append(leg((x*.30,y*.27,.13),(x*.305,y*.285,0),.030,.022,'木',10,[(0,1),(.3,1.1),(.7,1.05),(1,.85)]))
    L+=[p.at((.02,.085,.540),rot('y',6),rot('x',-16)) for p in pillow(.34,.32,.18,'枕','枕边',seed=15)];return L
def ying():
    "樱花小镇：弯弯的长椅，扶手跟靠背连成一条弧"
    S=Shell(1.69,.69,-.240,lambda t:.560+.235*float(ss(.80,.42,abs(t)))+.020*cos(pi*t/.9)*(abs(t)<.45),lambda t:.120+.01*float(ss(.6,.3,abs(t))),'布',z0=.135,p=3.2,nt=46,pad=.026,rc=.055);L=[S.part]
    for sg in(0,-1): L.append(tube(S.R[sg]+[0,-.010,0],.005,'边',True,4,up=(0,1,0)))
    L+=[p.at((0,-.030,.135)) for p in cushion(1.50,.53,.155,'布',None,crown=0,r=.06,bulge=.010,rings=(1,0),n=3,e=6,wr=0)]
    for x in(-1,1):
        L+=[p.at((x*.358,-.045,.285)) for p in cushion(.705,.535,.105,'垫','边',crown=.036,r=.085,bulge=.018,seed=4+x,wallk=4)]
        for y in(-1,1): L.append(leg((x*.64,y*.18,.15),(x*.69,y*.25,0),.021,.011,'木',8))
    L+=[p.at((-.48,.070,.560),rot('x',-16)) for p in pillow(.34,.33,.17,'枕','枕边',seed=3)]+[p.at((.46,.065,.555),rot('x',-18),rot('z',-8)) for p in pillow(.33,.33,.17,'枕二',None,seed=8,round_=True,button='枕二边')];return L
def corner(m):
    "小叶镇的转角沙发：跟单人那张一家，右边一只卷扶手，左边伸出来可以躺"
    L=[];c='布'
    L+=[p.at((0,.395,.13)) for p in cushion(2.17,.765,.165,c,None,crown=0,r=.05,bulge=.008,rings=(1,.5,0),n=3,e=7,wr=0)]
    L+=[p.at((-.710,-.385,.13)) for p in cushion(.765,.82,.165,c,None,crown=0,r=.05,bulge=.008,rings=(1,.5,0),n=3,e=4,wr=0)]
    for x,y,w,d in((.625,.290,.600,.590),(.020,.290,.600,.590),(-.595,.290,.620,.590),(-.610,-.395,.590,.770)): L+=[p.at((x,y,.290)) for p in cushion(w,d,.100,'布二','边',crown=.036,r=.065,bulge=.014,seed=int(x*9+20),wallk=4)]
    st=lambda V:np.c_[V[:,0],-V[:,2],V[:,1]]
    L+=[p.bend(st).at((0,.790,.44)) for p in cushion(2.17,.60,.115,c,'边',crown=.010,r=.07,bulge=.010,rings=(1,.7,0),n=3,e=7,wr=0)]
    L+=[p.bend(st).at((-1.090,-.005,.44),rot('z',90)) for p in cushion(1.57,.60,.115,c,'边',crown=.010,r=.07,bulge=.010,rings=(1,.7,0),n=3,e=5,wr=0)]
    L+=[p.at((-1.040,.740,.14)) for p in cushion(.13,.13,.598,c,None,crown=.008,r=.045,bulge=0,rings=(1,.6,0),n=3,e=1,wr=0,bottom=False)]
    for x in(.625,.020,-.585): L+=[p.bend(st).at((x,.690,.585),rot('x',-9)) for p in cushion(.590,.350,.105,'布二','边',crown=.045,r=.080,bulge=.014,seed=int(x*7+30),bottom=False)]
    for y in(.275,-.420): L+=[p.bend(st).at((-.985,y,.585),rot('x',-9),rot('z',90)) for p in cushion(.650 if y>0 else .700,.350,.095,'布二','边',crown=.045,r=.080,bulge=.014,seed=int(y*7+40),bottom=False)]
    L+=[p.bend(lambda V:V*[1,1.10,1]+[.700,.392,0]) for p in Y.roll(c,'边','边')]
    P=[e for e in m.soft if e['i'] in(2,3,4,5)];n=0
    for e,(x,y,a,r) in zip(P,((-.80,.470,38,0),(-.13,.520,4,0),(.56,.515,-5,1),(-.800,-.300,84,0))):
        n+=1;b=m.fab(e,'枕');q=m.solid(dk(e['col'],.80));L+=[p.at((x,y,.580),rot('x',-17),rot('z',a)) for p in pillow(.37,.36,.17,b,q,seed=n,round_=bool(r),button=q if r else None)]
    e=next(e for e in m.soft if e['i']==6);w=m.fab(e,'坐');L+=[p.at((-.610,-.450,.418)) for p in cushion(.56,.42,.020,w,None,crown=.008,r=.02,bulge=.003,e=4,wallk=2,rings=(1,.9,.6,0),wr=.006)];return L
def slab(m):
    "樱花一带的圆角木块、布垫，旧款是两块交叉的板加四个圆柱叠在一起，叠着的面会发黑。换成一整块圆角的"
    R=[];bb=lambda p:(p.V[p.F].reshape(-1,3).min(0),p.V[p.F].reshape(-1,3).max(0))
    for p in m.rest:
        if len(p.F)!=236: R.append(p);continue
        lo,hi=bb(p);e=next((e for e in m.soft if e['i']==int(p.m[1:]) and abs(e['lo'][2]-lo[2])<.01),None)
        if e:
            e['lo']=np.minimum(e['lo'],lo);e['hi']=np.maximum(e['hi'],hi);c,E,d=e['box'];d=d.copy()
            for a in range(3): d[int(np.argmax(np.abs(E[:,a])))]=e['hi'][a]-e['lo'][a]
            e['box']=((e['lo']+e['hi'])/2,E,d);continue
        R=[q for q in R if not(q.m==p.m and len(q.F)==12 and (bb(q)[0]>lo-.004).all() and (bb(q)[1]<hi+.004).all())];s=hi-lo;c=(lo+hi)/2;k=int(np.argmin(s))
        if k==1: R+=[q.at((c[0],hi[1],c[2]),rot('x',90)) for q in cushion(s[0],s[2],s[1],p.m,None,crown=0,r=min(.05,s[2]*.2),bulge=0,rings=(1,0),n=5,e=1,wr=0,wallk=1)]
        else: R+=[q.at((c[0],c[1],lo[2])) for q in cushion(s[0],s[1],s[2],p.m,None,crown=0,r=.05,bulge=0,rings=(1,0),n=5,e=1,wr=0,wallk=1)]
    m.rest=R
def settle(P):
    "抱枕离坐垫还有一两公分的，往下放到碰着"
    from 查远看 import groups,bvh
    P=[p for p in P if len(p.F)];C=[dict(V=p.V[np.unique(p.F)],F=np.unique(p.F,return_inverse=True)[1].reshape(-1,3)) for p in P];z0=min(c['V'][:,2].min() for c in C);G=groups(C,.005,True)
    for g in G:
        V=np.vstack([C[i]['V'] for i in g])
        if V[:,2].min()<z0+.1 or np.ptp(V[:,2])<.15 or len(g)==len(P): continue
        T=[bvh(C[i]['V'],C[i]['F']) for i in range(len(P)) if i not in g];h=[q[3] for v in V[V[:,2]<V[:,2].min()+.08] for t in T for q in [t.ray_cast(v.tolist(),(0,0,-1),.05)] if q[3] is not None]
        if h and .003<min(h)<.045:
            for i in g: P[i].V=P[i].V-[0,0,min(h)+.006]
    return P
def one(n):
    b=re.sub(r'_[A-Z](?=@|$)','',n);m=Model(SRC+n+'.glb',OUT);T=lambda *a,**k:tex(cloth(*a,**k),OUT);W=next((m.mats[p.m] for p in m.rest if m.mats[p.m][0] and m.mats[p.m][1]>=.9),None)
    if b in('扶手椅@晴','扶手椅@桥'):
        c=col(m,0);g=next(e for e in m.soft if e['i']==1)['col'];M=dict(边=(None,1,dk(c,.78 if b[-1]=='桥' else .82)),枕=(T(g,'条' if b[-1]=='晴' else '格',mix(g,'#f8f0dc',.75)),.36,None),枕边=(None,1,dk(g,.82)))
        if b[-1]=='晴': M['布']=(T(c,'细条',mix(c,'#f6ecd6',.22) if rgb(c).mean()<.75 else dk(c,.90)),.30,None);P=qing()
        else: M.update(布=(T(c,'绒'),.30,None),布二=(T(dk(c,1.05),'绒'),.30,None),木=(tex(wood('#5d4030'),OUT),.35,None),铜=(None,1,'#c9a04e'));P=qiao()
    elif b=='软长椅@樱':
        c=col(m,1);P=ying();M=dict(布=(T(c,'绒'),.30,None),垫=(T(dk(c,1.04),'花',mix(c,'#f6ecd6',.35)),.42,None),边=(None,1,dk(c,.78)),木=W or (tex(wood('#cfa575'),OUT),.35,None),枕=(T('#f3e9d8','花','#dba0a8'),.34,None),枕边=(None,1,'#c98a92'),枕二=(T('#dba0a8','绒'),.30,None),枕二边=(None,1,'#b87a84'))
    elif b=='沙发组@城':
        P=[];M=dict(m.mats);keep=[p for p in m.rest if not(p.V[:,2].max()<.13 and len(p.F)==12)]
        def add(ps,c,p1,p2,sfx,place):
            q=ren(ps,sfx)
            for p in q: p.bend(place)
            P.extend(q);M.update({k+sfx:v for k,v in dict(布=(T(c,'人字' if sfx=='一' else '绒'),.27,None),垫=(T(dk(c,1.05),'人字'),.24,None),边=(None,1,dk(c,.80)),木=(tex(wood({'A':'#b98a58','B':'#8a6142','C':'#cdb088'}[n.split('_')[1][0]]),OUT),.35,None),枕=(T(p1,'叶' if sfx=='一' else '点',mix(p1,'#f6ecd6',.7) if rgb(p1).mean()<.75 else '#d9b06a'),.38,None),枕边=(None,1,dk(p1,.84)),枕二=(T(p2,'绒'),.3,None),枕二边=(None,1,dk(p2,.8))).items()})
        add(Y.city_sofa()[0],col(m,0),col(m,3),col(m,4),'一',lambda V:V*[1,.925,1]+[0,.697,0])
        C=[e for e in m.soft if e['i'] in(5,7)];xs=sorted({e['i'] for e in C})
        for i,x,sf in((5,-.620,'二'),(7,.620,'三')): add(Y.city_one()[0],col(m,i),col(m,3),col(m,4),sf,lambda V,x=x:V*[-.91,-.91,1]+[x,-.730,0])
        P=keep+P
    elif b=='转角沙发@叶':
        c=col(m,1);P=corner(m);M=dict(m.mats);M.update(布=(T(c,'绒'),.30,None),布二=(T(dk(c,1.05)),.30,None),边=(None,1,dk(c,.78)));P=m.rest+P
    else:
        if b=='窗边长榻@樱': slab(m)
        if b=='头等车座椅@桥': m.rest=[p for p in m.rest if m.mats[p.m][2] is None]   # 白色的搭布重做
        if n=='扶手椅_C@叶': m.rest=[p for p in m.rest if p.V[:,2].max()>.17]        # 四根跟椅子没连着的小木桩拿掉
        m.go();P=m.parts;M=m.mats
        if b=='头等车座椅@桥': bk=[p for e,_ in zip(m.soft,m.soft) if e['hi'][2]-e['lo'][2]>.5 and e['kind']=='靠' for p in e['L']];P=P+drape(bk,-.23,.23,.70,.915,-.2,m.cloth('#f5efe1','平'),m.solid('#dfc9a0'))
    if b in('木沙发@晴','木沙发@海','坐垫地台@叶'): P=settle(P)
    z0=min(p.V[:,2].min() for p in P if len(p.V))
    if b in('转角沙发@叶','卧车沙发@桥'):   # 旧款的底座离地五六公分，下面没有脚，补一圈退进去的木底座
        M['底']=(tex(wood('#5d4030'),OUT),.35,None);bxs=[(0,.41,2.00,.60),(-.71,-.34,.60,.80)] if b[-1]=='叶' else [(0,0,1.54,.50)]
        for x,y,w,d in bxs: P=P+[p.at((x,y,0)) for p in cushion(w,d,.16 if b[-1]=='叶' else .10,'底',None,crown=0,r=.02,bulge=0,rings=(1,0),n=1,e=1,wr=0,wallk=1)]
    t,lo,hi=save(f'{OUT}/{n}.glb',n,P,M);from 远看 import far;f=far(f'{OUT}/{n}.glb',f'{OUT}/{n}_远.glb');return f'{n} {t} {f} 宽 {lo[0]:.2f} {hi[0]:.2f} 前后 {lo[1]:.2f} {hi[1]:.2f} 高 {hi[2]:.2f}'
if __name__=='__main__':
    for n in open(sys.argv[2]).read().split():
        if len(sys.argv)<4 or re.search(sys.argv[3],n): print(one(n))
