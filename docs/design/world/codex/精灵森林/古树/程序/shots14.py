import json,numpy as np,sys
d=json.load(open('/tmp/w14/位置.json'));C=np.array(d['中心']);W=d['走法'];H=d['屋'];v={};G=d['叶门']
def gv(n,g,back=9,up=1.7):
    p=np.array(g[:3]);t=np.array([np.cos(g[3]),np.sin(g[3])]);best=None
    Y=min(W,key=lambda y:np.linalg.norm(np.array(y['中线'])[:,1:]-p,axis=1).min());m=np.array(Y['中线']);j=np.linalg.norm(m[:,1:]-p,axis=1).argmin();u=m[:,0];k=np.abs(u-(u[j]-back)).argmin() if u[j]>back else np.abs(u-(u[j]+back)).argmin();e=m[k,1:]
    v[n]=[[e[0],e[2]+up,e[1]],[p[0],p[2]+1.2,p[1]]]
L=[g for g in G if g[6]=='叶'];T=[g for g in G if g[6]=='藤'];br=[y for y in W if y['名']=='枝路B'][0];m=np.array(br['中线'])[:,1:]
Lb=sorted(L,key=lambda g:np.linalg.norm(m-np.array(g[:3]),axis=1).min());gv('LMorn',Lb[len(Lb)//4] if 0 else Lb[1]);gv('VMorn',T[2])
cr=[h for h in H if h.get('树冠里')];P=np.array([h['地板中心'] for h in cr]);n=[(np.linalg.norm(P-p,axis=1)<75).sum() for p in P];i=int(np.argmax(n));p=P[np.linalg.norm(P-P[i],axis=1)<75].mean(0);m=min([np.array(y['中线'])[:,1:] for y in W if y['名'][:2]=='枝路'],key=lambda m:np.linalg.norm(m-p,axis=1).min());j=np.linalg.norm(m-p,axis=1).argmin();t=m[min(j+5,len(m)-1)]-m[j-5];t/=np.linalg.norm(t);e=p-t*70+np.array([-t[1],t[0],0])*45;v['KMorn']=[[e[0],p[2]-2,e[1]],[p[0],p[2]+3,p[1]]];print(max(n),(p-C).round())
def cam(n,h,off,up,side):
    p=np.array(h['地板中心']);a=h['门朝'];o=np.array([np.cos(a),np.sin(a)]);t=np.array([-o[1],o[0]]);e=p[:2]+o*off+t*side;v[n]=[[e[0],p[2]+up,e[1]],[p[0],p[2]+3,p[1]]]
q=[h for h in cr if h['凹处']=='枝背上'];cam('PMorn',q[len(q)//2],24,8,12);q2=[h for h in cr if h['凹处']=='枝下面'];cam('QMorn',q2[2],38,4,16);cam('RMorn',next(h for h in H if h['名字']=='木作屋'),50,14,18)
x=np.array([np.cos(np.radians(0))]);v['FootMorn']=[[3428.47,201.95,4335.53],[2985,299.16,3870]]

A=json.load(open('/tmp/w14/views_all.json'));v.update({k:A[k] for k in('FootMorn','PoolMorn','BackMorn','SideMorn','StepMorn') if k in A})
# 瀑布后面的路:站在路上往水看
P0=np.array(d['瀑布']['洞口中心']);best=None
for Y in W:
    m=np.array(Y['中线'])[:,1:];q=np.linalg.norm(m[:,:2]-P0[:2],axis=1);h=P0[2]-m[:,2];k=np.flatnonzero((h>20)&(h<60)&(q<32))
    if len(k) and (best is None or q[k].min()<best[0]):best=(q[k].min(),m,int(k[np.argmin(q[k])]),Y['名'])
if best:
    _,m,j,nm=best;a=max(j-12,0) if j>12 else min(j+12,len(m)-1);r=m[a,:2]-C[:2];r/=np.hypot(*r);e=m[a,:2]+r*.6;t=m[j,:2]+r*7;v['HideMorn']=[[e[0],m[a,2]+2.2,e[1]],[t[0],m[j,2]+3,t[1]]];r=P0[:2]-C[:2];r/=np.hypot(*r);tt=np.array([-r[1],r[0]]);e=P0[:2]+r*62-tt*52;v['FallMorn']=[[e[0],P0[2]-22,e[1]],[P0[0],P0[2]-28,P0[1]]];print('瀑布后面的路',nm,m[j]-C)
R=sorted(d['根下的路'],key=lambda p:abs(len(p['中线'])-40))[0]['中线'];p=np.array(R);t=p[0]-p[6];t/=np.linalg.norm(t);e=p[0]+t*17;v['TunMorn']=[[e[0]+t[1]*4,p[0][2]+3.2,e[1]-t[0]*4],[p[4][0],p[4][2]+4.5,p[4][1]]]

nh=[h for h in H if h['在']=='大枝' and h['凹处']=='枝下面' and not h.get('树冠里')] or [h for h in H if h['凹处']=='枝下面'];nh.sort(key=lambda h:np.hypot(*(np.array(h['地板中心'])-C)[:2]));print('吊着',len(nh))
for n_,h in zip(('HaMorn','HbMorn','HcMorn'),(nh[0],nh[len(nh)//3],nh[2*len(nh)//3])):cam(n_,h,46,-6,22)
k=sys.argv[1].split(',');json.dump({a:v[a] for a in k},open('/tmp/rig10/town/sylvan/views.json','w'))
