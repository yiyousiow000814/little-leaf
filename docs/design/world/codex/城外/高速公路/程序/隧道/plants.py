# ================= 山坡上的灌木、野花、石头。一丛一丛，疏密不一；不挡洞口、名牌、护坡格、路灯
_ob=mk.OB;mk.OB={};gp_=np.random.default_rng(11)
from scipy.spatial import ConvexHull
def hull(ob,mat,c,r,col,g,n=26,smooth=True):
    P_=g.normal(size=(n,3));P_/=np.linalg.norm(P_,axis=1)[:,None];P_*=g.uniform(.86,1.1,(n,1));h_=ConvexHull(P_);F=h_.simplices;V=c+P_*r;put(ob,mat,V,F,V[:,[0,2]]*.6,col,h_.equations[:,:3]*(1/np.asarray(r)),smooth=smooth)
def bush(nm,seed,blobs,cols,core,lf,flower=None,wd=.62):
    g=np.random.default_rng(seed);V=[];F=[];Cc=[];N_=[];top=max(b[1]+b[3] for b in blobs)
    for x,y,z,r in blobs:
        c=np.array([x,y,z]);hull(nm,'叶',c,(r*.84,r*.70,r*.84),hexs(core),g)
        for _ in range(int(150*r*r/(lf/.13)**2)+30):
            v=g.normal(size=3);v[1]=abs(v[1])*1.0-.25;v/=np.linalg.norm(v);p_=c+v*np.array([r,r*.86,r])*g.uniform(.80,1.06)
            if p_[1]<-.05:continue
            n_=v+up*.45;n_/=np.linalg.norm(n_);j=n_+g.normal(0,.55,3);j/=np.linalg.norm(j);a=np.cross(j,[.2,1,.1]);a/=np.linalg.norm(a);b=np.cross(j,a);t=g.uniform(0,6.28);a,b=a*math.cos(t)+b*math.sin(t),-a*math.sin(t)+b*math.cos(t);s=lf*g.uniform(.75,1.3);o_2=len(V)
            V+=[p_+(a*q*wd/.62+b*w_)*s for q,w_ in((0,-.6),(.34,-.15),(.26,.35),(0,.75),(-.26,.35),(-.34,-.15))];F+=[(o_2,o_2+k,o_2+k+1) for k in range(1,5)];f_=np.clip(p_[1]/top,0,1)
            fl=flower is not None and g.uniform()<flower[1]*(.25+f_);col=hexs(flower[0]) if fl else hexs(cols[min(len(cols)-1,max(0,int(g.normal(.4+f_*(len(cols)-1),.6))))]);Cc+=[np.clip(col*g.uniform(.95,1.06),0,1)]*6;N_+=[n_]*6
    add(nm,'叶',V,F,None,np.array(Cc),N=np.array(N_))
