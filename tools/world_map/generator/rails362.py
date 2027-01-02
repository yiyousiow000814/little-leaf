# rails362.py : the five tracks under 枫林中央站 lie level (user 2026-12-28 19:03: 不用一直问我 直接给; design 枫林城/大房子/铁轨_请放平.json), and the rail part of 立体分层.json written from the tracks as they lie now
import numpy as np
from scipy.ndimage import gaussian_filter1d as _gf
from shapely.geometry import Point,box
from shapely.ops import substring
LOW,X0,X1=12.45,24757.,24883.
def _z(x,z,main):
    a=np.interp(x,[24689,24753.5,X1],[16.35,LOW,LOW]);w=np.where(x<24689,z,a)          # going down from the west, never steeper than now
    if main: e=np.where(x<24965,np.minimum(z,LOW),z) # to the river tunnel in the east
    else: e=np.interp(x,[X1,25027,25043,25100],[LOW,13.75,13.63,13.1])              # sidings climb back to the line
    return np.where(x>X1,np.where(x<25100,e,z),np.where(x<24689,z,w))
def level(W):
    B=box(24760,7200,24880,7240);n=[]
    for r in W['rails']:
        if 'vz' not in r or not r['l'].intersects(B): continue
        s=np.asarray(r['vs'],float);main=not r.get('sd');P=[r['l'].interpolate(v) for v in s];x=np.array([p.x for p in P]);y=np.array([p.y for p in P])
        k=(x>24685)&(x<25100.5)&(y>7190)&(y<7250);z=np.asarray(r['vz'],float).copy();new=z.copy();new[k]=_z(x[k],z[k],main)
        f=np.linspace(s[0],s[-1],int(s[-1]/2)+1);g=_gf(np.interp(f,s,new),3,mode='nearest');new[k]=np.interp(s,f,g)[k];new[k&(x>=X0)&(x<=X1)]=LOW
        r['vg']=np.asarray(r['vg'],float)+(new-z);r['vz']=new;d=np.abs(np.diff(new)/np.diff(s));j=k[1:]|k[:-1];n.append((r.get('n') or '待避线',round(float(d[j].max()*100),1),round(float(np.abs(new-z).max()),2)))
    return n
_VK=('地面','路堤','路堑','高架','跨河桥','跨海桥','隧道','水下隧道');_LY={0:0,1:0,2:0,3:1,4:1,5:1,6:-1,7:-1}
def _dp(s,z,t):
    # points of a height line that matter
    keep={0,len(s)-1};st=[(0,len(s)-1)]
    while st:
        a,b=st.pop()
        if b-a<2: continue
        q=z[a]+(z[b]-z[a])*(s[a:b+1]-s[a])/(s[b]-s[a]);e=np.abs(q-z[a:b+1]);i=a+int(e.argmax())
        if e.max()>t: keep.add(i);st+=[(a,i),(i,b)]
    return sorted(keep)
def table(W,L):
    o=[];st=0
    for r in W['rails']:
        if 'vz' not in r or r.get('gone'): continue
        s=np.asarray(r['vs'],float);z=np.asarray(r['vz'],float);k=[int(v) for v in r['vk']];one=r.get('sd') or r['n'] not in('横贯线','眠风环线','南环线','雪山线','小叶线')
        e=[0]+[i for i in range(1,len(k)) if k[i]!=k[i-1]]+[len(k)]
        for a,b in zip(e[:-1],e[1:]):
            v=k[a];b=min(b,len(s)-1)
            if b<=a or s[b]<=s[a]: continue
            l=substring(r['l'],s[a],s[b]);q={round(float(r['l'].project(Point(c))),1) for c in l.simplify(.4).coords[1:-1]}|{round(float(s[a+i]),1) for i in _dp(s[a:b+1],z[a:b+1],.08)};q=sorted(v_ for v_ in q if s[a]-.2<=v_<=s[b]+.2);p=[]
            for v_ in q: c=r['l'].interpolate(v_);p.append([round(c.x,1),round(c.y,1),round(float(np.interp(v_,s,z)),2)])
            g=float(np.abs(np.diff(z[a:b+1])/np.maximum(np.diff(s[a:b+1]),.5)).max()*100);st=max(st,g)
            o.append(dict(线=r.get('n') or r.get('dep') or '待避线',类型=_VK[v],起=round(float(s[a])),止=round(float(s[b])),起点高=round(float(z[a]),2),终点高=round(float(z[b]),2),坡度=round(g,1),股道='单线',图层=_LY[v],线形=p))
    print('rail table',len(L['铁路分段']),'->',len(o),'steepest',round(st,1));L['铁路分段']=o
    for q in L['铁路和道路交叉']:              # 南线公路 runs under both lines (w368)
        if q['公路']=='南线公路' and abs(q['x']-8102.9)<3: q.update(方式='铁轨在上，路从下面过',净空=4.6,路面高=53.2,地面高=53.2)
    for q in L['车站']:
        if q['站']=='枫林中央站': q['月台高']=13.5
def branch(W):
    """旧城货港支线: it fell 11 metres within 40 (27 in 100) where it leaves the line; now one even viaduct down to the yard road, crossings beyond stay"""
    r=next(q for q in W['rails'] if q.get('n')=='旧城货港支线');s=np.asarray(r['vs'],float);z=np.asarray(r['vz'],float);a,b=492.,871.;i=int(np.argmin(abs(s-a)));j=int(np.argmin(abs(s-b)))
    n=z.copy();n[i:j+1]=np.interp(s[i:j+1],[s[i],s[j]],[z[i],z[j]]);f=_gf(n,1.2,mode='nearest');n[i-2:j+3]=f[i-2:j+3];g=np.asarray(r['vg'],float);k=np.asarray(r['vk']).copy()
    for c in range(i,j+1):
        h=n[c]-g[c]
        if h>2.2: k[c]=4 if k[c]==4 else 3
        elif h>.6: k[c]=1
        elif h>-.6: k[c]=0
    r['vz']=n;r['vk']=k;cut=lambda u,v:substring(r['l'],s[max(0,u)],s[min(len(s)-1,v)]);e=[0]+[c for c in range(1,len(k)) if k[c]!=k[c-1]]+[len(k)]
    for f_,ks in(('br',(3,4,5)),('tn',(6,7)),('bk',(1,)),('cu',(2,))):
        o=[]
        for u,v in zip(e[:-1],e[1:]):
            if int(k[u]) not in ks: continue
            if o and o[-1][1]==u: o[-1][1]=v
            else: o.append([u,v])
        r[f_]=[q for q in(cut(u,v) for u,v in o) if q.length>2]
    return round(float((np.abs(np.diff(n))/np.diff(s)).max()*100),1),round(float((n-g).max()),1)
