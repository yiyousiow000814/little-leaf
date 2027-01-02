import json,math,pickle,numpy as np
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
W=pickle.load(open('/tmp/bt/w369.pkl','rb'));BL=W['blds'];T=STRtree([b['g'] for b in BL])
HH={x[0]:x[1] for x in json.load(open('/tmp/x/hh368s.json'))['房子']}
import os
D=pickle.load(open('/tmp/cw/D369.pkl','rb'));L=[(LineString(P[:,:2]),np.asarray(s),Z,P) for P,s,Z in D.values()]
lift={i:c for i,b,c in json.load(open('/tmp/h/lift369.json'))}
YC=((11442,3684),(6972,1262))
for f in('368','369'):
    p=f'/tmp/h/ground{f}.json'
    if not os.path.exists(p+'.0'): open(p+'.0','w').write(open(p).read())
    G=json.load(open(p+'.0'));o=[];n=[0,0,0]
    for r,c,a,b in G:
        q=Point(c*6+3,r*6+3);A,B=a/50-200,b/50-200
        near=min(math.dist((q.x,q.y),y) for y in YC)<48
        if f=='369' and not near and B<A:
            l,s,Z,P=min(L,key=lambda l:l[0].distance(q));t=l.project(q);z=float(np.interp(t,s,Z))
            m=max(B,min(A,z-.05))
            if m-B>.02: n[0]+=1;B=m
        for i in T.query(q.buffer(1.5)):
            if BL[i]['g'].distance(q)>1.5 or near: continue
            if f=='369' and int(i) in lift and int(i)!=2021: B=lift[int(i)]-.05;n[1]+=1
            elif int(i) in HH and abs(B-HH[int(i)])>abs(A-HH[int(i)])+.3: B=A;n[2]+=1
        b=int(round((B+200)*50))
        if b!=a: o.append([r,c,a,b])
    if f=='369':
        done={(r,c) for r,c,*_ in o};H=None
    json.dump(o,open(p,'w'));print(f,len(G),'->',len(o),'kept up / to floor / kept under house',n)
