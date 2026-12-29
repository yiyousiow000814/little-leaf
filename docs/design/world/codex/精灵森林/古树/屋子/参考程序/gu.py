# 古树上的屋子：里面的形状跟着洞口走。位置.json 的「轮廓」是洞口正面（往旁边, 往上）；从墙往里多深、什么形状，这里定
import sys,json,random,time,math,collections,multiprocessing as mp
sys.path[:0]=['/tmp/r/di','/tmp/r','/tmp/r/lin']
import di
from pu import *            # 带着 nao、build、K、MID、fill、dense
from di import cutroom,edges,shape_,ext,rot_,tr_,sc_
from free import free
SD=int(next((a[3:] for a in sys.argv if a.startswith('sd=')),0))
POS=next((a[4:] for a in sys.argv if a.startswith('pos=')),'/mnt/project-files/story/精灵古树_树形/第十次/位置.json');OUT='/tmp/r/gu/'
OLD=json.load(open('/tmp/r/lin/all.json'));OLD=list(OLD.values()) if isinstance(OLD,dict) else OLD
BY={o['名字']:o for o in OLD if o['名字']};HM_=[o for o in OLD if o['用途']=='住家']
# 往里的形：(沿着墙的比例, 往里的比例)，从左前角到右前角
BK={'洞':[[(-.06,.45),(.05,.85),(.4,1),(.85,.9),(1.06,.5)],[(-.02,.3),(-.05,.7),(.25,.95),(.7,1),(1.02,.72),(1.08,.35)],[(.02,.5),(.2,1),(.6,.88),(1.1,.95),(1.12,.4)],[(-.12,.35),(-.1,.8),(.35,.86),(.55,1),(.95,.95),(1.03,.45)]],
'缝':[[(-.02,.5),(.1,1),(.75,.96),(1.1,.55)],[(-.15,.5),(-.18,.97),(.5,1),(.95,.6)],[(.03,.4),(.25,.98),(1.12,1),(1.15,.5)]],
'疤下':[[(-.02,.4),(.12,.8),(.42,1),(.78,.86),(1.02,.42)],[(0,.55),(.25,.8),(.65,1),(.98,.85),(1.03,.4)],[(-.04,.6),(.1,.95),(.45,.84),(.7,1),(1.04,.6)]],
'夹角':[[(.0,.5),(.12,.98),(.4,1),(.9,.45)],[(.1,.45),(.62,1),(.92,.95),(1.04,.5)],[(-.1,.4),(.05,.95),(.55,.9),(1.0,.62)]],
'整片凹陷':[[(-.02,.4),(.08,.85),(.35,1),(.62,.9),(.9,1),(1.04,.55)]]}
def poly_(L,R,b0=.05):
    o=[]
    for k,((x,y),(X,Y)) in enumerate(zip(L,L[1:]+L[:1])):
        l=math.hypot(X-x,Y-y);b=0 if k==len(L)-1 else R.uniform(.02,b0)*l
        for t in np.linspace(0,1,8)[:-1]:h=4*b*t*(1-t);o.append((x+(X-x)*t-(Y-y)/l*h,y+(Y-y)*t+(X-x)/l*h))
    return Polygon(o)
def wood_in(kind,a,b,D,R):          # 洞里的地板：前面是墙，两边和后面跟着木头
    w=b-a;t=R.choice(BK[kind]);t=[(1-x,y) for x,y in t][::-1] if R.random()<.5 else t;sk=R.uniform(-.14,.14)*D
    L=[(a+w*x+sk*y+R.uniform(-.15,.15),D*y*R.uniform(.94,1)) for x,y in t];P=poly_([(a,0)]+L+[(b,0)],R)
    P=P.buffer(0);P=P.buffer(-.35).buffer(.7).buffer(-.35);P=max(getattr(P,'geoms',[P]),key=lambda g:g.area);P=P.union(Polygon([(a+.05,0),(b-.05,0),(b-.35,.6),(a+.35,.6)])).intersection(box_(-30,0,30,30));return max(getattr(P,'geoms',[P]),key=lambda g:g.area)
