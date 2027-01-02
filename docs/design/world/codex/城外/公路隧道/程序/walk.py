"""人和卡车走一遍的路线 → gd/路线.json"""
from cams import P,yaw
from lay import *
C=[]
for n,x,w,h,r in[c for c in(('走道右',(RH+W)/2+(0 if NAR else .15),.7,1.75,0),('走道左',-(RH+W)/2-(0 if NAR else .15),.7,1.75,0),('车道右_卡车',1.8,2.5,4.,0),('车道左_卡车',-1.8,2.5,4.,0),('路肩_卡车',RH-1.5,2.5,4.,0)) if not(NAR and c[0][:2]=='路肩')]:
    a,b=(-2.,LEN+2.) if w<1 else (-6,LEN+6);p=[]
    for s in np.arange(a,b,.25):
        q=P(s,x,(HK if w<1 else 0)+.0);_,_,t=at(float(s));p.append([*q,float(math.atan2(t[0],t[1]))])
    C.append(dict(n=n,w=w,h=h,p=p))
json.dump(C,open(ROOT+'gd/路线.json','w'),ensure_ascii=False)
