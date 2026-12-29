exec(open('/tmp/cw/bridges.py').read())
import pickle
from shapely.geometry import shape
W=pickle.load(open('/tmp/bt/w368.pkl','rb'));BD=W['blds']
ID={id(q):i for i,q in enumerate(RH)};LN={ID[id(q)]:(q,l) for q,l in RD};K=list(LN);TT=STRtree([LN[k][1].l for k in K]);D={}
def dense(i):
    if i not in D: D[i]=LN[i][1].P[:,2].astype(float).copy()
    return D[i]
for i in LN:
    q,l=LN[i]
    if q['名字'] in('中环','上环') and l.P[:,0].min()>13900: print(i,q['名字'],round(l.n),[round(float(v),1) for v in l.P[0]],[round(float(v),1) for v in l.P[-1]])
def line(i,s0,s1,z1):      # even slope from s0 to s1, ending at z1
    q,l=LN[i];Z=dense(i);k=(l.s>=s0-.5)&(l.s<=s1+.5);z0=float(np.interp(s0,l.s,l.P[:,2]));Z[k]=np.interp(l.s[k],[s0,s1],[z0,z1]);print('line',i,q['名字'],round(z0,1),z1,round((z0-z1)/(s1-s0)*100,1),'% ; ends',round(float(l.n),1))
for i in LN:
    q,l=LN[i]
    if q['名字']=='中环' and 1310<l.n<1320: line(i,1203,l.n,float(l.P[0,2]))
    if q['名字']=='上环' and 770<l.n<780: line(i,684,l.n,580.6)
# every other end that does not meet the road it touches
bad=[]
for i in LN:
    q,l=LN[i]
    if q['名字'] in('中环','上环','下坡道') and l.P[:,0].min()>9000 and q['名字']!='下坡道': pass
    for e,s0 in((0,0.),(-1,l.n)):
        p=Point(l.P[e,:2]);best=None
        for k in TT.query(p.buffer(14)):
            j=K[k]
            if j==i: continue
            r,m=LN[j];d=m.l.distance(p)-r['宽']/2
            if d>1.0: continue
            z=float(np.interp(m.l.project(p),m.s,dense(j) if j in D else m.P[:,2]));dz=z-float((D[i] if i in D else l.P[:,2])[e])
            if best is None or abs(dz)<abs(best[0]): best=(dz,j,d)
        if best and .45<abs(best[0])<3.6: bad.append((i,e,s0,best))
print('ends that miss',len(bad))
brs=lambda q:[g for g in q['分段'] if g['位置']!='地面']
done=0
for i,e,s0,(dz,j,d) in bad:
    q,l=LN[i];r=LN[j][0];x,y=l.P[e,:2]
    onb=any(g['起']-2<=s0<=g['止']+2 for g in brs(q));sm=LN[j][1].l.project(Point(x,y));onr=any(g['起']-2<=sm<=g['止']+2 for g in brs(r));st=q.get('台阶')
    act='bridge' if onb or onr else ''
    if not act:
        T=max(8,min(l.n*.95,abs(dz)/.08));Z=dense(i);o=Z.copy();Z+=dz*np.clip(1-abs(l.s-s0)/T,0,1)
        g0=max(abs(np.diff(l.P[:,2])/np.maximum(np.diff(l.s),1)));g1=max(abs(np.diff(Z)/np.maximum(np.diff(l.s),1)));done+=1;act='%d->%d%%'%(g0*100,g1*100)
        if g1>(max(.24,g0+.03) if not st else .56) and q['种类'] not in('steps',): D[i]=o;act+=' UNDONE';done-=1
    print(i,q['名字'] or q['种类'],'end' if e else 'start',(round(float(x)),round(float(y))),'to',j,r['名字'] or r['种类'],round(dz,2),act,'steps' if st else '')