from shapely.geometry import box as box_
def span(b,z0,z1):      # 洞口在 z0 到 z1 都够宽的一段（含地板中间附近最长的）
    P=Polygon(b['轮廓']).buffer(0);I=None
    for z in np.linspace(z0,z1,6):
        g=LineString([(-60,z),(60,z)]).intersection(P);S=[(q.bounds[0],q.bounds[2]) for q in getattr(g,'geoms',[g]) if q.length>.5]
        if not S:return None
        s=max(S,key=lambda s:s[1]-s[0]);I=s if I is None else (max(I[0],s[0]),min(I[1],s[1]))
    return (I[0]+.2,I[1]-.2) if I and I[1]-I[0]>1.5 else None
def topz(b,u):
    P=Polygon(b['轮廓']).buffer(0);g=LineString([(u,.05),(u,60)]).intersection(P);g=min(getattr(g,'geoms',[g]),key=lambda q:q.bounds[1]) if not g.is_empty else None;return g.bounds[3] if g is not None and g.length else 0
def win_(F,m,R,front,b,z,shopban,big):      # 有外面的墙才有窗
    k=m['类'];W=[];small=k in('bath','wc','store');w,h,s=(.55,.55,1.5) if small else (1.1,1.2,.9);good=[]
    for x,y,a,kk,_ in edges(F.O,.12):
        if not m['P'].buffer(.03).contains(Point(x+math.cos(a)*.1,y+math.sin(a)*.1)) or kk>.3 or (front and not(y<.12 and math.sin(a)>.9)):continue
        if any(math.hypot(x-d[0][0],y-d[0][1])<w/2+.72 for d in F.doors) or any(math.hypot(x-p[0],y-p[1])<w/2+p[2] for p in shopban):continue
        if not F.W.is_empty and F.W.distance(Point(x,y))<w/2+.18:continue
        if front and (topz(b,x-w/2)<z+s+h+.15 or topz(b,x+w/2)<z+s+h+.15):continue
        good.append((x,y,a+PI))
    R.shuffle(good);n=1 if small else max(1,round(len(good)*.12/2.4+.4))
    while good and len(W)<n:
        c=max(good[:40],key=lambda p:min([math.hypot(p[0]-q['中'][0],p[1]-q['中'][1]) for q in W]+[4])+R.random()*1.2)
        if W and min(math.hypot(c[0]-q['中'][0],c[1]-q['中'][1]) for q in W)<w+.55:break
        g=1 if small else R.choice([.6,.8,1,1,1.3]);g=1 if any(math.hypot(c[0]-d[0][0],c[1]-d[0][1])<w*g/2+.72 for d in F.doors) or front and topz(b,c[0]+w*g/2)*0+min(topz(b,c[0]-w*g/2),topz(b,c[0]+w*g/2))<z+s+h+.1 else g
        W.append(dict(中=[r2(c[0]),r2(c[1])],朝=r2(math.degrees(c[2])),宽=r2(w*g),高=r2(h*(1 if small else R.choice([.8,1,1]))),底=s,间=m['名'],样='方窗'));good.remove(c)
    m['_w']=[(q['中'][0],q['中'][1],q['宽']) for q in W];return W
UP={'看云屋':'看云的地方','大桌屋':'小桌子的一层','过夜屋':'睡觉的一层','木作屋':'放木头和看图的一层','画墙屋':'画高处的一层','玩具屋':'坐着玩的一层','棋屋':'安静的一层','守夜屋':'看远处的一层'}
def who_(b,k):            # 这一间是谁：店和公共屋子照名字，家照顺序
    if b['类']=='店':x=P[b['名字']];return dict(t='店',o=BY[b['名字']],main=x[3][:4],mid_=x[3][4],ex=x[5],mids=x[6],out=x[8],nm=b['名字'])
    if b['类'] not in('住家','家'):x=GG[b['名字']];return dict(t='共',o=BY[b['名字']],main=tuple(x[2]),mid_=x[2][0] in SHARED_MID,ex=x[3],mids=x[4],nm=b['名字'])
    o=HM_[k];a=AS[o['编号']-1001];mn,*sz=Z[a[1]][2],*Z[a[1]][3];i=o['编号']-1001;return dict(t='家',o=o,main=(mn,*sz),mid_=mn in MIDN,ex=[],mids=MIDL[(i*3+a[2])%10:]+MIDL[:(i*3+a[2])%10],nm='')
