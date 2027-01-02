# OLD=旧款的家具夹 python3 全部垫.py 出的夹 型号…    摇椅垫、地垫、矮桌坐垫、暖桌的被子、叠起来的垫子、吊床枕头、森林的苔藓床，照用户点头的样子换软。印：名字、面数、大小
import sys,os,re,traceback;from math import radians;from 软床 import *;from 拆床 import parts
import 全部床 as Q,样品床 as Y
fabric,mix,lum,dk,CL,split=Q.fabric,Q.mix,Q.lum,Q.dk,Q.CL,Q.split
PT={'':['双格','细条'],'城':['星','细条'],'叶':['叶','点'],'晴':['毛衣','菱'],'枫':['织带','菱'],'桥':['格线','格'],'樱':['花','点'],'海':['宽条','横'],'湾':['横','点'],'眠':['菱','花'],'鹤':['羽','细条'],'雾':['菱','平'],'鹿':['点大','绒'],'岛':['花','宽条'],
 '宫':['织带','菱'],'馆':['格','花'],'云':['绒','点'],'林':['叶','叶'],'雪':['格','菱'],'笠':['格线浅','菱'],'沙':['织带','菱'],'灯':['点','细条'],'森':['格','叶'],'麦':['拼布','细条'],'店':['细条','平']}
SUI={'枫','眠','宫','樱'};BIAN={'海':'#f1e9d6','岛':'#f1e9d6','鹤':'#f1e9d6'}
def sat(c): q=rgb(c);return float(q.max()-q.min())
def obb(c):
    "方块的中心、三边、转向（z 朝上的那面当顶）"
    u=np.unique(np.round(c['V'],4),axis=0)
    if len(u)!=8: return (c['lo']+c['hi'])/2,c['hi']-c['lo'],np.eye(3)
    d=u-u[0];o=np.argsort(np.linalg.norm(d,axis=1));E=[]
    for i in o[1:]:
        v=d[i]
        if all(abs(v@e)<.02*np.linalg.norm(v)*np.linalg.norm(e)+1e-6 for e in E): E.append(v)
        if len(E)==3: break
    if len(E)<3: return (c['lo']+c['hi'])/2,c['hi']-c['lo'],np.eye(3)
    L=[np.linalg.norm(e) for e in E];A=[e/l for e,l in zip(E,L)];iz=int(np.argmax([abs(a[2]) for a in A]));r=[i for i in range(3) if i!=iz];ix=r[int(np.argmax([abs(A[i][0]) for i in r]))];iy=[i for i in r if i!=ix][0]
    z=A[iz]*np.sign(A[iz][2]);x=A[ix]*np.sign(A[ix][0]+1e-9);y=np.cross(z,x);return u.mean(0),np.array([L[ix],L[iy],L[iz]]),np.array([x,y,z]).T