Ga=['#5f8f49','#72a354','#88b863','#a0c873'];Gb=['#7c9f66','#93b47a','#abc78e','#c0d6a2'];Gc=['#4f8153','#62965f','#79aa6c','#92bd7c']
bush('灌木0',1,[(0,.42,0,.62),(.52,.34,.16,.46),(-.44,.32,.25,.48),(.05,.34,-.48,.44)],Ga,'#587f45',.125)
bush('灌木1',2,[(0,.60,0,.70),(.42,.48,-.35,.52),(-.52,.40,-.12,.52),(.12,.95,.10,.46),(-.1,.36,.55,.46)],Gc,'#4a7449',.135)
bush('灌木2',3,[(0,.26,0,.44),(.42,.22,.10,.36),(-.40,.22,-.06,.38),(.05,.20,.40,.32),(.72,.16,-.12,.26)],Gb,'#6b8d58',.095,wd=.34)
bush('灌木3',4,[(0,.46,0,.60),(.45,.36,-.20,.46),(-.40,.34,.28,.46),(.05,.72,.05,.38)],Ga,'#587f45',.12,('#f2ead9',.34))          # 开白花的
def flow(nm,seed,col,eye,n,h0,r,pet=6):          # 野花一小丛：细茎、几片叶、平开的花
    g=np.random.default_rng(seed)
    for k in range(n):
        a=g.uniform(0,6.28);b=np.array([math.cos(a),0,math.sin(a)])*g.uniform(.03,.30);h=h0*g.uniform(.7,1.2);tp=b*1.25+up*h;V=[];s=np.cross(b+[.01,0,.02],up);s/=np.linalg.norm(s);add(nm,'叶',[b-s*.006,b+s*.006,tp+s*.004,tp-s*.004],[(0,1,2),(0,2,3)],None,hexs('#6f9a4a'),N=np.tile(up,(4,1)))
        for q in range(2):aa=g.uniform(0,6.28);d=np.array([math.cos(aa),.75,math.sin(aa)]);w_=np.cross(d,up);w_/=np.linalg.norm(w_);m_=b+d*h*.30;add(nm,'叶',[b,m_+w_*.016,b+d*h*.62,m_-w_*.016],[(0,1,2),(0,2,3)],None,hexs('#7aa552'),N=np.tile(up,(4,1)))
        nn=up+np.array([math.cos(a),0,math.sin(a)])*.25+g.normal(0,.12,3);nn/=np.linalg.norm(nn);x=np.cross(nn,[0,0,1.]);x/=np.linalg.norm(x);z=np.cross(nn,x);rr_=r*g.uniform(.8,1.2);c_2=hexs(col)*g.uniform(.95,1.03);P_=[tp];
        for q in range(pet):
            for da,ra in((-.42,.72),(0,1.),(.42,.72)):t=(q+da)*2*np.pi/pet;P_.append(tp+(x*math.cos(t)+z*math.sin(t))*rr_*ra+nn*rr_*.18*ra)
        add(nm,'叶',P_,[f for q in range(pet) for f in((0,1+3*q,2+3*q),(0,2+3*q,3+3*q))],None,np.clip(c_2,0,1),N=np.tile(nn,(len(P_),1)));P_=[tp+nn*.006]+[tp+nn*.006+(x*math.cos(t)+z*math.sin(t))*rr_*.28 for t in np.arange(6)*np.pi/3];add(nm,'叶',P_,[(0,1+q,1+(q+1)%6) for q in range(6)],None,hexs(eye),N=np.tile(nn,(7,1)))
flow('花0',1,'#fffaf0','#f0bd35',11,.25,.085,8);flow('花1',2,'#ffd84e','#e0a22c',12,.22,.075,5);flow('花2',3,'#c9a6ea','#ffe68f',11,.27,.075,5);flow('花3',4,'#ff9f98','#ffe9a0',10,.24,.080,5)
for k,(r,n) in enumerate((((.62,.44,.48),22),((.42,.38,.50),20),((.85,.50,.55),26))):
    g=np.random.default_rng(40+k);hull(f'石头{k}','石',np.array([0,r[1]*.42,0]),r,hexs('#9fa394'),g,n,False);hull(f'石头{k}','石',np.array([r[0]*.9,r[1]*.10,r[2]*.3]),np.array(r)*.45,hexs('#adb0a0'),g,12,False)
# 沙漠红岩用的：灰绿的矮丛、金黄的干草、龙舌兰（开橙色花穗的也有）、两种小花、红石头
def tuft(nm,seed,n,h0,cols):
    g=np.random.default_rng(seed);V=[];F=[];Cc=[];N_=[]
    for _ in range(n):
        a=g.uniform(0,6.28);d=np.array([math.cos(a),0,math.sin(a)]);b=d*g.uniform(0,.16);h=h0*g.uniform(.6,1.15);o_=g.uniform(.15,.55);s=np.cross(d,up)*.011;m=b+d*o_*h*.35+up*h*.62;e_=b+d*o_*h+up*h*.95;c=hexs(cols[g.integers(len(cols))])*g.uniform(.95,1.05);k=len(V)
        V+=[b-s,b+s,m+s*.9,m-s*.9,e_];F+=[(k,k+1,k+2),(k,k+2,k+3),(k+3,k+2,k+4)];Cc+=[c*.86,c*.86,c,c,np.clip(c*1.06,0,1)];N_+=[up*.8+d*.4]*5
    add(nm,'叶',V,F,None,np.clip(np.array(Cc),0,1),N=np.array(N_))