def rooms_(I,A,n,R):     # A = 每层面积；每层第一间是留下来最大的一间
    t=I['t'];nm=I['nm'];fam=any(z in I['o']['住的人']['谁'] for z in('一家','兄弟','姐妹','孩子','四口','双胞胎','夫妻'))
    bath=('洗澡间','bath',2.9,5.2,1.35);wc=('厕所','wc',2.2,3.6,1.2);st=('放东西的小间','store',2.4,4.6,1.2)
    if t=='共':return [[(nm,'hall'),wc]+([st] if A[0]>34 else [])]+([[(UP.get(nm,'楼上的一层'),'top2')]] if n>1 else [])
    if t=='店':
        if n>1:return [[(nm,'hall'),('放货和洗手的小间','store',3.2,5.5,1.3)],[('店主的家','bed'),bath]]
        return [[(nm,'hall')]+([wc] if A[0]>42 else [])+[('放货的小间' if A[0]>42 else '放货和洗手的小间','store',2.8,5,1.3)]]
    bed=('卧室','bed1',8,13,2.3);kid=(R.choice(['孩子的小屋'] if fam else ['放东西和做手工的小屋','安静的小间']),'pod',5,8.5,1.8)
    if n>1 and A[0]<33:return [[('厅和厨房','hall')],[('楼上的卧室','bed'),bath]]
    if n>1:return [[('厅和厨房','hall'),bath],[('楼上的卧室','bed')]+([kid] if A[1]>24 else [])]
    if A[0]>44:return [[('厅和厨房','hall'),bath,bed,kid]]
    if A[0]>31:return [[('厅和厨房','hall'),bath,bed]]
    return [[('住人的一间','one'),bath]]
def bathf(F,m,R,miss):
    for q in(['小根澡盆','苔厕','树结水盆'],['叶子淋水','苔厕','小树结水盆']):
        sv=(F.obs.copy(),F.soft.copy(),list(F.fronts));z=[y_ for y_ in q if not F.wallput(m,y_,*K[y_],R,m['_w'])]
        if not z:break
        F.obs,F.soft,F.fronts=sv;m['家具'].clear()
    else:miss.append('洗澡')
    fill(F,m,['挂巾藤'],R)
