# ================= 路面上的东西：反光路钉、箭头。弯道由墙上的箭头牌提醒。都照靠左走，没有字和数字
RD=dict(路钉=0,箭头=[])
def decal(Q,F,ob_s,z=.005):          # Q：(沿线, 右边) 的点
    Q=np.array(Q,float);put(f'洞身_{CH(ob_s)+1}','标线',X3(Q[:,0],Q[:,1],np.full(len(Q),z)),F,Q[:,::-1],hexs(C['标线']),up)
bends=[];_s=np.arange(0,LEN,.5);_k=np.abs(np.interp(_s,S_,CURV))>1/(85 if not NAR else 60)
for a,b in zip(_s[:-1],_k[:-1]):
    if b:
        if bends and a-bends[-1][1]<40:bends[-1][1]=float(a)
        else:bends.append([float(a),float(a)])
bends=[b for b in bends if b[1]-b[0]>12]
# ---- 路钉：直路每 18 米，弯道每 9 米（英国标线手册的数），中线和两边边线。两面都有反光片
s=9.
while s<LEN-4:
    T_,N_=frame(s);near=any(a-20<s<b+20 for a,b in bends)
    for x in((0.,) if not NAR else ())+(-LANE-.16,LANE+.16):
        c=X3(np.array([s]),np.array([x]),np.array([.004]))[0];ob=f'洞身_{CH(s)+1}';grp('路钉',c,T_,up,N_);bx(ob,'石',c+up*.012,T_,up,(.060,.013,.065),hexs('#d9d3c4'),.006)
        for q in(-1,1):bx(ob,'反光',c+up*.0135+T_*q*.0585,T_,up,(.003,.009,.052),hexs('#fff6dc'),.001)
        grp();RD['路钉']+=1
    s+=9. if near else 18.
# ---- 直行箭头：进洞 20 米一个，长的洞每 130 米左右再一个。左边的车往 s 大的方向开
def arrow(s,x,d):
    t_=np.arange(max(8,s-14),min(LEN-8,s+14)+.1,1.);c_=np.array([np.abs(np.interp(np.arange(v-5,v+6),S_,CURV)).max() for v in t_]);j=int(np.argmin(c_+np.abs(t_-s)*2e-5))
    if c_[j]>1/90:return          # 弯里不画，直的箭头在弯道上看起来会歪
    s=float(t_[j])
    L=4.5;h=1.7;w=.10;n=8;t=np.linspace(0,L-h,n);Q=[(s+d*(v-L/2),x+q*w) for v in t for q in(-1,1)];F=[f for i in range(n-1) for f in((2*i,2*i+1,2*i+3),(2*i,2*i+3,2*i+2))]
    k=len(Q);Q+=[(s+d*(L/2-h),x-.36),(s+d*(L/2-h),x+.36),(s+d*L/2,x)];F.append((k,k+1,k+2))
    T_,_n=frame(s);N2=at(np.array([s]))[1][0];o_=X3(np.array([s]),np.array([x]),np.zeros(1))[0];t2=np.array([T_[0],T_[2]]);t2/=np.hypot(*t2);A_=np.array(Q,float);W_=o_[[0,2]]+(A_[:,:1]-s)*t2+(A_[:,1:]-x)*N2[:2];a_,b_,_z=sx(W_[:,0]+OX,W_[:,1]+OZ);Q=np.c_[a_,b_]          # 箭头自己是直的，不跟着路弯
    decal(Q,F,s);RD['箭头'].append(dict(离东口=round(s,1),离中线=x,朝=('大' if d>0 else '小')))
xl=1.8 if not NAR else RH/2
if not NAR:
    m=max(1,int(round((LEN-40)/130))) if LEN>=150 else 0
    for v in(np.linspace(20,LEN-20,m+1)[:-1] if m else [LEN*.3]):arrow(float(v),-xl,1);arrow(float(LEN-v),xl,-1)
GEAR['路面']=RD;print('路面',RD['路钉'],len(RD['箭头']),'弯',bends)
