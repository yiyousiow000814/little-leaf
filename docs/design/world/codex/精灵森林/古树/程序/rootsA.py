# ==== 树根重新长:沿着屋子和池子中间最宽的空走,根很粗、很长,一路慢慢变细,越远越往土里去
# 号:(方向, 树脚的半径, 长)
MAIN={14:(47,54,760),2:(71,37,560),3:(134,50,640),4:(152,30,470),6:(203,46,690),7:(236,43,600),10:(279,40,540),11:(316,48,680),13:(343,30,430),0:(88,20,360),5:(168,21,520),9:(261,17,300),8:(249,11,240),1:(36,13,330),12:(2,17,300)}
# 岔根:(从哪条, 从多远处分, 偏多少度, 粗是母根的几成, 长)
FORK={20:(14,.34,27,.6,380),21:(14,.55,-24,.7,250),22:(3,.3,-29,.62,330),23:(3,.52,25,.6,220),24:(6,.38,26,.68,340),25:(6,.36,-31,.42,240),26:(7,.46,-24,.6,260),27:(11,.33,-28,.58,330),28:(11,.58,25,.66,210),29:(2,.45,-25,.62,240),30:(10,.42,27,.55,250),31:(13,.5,24,.6,190),32:(4,.5,24,.6,190)}
# 每条根自己的样子:拱(在哪里拱起, 多宽, 离地多高) / 沉(钻进土里再出来) ;起伏大小
ARCH={14:[(.40,.085,17)],11:[(.33,.08,14)],6:[(.5,.075,12)],7:[(.62,.07,8)],3:[(.58,.06,9)],5:[(.35,.08,9)],1:[(.45,.09,7)],27:[(.4,.1,7)],24:[(.45,.1,7)]}
SINK={2:[(.55,.06)],10:[(.52,.07)],4:[(.6,.07)],13:[(.55,.07)],20:[(.55,.08)],14:[(.68,.05)],6:[(.75,.05)],0:[(.6,.08)],9:[(.62,.08)]}
UP={14:.16,2:.3,3:.1,4:.26,6:.2,7:.08,10:.24,11:.22,13:.14}
def shape(i,x,r,base):
    z=base.copy()
    for c,w,hh in ARCH.get(i,[]):b=np.exp(-((x-c)/w)**2);z=z*(1-b)+(r+hh)*b
    for c,w in SINK.get(i,[]):w=max(w,17./len(x));b=np.exp(-((x-c)/w)**2);z=z*(1-b)-1.12*r*b
    return z
_H=5.;_ax=np.arange(-1000,1001,_H);_X,_Y=np.meshgrid(_ax,_ax,indexing='ij');_Q=np.column_stack([_X.ravel(),_Y.ravel()]);_R,_A=pf(_Q);_D0=np.minimum(cKDTree(HP).query(_Q)[0]-7.5,sh.distance(sh.points(_Q),POOL)-3)
def _dir(a):b=np.radians(a);return np.array([np.cos(b)*S[0]+np.sin(b)*T[0],np.cos(b)*S[1]+np.sin(b)*T[1]])
_nb=[(i,j) for i in(-2,-1,0,1,2) for j in(-2,-1,0,1,2) if (i or j) and not(abs(i)==2 and abs(j)==2) and not(i%2==0 and j%2==0)]
def plan(p0,a_,r0,ln,wid,others):
    # 从 p0 往方向 a_ 走 ln 米,挑宽的地方走
    d=_D0.copy()
    for q,r in others:d=np.minimum(d,cKDTree(q).query(_Q)[0]-r-5)
    e=_Q-p0;f=e@_dir(a_);l=np.hypot(*e.T);m=(f>-12)&(l<ln*1.08)&(np.abs(e@_dir(a_+90))<25+l*np.sin(np.radians(wid)))&(d>3);x=np.clip(l/ln,0,1);need=r0*(1-x)**.8+4
    c=np.where(m,1+3*np.clip(need/np.maximum(d,1)-.8,0,6)**1.5,np.nan);idx=np.full(len(_Q),-1);k=np.flatnonzero(m);idx[k]=np.arange(len(k));n=len(_ax);r_=[];c_=[];v_=[]
    for i,j in _nb:
        ii,jj=k//n+i,k%n+j;g_=(ii>=0)&(ii<n)&(jj>=0)&(jj<n);t=idx[(ii*n+jj)[g_]];s=idx[k[g_]];h=t>=0;r_.append(s[h]);c_.append(t[h]);v_.append(np.hypot(i,j)*_H*(c[k[s[h]]]+c[k[t[h]]])/2)
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    G=coo_matrix((np.concatenate(v_),(np.concatenate(r_),np.concatenate(c_))),shape=(len(k),)*2).tocsr();s0=int(np.argmin(l[k]));ds,pr=dijkstra(G,indices=s0,return_predecessors=True);z=np.flatnonzero((l[k]>ln*.97)&np.isfinite(ds))
    if not len(z):z=np.array([np.argmax(np.where(np.isfinite(ds),l[k],-1))])
    t=int(z[np.argmin(ds[z]+.6*np.abs(_Q[k[z]]-p0)@np.abs(_dir(a_+90)))]);P=[]
    while t>=0:P.append(_Q[k[t]]);t=int(pr[t])
    P=np.array(P[::-1]);P[0]=p0;u=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];uu=np.arange(0,u[-1],3.);P=np.column_stack([np.interp(uu,u,P[:,j]) for j in(0,1)]);P=smooth(P,14.);u=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    cl=np.minimum(cKDTree(HP).query(P)[0]-7.5,sh.distance(sh.points(P),POOL)-3);x=u/u[-1];r=r0*(1-x)**.8*(1+.07*np.sin(u/37+a_))+1.2;r=np.minimum(r,np.maximum(cl,3.));r=np.minimum(gaussian_filter1d(r,7,mode='nearest'),np.maximum(cl,3.));return P,gaussian_filter1d(r,3,mode='nearest'),x
ROOT={};_oth=[]
for i,(a_,r0,ln) in MAIN.items():
    P,r,x=plan(_dir(a_)*150.,a_,r0,ln,15,_oth if r0>25 else []);u=x*ln;r=r*(1+.09*np.sin(u/(23+i%5*4)+i)+.06*np.sin(u/11+2*i));zz=shape(i,x,r,r*(.5-1.65*x**1.5)+UP.get(i,.2)*r*np.sin(u/(33+i%4*9)+i*1.7)*np.sin(pi*x));ROOT[i]=(np.column_stack([P,ground(P)+zz]),r,zz);_oth+=[(P[::4][k:k+1],r[::4][k]) for k in range(0,len(P[::4]),6)];print('大根',i,'长',round(ln),'到树心',round(float(np.hypot(*P[-1]))),'粗',r[[0,len(r)//5,2*len(r)//5,3*len(r)//5,4*len(r)//5]].round(),flush=True)
PAR={};SIDE=[]