def furnish(F,m,I,R,ent,sh,miss,only):
    k=m['类'];A=m['P'].area;c0=(m['P'].representative_point().x,m['P'].representative_point().y);main=I['main'];t=I['t'];mids=I['mids']
    if k in('hall','one'):
        ok=0
        if main[0]!='石炉灶' or t!='家':
            if I['mid_']:
                for q in(1,.88,.76):
                    if F.midput(m,main[0],r2(main[1]*q),r2(main[2]*q),main[3],R,.4 if t=='共' else .3,at=c0,angs=(R.uniform(-30,30),0,90,45) if main[1]!=main[2] else (0,),主=1,tries=22):ok=1;break
            else:
                for q in(1,.85,.72):
                    if not fill(F,m,[(main[0],dict(size=(r2(main[1]*q),r2(main[2]*q),main[3],.55),主=1))],R):ok=1;break
            if not ok:return '招牌放不下 '+main[0]
        else:miss+=fill(F,m,[('石炉灶',dict(主=1))],R)
        if t=='店':
            if '柜台和背后的货架' in I['ex']:
                for g in(1,.86,.75):
                    q=F.wallput(m,'柜台和背后的货架',r2(2.2*g),1.6,1.95,.6,R,m['_w'],near=sh or ent)
                    if q:break
                else:return '柜台放不下'
            if '揉面的大木桌*' in I['ex']:
                if not any(F.midput(m,'揉面的大木桌',r2(1.8*g),r2(.85*g),.85,R,.35,at=c0,angs=(0,90,45,135)) for g in(1,.85,.72)):return '木桌放不下'
            for z in mids:
                if z[-1]=='#':F.midput(m,z[:-1],1.0,1.0,.8,R,.42,at=c0,angs=(0,));break
            fill(F,m,[z for z in I['ex'] if z!='柜台和背后的货架' and z[-1]!='*'],R);dense(F,m,R,[z for z in mids if z[-1]!='#'],1.2,2+int(A/18))
        elif t=='共':
            fill(F,m,['叶子斗篷架']+I['ex'],R)
            if not any(z=='*空着' for z in mids):
                for z in mids:
                    if z[0]=='*':mid(F,m,z[1:],R,c0)
                dense(F,m,R,[z for z in mids if z[0]!='*'],1.3,2+int(A/14))
        else:
            if k=='one':
                if '床' not in main[0]:miss+=['床'] if fill(F,m,[R.choice(['苔藓小床','苔藓小床','豆荚床'])],R) else []
            if main[0] not in('石炉灶','小石炉'):miss+=fill(F,m,['小石炉' if k=='one' or A<22 else '石炉灶'],R)
            if not I['mid_']:
                for z in mids:
                    if MID[z][0]!=main[0] and mid(F,m,z,R,c0,(1,.85,.72) if z not in('小桌','摇椅','吊椅') else (1,)):break
            fill(F,m,['根水槽','小树皮架']+R.sample(['长苔凳','蕨盆','矮藤柜','碗和木勺架','藤箱','窗下卧榻','果子灯枝','靠墙小桌','叶子斗篷架'],3+int(A/8)),R);dense(F,m,R,['小桌','摇椅','垫','蘑菇凳'],1.25,1+int(A/16))
    elif k=='bath':bathf(F,m,R,miss)
    elif k=='wc':miss+=fill(F,m,['苔厕','小树结水盆'],R)
    elif k=='store':miss+=fill(F,m,['小树结水盆'],R) if '洗手' in m['名'] else [];fill(F,m,['小树皮架','藤箱','柴枝堆','藤衣篓'],R)
    elif k in('bed','bed1'):
        if fill(F,m,[R.choice(['叶帐大床','苔藓大床'])],R) and fill(F,m,['苔藓小床'],R):miss.append('床')
        if t=='店':miss+=fill(F,m,['小石炉'],R);fill(F,m,['根水槽','靠墙小桌','叶子斗篷架','藤箱','窗下卧榻','蕨盆'],R)
        else:fill(F,m,['床边树墩','叶子斗篷架','矮藤柜','树桌和凳','窗下卧榻','藤箱','蕨盆'][:3+int(A/6)],R)
        dense(F,m,R,['摇椅','小桌','垫'],1.2,1+int(A/16))
    elif k=='pod':
        if '孩子' in m['名']:miss+=['小床'] if fill(F,m,['豆荚床'],R) else [];fill(F,m,['孩子的木玩','床边树墩','藤箱','小树皮架'],R)
        elif '安静' in m['名']:fill(F,m,['窗下卧榻','小树皮架','坐垫堆','果子灯枝'],R)
        else:fill(F,m,['树桌和凳','小树皮架','晾叶架','藤箱','落叶筐'],R)
    elif k=='top2':
        if I['nm']=='过夜屋':fill(F,m,['上下两层的树床']*4+['藤箱','床边树墩'],R);dense(F,m,R,['小桌','垫'],1.3,2)
        else:fill(F,m,R.sample(I['ex'],len(I['ex']))[:6]+['窗下卧榻','窗下卧榻','蕨盆'],R);dense(F,m,R,[z for z in mids[::-1] if z[0]!='*'],1.25,2+int(A/16))
    m['家具'].sort(key=lambda q:-q.get('主',0))
