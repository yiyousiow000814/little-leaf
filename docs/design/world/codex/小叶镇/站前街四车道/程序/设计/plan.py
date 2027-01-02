# plan.py 段 s0 s1 v0 v1 旧网格.json  俯视看三角（新的有色，旧的灰红边），西在上... 左=大 s
import sys,json,numpy as np
from PIL import Image,ImageDraw
ns={};exec(open('/tmp/x/base.py').read(),ns);sv=ns['sv']
W,a,b,c,d=sys.argv[1],*map(float,sys.argv[2:6]);K=min(1500/(b-a),1000/(d-c))
p0=np.array(ns['at']((a+b)/2,(c+d)/2));R=np.hypot(b-a,d-c)/2+1;L=[]
def add(v,col,new):
  v=np.array(v,float).reshape(-1,3,3);v=v[np.hypot(*(v[:,:,[0,2]].mean(1)-p0).T)<R]
  for t in v:
    q=[sv(p) for p in t[:,[0,2]]]
    L.append((t[:,1].mean()+(0 if new else -.0),[((b-x[0])*K,(d-x[1])*K) for x in q],col,new))
if len(sys.argv)>6:
  for o in json.load(open(sys.argv[6]))['m']:add(o['v'],'#cfcfcf',0)
for w in W:
  for p in json.load(open(f'/tmp/g/v/geo_{w}.json'))['parts']:add(p['v'],p['c'],1)
L=[l for l in L if l[0]<float(sys.argv[7] if len(sys.argv)>7 else 1e9)]
I=Image.new('RGB',(int((b-a)*K),int((d-c)*K)),'#5a8f3a');D=ImageDraw.Draw(I)
for h,q,co,n in sorted(L,key=lambda l:l[0]):D.polygon(q,fill=co,outline='#333' if n else '#e07070')
for s in range(int(a)+1,int(b)+1):D.text(((b-s)*K,2),str(s),fill='red')
for v in range(int(c)+1,int(d)+1):D.text((2,(d-v)*K),str(v),fill='red')
I.save('z.png');print(len(L),I.size)