class T_:
    def __init__(s,name,OUT): s.C=parts(OLD+name+'.glb');s.L=[];s.M={};s.OUT=OUT;s.k,s.v,s.reg=split(name.split('·')[0]+('@'+name.split('@')[1] if '·' in name else ''));s.name=name;s.pt=PT.get(s.reg,PT['']);s.n=0
    def drop(s,cs): ids={id(c) for c in cs};s.C=[c for c in s.C if id(c) not in ids]
    def fab(s,key,kind,c,f=1.):
        a,b,d=fabric(kind,c,s.OUT);s.M[key]=(a,b*f,d)
    def pipe(s,key,c): s.M[key]=(None,1,BIAN.get(s.reg) or dk(c,.72))
    def floor(s,x,y,z,w,d,h,c,round_=False,rz=0.,tuft=True,f=.62,kind=None,lay=False):
        w-=.032;d-=.032;i=s.n;s.n+=1;k=kind or s.pt[i%2];a,b=f'垫{i}',f'垫边{i}';s.fab(a,k,c,f);s.pipe(b,c);O=None
        if round_: t=np.arange(28)*2*pi/28;O=np.c_[np.cos(t)*w/2,np.sin(t)*d/2]
        cr=min(.038,h*.55) if not lay else .006;hh=max(.03,h-cr*.55) if not lay else h-.008
        P=cushion(w,d,hh,a,b,O=O,crown=cr,r=min(.06,.14*w),bulge=min(.018,h*.2),n=4 if not lay else 3,e=3 if not lay else 1,wallk=2,**({} if not lay else dict(rings=(1,.9,.5,0),wr=0)))
        def tf(V): V=V.copy();V[:,2]-=.022*np.exp(-(np.hypot(V[:,0],V[:,1])/.045)**2)*(V[:,2]>hh*.8);return V
        R=rot('z',rz);s.L+=[(p.bend(tf) if tuft else p).at((x,y,z),R) for p in P]
        if tuft: s.L.append(knob((x,y,z+hh+cr-.020),.013,b,(0,0,1),8,.5))
        if tuft and s.reg in SUI and not round_:
            for p in(1,-1):
                for q in(1,-1): v=R[:2,:2]@np.array([p*(w/2-.014),q*(d/2-.014)]);e=v/np.linalg.norm(v);s.L+=[tube([(x+v[0],y+v[1],z+hh-.005),(x+v[0]+e[0]*.022+j*e[1]*.010,y+v[1]+e[1]*.022-j*e[0]*.010,z+hh*.5),(x+v[0]+e[0]*.030+j*e[1]*.016,y+v[1]+e[1]*.030-j*e[0]*.016,z+.006)],[.004,.0055,.003],b,False,4) for j in(-1,0,1)]
    def rug(s,c,x=0,y=0):
        w=c['d'][0]-.02;d=c['d'][1]-(.08 if s.reg not in BIAN else .02);s.fab('席',{'海':'宽条','樱':'花','叶':'叶','桥':'格线','眠':'菱','鹤':'羽','晴':'毛衣','':'双格'}.get(s.reg,'织带'),c['col'],1.3);s.M['席边']=(None,1,'#f3e6c8');q=(c['lo']+c['hi'])/2
        s.L+=[p.at((q[0],q[1],0)) for p in cushion(w,d,.010,'席','席边' if s.reg in BIAN or s.reg=='樱' else None,crown=.003,r=.02,bulge=.002,rings=(1,.9,0),n=2,e=2,wr=0,wallk=1,pr=.008)]
        if s.reg not in BIAN and s.reg!='樱':
            for g in(-1,1): s.L+=fringe(np.array([[q[0]-w/2+.03,q[1]+g*d/2,.008],[q[0]+w/2-.03,q[1]+g*d/2,.008]]),'席边',.036,40,.0042,out=(0,g,.90))
    def back(s,cx,zt,w,c,half,leaf=False):
        "椅背上绑的薄靠垫：斜度照木条量；有竖条就绑在竖条上，没有就搭过最上面那根横木"
        G=[];V=[];H=[]
        for q in s.C:
            m=(q['lo']+q['hi'])/2
            if abs(m[0]-cx)>half or q['cloth']: continue
            if q['d'][2]>.30 and q['hi'][2]>zt+.3 and q['d'][0]<.08:
                a=q['V'][q['V'][:,2]<q['lo'][2]+.05].mean(0);b=q['V'][q['V'][:,2]>q['hi'][2]-.05].mean(0)
                if abs(m[0]-cx)<half*.86: V.append((m[0],a,b,q['d'][0]/2))
                f=lambda z:a[1]+(b[1]-a[1])*(z-a[2])/(b[2]-a[2])-.5*min(q['d'][0],.04)
                G+=[(z,f(z)) for z in(zt+.1,zt+.45)]
            elif q['d'][0]>.25 and q['d'][2]<.14 and m[2]>zt+.05: G.append((m[2],q['lo'][1]));H.append(q)
        if not G: return
        G=np.array(G);k,b0=np.polyfit(G[:,0],G[:,1],1) if np.ptp(G[:,0])>.1 else (.25,G[:,1].mean()-.25*G[:,0].mean());qz=lambda z:k*z+b0;an=np.degrees(np.arctan(k));top=max([h['hi'][2] for h in H] or [0])
        h=.42;zc=zt+.045+h/2
        if top: zc=min(zc,top-h/2-.015)
        kd=s.pt[1] if s.pt[1] in('点','菱','细条','花','叶','格','横') else '细条';cc=c if lum(c)<.72 else dk(c,.72);s.M['靠']=(tex(cloth(mix('#f8efdc',c,.10),kd,mix(cc,'#f8efdc',.45 if kd=='格' else .12)),s.OUT),{'点':.26,'菱':.34,'细条':.36,'花':.34,'叶':.34,'格':.32,'横':.38}[kd],None);s.pipe('靠边',c);O=None
        if leaf: t=np.linspace(0,2*pi,29)[:-1];O=np.c_[.19*np.sin(t)*(1-.18*np.cos(t)),-.27*np.cos(t)-.03*np.cos(2*t)];N_=np.roll(O,-1,0);O=O if (O[:,0]*N_[:,1]-O[:,1]*N_[:,0]).sum()>0 else O[::-1]
        s.L+=[p.at((cx,qz(zc)-.016*cos(radians(an)),zc),rot('x',90-an)) for p in cushion(w,h,.030,'靠','靠边',O=O,crown=.024,r=.07,bulge=.008,n=4,e=3,wallk=2)]
        if leaf: 
            for g in(-1,1): s.L.append(tube([(cx,qz(zc-.20)-.070,zc-.20),(cx,qz(zc)-.076,zc),(cx,qz(zc+.22)-.062,zc+.22)],.0035,'靠边',False,4)) if g>0 else 0
        s.L=[q for q in s.L if not isinstance(q,int)]
        if V:
            for g in(-1,1):
                v=min(V,key=lambda v:abs(v[0]-(cx+g*w*.42)));X=v[0];r=v[3]+.006
                for z in(zc-h/2+.03,zc+h/2-.025):
                    y0=v[1][1]+(v[2][1]-v[1][1])*(z-v[1][2])/(v[2][2]-v[1][2]);a=np.linspace(0,2*pi,9)[:-1];s.L.append(tube(np.c_[X+r*np.cos(a),y0+r*np.sin(a),np.full(8,z)],.0045,'靠边',True,4));s.L+=[tube([(X,y0-r+.002,z),(X+j*.022,y0-r-.010,z-.030),(X+j*.030,y0-r-.004,z-.075)],[.0045,.0045,.003],'靠边',False,4) for j in(-1,1)]
        elif H:
            t=max(H,key=lambda h:h['hi'][2]) if zc+h/2>max(x['lo'][2] for x in H)-.12 else min(H,key=lambda x:abs(x['lo'][2]-zc-h/2))
            for g in(-1,1): X=cx+g*w*.28;yf,yb,zz=t['lo'][1]-.007,t['hi'][1]+.007,t['hi'][2]+.006;s.L.append(tube([(X,qz(zc+h/2)-.022,zc+h/2-.02),(X,yf,max(zz-.03,zc+h/2)),(X,yf+.004,zz),(X,yb-.004,zz),(X,yb,zz-.03),(X,yb,t['lo'][2]-.01)],[.004]*6,'靠边',False,4).bend(lambda P,X=X:np.c_[X+(P[:,0]-X)*4.5,P[:,1:]]))
    def done(s):
        for j,c in enumerate(s.C):
            key=(tex(c['A']/255.,s.OUT) if c['tex'] else None,c['sz'] if c['tex'] else 1,None if c['tex'] else c['col']);mn=next((a for a,b in s.M.items() if b==key),None)
            if mn is None: mn='旧%d'%j;s.M[mn]=key
            p=None
            if c['n']==12 and c['tex'] and sorted(c['d'])[1]>.05 and min(c['d'])>.012 and len(np.unique(np.round(c['V'],4),axis=0))==8 and np.allclose(obb(c)[2],np.eye(3),atol=.01): p=box(*np.c_[c['lo'],c['hi']].ravel(),mn,min(.012,.25*min(c['d'])));Q.reuv(p,c)
            if p is None: p=Part(c['V'],c['F'],c['U'],mn);p.N=c['N']
            s.L.append(p)
        return s.L,s.M
