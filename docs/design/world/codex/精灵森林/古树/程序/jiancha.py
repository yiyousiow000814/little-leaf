"""独立检查:只读 位置.json。每段路的坡和台阶、每间屋的洞口、从地面走到每一间门前。"""
import json,sys,numpy as np
from collections import Counter,deque
from scipy.spatial import cKDTree
D=sys.argv[1] if len(sys.argv)>1 else '/mnt/project-files/story/精灵古树_树形/定稿/';d=json.load(open(D+'位置.json'));W=d['走法'];H=d['屋'];bad=Counter();ex={}
def b(k,v):bad[k]+=1;ex.setdefault(k,[]).append(v)
PT=[];ID=[];FL=[]
for i,Y in enumerate(W):
    m=np.array(Y['中线']);ue=m[-1,0];p=0;last=None
    _m=np.array(Y['中线']);_e=max(abs(Y['段'][0][2]-_m[0,3]),abs(Y['段'][-1][3]-_m[-1,3]))
    if _e>.05:b('段的高度和中线不一样',(Y['名'],round(_e,2)))
    for a,c,z0,z1,n in Y['段']:
        L=c-a;R=abs(z1-z0)
        if last is not None and abs(z0-last)>.02:b('段和段高度对不上',(Y['名'],round(z0-last,2)))
        last=z1
        if n:
            if R/n>.172:b('台阶太高',(Y['名'],Y['类'],round(R/n,3)))
            if L/n<.285:b('踏面太浅',(Y['名'],Y['类'],round(L/n,3)))
            if n>12:b('一段超过12级',(Y['名'],n))
        elif L>.05 and R/L>.082:b('斜坡太陡',(Y['名'],Y['类'],round(R/L,3),round(L,1)))
    S=Y['段']
    for s0,s1,s2 in zip(S[:-2],S[1:-1],S[2:]):
        if s0[4] and s2[4] and not s1[4] and s1[1]-s1[0]<1.15:b('平台短于1.2米',(Y['名'],Y['类'],round(s1[1]-s1[0],2)))
    for s0,s1 in zip(S[:-1],S[1:]):
        if s0[4] and s1[4]:b('两段台阶中间没平台',(Y['名'],Y['类']))
    if Y['宽']<1.4 and Y['类']!='门前':b('太窄',(Y['名'],Y['类'],Y['宽']))
    u=np.arange(0,ue+.4,.5).clip(0,ue);Q=np.column_stack([np.interp(u,m[:,0],m[:,k]) for k in(1,2,3)]);PT.append(Q);ID.append(np.full(len(Q),i))
MAIN=len(PT);SID=[]
for i,Y in enumerate(W):
    if '外边' in Y:
        m=np.array(Y['中线']);o=np.array(Y['外边']);Q=PT[i];k=cKDTree(m[:,1:3]).query(Q[:,:2])[1]
        for t in np.linspace(0,1,8)[1:]:R=Q+(np.column_stack([o[k,0],o[k,1]])-m[k,1:3])[:,[0,1,1]]*[1,1,0]*t;PT.append(R);ID.append(np.full(len(R),i));SID.append((i,len(PT)-1))
P=np.concatenate(PT);I=np.concatenate(ID);K=cKDTree(P[:,:2]);wd=np.array([Y.get('外宽',Y['宽']) for Y in W])
# 相邻:平面上碰到,高度差不超过一级
adj=[[] for _ in P];off=np.r_[0,np.cumsum([len(q) for q in PT])]
for i,j in SID:
    for k in range(len(PT[i])):adj[off[i]+k].append(off[j]+k);adj[off[j]+k].append(off[i]+k)
for a,c in zip(off[:-1],off[1:]):
    for k in range(a,c-1):adj[k].append(k+1);adj[k+1].append(k)
for a,c in K.query_pairs(8.):
    if I[a]!=I[c] and abs(P[a,2]-P[c,2])<.26 and np.hypot(*(P[a,:2]-P[c,:2]))<(wd[I[a]]+wd[I[c]])/2+.5:adj[a].append(c);adj[c].append(a)
start=[off[i+1]-1 for i,Y in enumerate(W) if Y['类']=='树根']+[off[i+1]-1 for i,Y in enumerate(W) if Y['类']=='门阶'];seen=np.zeros(len(P),bool);q=deque(start);seen[start]=True
while q:
    a=q.popleft()
    for c in adj[a]:
        if not seen[c]:seen[c]=True;q.append(c)
for i,Y in enumerate(W):
    s=seen[off[i]:off[i+1]].mean()
    if s<.5:b('走不到的路',(Y['名'],Y['类'],round(Y['中线'][-1][0]),(np.array(Y['中线'][0][1:])-d['中心']).round().tolist()))
KS=cKDTree(P[seen][:,:2]);PS=P[seen];wS=wd[I[seen]]
for h in H:
    e=np.array(h['门前的点']);j=KS.query_ball_point(e[:2],6.5);ok=[k for k in j if abs(PS[k,2]-e[2])<.26 and np.hypot(*(PS[k,:2]-e[:2]))<wS[k]/2+2.6]
    if not ok:near=min([(round(float(np.linalg.norm(PS[k]-e)),1)) for k in KS.query_ball_point(e[:2],25)] or [99]);b('走不到的屋',(h['编号'],h['名字'] or h['类'],h['在'],h['群'],'最近',near))
    if abs(e[2]-h['地板海拔'])>.03:b('门前和地板不一样高',(h['编号'],h['在'],round(e[2]-h['地板海拔'],2)))
    if h['在']=='大枝':
        if min(h['最大宽'],h['最大深'])<4.4:b('吊着的太小',h['编号'])
        continue
    B=np.array(h['轮廓']);wat=lambda v:np.ptp([np.interp(v,sorted((B[i,1],B[i+1,1])),(B[i,0],B[i+1,0]) if B[i,1]<=B[i+1,1] else (B[i+1,0],B[i,0])) for i in np.flatnonzero(np.diff(np.sign(B[:,1]-v-1e-4)))] or [0])
    mw=min(wat(v) for v in(.05,.7,1.4,2.1));n=9 if h['类']=='公共' else 6 if h['类']=='店' or h['层数']>1 else 5
    if mw<n-.05:b('洞口窄一点(最窄4米)' if mw>=4 else '洞口太窄',(h['编号'],h['类'],h['层数'],round(mw,1)))
    if h['层数']==2 and (B[:,1].max()<6 or wat(5.)<3):b('两层不够高',(h['编号'],round(B[:,1].max(),1),round(wat(5.),1)))
    dp=h.get('最多往里',99);nd=7.5 if h['类']=='公共' else 6.5 if h['类']=='店' or h['层数']>1 else 5.5
    if dp<4:b('木头太薄',(h['编号'],dp))
    elif dp<nd:b('木头薄一点(写了最多往里)',(h['编号'],h['类'],dp))
print('路',len(W),'条 总长',round(sum(Y['中线'][-1][0] for Y in W)),'米 台阶',sum(s[4] for Y in W for s in Y['段']),'级;屋',len(H),Counter(h['类'] for h in H),'两层',sum(h['层数']==2 for h in H))
for k,v in bad.most_common():print(k,v,ex[k][:14])
c=np.array([h['地板中心'] for h in H]);dd=np.sort(np.linalg.norm(c[:,None]-c[None],axis=2),1)[:,1];print('最近的邻居 最小',dd.min().round(1),'中位',np.median(dd).round(1))
