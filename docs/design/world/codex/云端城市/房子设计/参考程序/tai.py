# 门前台阶不能把走道堵住：直着放不下的，改成贴墙脚往旁边下。tai.py 地图夹 spec.json 石|木 每边走道街道json
import sys,json,numpy as np,math
A=sys.argv;sys.argv=[A[0],A[1],A[2],A[4]];import jie;from jie import *;K_=A[3]
W={r['路']:r for r in json.load(open(OUT))};PT=[]
for i,r in enumerate(Q):
    if len(r['线形'])<2:continue
    l,c=line(r);u=np.arange(0,c[-1]+.5,.5);P=np.column_stack([np.interp(u,c,l[:,k]) for k in(0,1)]);PT.append((i,r,P))
n0=0;tight=[]
for k,s in S.items():
    F=s['外观']['门前']
    if F['比谁'] not in('最近的路','走道的平台') or F['往']!='上':continue
    x,y=DO[k];b=min(((np.hypot(P[:,0]-x,P[:,1]-y).min()-r['宽']/2),i) for i,r,P in PT);r=Q[b[1]];fw=r['人行道宽'];n=F['台阶'];e=F['离路边']
    mid=r['宽']<6 and r['宽']/2+fw>=2.4;room=e-fw+(2.0 if mid else .6 if fw else 0)       # 走道上至少留 1.2 米
    if K_=='石':w='直直的石阶，每级高 0.17、深 0.3，宽 2' if n*.3<=room else '石阶贴着墙脚往旁边下去，每级高 0.17、深 0.3，宽 1.2，每 12 级一个平台，外边一条绳'
    else:w='木台阶，每级高 0.17、深 0.3，宽 1.6' if n*.3<=room else '木台阶贴着墙脚往旁边下去，每级高 0.17、深 0.3，宽 1.2，每 12 级一个平台，外边有木扶手'
    n0+=w!=F['怎么走'];F['怎么走']=w
    if '贴' in w:
        F['怎么走']=w.replace('往旁边','往低的一边')
        if room<1.2 and fw:F['怎么走']+='。这里台阶走道断开，行人从旁边的斜走道过去';tight.append((k,round(room,1)))
if K_=='石':
    for s in S.values():
        F=s['外观']['门前'];F['怎么走']=F['怎么走'].replace('木台阶','石阶').replace('外边有木扶手','外边一条绳')
        if F['往']=='平':F['怎么走']='门口一块石板，平着走进去'
json.dump(S,open(SP,'w'),ensure_ascii=False);from collections import Counter
print('改了',n0,Counter(s['外观']['门前']['怎么走'][:11] for s in S.values()),'门前不到 1.2 米',len(tight),tight[:20])