def quilted(s,half,zt,c,floor_,clamp,kind,puff=.024,lq=.27):
    "暖桌的被子：一大块棉被从桌上垂到地上"
    W=2*(half+zt+clamp-half)-.06;W=max(2,round(W/lq))*lq;n=min(50,int(round(W/lq))*5+1);H=[block(2*half,2*half,0,zt,.03),block(2*clamp+1,2*clamp+1,-.08,floor_+.002,.02)]
    R,P=drape(W,W,n,n,0,zt+.05,H,seed=4,**CL);R=smooth(R);g=.022+puff
    for a in(0,1):
        v=R[:,:,a];e=clamp-g;b=half+.01;R[:,:,a]=np.sign(v)*np.where(np.abs(v)>b,b+(e-b)*np.tanh((np.abs(v)-b)/(e-b)),np.abs(v))
    R[:,:,2]=np.maximum(R[:,:,2],floor_+.006);a=W/2;pf=lambda x,y:puff*np.abs(np.sin(pi*(x+a)/lq)*np.sin(pi*(y+a)/lq))**.5
    s.fab('被',kind,c);t=s.M['被']
    if kind.startswith('格线'): s.M['被']=(t[0],4*lq,None)
    s.L.append(quilt(R,P,'被',.022,pf,under=.02,uv=(a,a)))