def agave(nm,seed,r,cols,stalk=False):
    g=np.random.default_rng(seed)
    for ring,(n,el,l) in enumerate(((9,.35,1.),(8,.75,.88),(6,1.15,.66))):
        for q in range(n):
            a=(q+.5*(ring%2)+g.uniform(-.12,.12))*2*np.pi/n;d=np.array([math.cos(a),0,math.sin(a)]);s=np.cross(up,d);L=r*l*g.uniform(.92,1.06);p=lambda x:d*(.05+L*x*math.cos(el*(1-.25*x)))+up*(.02+L*x*math.sin(el*(1-.25*x)));c=hexs(cols[g.integers(len(cols))]);V=[];C_=[]
            for x,w_,k in((0,.075,.02),(.35,.105,.03),(.7,.062,.018)):V+=[p(x)-s*w_*r/.55+up*k,p(x)-up*.004,p(x)+s*w_*r/.55+up*k];C_+=[c*.9,c,c*.9]
            V+=[p(1.02)];C_+=[hexs('#8a6a4c')];F=[(0,3,4),(0,4,1),(1,4,5),(1,5,2),(3,6,7),(3,7,4),(4,7,8),(4,8,5),(6,9,7),(7,9,8)];n_=up*.75-d*.3+d*math.sin(el)*-.2;n_=n_/np.linalg.norm(n_);V=np.array(V)
            add(nm,'叶',V,F,None,np.clip(np.array(C_),0,1),N=np.tile(n_,(10,1)));add(nm,'叶',V-n_*.006,np.array(F)[:,::-1],None,np.clip(np.array(C_)*.82,0,1),N=np.tile(-n_,(10,1)))
    if stalk:
        tube(nm,'叶',[np.array([0,.1,0]),np.array([.02,1.45,.01])],[.022,.014],hexs('#8fa06a'),7)
        for i in range(16):
            h=.85+.6*(i/15);a=i*2.4;d=np.array([math.cos(a),0,math.sin(a)]);c=np.array([.015,h,0])+d*(.085*(1.15-i/18));hull(nm,'叶',c,(.032,.045,.032),hexs('#ef8a3c') if i%3 else hexs('#f6b04f'),g,10)
bush('旱0',61,[(0,.24,0,.42),(.40,.20,.12,.34),(-.38,.20,-.08,.36),(.05,.18,.38,.30)],['#8f9c78','#a3ae8a','#b7bf9c','#c9cdae'],'#7f8a69',.085,wd=.30)
tuft('旱1',62,70,.62,['#d9b765','#cda653','#e6c97d','#c29a4c']);agave('旱2',63,.62,['#8fae94','#9dbba0','#84a38c']);agave('旱3',64,.55,['#97b38c','#a6c09a'],True)
flow('旱花0',65,'#f0793f','#ffd98a',11,.24,.080,5);flow('旱花1',66,'#f7c7d4','#f0bd35',12,.20,.070,5)
for k,(r,n) in enumerate((((.66,.42,.50),20),((.46,.40,.54),18),((.95,.55,.60),24))):
    g=np.random.default_rng(70+k);hull(f'红石{k}','石',np.array([0,r[1]*.40,0]),r,hexs('#b8734d'),g,n,False);hull(f'红石{k}','石',np.array([r[0]*.9,r[1]*.10,r[2]*.3]),np.array(r)*.45,hexs('#c9865c'),g,11,False)
exec(open('hedge.py').read())
o={}
for (nm,mat),v in mk.OB.items():P,N,U,Cc=[np.concatenate([a[i] for a in v]) for i in range(4)];o.setdefault(nm,{})[mat]=(P,N,U,np.c_[np.zeros(len(P)),np.ones(len(P))],np.c_[Cc,np.clip(.70+P[:,1]*.9,.55,1) if nm.startswith(('石','红石')) else np.ones(len(P))])
save(OUT+'植物.glb',o,None);PK=list(o);mk.OB=_ob;PLANT=[];PKN=PK;DES={'灌木0':'旱0','灌木1':'旱1','灌木2':'旱1','灌木3':'旱2','花0':'旱花0','花1':'旱花1','花2':'旱花0','花3':'旱花1','石头0':'红石0','石头1':'红石1','石头2':'红石2'}
class PKL(list):
    def index(s,k):return list.index(s,DES.get(k,k) if SAND else k)