def house(b,k,seed):
    R=random.Random(b['编号']*97+seed);kind=b['凹处'];I=who_(b,k);t=I['t'];front=not kind.startswith('枝');n=min(b['层数'],2);H=b['高'];fh=3.2 if H>=5.9 or not front else 2.9;NS=round(fh/.1775);dp=(b.get('墙离洞口') or 0)
    if front:
        s0=span(b,.1,2.15)
        if not s0:return None,'洞口太窄'
        W0=s0[1]-s0[0];lim=min(b.get('最多往里') or 9,{'共':7.5,'店':6.5}.get(t,6.5 if b['层数']>1 else 5.5))
        if n>1 and (H<5.4 or not span(b,fh+.1,fh+2.0) or t!='共' and W0<3.9 or ONE and t!='共'):n=1
        want={'共':64,'店':40 if I['main'][1]*I['main'][2]>3 else 32}.get(t,38 if n==1 else 30);cap=want*1.35
        if W0>12.5:s0=(lambda c:(c-6.2,c+6.2))(R.uniform(s0[0]+6.2,s0[1]-6.2));W0=12.4
        D=max(4.2,min(lim,cap/W0*1.12))*R.uniform(.93,1);O=[wood_in(kind,*s0,D,R)]
    else:
        n=1 if ONE else n
        w,d=b.get('最大宽') or max(b['宽'],6.2),b.get('最大深') or max(b['深'],5.6);w=min(w,{'共':10.5,'店':8.5}.get(t,8));q_=R.uniform(.62,1) if b.get('_窄') else 1;w*=q_;d*=R.uniform(.62,1) if b.get('_窄') else 1;nm=R.choice(list(di.SH));O=[shape_(nm,R,R.choice((1,-1)),R.uniform(-20,20),(w/9.4,d/7.2))];y0=O[0].bounds[1];O=[tr_(O[0],0,-y0)];x0,_,x1,y1=O[0].bounds;q_=min(1,(b.get('最大宽') or 9)/(x1-x0),(b.get('最大深') or 9)/y1);O=[tr_(sc_(O[0],q_,q_,origin=(0,0)),-(x0+x1)/2*q_,0)]
    O[0]=O[0].simplify(.01)
    if n>1:
        if front:
            s1=span(b,fh+.1,fh+2.0);w1=s1[1]-s1[0]
            P1=wood_in(kind,*s1,min(lim,max(D*R.uniform(.86,1),24/w1)),R)
            if w1<4.8:P1=P1.union(tr_(sc_(O[0],.86,.8,origin=(0,0)),0,.9)).buffer(-.3).buffer(.3)      # 上面的洞口窄，往里才变宽
            P1=max(getattr(P1,'geoms',[P1]),key=lambda g:g.area)
        else:P1=O[0].buffer(R.uniform(-.45,.1)).simplify(.01)
        O.append(P1)
    sh_=(0,0)
    if not front:
        dp_=O[0].bounds[3]-O[0].bounds[1];Q_=[Polygon([(x,dp_/2-y) for x,y in o_.buffer(.22).exterior.coords]) for o_ in O];U_=[free(b,3. if f_==0 else 5.9).buffer(.05) for f_ in range(n)];fw_=b['门朝'];gw=(b['门前的点'][0]-b['地板中心'][0])*math.cos(fw_)+(b['门前的点'][1]-b['地板中心'][1])*math.sin(fw_)
        for g_ in range(1 if not b.get('_窄') else 60):
            su,sw=(0,0) if g_==0 else (R.uniform(-1,1)*g_/60*4.5,R.uniform(-1,.6)*g_/60*4.5)
            if dp_/2+sw<gw-.6 and all(u_.contains(tr_(q_,su,sw)) for u_,q_ in zip(U_,Q_)):sh_=(su,sw);break
        else:return None,'碰到木头'
    PL=rooms_(I,[p.area for p in O],n,R);st=None
    if n>1:
        J=O[0].intersection(O[1]);r=.5;rm=1.08;sw=math.degrees(NS*.285/rm);best=None;x0,y0,x1,y1=J.bounds
        for _ in range(500):
            x,y=R.uniform(x0,x1),R.uniform(y0,y1);c=Point(x,y)
            if y<2.4 and front or not J.contains(c.buffer(1.66)):continue
            e=O[0].exterior.distance(c);a0=R.uniform(-180,180);s=R.choice((1,-1))
            f=lambda q:O[0].contains(Point(x+math.cos(rad(q))*2.0,y+math.sin(rad(q))*2.0).buffer(.3)) 
            if e<2.3 or _>250:best=(x,y,a0,s);break
        if not best:return None,'楼梯放不下'
        x,y,a0,s=best;st=dict(种='绕着一根粗枝柱子上去的楼梯',心=[r2(x),r2(y)],内=.5,外=1.6,起=r2(a0),止=r2(a0+s*sw),级数=NS,每级高=round(fh/NS,4))
    # 大门
    C=[(x,y,a) for x,y,a,kk,_ in edges(O[0],.1) if math.sin(a)>.9 and kk<.2 and y<(.1 if front else 1.6) and (not front or min(topz(b,x-.65),topz(b,x+.65))>2.55)]
    if st:C=[c for c in C if math.hypot(c[0]-st['心'][0],c[1]-st['心'][1])>2.75]
    dx=b['_门']-sh_[0];C=[c for c in C if abs(c[0]-dx)<(DOORW if front else 1.3)]
    if not C:return None,'没有地方开大门'
    x,y,a=R.choice(C);main=((x,y),a,1.2,'大门');ent=(x+math.cos(a)*.5,y+math.sin(a)*.5);sh=None;shw=None
    if t=='店':
        q=[(p,abs(p[0]-x)) for p in edges(O[0],.1) if math.sin(p[2])>.88 and p[3]<.22 and p[1]<(.1 if front else 1.8) and 1.65<math.hypot(p[0]-x,p[1]-y)<4.6 and (not front or min(topz(b,p[0]-.85),topz(b,p[0]+.85))>2.3) and O[0].buffer(.01).contains(Point(p[0]-.9*math.sin(p[2])*0,p[1]+.05)) and min(abs(p[0]-O[0].bounds[0]),abs(p[0]-O[0].bounds[2]))>.95]
        if not q:return None,'店窗没有地方'
        q=R.choice(q)[0];sh=(q[0]+math.cos(q[2])*.5,q[1]+math.sin(q[2])*.5);shw=dict(中=[r2(q[0]),r2(q[1])],朝=r2(math.degrees(q[2]+PI)),宽=1.7,高=1.15,底=.95,间=I['nm'],样='店窗')
    FL=[]
    def floor_(f):
        Pf=O[f];up=st if f==0 and n>1 else None;hole=st if f else None;ds=[main] if f==0 else [];ban=Polygon()
        if f==0:ban=Point(ent[0]+math.cos(a)*.4,ent[1]+math.sin(a)*.4).buffer(1.0)
        if sh and f==0:ban=ban.union(Point(sh).buffer(1.0))
        if st:s_=1 if st['止']>st['起'] else -1;ban=ban.union(Point(st['心']).buffer(1.66)).union(sector(st['心'],.5,1.62,st['起']-s_*48,st['止']+s_*48).buffer(.1))
        body=Pf.difference(Point(st['心']).buffer(.5)) if st else Pf;post=body;M=Pf;Wl=[];sd=[]
        for (nm,kk,a0_,a1_,mn) in PL[f][1:]:
            for _ in range(160):
                q=cutroom(M,Pf,R,a0_,a1_,ban,mn)
                if q:break
            else:return 0,'%d 切不出 %s'%(f,nm)
            p,M,w,d=q;Wl.append(w);ds.append(d);c=p.representative_point();sd.append(((c.x,c.y),nm,kk))
        c=M.difference(ban).representative_point() if not M.difference(ban).is_empty else M.representative_point();sd.append(((c.x,c.y),*PL[f][0][:2]))
        if M.area<{'共':24,'店':13}.get(t,12) and f==0 or M.area<9:return 0,'大房间太小'
        F=Floor(post,Wl,ds,up,hole,sd);F.O_r=99
        if len(F.rooms)!=len(sd) or sum(p.area for p in F.left)>.6:return 0,'分不出房间'
        if not F.start():return 0,'走不通 %d'%f
        z=fh*f;W_=[];bn=[(sh[0],sh[1]-.4 if front else sh[1],1.1)] if sh and f==0 else []
        for m in F.rooms:W_+=win_(F,m,R,front,b,z,bn,t!='家')
        if f==0 and shw:W_.append(dict(shw));next(m for m in F.rooms if m['类']=='hall').setdefault('_w',[]).append((*shw['中'],1.7))
        if not any(m['类'] in('hall','one','bed','top2') and m['_w'] for m in F.rooms):return 0,'没有窗'
        miss=[]
        for m in sorted(F.rooms,key=lambda m:-m['P'].area):
            e=furnish(F,m,I,R,ent,sh,miss,n==1)
            if e:return 0,e
        if miss:return 0,'缺 '+','.join(map(str,miss))
        e=ent if f==0 else F.pts[-1]
        for _ in range(3):
            q_=F.check(e);z_=[q[4:] for q in q_ if '碰不到' in q]
            if not z_:break
            if any(k_ in q for q in z_ for k_ in('床','苔厕','石炉','澡盆','淋水','结水盆','柜台')) and not all('树墩' in q for q in z_ if '床' in q):return 0,'床或水盆碰不到'
            for m in F.rooms:
                for q in list(m['家具']):
                    if q['东西'] in z_ and not q.get('主'):m['家具'].remove(q);F.obs&=~F.fill([q['_S']])
        if q_:return 0,'走不到 %s'%q_[:2]
        F.H=fh;F.W_=W_;F.A=[];FL.append(F);return 1,None
    for f in range(n):
        for _ in range(9):
            g,y_=floor_(f)
            if g:break
        else:return None,y_
    return dict(b=b,I=I,FL=FL,st=st,O=O,n=n,fh=fh,R=R,front=front,main=main,seed=seed,sh=sh_),None
