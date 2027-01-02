exec(open('/tmp/bt/site51.py').read().split("Wd,Hd=")[0])
from shapely.geometry import LineString
FR=np.load('/tmp/bt/free51.npy');UG=np.load('/tmp/bt/ug51.npy');RE=np.load('/tmp/bt/re51.npy');HB=cKDTree([(b['g'].centroid.x,b['g'].centroid.y) for b in W['blds'] if b['k']!='shed']);HT=np.asarray(Image.open('/tmp/h/gamedata/高度图_16位.png'),dtype=np.float32)/50-200
def need(p):
    n,i=p['n'],p['i'];h=lambda *z:any(q in n for q in z)
    if h('停车线','停车场','车辆段','跨海','卸','忘归','无人灯','工地','铺路中','修桥中','消防','水龙','巡守','垃圾'): return 0
    T_={'星川中央站':140,'枫林中央站':140,'小叶车站':60,'长桥站':80,'灯河港站':50,'旧城车站':50,'海边车站':50,'森林车站':50,'绿洲车站':40,'白鹤城站':40,'樱花车站':50,'星川百货':160,'锦街市场':60,'星川综合医院':90,'枫林医院':60,'星川水族馆':90,'海边的摩天轮':90,'滑雪坡':90,'雪橇坡':24,'镜面冰场':20,'温泉谷':50,'古树':120,'旧城大教堂':40,'蓝顶集会堂':40,'白绒山顶站':0,'半山站':0,'操场':20,'星川球场':80,'露营地':24,'果园谷':20,'葡萄园':12,'城下百货':60,'沙市百货':30,'枫林旧宫':60,'鹤寿寺':24,'鹿鸣大殿':40,'茶山':24,'千层田':16,'海龟湾':16,'海豹滩':12,'芦苇滩观鸟塔':12,'云影水坝':12,'瀑布看台':10,'山脊看台':8,'世界边缘':0,'公园游乐场':40,'周末集市':40,'早市集':40,'旧城图书馆':20,'镇公所和图书馆':16,'末班电影院':40,'星空塔':50,'望枫台':24,'花见庭':30,'鹿之草地':30,'镇墓园':12,'修道院':12,'白顶峰':0,'红岩观景台':10,'初晴驾照中心':20,'眠风驾照中心':20,'纸鸢展厅':10,'圆角车行':8,'圆角稳稳汽车厂':60,'Little Leaf Café':0,'大钟楼':16,'灯光坡咖啡座':4,'乐园':40}
    if n in T_: return T_[n]
    if i=='train': return 12
    if i=='cable': return 30
    if i=='ferry' or i=='anchor' and h('码头'): return 24
    if h('超市'): return 24
    if i in('fish','market') or h('市场','集市'): return 20
    if i=='cross': return 10 if h('医院') else 4
    if i=='school' and h('小学','中学','学园','学院','学堂','学校'): return 12
    if i in('temple','church'): return 8
    if i in('steam',): return 8
    if i=='bed': return 8
    if i=='factory': return 12
    if i in('eye','star','palm','peak'): return 5
    if i=='leaf' and h('园','庭','谷','坡'): return 6
    if i=='tree': return 6
    if i in('bowl','cup','bread','basket','cake','book','thread','key','car','light','feather'): return 2
    return 0
PT=[];HOME=len(un)
for x,y,g in un: PT.append((x,y,1,g,''))
used=[(p[1],p[2]) for p in W['pts'] if p[0] in('bay','bayb','bayg','bayh','baya')];ku=cKDTree(used);taken=np.zeros(len(used),bool)
vis=sorted(((need(p),p) for p in W['pois']),key=lambda q:-q[0]);VR=[]
for n,p in vis:
    if not n: continue
    ids=[i for i in ku.query_ball_point((p['x'],p['y']),170) if not taken[i]][:n]
    for i in ids: taken[i]=1
    VR.append((p['n'],p['x'],p['y'],n,len(ids)))
    if n-len(ids)>0: PT.append((p['x'],p['y'],n-len(ids),reg((p['x'],p['y'])),p['n']))
print('visitor need',sum(v[3] for v in VR),'have',sum(v[4] for v in VR));D=np.array([p[:2] for p in PT]);Q=np.array([p[2] for p in PT],float)
NOCAR=np.array([p[3] in('精灵森林','云端城市') for p in PT]);Q[NOCAR]=0
BIG={'枫林城','小叶镇','星川','欧洲旧城区','海边小镇','樱花小镇','白鹤城','灯河港','森林小镇','长桥镇','沙漠绿洲'}
dt=cKDTree(D);SZ=[(46,40),(46,26),(26,46),(26,20.5),(26,14.6),(20.5,14.6),(11,25),(9,15)];cd=[]
for ri,r in enumerate(W['roads']):
    if r['c'] not in('main','street','lane','rural','hw','track') or r.get('tn') or r['w']<3 or r['l'].length<20 or (r.get('br') and any(hasattr(b,'length') for b in r['br'])): continue
    l=LineString([z[:2] for z in r['l'].coords]);s=np.arange(9,l.length-8,9)
    if not len(s): continue
    ps=np.array([l.interpolate(q).coords[0] for q in s]);p2=np.array([l.interpolate(q+1).coords[0] for q in s]);t=p2-ps;t/=np.hypot(*t.T)[:,None]+1e-9
    dd,_=dt.query(ps);ok=dd<430;ps,t=ps[ok],t[ok]
    if r['w']<4 and reg(ps[0] if len(ps) else (0,0)) in BIG: continue
    for sd in(1,-1):
        nn=np.stack([-t[:,1]*sd,t[:,0]*sd],1)
        for k,(a,b) in enumerate(SZ):
            for off in(4.2,1.2):
                c=ps+nn*(r['w']/2+off+b/2)
                for j in range(len(ps)): cd.append((c[j,0],c[j,1],t[j,0],t[j,1],nn[j,0],nn[j,1],k,ri,off))