print('done',done)
# points, ground, floors
A=json.load(open('/tmp/h/add363.json'));add={}
for a,k,x,y,z in A: add.setdefault(a,[]).append((x,y))
G0=np.asarray(Image.open(G+'高度图_16位.png')).astype(int);G1=HM.copy();best=np.full(HM.shape,1e9);R=[];lift=[];HH={r[0]:r for r in json.load(open(G+'房子高度.json'))['房子']};CH=[]
for i,Z in D.items():
    q,l=LN[i];dz=Z-l.P[:,2]
    if abs(dz).max()<.05: continue
    k0=0
    for k in range(len(l.P)):
        x,y=l.P[k,:2]
        if not any(math.dist((x,y),u)<.06 for u in add.get(i,[])):
            if abs(dz[k])>=.05: R.append([i,k0,round(float(x),1),round(float(y),1),round(float(l.P[k,2]),2),round(float(Z[k]),2)])
            k0+=1
    CH.append(i);w=q['宽']/2+q['人行道宽'];ch=[k for k in range(len(l.s)) if abs(dz[k])>.05];a,b=l.s[max(0,ch[0]-1)],l.s[min(len(l.s)-1,ch[-1]+1)]
    for t in np.arange(a,b+.1,2.):
        if any(g['起']-1<t<g['止']+1 for g in brs(q)): continue
        x,y,_,h=l.at(t);z=float(np.interp(t,l.s,Z));zo=float(np.interp(t,l.s,l.P[:,2]))
        if abs(z-zo)<.05: continue
        R0=w+3+abs(z-zo)*2+4
        for r in range(max(0,int((y-R0)//6)),min(HM.shape[0],int((y+R0)//6)+1)):
            for c in range(max(0,int((x-R0)//6)),min(HM.shape[1],int((x+R0)//6)+1)):
                d=math.hypot(c*6+3-x,r*6+3-y)
                if d<best[r,c] and d<R0:
                    best[r,c]=d;f=np.clip(1-(d-w-9)/9,0,1);G1[r,c]=HM[r,c]+(z-zo)*f      # the ground beside the street goes with it and fades out behind the houses
    # houses whose door faces this street
    for h,B in enumerate(BD):
        if not B.get('door') or B['g'].distance(Point(l.at((a+b)/2)[:2]))>(b-a)/2+30: continue
        p=Point(float(B['door'][0]),float(B['door'][1]))
        if l.l.distance(p)>w+14: continue
        nr=min(K,key=lambda k:LN[k][1].l.distance(p)-LN[k][0]['宽']/2) if False else min((K[k] for k in TT.query(p.buffer(25))),key=lambda k:LN[k][1].l.distance(p)-LN[k][0]['宽']/2)
        if nr!=i: continue
        v=float(np.interp(l.l.project(p),l.s,dz))
        if abs(v)>.3 and h in HH: lift.append([h,HH[h][1],round(HH[h][1]+v,2)])
lift.append([2021,9.1,9.5]);print('floors',lift)
# level yards of the two car workshops
YD=json.load(open('/tmp/h/yard369.json'))
for n,Y in YD.items():
    P=shape(Y['yard'])
    for r in range(int(P.bounds[1]//6)-4,int(P.bounds[3]//6)+5):
        for c in range(int(P.bounds[0]//6)-4,int(P.bounds[2]//6)+5):
            p=Point(c*6+3,r*6+3);d=P.distance(p)
            if d>18: continue
            o=G1[r,c]
            if d<2: G1[r,c]=Y['z']
            else:
                rd=min((LN[K[k]] for k in TT.query(p.buffer(12))),key=lambda q:q[1].l.distance(p),default=None)
                if rd and rd[1].l.distance(p)<rd[0]['宽']/2+rd[0]['人行道宽']+2: continue
                G1[r,c]=min(max(o,Y['z']-(d-1)*.6),Y['z']+(d-1)*.6)
gr=[[int(r),int(c),int(G0[r,c]),int(round((G1[r,c]+200)*50))] for r,c in zip(*np.where(abs(G1-HM)>.03))]
json.dump(R,open('/tmp/h/road369.json','w'));json.dump(gr,open('/tmp/h/ground369.json','w'));json.dump(lift,open('/tmp/h/lift369.json','w'))
print('points',len(R),'cells',len(gr),'most',max(abs(b-a) for *_,a,b in gr)/50,'roads',CH)
import pickle;pickle.dump({i:(LN[i][1].P,LN[i][1].s,D[i]) for i in CH},open('/tmp/cw/D369.pkl','wb'))
