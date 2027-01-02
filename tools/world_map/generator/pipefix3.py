# cables and water of the old harbour run beside the warehouse 旧港货仓, not under it
import json
F='/tmp/h/site/under.json';U=json.load(open(F));B=(11081,10386.5,11101,10449);n=0
ins=lambda p:B[0]<p[0]<B[2] and B[1]<p[1]<B[3]
from shapely.geometry import LineString,box
b=box(11082,10387,11100,10448)
for e in U['e']:
    d=e[0];x,y=d[0],d[1];o=[(x/10,y/10)]
    for j in range(2,len(d),2): x+=d[j];y+=d[j+1];o.append((x/10,y/10))
    if len(o)<2 or LineString(o).intersection(b).length<2.5: continue
    X=11101.4 if set(e[3])=={'e'} else 11102.2;N=[]
    for i,p in enumerate(o):
        q=(X,p[1]) if ins(p) else p
        if N:
            a=N[-1]
            if LineString([a,q]).intersects(b):
                N+=[(X,10386.4 if min(a[1],q[1])<10387 else a[1])] if a[1]<q[1] else [(X,10448.8 if a[1]>10448 else a[1])]
                if q[1]>10448: N+=[(X,10448.8)]
                elif q[1]<10387: N+=[(X,10386.4)]
        N.append(q)
    M=[N[0]]
    for q in N[1:]:
        if abs(q[0]-M[-1][0])+abs(q[1]-M[-1][1])>.15: M.append(q)
    if len(M)<2: continue
    r=[(round(p[0]*10),round(p[1]*10)) for p in M];D=list(r[0])
    for a,c in zip(r,r[1:]): D+=[c[0]-a[0],c[1]-a[1]]
    e[0]=D;n+=1;print(M,round(LineString(M).intersection(b).length,1))
json.dump(U,open(F,'w'),ensure_ascii=False,separators=(',',':'));print('moved',n)