A=np.array(cd);print('cands',len(A),round(time.time()-t0));keep=np.zeros(len(A),bool);md=np.zeros(len(A),int);nh=np.zeros(len(A));ty=np.zeros(len(A),int);sl=np.zeros(len(A))
for k,(a,b) in enumerate(SZ):
    m=np.where(A[:,6]==k)[0];u,v=np.meshgrid(np.linspace(-a/2,a/2,int(a/1.9)+1),np.linspace(-b/2,b/2,int(b/1.9)+1));u,v=u.ravel(),v.ravel()
    X=A[m,0,None]+A[m,2,None]*u+A[m,4,None]*v;Y=A[m,1,None]+A[m,3,None]*u+A[m,5,None]*v;I=np.clip((X/2).astype(int),0,14003);J=np.clip((Y/2).astype(int),0,8801);F=FR[J,I];h=HT[np.clip(J//3,0,2933),np.clip(I//3,0,4667)]
    keep[m]=((F==0).mean(1)<=.0);uu=(UG[J,I]==1).mean(1)>=.995;st=(v<-b/2+7.5);uu&=(F[:,st]!=0).mean(1)>.8;z=m[~keep[m]&uu] if a*b>=900 else m[:0];keep[z]=1;md[z]=2;rr=(RE[J,I]!=0).all(1) if a*b>=900 or k>=6 else np.zeros(len(m),bool);z=m[~keep[m]&rr];keep[z]=1;md[z]=3;ty[m]=np.where((F==2).mean(1)>.35,2,np.where((F==3).mean(1)>.5,3,np.where((F==4).mean(1)>.5,4,9)));sl[m]=h.max(1)-h.min(1)
keep&=sl<np.where(np.array([SZ[int(k)][1] for k in A[:,6]])<15,4,6.5)+np.where(np.hypot(A[:,0]-11500,A[:,1]-3200)<1700,8.,0);A,ty,sl,md=A[keep],ty[keep],sl[keep],md[keep];print('free',len(A),collections.Counter(ty),round(time.time()-t0))
exec(open('/tmp/bt/filt51.py').read());_k=np.array([okay(*z[:6],*SZ[int(z[6])]) for z in A])&((md!=3)|(A[:,6]>=6)|(np.minimum(np.hypot(A[:,0]-11477,A[:,1]-3329),np.hypot(A[:,0]-11501,A[:,1]-3521))<2)|(np.hypot(A[:,0]-6797,A[:,1]-15270)<2));A,ty,sl,md=A[_k],ty[_k],sl[_k],md[_k];HL=[None]*len(A);_zk=cKDTree([p[1:3] for p in W['pts'] if p[0][:3]=='zeb' and p[0][3:].isdigit()]);_rb=np.array([(z_['x'],z_['y'],z_['半径']) for z_ in json.load(open('/tmp/h/roundabouts.json'))]);_k=np.ones(len(A),bool);NOU={'热带岛屿','雪山村庄','雪笠村','云端城市','精灵森林'};MOD={'星川','长桥镇','灯河港'}
for i,z in enumerate(A):
    kk=int(z[6])
    if len(_rb) and np.min(np.hypot(_rb[:,0]-z[0],_rb[:,1]-z[1])-_rb[:,2])<30: _k[i]=False;continue
    _m=(z[0]-z[4]*(SZ[kk][1]/2+z[8]+2),z[1]-z[5]*(SZ[kk][1]/2+z[8]+2))
    if SZ[kk][0]<27 and _zk.query(_m)[0]<7: _k[i]=False;continue
    if kk<6: continue
    if len(HB.query_ball_point(z[:2],42))<5: _k[i]=False;continue
    g_=reg(z[:2]);
    if kk==7: _k[i]=g_ in MOD or math.dist(z[:2],(24690,6700))<230
    else:
        HL[i]=None if g_ in NOU or g_ not in BIG else hall(*z[:6],*SZ[6]);_k[i]=HL[i] is not None and z[8]>3
HL=[h for h,q in zip(HL,_k) if q];A,ty,sl,md=A[_k],ty[_k],sl[_k],md[_k];print('after filter',len(A),collections.Counter(A[:,6].astype(int)));rem=Q.copy();sites=[]
for RAD,mn in((190,4),(320,5),(430,9)):
  G=[reg(q) for q in A[:,:2]];nb=dt.query_ball_point(A[:,:2],RAD);ar=np.array([SZ[int(k)][0]*SZ[int(k)][1] for k in A[:,6]])
  lev=np.array([ (3 if t==2 or m==2 else 4) if g in BIG and a>=900 else (1 if m==0 else 2 if m==2 else 0) for g,t,a,m in zip(G,ty,ar,md)]);nh=np.array([0 if m_!=3 else sum(1 for h in HB.query_ball_point(q[:2],33) if abs((HB.data[h][0]-q[0])*q[2]+(HB.data[h][1]-q[1])*q[3])<SZ[int(q[6])][0]/2+4.5 and abs((HB.data[h][0]-q[0])*q[4]+(HB.data[h][1]-q[1])*q[5])<SZ[int(q[6])][1]/2+4.5) for q,m_ in zip(A,md)]);cap=np.floor(ar/58*lev);cap1=np.floor(ar/58);_u=A[:,6]==6;_w=A[:,6]==7;lev[_u]=3;lev[_w]=1;cap[_u]=120;cap1[_u]=40;cap[_w]=36;cap1[_w]=36;ar=np.where(_u,900,np.where(_w,500,ar))
  rw=np.repeat(np.arange(len(A)),[len(n) for n in nb]);cl=np.concatenate([np.array(n,int) for n in nb]);S_=csr_matrix((np.ones(len(cl)),(rw,cl)),shape=(len(A),len(D)));alive=alive if 'alive' in globals() else np.ones(len(A),bool);
  while len(sites)<600:
      cov=S_@rem;got=np.minimum(cov,cap);sc=got-.01*ar-np.where(lev>1,6,0)-np.maximum(0,sl-1.5)*np.where(np.hypot(A[:,0]-11500,A[:,1]-3200)<1700,.5,2)-(A[:,8]<2)*3-nh*7-(md==2)*3;sc[~alive]=-9
      i=int(sc.argmax())
      if got[i]<mn or sc[i]<(0 if RAD<300 else -25): break
      ids=sorted(nb[i],key=lambda j:math.dist(D[j],A[i,:2]));c=cap[i];g0=0;who=collections.Counter()
      for j in ids:
          q=min(rem[j],c)
          if q>0: rem[j]-=q;c-=q;g0+=q;who[PT[j][4] or '住家']+=q
          if c<=0: break
      n=max(1,math.ceil(g0/cap1[i]-1e-6)) if lev[i]>1 else 1
      sites.append(dict(i=i,x=A[i,0],y=A[i,1],t=tuple(A[i,2:4]),n=tuple(A[i,4:6]),size=SZ[int(A[i,6])],ty=int(ty[i]),md=int(md[i]),nh=int(nh[i]),kd=('ug' if int(A[i,6])==6 else 'tw' if int(A[i,6])==7 else 'deck' if n>1 else 'lot'),hall=HL[i],lev=n,big=bool(lev[i]>1),need=int(g0),who=dict(who),reg=G[i],road=int(A[i,7]),off=A[i,8],sl=float(sl[i])))
      alive&=np.hypot(A[:,0]-A[i,0],A[:,1]-A[i,1])> 50
  
tt=collections.defaultdict(lambda:[0,0,0]);
for s in sites: z=tt[s['reg']];z[0]+=1;z[1]+=s['need'];z[2]=max(z[2],s['lev'])
miss=collections.Counter();mv=[]
for j in range(len(D)):
    if rem[j]>0: miss[PT[j][3]]+=rem[j];
    if rem[j]>0 and PT[j][4]: mv.append((PT[j][4],int(rem[j])))
print(len(sites),dict(tt));print('missing',miss);print([m for m in mv if m[1]>9],len(mv));print('houses gone',sum(s['nh'] for s in sites))
print(collections.Counter((s['md'],s['lev']) for s in sites));pickle.dump((sites,PT,VR,rem),open('/tmp/bt/sites51.pkl','wb'));print(round(time.time()-t0))

ex=[]
for (x,y,k,l,nd,who) in((11477,3329,0,4,108,{'滑雪坡':60,'谷口缆车站':24,'镜面冰场':10,'住家':14}),(11501,3521,0,4,108,{'滑雪坡':24,'铜栗缆车站':21,'雪橇坡':24,'住家':39}),(6797,15270,1,2,32,{'椰风码头':24,'住家':8})):
    i=np.where((A[:,6]==k)&(np.hypot(A[:,0]-x,A[:,1]-y)<1.5))[0]
    if not len(i): print('gone',x,y);continue
    i=int(i[0]);ex.append(dict(kd='deck',hall=None,i=i,x=A[i,0],y=A[i,1],t=tuple(A[i,2:4]),n=tuple(A[i,4:6]),size=SZ[k],ty=int(ty[i]),md=int(md[i]),nh=int(nh[i]),lev=l,big=l>1,need=nd,who=who,reg=reg(A[i,:2]),road=int(A[i,7]),off=A[i,8],sl=float(sl[i])))
pickle.dump((sites+ex,PT,VR,rem),open('/tmp/bt/sites51.pkl','wb'));print(len(ex))