pts=lambda P,e=.02:[[r2(x),r2(y)] for x,y in P.simplify(e).exterior.coords[:-1]]
def pack(h):          # 写成数字；外观在 wai() 里接
    b=h['b'];o=h['I']['o'];R=h['R'];st=h['st'];x0,y0,x1,y1=h['O'][0].bounds
    S={k:o[k] for k in('风格','名字','用途','住的人','架子上','里面的样子','痕迹')};S.update(编号=o['编号'],古树上=b['编号'],凹处=b['凹处'],宽=r2(x1-x0),深=r2(y1-y0),层数=h['n'],大门=0,中心='',外边=pts(h['O'][0].buffer(.22)),旁屋=[],树=dict(心=st['心'],半径=.5) if st else dict(心=[99,99],半径=.5),木洞=int(h['front']),里面=[])
    if '忙的时候' in o:S['忙的时候']=o['忙的时候']
    for f,F in enumerate(h['FL']):
        for m in F.rooms:m['地毯']=rugs(F,m,R);m['墙上']=hang(F,m,R)
        d=dict(层=f+1,底=r2(h['fh']*f),层高=h['fh'] if f<h['n']-1 else 2.6,半径=r2(math.sqrt(F.O.area/PI)),墙厚=.22,墙='前面编枝，两边和后面是古树的木头' if h['front'] else '编枝',里面的边=pts(h['O'][f]),房间=[dict(名=m['名'],类=m['类'],边=pts(m['P']),面积=m['面积'],镜头=m['镜头'],家具=[{k:v for k,v in q.items() if k[0]!='_' and k!='方'} for q in m['家具']],地毯=m['地毯'],墙上=m['墙上'],字位=lab(m)) for m in F.rooms],隔墙=[dict(线=[[r2(a),r2(c)] for a,c in clip(w,F.O)],厚=.12) for w,_ in F.walls],门=[dict(中=[r2(p[0]),r2(p[1])],朝=r2(math.degrees(a)),宽=w,高=2.3 if k=='大门' else 2.15,种=k) for p,a,w,k in F.doors],窗=F.W_)
        if F.up:d['上楼']=F.up
        if F.hole:d['楼梯口']=F.hole
        S['里面'].append(d)
    S['挪']=[r2(h['sh'][0]),r2(h['sh'][1])];S['门偏']=r2(h['main'][0][0]-b['_门']+h['sh'][0]);return S
