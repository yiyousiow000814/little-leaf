import json,math,numpy as np
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
P=json.load(open('/mnt/project-files/story/精灵古树_树形/第十四次_定稿/位置.json'));hm=np.asarray(Image.open('/tmp/h/gamedata/高度图_16位.png'))
rt=[];top=[]
for n,v in P['大树根'].items():
    L=v['中线']
    if n=='A' or len(L)<4: continue
    g=[hm[int(q[1]//6),int(q[0]//6)]/50-200 for q in L];o=[]
    for q,z in zip(L,g):
        d=z-q[2];w=2*q[3] if d<=0 else 2*math.sqrt(max(0,q[3]**2-d*d));o.append((round(q[0],1),round(q[1],1),round(w,1),q[2]-z))
    # from outside in: stop once the strand stands high over the ground beside the trunk
    if math.dist(o[0][:2],(2970,3870))<math.dist(o[-1][:2],(2970,3870)): o=o[::-1]
    s=[]
    for q in o:
        s.append(q[:3])
        if math.dist(q[:2],(2970,3870))<70: break
    e=s[-1];d=math.dist(e[:2],(2970,3870))
    if 85<d<215 and o[len(s)-1][3]>20:                      # the strand turns up into the trunk: seen from above it runs on into it
        a0=math.atan2(e[1]-3870,e[0]-2970)
        for t in np.linspace(d,70,max(2,int((d-70)/18)))[1:]: s.append((round(2970+math.cos(a0)*t,1),round(3870+math.sin(a0)*t,1),e[2]))
    k=[q for q in s if q[2]>.3];print(n,len(L),len(k),'from',round(math.dist(k[0][:2],(2970,3870))) if k else None,'to',round(math.dist(k[-1][:2],(2970,3870))) if k else None,'widest',max(q[2] for q in k) if k else 0)
    if len(k)>2: rt.append((max(o[i][3] for i in range(min(len(k),len(o)))),[list(q) for q in k][::-1]))
rt=[r for _,r in sorted(rt,key=lambda t:t[0])]
tu=[[[round(x,1),round(y,1)] for x,y,_ in q['中线'][::4]+[q['中线'][-1]]] for q in P['根下的路']]
h=json.load(open('/tmp/cx/hit14.json'))
json.dump(dict(rt=rt,tu=tu,hit=[q[:3] for q in h['hit']]),open('/tmp/h/elder373.json','w'))