def leafcloth(c,n=512):
    "一整片大叶子：中脉、侧脉，边上浅一点"
    A=cloth(c,'绒',n=n);y,x=np.mgrid[:n,:n]/n;x=np.abs(x-.5);h=rgb(mix(c,'#f3f6c8',.62));lo=rgb(dk(c,.86));k=x<.0055;q=(y-.9*x)*11;f=np.abs(q-np.round(q))/11
    band=((np.floor(q+.5)%2)==0);A=np.where(band[...,None],A,A*.965);A[f<.0030]=h;A[k]=h;return A
def moss(c,n=256):
    "苔藓：一小团一小团，深浅不一，夹几朵小白花"
    rng=np.random.default_rng(3);A=cloth(c,'绒',n=n);y,x=np.mgrid[:n,:n];P=[rgb(dk(c,.86)),rgb(mix(c,'#c9d97a',.35)),rgb(mix(c,'#4f7d45',.35)),rgb(mix(c,'#e6ecaa',.35))]
    for i in range(150):
        cx,cy,r=rng.uniform(0,n,2).tolist()+[rng.uniform(5,15)];dx,dy=(x-cx+n/2)%n-n/2,(y-cy+n/2)%n-n/2;d=np.hypot(dx,dy);q=P[i%4];k=np.clip(1.15-d/r,0,1)[...,None]*.6;A=A*(1-k)+q*k
    for i in range(7):
        cx,cy=rng.uniform(0,n,2);dx,dy=(x-cx+n/2)%n-n/2,(y-cy+n/2)%n-n/2;d=np.hypot(dx,dy);an=np.arctan2(dy,dx);A[d<5.5*(.6+.4*np.abs(np.cos(2.5*an)))]=rgb('#fbf7e6');A[d<1.6]=rgb('#e9c04f')
    return np.clip(A,0,1)
def bedleaf(s,lo,hi,zb,zt,head,col,foot,wmax,pill,hard=(),ell=False,low=None,mcol='#7ea65a'):
    "森林的床：苔藓褥子上盖一片大叶子被；lo hi 褥子的长方（头朝 +y 的坐标），head 叶子到哪里"
    L=[];n=f'林{s.n}';s.n+=1;w,d=hi[0]-lo[0],hi[1]-lo[1];cy=(lo[1]+hi[1])/2;O=None
    if ell: t=np.arange(32)*2*pi/32;q=lambda v:np.sign(v)*np.abs(v)**.82;O=np.c_[q(np.cos(t))*w/2,q(np.sin(t))*d/2]
    s.M[n+'苔']=(tex(moss(mcol),s.OUT),.70,None);s.M[n+'苔边']=(None,1,dk(mcol,.82));h=zt-zb
    L+=[p.at((0,cy,zb)) for p in cushion(w,d,h-.014,n+'苔',n+'苔边',O=O,crown=.014,r=.18 if w>.8 else .12,bulge=.022,rings=(1,.97,.85,.45,0),n=5,e=4,wr=.006,pr=.007)]
    l=head-foot;cyl=(head+foot)/2;W=wmax
    def warp(x,y): u=(y+l/2)/l;k=np.clip(1.06*np.sin(pi*np.clip(.10+.80*u,0,1))**.62,.12,1);k=np.where(u>.80,k*(1-.10*((u-.8)/.2)**2),k);sc=1+.045*np.cos(u*2*pi*5.5);return x*k*np.where(np.abs(x)>W*.44,sc,1),y
    nx,ny=25 if W>.9 else 21,31 if l>1.1 else 25;H=[block(w,d,zb-.02,zt+.004,.16 if w>.8 else .10,c=(0,cy))]+list(hard)
    R,P=drape(W,l,nx,ny,cyl,zt+.05,H,seed=6,warp=warp,**CL);R=smooth(R);gz=low if low is not None else zb-.02;z=R[:,:,2];R[:,:,2]=np.where(z<gz,gz-.2*(gz-z),z);S_=max(W,l)*1.02;s.M[n+'叶']=(tex(leafcloth(col),s.OUT),S_,None)
    if ell: R=inside(R,w/2+.015,foot-.02,None)
    L.append(quilt(R,P,n+'叶',.022,lambda x,y:.010*np.abs(np.sin(pi*(y-.9*np.abs(x)+S_/2)/S_*11))**.6*np.clip(np.abs(x)/.06,0,1),under=.02,uv=(S_/2,S_/2)))
    for i,(x,y,pw,pd,pc) in enumerate(pill): s.fab(f'{n}枕{i}','叶' if i==0 else '点',pc,.9);s.M[f'{n}枕边{i}']=(None,1,'#8fae74');L+=[p.at((x,y,zt+.006),rot('x',8),rot('z',(-4,5)[i%2])) for p in lump(pw,pd,.15,f'{n}枕{i}',f'{n}枕边{i}',seed=2+i,dent=.016)]
    return L