def show(h):
    from PIL import ImageFont
    s=26;W=int(16*s);n=len(h['FL']);im=Image.new('RGB',(W*2,int(10.5*s)),'#f6f1e4');d=ImageDraw.Draw(im);ft=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',12);cx=h['O'][0].centroid.x
    for f,F in enumerate(h['FL']):
        g=lambda p:(W*f+W/2+(p[0]-cx)*s,im.height-30-p[1]*s);pg=lambda P,**k:d.polygon([g(p) for p in P.exterior.coords],**k)
        for m in F.rooms:pg(m['P'],fill={'bath':'#cfe0d6','wc':'#cfe0d6','bed':'#ecd9cf','bed1':'#ecd9cf','store':'#d8cfb8','pod':'#dfe6c4'}.get(m['类'],'#efe4c6'),outline='#8a7458')
        d.polygon([g(p) for p in h['O'][f].exterior.coords],outline='#5a4636')
        for k in(F.up,F.hole):
            if k:pg(sector(k['心'],k['内'],k['外'],k['起'],k['止']),fill='#c98f6a' if k is F.up else '#b9b0a0');pg(Point(k['心']).buffer(.5),fill='#7a624a')
        for m in F.rooms:
            for q in m['家具']:pg(q['_S'],fill='#a9c07a' if not q.get('主') else '#e0a24a',outline='#5a6a3a')
        for p,a,w,k in F.doors:d.line([g((p[0]-math.sin(a)*w/2,p[1]+math.cos(a)*w/2)),g((p[0]+math.sin(a)*w/2,p[1]-math.cos(a)*w/2))],fill='#d04030',width=4)
        for q in F.W_:a=rad(q['朝']);p=q['中'];w=q['宽'];d.line([g((p[0]-math.sin(a)*w/2,p[1]+math.cos(a)*w/2)),g((p[0]+math.sin(a)*w/2,p[1]-math.cos(a)*w/2))],fill='#3a80c0',width=4)
        for m in F.rooms:c=m['P'].representative_point();x,y=g((c.x,c.y));d.text((x-26,y-6),m['名'][:6],'#302820',ft)
    d.text((6,4),'%d %s %s %s'%(h['b']['编号'],h['b']['类'],h['I']['nm'] or h['I']['o']['住的人']['谁'][:12],h['b']['凹处']),'#302820',ft);return im
