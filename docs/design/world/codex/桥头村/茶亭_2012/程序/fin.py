# 一份数据 -> 一包成品：房子、屋顶、窗后的房间、门扇、门前、桌子、碰撞、影子、远处用的
import pickle,json,struct,sys,os,numpy as np
R=pickle.load(open('/茶亭/tea.pkl','rb'));OUT=sys.argv[1];VAR=os.environ.get('VAR','');os.makedirs(OUT,exist_ok=True)
lin=lambda h:np.array([(lambda c:c/12.92 if c<.04045 else((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(0,2,4)])
def wash(p):return np.sin(p[...,0]*.9+p[...,2]*.7+1.)*np.sin(p[...,1]*.8-p[...,2]*.5+2.)+.6*np.sin(p[...,0]*2.1-p[...,2]*1.7)*np.sin(p[...,1]*2.3+p[...,2]*1.1+.7)
WALL=[(1,0,-1),(1,9.6,1),(0,5.4,1),(0,-5.4,-1)]
G={}   # 件 -> 材质 -> [三角]
def put(pc,mat,T,N,C,keep=None):
    A=np.concatenate([T,N,np.clip(C,0,1)],2)
    if keep is not None:A=A[keep]
    if len(A):G.setdefault(pc,{}).setdefault(mat,[]).append(A.astype('f4'))
def both(pc,mat,T,N,C):put(pc,mat,T,N,C);put(pc,mat,T[:,::-1],-N[:,::-1],C[:,::-1])
TH=np.arctan2(10.36-5.66,4.95);NA=np.array([0,-np.sin(TH),np.cos(TH)]);NB=NA*[1,-1,1]
ST=[]   # 每块墙石的样子，远处的模型用
def comps(T):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _,u=np.unique(np.round(T.reshape(-1,3)*5000).astype(int),axis=0,return_inverse=True);J=u.reshape(-1,3);n=J.max()+1
    return connected_components(coo_matrix((np.ones(len(J)*2),(np.r_[J[:,0],J[:,1]],np.r_[J[:,1],J[:,2]])),(n,n)),False)[1][J[:,0]]
SILL={};FAR_={};LINT=lin('d9cdae')*1.03
for g,n,m,p,nn,c in R:
    if n.split('.')[0]=='win_plaster':
        lo,hi=p.min(0),p.max(0);SILL[n.split('.')[1]]=(min(WALL,key=lambda q:min(abs(lo[q[0]]-q[1]),abs(hi[q[0]]-q[1]))+(hi[q[0]]-lo[q[0]]>.4)),lo,hi)
for g,n,m,p,nn,c in R:
    b=n.split('.')[0];T=p.reshape(-1,3,3);N=nn.reshape(-1,3,3);C=c.reshape(-1,3,3).copy();fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);l=np.linalg.norm(fn,axis=1);ok=l>1e-9;T,N,C,fn=T[ok],N[ok],C[ok],fn[ok]/l[ok,None]
    M=m[0] if m else '';cen=T.mean(1)
    if b=='win_stone':       # 窗边的浅色石套：往外凸 3 厘米盖住墙石的边，两边跟窗台一样宽，下面收进窗台
        sl=SILL[n.split('.')[1]];a_,w_,s_=sl[0];o_=1-a_;d=(T[:,:,a_]-w_)*s_;f=d>-.02
        T[:,:,a_]+=np.where(f,.03*s_,0);k=d>-.12;C[k]*=LINT/np.array([.91,.84,.69])
        T[:,:,o_]=np.clip(T[:,:,o_],sl[1][o_],sl[2][o_]);T[:,:,2]=np.maximum(T[:,:,2],sl[1][2]+.012);cen=T.mean(1);FAR_[n]=(T,N,C)
    if b=='wallp_stone':
        a,w,s=WALL[int(np.median(np.stack([np.abs(cen[:,a]-w) for a,w,_ in WALL],1).argmin(1)))]
        k=fn[:,a]*s>-.15;dep=(w+s*.02-T[:,:,a])*s;C0=C.copy();C*=(1-.34*np.clip((dep-.015)/.045,0,1))[...,None];q=wash(T);h=T[:,:,2]
        ev=np.interp(h,[-.5,.05,5.0,5.9],[.93,1,1,.84]) if a==1 else np.interp(h,[-.5,.05],[.93,1]);C*=(1+.055*q)[...,None];C+=(q*.018)[...,None]*np.array([1,0,-1])*C.mean();C*=ev[...,None]
        put('house_body','mq_stone',T,N,C,k);lb=comps(T)
        for i in range(lb.max()+1):
            z=lb==i
            if z.any():ST.append((a,s,T[z].reshape(-1,3).min(0),T[z].reshape(-1,3).max(0),C[z&k].reshape(-1,3).mean(0) if (z&k).any() else C0[z].reshape(-1,3).mean(0)))
    elif b in('rfa','rfb','ridge'):
        k=np.ones(len(T),bool) if b=='ridge' else fn@(NA if b=='rfa' else NB)>-.35     # 瓦的前沿要留着，不然看到底下的黑
        C*=(1+.06*wash(T))[...,None];put('house_roof','mq_tile',T,N,C,k)
    elif b in('rfa_u','rfb_u'):C[:]=lin('7d4a3a');both('house_roof','mq_tile',T,N,C)
    elif b in('eave_wood','eave_metal'):put('house_roof' if b=='eave_wood' else 'house_body','mq_wood' if b=='eave_wood' else 'mq_metal',T,N,C)
    elif b in('win_room','win_cur','win_lamp') or b=='Sphere':
        if M.startswith('glow'):C[:]=lin('ffd9a0')
        if b=='win_room':C*=np.array([.97,1.06,.80])
        (both if b=='win_cur' else put)('window_rooms','mq_cloth' if b=='win_cur' else 'mq_plain',T,N,C)
    elif M=='glass':
        put('door_M1' if (T[...,0].min()>3.6 and T[...,0].max()<4.7 and T[...,2].max()<2.2) else 'house_body','mq_glass',T,N,C)
    elif b in('door_wood','door_metal'):put('door_M1','mq_wood' if b=='door_wood' else 'mq_metal',T,N,C)
    elif b=='door_stone':put('house_body','mq_stone',T,N,C,~((cen[:,2]<-.0)&(cen[:,1]<.02)))    # 原来那一级平台由新台阶代替
    elif b=='chimn_stone':put('house_body','mq_stone',T,N,C,((fn[:,2]>-.5)|(cen[:,2]>10.7))&(T[:,:,2].max(1)>8.5))      # 屋顶下面那段看不到，会穿进二楼
    elif b in('hang',):both('shop_cloth','mq_cloth',T,N,C)
    elif b in('pot','fl'):both('pots','mq_plant',T,N,C)
    elif b=='teaout_stone':put('pots','mq_stone',T,N,C)
    elif b=='stool_wood':put('stools','mq_wood',T,N,C)
    elif b.startswith('cntr'):put('counters','mq_wood',T,N,C)
    elif b.startswith('fro'):put('front_paving','mq_stone',T,N,C)
    elif b.startswith('step'):put('front_steps','mq_stone',T,N,C)
    elif b.startswith('grv'):put('gravel','mq_stone',T,N,C)
    elif b.startswith('ltab'):put('table_A' if b.startswith('ltabA') else 'table_B','mq_wood',T,N,C)
    elif g=='tea':
        out=cen[:,1]<.215 if b!='rod_wood' else np.ones(len(T),bool)          # 木框、台面、杯子留在外面，里面的跟假房间一起收
        inn=~out&(b!='rod_wood')
        mt='mq_'+(M if M in('metal','stone','wood') else 'plain');put('house_body',mt,T,N,C,out);put('window_rooms',mt,T,N,C*1.25,inn)
    else:
        if b in('win_paint',):C*=np.array([.80,.79,.78])
        if b=='wallb':C*=.9
        put('house_body','mq_'+(M if M in('stone','wood','paint','plaster','metal') else 'plain'),T,N,C)
if VAR:exec(open('/茶亭/side_fin.py').read())
# 窗台下面少了一排石头，露出一条灰缝：照旁边的石头补上（圆角不拉宽，只改长短高低）
_r=np.random.default_rng(2012);_A=np.concatenate(G['house_body']['mq_stone']);_n=0
for k_,((a_,w_,s_),lo,hi) in SILL.items():
    o_=1-a_;u0,u1=lo[o_]+.075-.006,hi[o_]-.075+.006
    B=[q for q in ST if q[0]==a_ and q[1]==s_ and q[2][o_]<u1-.05 and q[3][o_]>u0+.05 and q[3][2]<lo[2]+.02 and q[3][2]>lo[2]-.8]
    if not B:continue
    top=max(q[3][2] for q in B)+.013;h_=lo[2]+.004-top
    if h_<.03:continue
    Q=[q for q in ST if q[0]==a_ and q[1]==s_ and .30<q[3][o_]-q[2][o_]<.55 and .15<q[3][2]-q[2][2]<.30];m_=2 if u1-u0>.7 else 1;cut=[u0]+([u0+(u1-u0)*_r.uniform(.38,.62)] if m_==2 else [])+[u1]
    for i in range(m_):
        q=Q[_r.integers(len(Q))];c_=_A[:,:,:3].mean(1);z_=((c_>q[2]-.001)&(c_<q[3]+.001)).all(1);A=_A[z_].copy();P=A[:,:,:3]
        for ax,n0,n1 in((o_,cut[i]+(.0065 if i else 0),cut[i+1]-(.0065 if i<m_-1 else 0)),(2,top,top+h_)):
            mid=(q[2][ax]+q[3][ax])/2;hf=(q[3][ax]-q[2][ax])/2;v=P[:,:,ax]-mid;bv=min(hf,(n1-n0)/2);P[:,:,ax]=(n0+n1)/2+np.sign(v)*np.maximum((n1-n0)/2-(hf-np.abs(v)),0)
        A[:,:,:3]=P;G['house_body']['mq_stone'].append(A);_n+=1
print('窗台下补石头',_n)
# ---- 远处 ----
def quad(pc,mat,P,c,n):
    P=np.array(P,float);T=np.stack([P[[0,1,2]],P[[0,2,3]]]);f=np.cross(P[1]-P[0],P[2]-P[0])
    if f@n<0:T=T[:,::-1]
    put(pc,mat,T,np.tile(np.array(n,float),(2,3,1)),np.tile(np.array(c,float),(2,3,1)))
def rect(pc,mat,a,w,s,u0,u1,z0,z1,c):
    o=1-a;P=[]
    for u,z in((u0,z0),(u1,z0),(u1,z1),(u0,z1)):q=[0,0,z];q[a]=w;q[o]=u;P.append(q)
    n=[0,0,0];n[a]=s;quad(pc,mat,P,c,n)
mort=lin('8f8468')
for a,w,s in WALL:     # 底
    if a==1:rect('far','mq_stone',1,w-s*.065,s,-5.4,5.4,-1.1,5.75,mort)
    else:
        P=[[w-s*.065,0,-1.1],[w-s*.065,9.6,-1.1],[w-s*.065,9.6,5.7],[w-s*.065,4.8,10.25],[w-s*.065,0,5.7]];n=[s,0,0]
        for t in((0,1,2),(0,2,3),(0,3,4)):quad('far','mq_stone',[P[t[0]],P[t[1]],P[t[2]],P[t[2]]],mort,n)
for a,s,lo,hi,c in ST:
    w=[q for q in WALL if q[0]==a and q[2]==s][0][1];o=1-a;v=max(0,hi[a]*s-w*s) if 0 else 0
    rect('far','mq_stone',a,w+s*(.012 if (hi[a]-lo[a])>.0 and hi[2]-lo[2]<.32 else .03),s,lo[o],hi[o],lo[2],hi[2],c)
json.dump([0],open('/茶亭/_x','w'))
def copyfar(src,mats,test=None,mat=None):
    for k in mats:
        for A in G[src].get(k,[]):
            T,N,C=A[:,:,:3],A[:,:,3:6],A[:,:,6:];put('far',mat or k,T,N,C,test(T.mean(1)) if test else None)
for g_,n,m,p,nn,c in R:
    b=n.split('.')[0]
    if b in('win_stone','sign_metal','cups','cupl_metal','door_stone'):
        T,N,C=FAR_[n] if n in FAR_ else (p.reshape(-1,3,3),nn.reshape(-1,3,3),c.reshape(-1,3,3))
        if T[...,2].max()>0:put('far','mq_stone',T,N,C)
# 屋顶：每 0.5 米一格，颜色取那一格瓦的平均
rt=np.concatenate(G['house_roof']['mq_tile']);rc=rt[:,:,:3].mean(1);rn=rt[:,:,3:6].mean(1);col=rt[:,:,6:].mean(1)
for sd,NN in((0,NA),(1,NB)):
    sel=((rc[:,1]<4.8) if sd==0 else (rc[:,1]>4.8))&(rn@NN>.6);X=np.linspace(-5.52,5.52,23);V=np.linspace(0,1,13)
    for i in range(22):
        for k in range(12):
            y0,y1=(-.22+V[k]*5.02,-.22+V[k+1]*5.02);z0,z1=5.72+(y0+.22)*np.tan(TH),5.72+(y1+.22)*np.tan(TH)
            if sd:y0,y1=9.6-y0,9.6-y1
            q=sel&(rc[:,0]>X[i])&(rc[:,0]<X[i+1])&(rc[:,1]>min(y0,y1))&(rc[:,1]<max(y0,y1));cc=(col[q].mean(0) if q.sum()>3 else lin('a4634c'))*.86
            quad('far','mq_tile',[[X[i],y0,z0],[X[i+1],y0,z0],[X[i+1],y1,z1],[X[i],y1,z1]],cc,NN)
copyfar('house_roof',['mq_wood'],lambda c:np.abs(c[:,0])>5.3)
def cube(pc,mat,lo,hi,c,skip=()):
    lo,hi=np.array(lo,float),np.array(hi,float)
    for a in range(3):
        for s in(-1,1):
            if (a,s) in skip:continue
            o=[q for q in range(3) if q!=a];P=[]
            for u,v in((0,0),(1,0),(1,1),(0,1)):q=np.zeros(3);q[a]=hi[a] if s>0 else lo[a];q[o[0]]=(lo,hi)[u][o[0]];q[o[1]]=(lo,hi)[v][o[1]];P.append(q)
            n=np.zeros(3);n[a]=s;quad(pc,mat,P,c,n)
def vent(a,w,s,u,z,h=.20):       # 抽油烟机的出风口：浅灰小方盖，三片斜叶
    c=lin('a9aca6');o=1-a
    def q(u0,u1,d0,d1,z0,z1,c):
        lo=[0,0,z0];hi=[0,0,z1];lo[o],hi[o]=u0,u1;lo[a],hi[a]=sorted((w+s*d0,w+s*d1));cube('house_body','mq_metal',lo,hi,c)
    q(u-h/2,u+h/2,-.06,.022,z-h/2,z+h/2,c*.55)
    for e in((u-h/2-.012,u-h/2+.012,z-h/2,z+h/2),(u+h/2-.012,u+h/2+.012,z-h/2,z+h/2),(u-h/2-.012,u+h/2+.012,z+h/2-.012,z+h/2+.014),(u-h/2-.012,u+h/2+.012,z-h/2-.014,z-h/2+.012)):q(e[0],e[1],-.03,.055,e[2],e[3],c)
    for k in range(3):y=z-h/2+.045+k*.05;q(u-h/2+.012,u+h/2-.012,.0,.045,y,y+.022,c*.92)
vent(0,-5.4,-1,3.01,5.38);vent(1,9.6,1,-2.10,2.55)
cx,cy=1.86,5.70;ch=np.concatenate(G['house_body']['mq_stone']);q=(ch[:,:,2].mean(1)>9.2)&(np.abs(ch[:,:,0].mean(1)-cx)<.5)&(np.abs(ch[:,:,1].mean(1)-cy)<.5);assert q.any();cube('far','mq_stone',(cx-.36,cy-.36,8.6),(cx+.36,cy+.36,11.05),ch[q][:,:,6:].mean((0,1)));cube('far','mq_stone',(cx-.41,cy-.41,10.9),(cx+.41,cy+.41,11.08),lin('cbbb93'));cube('far','mq_tile',(cx-.1,cy-.1,11.08),(cx+.1,cy+.1,11.5),lin('a4634c'))
def fwin(a,w,s,u,z,wd,h):
    FR_=lin('e6dfd0')*.9;GL=lin('8d97a0')
    rect('far','mq_plain',a,w-s*.06,s,u-wd/2,u+wd/2,z,z+h,GL)
    for x0,x1,z0,z1 in((u-wd/2,u-wd/2+.09,z,z+h),(u+wd/2-.09,u+wd/2,z,z+h),(u-wd/2,u+wd/2,z,z+.09),(u-wd/2,u+wd/2,z+h-.09,z+h),(u-.035,u+.035,z,z+h),(u-wd/2,u+wd/2,z+h*.62,z+h*.62+.06)):rect('far','mq_plain',a,w-s*.045,s,x0,x1,z0,z1,FR_)
for c_ in(-3.35,.55):rect('far','mq_plain',1,.16,-1,c_-1.55,c_+1.55,.85,2.7,lin('c9a467')*.8);rect('far','mq_cloth',1,.02,-1,c_-1.5,c_+1.5,2.12,2.6,lin('6f8a92'))
rect('far','mq_wood',1,.10,-1,3.66,4.66,0,2.15,lin('56624a')*.0+np.array([.155,.21,.12]))
for y_,z_,w2,h2 in((4.8,.95,1.0,1.15),):fwin(0,5.4,1,y_,z_,w2,h2)
for y_,z_,w2,h2 in((7.7,.95,.85,1.15),(7.7,3.95,.85,1.15),(4.8,.95,.85,1.15),(1.6,.95,.85,1.15),(1.19,3.95,.72,1.15),(2.01,3.95,.72,1.15)):fwin(0,-5.4,-1,y_,z_,w2,h2)
for x_,z_,w2,h2 in((3.6,3.95,.85,1.15),(-3.6,1.05,.85,1.15),(1.9,1.35,.5,.75),(-3.6,3.95,.85,1.15),(.115,4.35,.6,.75),(1.86,4.35,.6,.75)):fwin(1,9.6,1,x_,z_,w2,h2)
for x_ in(-4.05,0,4.05):fwin(1,0,-1,x_,3.95,.85,1.09)
for k in('mq_stone',):
    for A in G['front_steps'][k]:put('far',k,A[:,:,:3],A[:,:,3:6],A[:,:,6:])
# 远处只留下够大的面，窗框不用细的
# ---- 影子：简单的墙和屋顶 ----
K=lin('b9ac8c')
def prism(pc,poly,a,lo,hi):
    """poly 在另外两个轴上的多边形（凸），沿 a 轴拉伸"""
    o=[q for q in range(3) if q!=a];n=len(poly);c=np.mean(poly,0)
    for w,s in((lo,-1),(hi,1)):
        for i in range(1,n-1):
            P=[];
            for t in(0,i,i+1,i+1):q=np.zeros(3);q[a]=w;q[o[0]],q[o[1]]=poly[t];P.append(q)
            v=np.zeros(3);v[a]=s;quad(pc,'mq_plain',P,K,v)
    for i in range(n):
        p,q=poly[i],poly[(i+1)%n];P=[]
        for w,t in((lo,p),(hi,p),(hi,q),(lo,q)):r=np.zeros(3);r[a]=w;r[o[0]],r[o[1]]=t;P.append(r)
        d=np.array([q[1]-p[1],-(q[0]-p[0])]);mid=(np.array(p)+q)/2-c;d=d*np.sign(d@mid);v=np.zeros(3);v[o[0]],v[o[1]]=d/np.linalg.norm(d);quad(pc,'mq_plain',P,K,v)
ins=.045
def shw(a,lo,hi,u0,u1,H):       # 一面墙的影子，留洞 (从,到,底,顶)
    o=1-a;us=sorted({u0,u1}|{v for h in H for v in h[:2]});zs=sorted({-1.1,5.7}|{v for h in H for v in h[2:]})
    for i in range(len(us)-1):
        for k in range(len(zs)-1):
            m,n=(us[i]+us[i+1])/2,(zs[k]+zs[k+1])/2
            if any(h[0]<m<h[1] and h[2]<n<h[3] for h in H):continue
            l=[0,0,zs[k]];q=[0,0,zs[k+1]];l[a],q[a]=lo,hi;l[o],q[o]=us[i],us[i+1];cube('wall_shadow','mq_plain',l,q,K)
_h=lambda L:[(c-w/2,c+w/2,z,z+h) for c,z,w,h in L]
shw(1,ins,.30,-5.4+ins,5.4-ins,_h([(-3.35,.80,3.2,1.95),(.55,.80,3.2,1.95),(-4.05,3.95,.85,1.09),(0,3.95,.85,1.09),(4.05,3.95,.85,1.09),(4.16,0,1.0,2.15)]))
shw(1,9.30,9.6-ins,-5.4+ins,5.4-ins,_h([(-3.6,1.05,.85,1.15),(1.9,1.35,.5,.75),(-3.6,3.95,.85,1.15),(.115,4.35,.6,.75),(1.86,4.35,.6,.75),(3.6,3.95,.85,1.15)]))
shw(0,-5.4+ins,-5.10,.30,9.30,_h([(1.6,.95,.85,1.15),(4.8,.95,.85,1.15),(7.7,.95,.85,1.15),(1.6,3.95,1.53,1.15),(7.7,3.95,.85,1.15)]))
shw(0,5.10,5.4-ins,.30,9.30,_h([(4.8,.95,1.0,1.15)]))
for x0,x1 in((-5.4+ins,-5.2),(5.2,5.4-ins)):prism('wall_shadow',[(ins,5.7),(9.6-ins,5.7),(4.8,10.2)],0,x0,x1)
cube('wall_shadow','mq_plain',(1.5,5.34,8.6),(2.22,6.06,11.),K)
for s_ in(0,1):
    f=lambda y:9.6-y if s_ else y
    prism('roof_shadow',[(f(-.20),5.66),(f(4.8),10.34),(f(4.8),10.24),(f(-.20),5.56)],0,-5.48,5.48)
# ---- 写出去 ----
PIV={'door_M1':np.array([3.66,.125,0.])}
def glb(path,name,mats,off=(0,0,0)):
    J={'asset':{'version':'2.0','generator':'little leaf'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':name,'mesh':0}],'meshes':[{'name':name,'primitives':[]}],'materials':[],'accessors':[],'bufferViews':[],'buffers':[]};B=bytearray();tot=0
    def acc(a,t,ct,tg,nz=False):
        while len(B)%4:B.append(0)
        J['bufferViews'].append({'buffer':0,'byteOffset':len(B),'byteLength':a.nbytes,'target':tg});B.extend(a.tobytes());q={'bufferView':len(J['bufferViews'])-1,'componentType':ct,'count':len(a),'type':t}
        if nz:q['normalized']=True
        if t=='VEC3' and not J['accessors'] or t=='VEC3' and tg==34962:q['min']=a.min(0).tolist();q['max']=a.max(0).tolist()
        J['accessors'].append(q);return len(J['accessors'])-1
    for mt,l in mats.items():
        A=np.concatenate(l).reshape(-1,9);tot+=len(A)//3;k=np.c_[np.round(A[:,:3]*2000),np.round(A[:,3:6]*50),np.round(A[:,6:]*300)].astype('i4')
        _,f,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);V=A[f];I=inv.reshape(-1,3);I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])].reshape(-1).astype('u4');o=np.array(off)
        P=np.c_[V[:,0]-o[0],V[:,2]-o[2],-(V[:,1]-o[1])].astype('f4');N=V[:,3:6];N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9);N=np.c_[N[:,0],N[:,2],-N[:,1]].astype('f4');C=np.c_[np.round(V[:,6:]*65535),np.full(len(V),65535)].astype('u2')
        at={'POSITION':acc(P,'VEC3',5126,34962),'NORMAL':acc(N,'VEC3',5126,34962),'COLOR_0':acc(C,'VEC4',5123,34962,True)}
        J['meshes'][0]['primitives'].append({'attributes':at,'indices':acc(I,'SCALAR',5125,34963),'material':len(J['materials'])});J['materials'].append({'name':mt})
    while len(B)%4:B.append(0)
    J['buffers']=[{'byteLength':len(B)}];j=json.dumps(J).encode();j+=b' '*(-len(j)%4)
    open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x004E4942)+bytes(B));return tot,len(B)
S={}
for pc,mats in G.items():t,by=glb(f'{OUT}/{pc}.glb',pc,mats,PIV.get(pc,(0,0,0)));S[pc]=t;print(pc,t,'三角',round(by/1e6,2),'MB')
print('近处合计',sum(v for k,v in S.items() if k not in('far','wall_shadow','roof_shadow')));json.dump(S,open('/茶亭/tris.json','w'))