PK=PKL(PK)
if SAND:PK_w=(26,10,18)
else:PK_w=(64,22,46)          # 每行：第几种、x、y、z、转多少、多大
for p,P in zip(PO,PATCH):
    def ok(u,t,r):
        q=p.xy(u,t);s_,d,_=sx(q[0],q[1]);a=abs(float(d[0]));s_=float(s_[0])
        if t>-3.2-r and abs(u)<WX+2+r:return None          # 墙、墙顶后面那条平台、洞口前
        if t>-TH-r and a<15.55+min(r,.35):return None          # 路、沟、矮石墙
        if t>30:return None
        return q
    def place(k,u,t,s,r=0.):
        q=ok(u,t,r)
        if q is None:return 0
        if any((q[0]-x)**2+(q[1]-y)**2<((R_+r)*.62)**2 for x,y,R_ in occ_):return 0
        g_2=float(ground(q[0],q[1])[0]);e_=max(abs(float(ground(q[0]+1,q[1])[0])-g_2),abs(float(ground(q[0],q[1]+1)[0])-g_2));PLANT.append((PK.index(k),q[0]-OX,g_2-.03-(.10+.55*e_)*min(r,1.2),q[1]-OZ,gp_.uniform(0,6.28),s));r>0 and occ_.append((q[0],q[1],r));return 1
    occ_=[];cl=[]
    while len(cl)<PK_w[0]:          # 一丛的中心：山坡近处多、远处少
        u,t=gp_.uniform(-82,82),-3-71*gp_.uniform()**1.25
        if gp_.uniform()<.22:t=gp_.uniform(-3,30)
        if min([math.hypot(u-a,t-b) for a,b in cl] or [99])>gp_.choice([6,9,13]):cl.append((u,t))
    z_2=0          # 洞口正上方看得最清楚，多放几丛
    while z_2<PK_w[1]:
        u,t=gp_.uniform(-42,42),gp_.uniform(-46,-5)
        if min(math.hypot(u-a,t-b) for a,b in cl)>5.5:cl.append((u,t));z_2+=1
    for u,t in cl:
        big=gp_.uniform();kn=gp_.choice(['灌木0','灌木1','灌木2','灌木3'],p=[.32,.22,.28,.18]);n_=int(gp_.integers(1,4) if big<.35 else gp_.integers(6,15));sp=.9+.20*n_
        for i in range(n_):
            s=gp_.uniform(.7,1.35) if i else gp_.uniform(1.4,2.3);place(kn if gp_.uniform()<.72 else '灌木2',u+gp_.normal(0,sp)*.8,t+gp_.normal(0,sp)*.6,s,.62*s)
        if gp_.uniform()<.45:
            for i in range(int(gp_.integers(1,4))):s=gp_.uniform(.7,1.9);place(f'石头{gp_.integers(3)}',u+gp_.normal(0,sp),t+gp_.normal(0,sp*.8),s,.5*s)
    for _ in range(PK_w[2]):          # 野花：一片一个颜色，中间密、边上稀
        u,t=gp_.uniform(-62,62),gp_.choice([gp_.uniform(-30,-1.7),gp_.uniform(-62,28)]);k=f'花{gp_.choice(4,p=[.38,.28,.20,.14])}';w_=gp_.uniform(.8,2.4)
        for i in range(int(gp_.integers(22,60))):
            uu,tt=u+gp_.normal(0,w_),t+gp_.normal(0,w_*.7)
            if -3.6<tt<-1.9 and abs(uu)<WX-4 and gp_.uniform()<.55:q=p.xy(uu,tt);PLANT.append((PK.index(k),q[0]-OX,float(ground(q[0],q[1])[0])-.02,q[1]-OZ,gp_.uniform(0,6.28),gp_.uniform(.8,1.25)))
            else:place(k,uu,tt,gp_.uniform(.85,1.45))
exec(open('border.py').read());json.dump(list(PK),open(OUT+'植物种类.json','w'),ensure_ascii=False)
for p in PO:
    for e in(-1,1):border(p.s-p.sg*.5,p.s-p.sg*(EXT-.3),e);lower(p.s-p.sg*3,p.s-p.sg*(EXT-1),e,.16)
print('植物',len(PLANT),{k:int(sum(1 for a in PLANT if a[0]==i)) for i,k in enumerate(PK)},{k:sum(len(a[0])//3 for a in v.values()) for k,v in o.items()})