def run(a):
    global ONE,DOORW
    b,k=a;b['_窄']=b['编号'] in NAR;why=[];t=time.time()
    for s in range(SD,SD+3000):
        if time.time()-t>TL:break
        DOORW=.3 if time.time()-t<TL*.45 else .9;ONE=time.time()-t>TL*.65
        try:h,y=house(b,k,s)
        except StopIteration:h,y=None,'?'
        except (ValueError,IndexError,TypeError,ZeroDivisionError) as e:h,y=None,'错 '+repr(e)[:60]
        if h:
            json.dump(pack(h),open(f"{OUT}o/{b['编号']}.json",'w'),ensure_ascii=False)
            show(h).save(f"{OUT}p/{b['编号']}.png");return b['编号'],s,h['n'],[round(p.area) for p in h['O']],round(time.time()-t,1),why
        why.append(y)
    return b['编号'],None,b['层数'],b['凹处'],b['类'],why
NAR=[129,174,161,100,123,125,120,143,158,109]
TL=float(next((a[3:] for a in sys.argv if a.startswith('tl=')),25));ONE=0;DOORW=.3
if __name__=='__main__':
    B_=json.load(open(POS))['屋'];k=0;L=[];SG=json.load(open(OUT+'sg.json'))
    for b in B_:
        q=SG[str(b['编号'])];b['轮廓']=[[q*x,y] for x,y in b['轮廓']];f=b['门朝'];c=b['地板中心'];p=b['门前的点'];b['_门']=-(p[0]-c[0])*math.sin(f)+(p[1]-c[1])*math.cos(f)
    for b in B_:
        L.append((b,k));k+=b['类'] in('住家','家')
    ids=[int(a) for a in sys.argv[1:] if a.isdigit()];L=[l for l in L if not ids or l[0]['编号'] in ids];import os;os.makedirs(OUT+'p',exist_ok=True);os.makedirs(OUT+'o',exist_ok=True);res={};t=time.time()
    with mp.Pool(4) as p:
        for r in p.imap_unordered(run,L,1):
            if r[1] is None:print(r[0],r[3],r[4],r[2],collections.Counter(w[:24] for w in r[5]).most_common(3),flush=True)
            res[r[0]]=r[1:5]
    g=[r for r in res.values() if r[0] is not None];print(len(g),'/',len(res),'改成一层',sum(1 for (b,_) in L if res[b['编号']][0] is not None and b['层数']>res[b['编号']][1]),round(time.time()-t));json.dump(res,open(OUT+'res.json','w'))
