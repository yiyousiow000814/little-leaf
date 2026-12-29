import csv
src=open('/tmp/cw/join369.py').read();exec(src[:src.index("for i in LN:\n    q,l=LN[i]\n    if q['名字'] in('中环','上环')")].replace('w368.pkl','w371.pkl'))
T0=[(14459,3123,548.7),(14449,3082,552.2),(7695,6186,51.3),(7906,6193,48.3),(22882,7003,39.1),(16384,5524,23.9),(13508,7750,94.8),(25494,11611,16.5),(25491,11618,16.7)]
for x,y,z in T0:
    c=[]
    for i in LN:
        q,l=LN[i]
        for e in(0,-1):
            if math.dist(l.P[e,:2],(x,y))<9: c.append((round(abs(z-l.P[e,2]),2),i,e))
    if not c: print('none',x,y);continue
    c=[v for v in c if v[0]>.6] or c;_,i,e=max(c);q,l=LN[i];s0=0 if e==0 else l.n;dz=z-l.P[e,2]
    Z=dense(i);o=Z.copy();T=min(l.n*.95,max(12,abs(dz)/(.03 if '公路' in (q['名字'] or '') else .09) if abs(dz)<5 else 40));Z+=dz*np.clip(1-abs(l.s-s0)/T,0,1);g=lambda Z:max(abs(np.diff(Z))/np.maximum(np.diff(l.s),1));print((x,y),i,q['名字'] or q['种类'],round(l.n),'dz',round(dz,2),'T',round(T),'slope %.2f->%.2f'%(g(l.P[:,2]),g(Z)),q.get('台阶'),[v['位置'] for v in q['分段']])
A=json.load(open('/tmp/h/add363.json'));add={}
for a,k,x,y,z in A: add.setdefault(a,[]).append((x,y))
G0=np.asarray(Image.open(G+'高度图_16位.png')).astype(int);HM=G0/50-200;G1=HM.copy();RR=[]
rows,cols=HM.shape;N2={}
def cells(l,R0):
    b=l.buffer(R0).bounds
    for r in range(max(0,int(b[1]//6)),min(rows,int(b[3]//6)+1)):
        for c in range(max(0,int(b[0]//6)),min(cols,int(b[2]//6)+1)):
            yield r,c,Point(c*6+3,r*6+3)
for i,Z in D.items():
    q,l=LN[i];dz=Z-l.P[:,2];k0=0
    for k in range(len(l.P)):
        x,y=l.P[k,:2]
        if not any(math.dist((x,y),u)<.06 for u in add.get(i,[])):
            if abs(dz[k])>=.05: RR.append([i,k0,round(float(x),1),round(float(y),1),round(float(l.P[k,2]),2),round(float(Z[k]),2)])
            k0+=1
HT=STRtree([b['g'] for b in BD])
# ground under every street follows it where they were metres apart (nearest road rules; not under houses, bridges, tunnels, nor where two roads lie at different heights)
near={}
for i in LN:
    q,l=LN[i];w=q['宽']/2+q['人行道宽'];Z=D.get(i,l.P[:,2])
    for r,c,p in cells(l.l,w+4):
        d=l.l.distance(p)-w
        if d>4: continue
        t=l.l.project(p);z=float(np.interp(t,l.s,Z));g=any(v['起']-7<t<v['止']+7 for v in q['分段'] if v['位置']!='地面')
        near.setdefault((r,c),[]).append((d,z,g,i))
n=0
for (r,c),L in near.items():
    L.sort();d,z,g,i=L[0]
    if any(v[2] for v in L) or d>1.5 or any(abs(v[1]-z)>2 for v in L[1:]): continue
    if abs(HM[r,c]-z)>(1.2 if i in D else 2.2) and not len(HT.query(Point(c*6+3,r*6+3),predicate='within')): G1[r,c]=z-.05;n+=1
print('street cells',n)
def level(poly,z,edge=1.5,slope=.6,out=14,keep=()):
    m=0
    for r,c,p in cells(poly,out):
        d=poly.distance(p)
        if d>out: continue
        if d<=edge: v=z
        else:
            L=near.get((r,c))
            if L and min(L)[0]<1.5: continue
            if len(HT.query(p,predicate='within')): continue
            o=G1[r,c];v=min(max(o,z-(d-edge)*slope),z+(d-edge)*slope*1.6)
        if abs(v-G1[r,c])>.05: G1[r,c]=v;m+=1
    return m
exec(open('/tmp/cw/more372.py').read())
gr=[[int(r),int(c),int(G0[r,c]),int(round((G1[r,c]+200)*50))] for r,c in zip(*np.where(abs(G1-HM)>.05))]
json.dump(RR,open('/tmp/h/road372.json','w'));json.dump(gr,open('/tmp/h/ground372.json','w'));json.dump(lift,open('/tmp/h/lift372.json','w'))
print('points',len(RR),'cells',len(gr),'most',max(abs(b-a) for *_,a,b in gr)/50,'lift',len(lift))