def flat(x,o=None):
    o=[] if o is None else o
    for p in x: flat(p,o) if isinstance(p,(list,tuple)) else o.append(p)
    return o
def main(name):
    s=T_(name,OUT);k=s.k;C=s.C;al=np.vstack([c['V'] for c in C]);LO,HI=al.min(0),al.max(0)
    for c in C: c['d']=c['hi']-c['lo'];c['m']=(c['lo']+c['hi'])/2;c['box']=c['n']==12 and len(np.unique(np.round(c['V'],4),axis=0))==8
    col=lambda c:c['col'] if not c['strip'] else '#%02x%02x%02x'%tuple(int(q) for q in (lambda X,v:np.median(X[v>=np.quantile(v,.6)],0))(c['A'].reshape(-1,3),np.ptp(c['A'].reshape(-1,3),axis=1)))
    soft=lambda c:c['cloth'] or (not c['tex'] and sat(c['col'])>.12)
    inn=lambda a,b,e=.02:(a['lo'][:2]>b['lo'][:2]-e).all() and (a['hi'][:2]<b['hi'][:2]+e).all()
    if '@林' in name and ('床' in k):
        g=lambda c:not (c['tex'] and not c['cloth']) and c['n'] in(28,320);P=[c for c in C if c['n']==320 and not c['tex'] and lum(c['col'])>.8];duv=[c for c in C if c['n']==320 and c['cloth']];zmax=1.0 if '树床' not in k else 9
        if '树床' in k:
            for D in duv:
                z0=D['lo'][2]-.07;s.drop([c for c in C if z0-.02<c['lo'][2]<z0+.35 and (c['n'] in(320,64) or c['n']<=2)]);p=[c for c in P if abs(c['lo'][2]-D['lo'][2])<.1][0]
                l=flat(bedleaf(s,(-.43,-.92),(.43,.92),z0+.005,z0+.13,.40,D['col'],-.86,1.06,[(0,.66,.60,.36,p['col'])],low=z0+.01,mcol='#6f9f58'));B=np.array([[0,1.,0],[-1.,0,0],[0,0,1]]);[q.bend(lambda V:V@B) for q in l];s.L+=l
            return save(f'{OUT}/{name}.glb',name,*s.done()),LO,HI
        base=[c for c in C if c["n"] in(28,320) and not c["cloth"] and lum(c["col"])<.66 and rgb(c["col"])[1]>rgb(c["col"])[0]+.05 and c['lo'][2]<.35 and c['d'][1]>1.2][0];D=duv[0];s.drop([base,D]+P+[c for c in C if c['n']<=2 and c['hi'][2]<.7])
        if '豆荚' in k: s.L+=bedleaf(s,(-.33,-.70),(.33,.70),.30,.47,.36,D['col'],-.62,.62,[(0,.47,.42,.28,P[0]['col'])],ell=True,low=.36)
        else:
            b=base;zt=b['hi'][2]+.03;s.L+=bedleaf(s,b['lo']+[.01,.01,0],b['hi']-[.01,.01,0],b['lo'][2],zt,.52,D['col'],-1.02,1.62 if len(P)>1 else min(1.3,b['d'][0]+.13),[(c['m'][0],c['m'][1]-.02,.54,.36,c['col']) for c in P],low=b['lo'][2]+.03)
        return save(f'{OUT}/{name}.glb',name,*s.done()),LO,HI
    if k in('被炉','厚棉被矮桌','棉被火桌'):
        big=[c for c in C if c['cloth'] and c['box'] and c['d'][:2].max()>1.0];body=max([c for c in big if c['d'][:2].min()>.9],key=lambda c:c['hi'][2]);cl=max(c['hi'][0] for c in big);c0=col(body);zt=body['hi'][2]
        if k=='被炉': cl=.66;zt=max(zt,.30)
        s.drop(big);half=body['hi'][0]-(0 if k=='被炉' else .03);quilted(s,half,zt-.030,c0,0. if k!='被炉' else .012,cl+.01,'织带' if k=='被炉' else '格线浅' if k=='厚棉被矮桌' else '菱')
    if k=='行军床':
        cv=[c for c in C if c['cloth'] and c['d'][0]>1.5][0];fo=[c for c in C if c['cloth'] and c['box'] and .5<c['d'][0]<.9 and c['d'][2]>.05][0];pi_=[c for c in C if c['cloth'] and c['box'] and c['d'][1]>.5 and c['d'][0]<.5][0];ln=[c for c in C if c['n']==12 and c['d'][1]<.02 and abs(c['lo'][0]-fo['lo'][0])<.03];s.drop([cv,fo,pi_]+ln)
        nx,ny=25,9;u,v=np.meshgrid(np.linspace(-1,1,nx),np.linspace(-1,1,ny));X=u*cv['d'][0]/2;Yy=v*.335;Z=.352-.030*(1-v**2)*(1-.35*u**2);s.fab('帆布','平',cv['col']);s.L.append(quilt(np.stack([X,Yy,Z],-1),np.stack([X,Yy],-1),'帆布',.006,under=.02))
        for i in range(4): s.fab('叠%d'%(i%2),'细条',fo['col']);s.M['叠边']=(None,1,'#e9d9b4');s.L+=[p.at((fo['m'][0]+(-1)**i*.006,fo['m'][1]+.004*i,.334+.030*i),rot('z',(1,-1.2,.6,-.5)[i])) for p in cushion(.66-.008*i,.58-.006*i,.026,'叠%d'%(i%2),'叠边',crown=.006,r=.04,bulge=.010,rings=(1,.9,.5,0),n=3,e=3,wr=.002,pr=.004)]
        for c in s.C:
            if .34<c['lo'][2]<.385 and c['hi'][2]<.41 and c['d'][0]<.4: c['V'][:,2]-=.024;c['lo'][2]-=.024;c['hi'][2]-=.024
        s.fab('枕','细条',pi_['col']);s.pipe('枕边',pi_['col']);s.L+=[p.at((pi_['m'][0],pi_['m'][1],.338),rot('z',90)) for p in lump(.52,.36,.14,'枕','枕边',dent=.014)]
        return save(f'{OUT}/{name}.glb',name,*s.done()),LO,HI
    if k=='懒人坐垫':
        b=[c for c in C if c['cloth']];s.drop(b);c0=b[0]['col'];n,m=17,33;t=np.linspace(0,pi,n)[:,None];a=np.linspace(0,2*pi,m)[None,:];x=.375*np.sin(t)**.72*np.cos(a);y=.335*np.sin(t)**.72*np.sin(a);z=.235*(1-np.cos(t))*np.ones_like(a);z=np.maximum(z-.035,0);hi=z/.44
        y=y+.09*hi**2;up=hi**1.5;q_=np.clip((.06-y)/.20,0,1);q_=q_*q_*(3-2*q_);z=np.where(z>.17,.17+(z-.17)*(1-.52*q_),z)+.17*up*np.clip((y+.02)/.3,0,1.)-.05*np.exp(-((x/.22)**2+((y+.12)/.17)**2))*(np.cos(t)<.1);r=1+.014*np.cos(3*a)*np.sin(t);x,y=x*r,y*r+.0;y=np.clip(y,-.40,.345)
        R=np.stack([x,y,z],-1);NN_=nrm(R);NN_=NN_*np.where(((R-[0,0,.2])*NN_).sum(-1,keepdims=True)>0,1,-1);s.fab('袋','绒' if s.v!='B' else '点',c0);s.M['袋边']=(None,1,dk(c0,.86));s.L.append(clean(Part(*grid(R,np.stack([a*.33*np.ones_like(t),t*.4*np.ones_like(a)],-1),False),'袋',80)));V=s.L[-1];
        q=R.reshape(-1,3);q=q[q[:,2].argmax()];s.L.append(tube([(q[0]+.052*cos(a),q[1],q[2]-.008+.042*sin(a)) for a in np.linspace(-.25,pi+.25,8)],.009,'袋边',False,6))
        return save(f'{OUT}/{name}.glb',name,*s.done()),LO,HI
    if k=='厚羊皮和靠垫':
        sk=[c for c in C if c['hi'][2]<.06 and max(c['d'][:2])>.6];s.drop(sk)
        for i,c in enumerate(sorted(sk,key=lambda c:-c['d'][0]*c['d'][1])[:2]):
            t=np.linspace(0,2*pi,41)[:-1];r=.80+.20*np.abs(np.cos(2*t))**3+.02*np.cos(9*t);w,d=c['d'][0],c['d'][1];O=np.c_[np.cos(t)*r,np.sin(t)*r];O=O/np.abs(O).max(0)*[w/2,d/2]*.99;s.fab('羊%d'%i,'绒',('#f4ecdc','#e6d6bd')[i]);s.L+=[p.at((c['m'][0],c['m'][1],c['lo'][2]+.001)) for p in cushion(w,d,.022,'羊%d'%i,None,O=O,crown=.020,bulge=.012,rings=(1,.94,.8,.5,.2,0),wr=.006,wallk=2)]
    chair=any(q in k for q in('摇椅',))
    if chair and '羊' not in k:
        seats=[c for c in s.C if (soft(c) or '弯枝' in k and c['n']==320) and .36<c['lo'][2]<.50 and c['d'][2]<.16 and .34<c['d'][0]<.62 and .30<c['d'][1]<.62 and c['n'] in(12,320)]
        for sc in seats:
            cx=sc['m'][0];c0=col(sc);bk=[c for c in s.C if soft(c) and abs(c['m'][0]-cx)<.12 and c is not sc and c['lo'][2]>sc['lo'][2]+.05 and c['d'][0]>.18 and c['n'] in(1,2,12,320,324)]
            bc=col(bk[0]) if bk else c0;s.drop([sc]+bk);w,d=min(sc['d'][0],.50),min(sc['d'][1],.50)
            if s.reg=='城':     # 原来坐垫底下没有座板，悬空的：加一块薄座板接到四根柱子
                w=.53;po=[q for q in s.C if q['n']<=40 and abs(abs(q['m'][0]-cx)-.295)<.03 and q['d'][2]>.4];z0=sc['lo'][2];key=(tex(po[0]['A']/255.,s.OUT),po[0]['sz'],None) if po[0]['tex'] else (None,1,po[0]['col']);s.M['座板']=key;s.L.append(box(cx-.298,cx+.298,sc['lo'][1]+.005,sc['hi'][1]+.005,z0-.022,z0+.004,'座板',.010))
            if s.reg=='湾':     # 座位的横竹原来两头没有托：加两根边竹接到前后柱
                sl=[q for q in s.C if q['d'][0]>.5 and .36<q['m'][2]<.45 and q['d'][2]<.06];q=sl[0];s.M['边竹']=(tex(q['A']/255.,s.OUT),q['sz'],None) if q['tex'] else (None,1,q['col'])
                for g in(-1,1): s.L.append(tube([(cx+g*(q['hi'][0]-cx-.012),sc['lo'][1]-.03,q['m'][2]),(cx+g*(q['hi'][0]-cx-.012),max(x['hi'][1] for x in sl)+.05,q['m'][2])],.019,'边竹',False,7))
            zb=sc['lo'][2];y=sc['m'][1];h=max(.055,min(.075,sc['d'][2]));leaf='@林' in name
            s.fab('座',s.pt[0],c0,.62);s.pipe('座边',c0);O=None
            if leaf: t=np.arange(28)*2*pi/28;O=np.c_[np.cos(t)*w/2,np.sin(t)*d/2]
            s.L+=[p.at((cx,y,zb)) for p in cushion(w,d,h,'座','座边',O=O,crown=.030,r=.07,bulge=.014,n=4,e=3,wallk=2)];s.back(cx,zb+h+.02,min(.37,w-.03) if not leaf else .37,bc,sc['d'][0]/2+.06,leaf)
        return save(f'{OUT}/{name}.glb',name,*s.done()),LO,HI
    # 地垫、坐垫、叠着的垫子、枕头
    W=[];rugs=[]
    for c in s.C:
        d=c['d']
        if c['cloth'] and c['box'] and d[2]<.03 and max(d[:2])>1.0: rugs.append(c);continue
        if (not soft(c) and c['n']!=104 and not('坐垫堆' in k and '林' in name and c['n']==320)) or d[2]<.035 and not c['box'] or d[2]>.26: continue
        o=obb(c)[1] if c['box'] else d
        if not(.25<o[:2].max()<1.0 and o[:2].min()>.18 and o[2]<.20 and o[:2].min()/o[:2].max()>.42): continue
        if c['box'] or ('坐垫堆' in k and c['n']==320) or (c['n'] in(72,80,88,90,96,104,140,144,160,168,180,200,224,240,256,288,320,324,364) and abs(d[0]-d[1])<.07 and not(s.reg=='笠' and c['n']==364)): W.append(c)

    ring=[]
    for c in W:
        if c['n']==104:
            for q in s.C:
                if q['n']==800 and np.hypot(*(q['m']-c['m'])[:2])<.02 and abs(q['lo'][2]-c['lo'][2])<.06: ring.append(q);c['col']=q['col'] if c['tex'] else c['col'];c['hi'][:2]=q['hi'][:2]-.012;c['lo'][:2]=q['lo'][:2]+.012;c['d']=c['hi']-c['lo']
    X=[]
    for c in sorted(W,key=lambda c:c['lo'][2]):     # 上下两半的合成一个
        p=[q for q in X if q['n']==96==c['n'] and q['col']==c['col'] and abs(q['hi'][2]-c['lo'][2])<.02 and np.hypot(*(q['m']-c['m'])[:2])<.03 and q['d'][2]<.09]
        if p: ring.append(c);p[0]['hi']=np.maximum(p[0]['hi'],c['hi']);p[0]['d']=p[0]['hi']-p[0]['lo'];p[0]['m']=(p[0]['hi']+p[0]['lo'])/2
        else: X.append(c)
    W=X;s.drop(ring)
    # 上面又叠一层薄的、扣子：去掉
    up=[c for c in W if any(o is not c and inn(c,o) and c['d'][0]<o['d'][0]-.04 and abs(c['lo'][2]-o['hi'][2])<.02 for o in W)];W=[c for c in W if not any(c is u for u in up)]
    bt=[c for c in s.C if not any(c is w for w in W) and max(c['d'][:2])<.16 and any(inn(c,o,-.08) and abs(c['lo'][2]-o['hi'][2])<.04 and np.hypot(*(c['m']-o['m'])[:2])<.05 for o in W) and (not c['tex'] or c['cloth']) and c['n'] in(8,12,20,24,32,48,64,80,96,112,120,140,144,160,168,200,224)];s.drop(W+rugs+up+bt)
    for r in rugs[:1]: s.rug(r)
    for c in rugs[1:]: s.C.append(c)
    stack='堆' in k or '叠' in k;W.sort(key=lambda c:(round(c['lo'][2],1),c['lo'][0]))
    pil=k in('吊床','帆布吊铺','大砖炉','厚羊皮和靠垫') or '大砖炉' in k or '吊床' in k
    for i,c in enumerate(W):
        if k.startswith('一叠') and c['box'] and c['hi'][2]<.5: c['hi'][2]+=.026;c['d']=c['hi']-c['lo']
        ce,o,R=obb(c) if c['box'] else (c['m'],c['d'],np.eye(3));c0=col(c)
        if pil or (k.startswith('一叠') and not c['box']):
            n_=f'枕{i}';s.fab(n_,s.pt[0] if s.pt[0]!='毛衣' else '菱',c0,.6);s.pipe(n_+'边',c0);w,d=max(o[0],o[1]),min(o[0],o[1]);R2=R@rot('z',90).T if o[1]>o[0] else R;h=min(.15,max(.11,o[2]*1.25));s.L+=[p.at(tuple(ce-R[:,2]*(o[2]/2-.004+(.030 if k.startswith('一叠') else 0))),R2) for p in lump(w*1.04,max(d,.26),h,n_,n_+'边',seed=i,dent=.012)];continue
        top=not any(q is not c and abs(q['lo'][2]-c['hi'][2])<.035 and np.hypot(*(q['m']-c['m'])[:2])<.25 for q in W);rz=np.degrees(np.arctan2(R[1,0],R[0,0]))
        s.floor(c['m'][0],c['m'][1],(.023 if s.reg=='樱' else c['lo'][2]) if c['lo'][2]>.015 or rugs==[] else .012,o[0],o[1],(o[2] if not k.startswith('一叠') else c['d'][2]),c0,not c['box'],rz+(0 if stack or rugs==[] else (3,-4,2,-3)[i%4]),tuft=top and o[2]>.045,lay=stack and not top,kind=s.pt[i%2] if not stack else None,f=.62 if o[:2].max()<.7 else 1.)
    if not W and not rugs and k not in('被炉','厚棉被矮桌','棉被火桌'): return None,LO,HI
    return save(f'{OUT}/{name}.glb',name,*s.done()),LO,HI
if __name__=='__main__':
    OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True);OLD=os.environ.get('OLD','.').rstrip('/')+'/';Y.OUT=OUT
    for n in sys.argv[2:]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        try:
            r,A,B=main(n)
            if r is None: print('没东西可换',n,flush=True);continue
            t,lo,hi=r;print(f'{n} {t} 左右 {lo[0]:.2f} {hi[0]:.2f}（{A[0]:.2f} {B[0]:.2f}）前后 {lo[1]:.2f} {hi[1]:.2f}（{A[1]:.2f} {B[1]:.2f}）高 {hi[2]:.2f}（{B[2]:.2f}）底 {lo[2]:.3f}（{A[2]:.3f}）',flush=True)
        except Exception as e: print('坏了',n,repr(e)[:160],[q for q in traceback.format_exc().split('\n') if '全部垫' in q or '软' in q][-1][:140],flush=True)
