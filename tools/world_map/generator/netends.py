# every bus line reaches the stop where it begins and the stop where it ends: along the streets, not across the houses
import json,math,pickle,heapq
from shapely.geometry import LineString,Point
from shapely import STRtree
N=json.load(open('/tmp/h/site/net.json'));W=pickle.load(open('/tmp/h/world.pkl','rb'))
R=[LineString([z[:2] for z in r['l'].coords]) for r in W['roads'] if r['c'] in('hw','main','street','rural','lane','ramp') and r['l'].length>2 and not r.get('gone')];T=STRtree(R);B=STRtree([b['g'] for b in W['blds'] if b['k']!='shed']);MI=[(z[0],z[1],(z[2]+z[3])/2) for z in W.get('mini',[])]
def way(a,b):                                              # shortest way over the streets near by
    c=Point((a[0]+b[0])/2,(a[1]+b[1])/2);Z=c.buffer(math.dist(a,b)/2+130);G={};pts=[]
    for i in T.query(Z,predicate='intersects'):
        l=R[int(i)];n=max(1,int(l.length/3));q=[(round(p.x,1),round(p.y,1)) for p in (l.interpolate(k*l.length/n) for k in range(n+1)) if Z.buffer(5).contains(p)]
        for u,v in zip(q,q[1:]):
            if u!=v and math.dist(u,v)<5: G.setdefault(u,{})[v]=G.setdefault(v,{})[u]=math.dist(u,v)
        for e in(0,-1): pts.append((round(l.coords[e][0],1),round(l.coords[e][1],1)))
    if not G: return None
    K=list(G);t=STRtree([Point(k) for k in K])
    for e in pts:
        if e in G:
            for j in t.query(Point(e),predicate='dwithin',distance=2.6):
                if K[int(j)]!=e: G[e][K[int(j)]]=G[K[int(j)]][e]=math.dist(e,K[int(j)])
    f=lambda p:K[int(t.query_nearest(Point(p))[0])];s,g=f(a),f(b);D={s:0};P={};h=[(0,s)]
    while h:
        d,u=heapq.heappop(h)
        if u==g: break
        if d>D[u]: continue
        for v,w in G[u].items():
            if d+w<D.get(v,9e9): D[v]=d+w;P[v]=u;heapq.heappush(h,(d+w,v))
    if g not in D: return None
    o=[g]
    while o[-1]!=s: o.append(P[o[-1]])
    return D[g],list(LineString(o[::-1]).simplify(.3).coords) if len(o)>1 else o
n=0
for l in N['lines']:
    if l['m']!='bus' or not l['p']: continue
    for i,e in((0,0),(-1,1)):
        p=l['p'][i];q=list(zip(p[::2],p[1::2]));s=N['nodes'][l['s'][0 if not e else -1]];
        if e and l.get('loop'): s=N['nodes'][l['s'][0]] if len(l['p'])==len(l['s']) else s
        b=tuple(s[1:3]);a=q[-1] if e else q[0];d=math.dist(a,b)
        if d<9 or d>400: continue
        g=LineString(q) if len(q)>1 else None
        if g and g.distance(Point(b))<7:                 # it passes the stop already: it ends there
            z=g.project(Point(b));m=g.interpolate(z);q=[c for c in q if g.project(Point(c))<z-1]+[(m.x,m.y)] if e else [(m.x,m.y)]+[c for c in q if g.project(Point(c))>z+1];how='cut'
        else:
            w=way(a,b)
            if not w or w[0]>d*3+60: print('no way',l['no'],s[0],round(d),w and round(w[0]));continue
            k=[c for c in w[1] if math.dist(c,a)>2]
            if math.dist(k[-1] if k else a,b)>3 and not len(B.query(LineString([k[-1] if k else a,b]),predicate='intersects')): k.append(b)
            q=q+k if e else k[::-1]+q;how='on'
        l['p'][i]=[round(v,1) for c in q for v in c];n+=1;print(how,l['no'],s[0],round(d),'->',round(math.dist(q[-1] if e else q[0],b)))
json.dump(N,open('/tmp/h/site/net.json','w'),ensure_ascii=False,separators=(',',':'));print('bus lines led to their stop',n)
# stops where nobody lives are gone: every line, time and transfer is counted anew
import os
if os.path.exists('/tmp/h/stops_out.json'):
    X=set(json.load(open('/tmp/h/stops_out.json')));N=json.load(open('/tmp/h/site/net.json'));mp={};k=0
    if len(N['nodes'])==433:
        for i in range(433):
            if i not in X: mp[i]=k;k+=1
        for l in N['lines']:
            j=0
            while j<len(l['s']):
                if l['s'][j] in X:
                    n0=len(l['s']);p=l['p']
                    if 0<j<n0-1: p[j-1]=p[j-1]+(p[j][2:] if p[j][:2]==p[j-1][-2:] else p[j]);del p[j]
                    elif j==0: del p[0]
                    else: del p[-1]
                    for q in('s','km','t'): del l[q][j]
                    if l.get('rs') and isinstance(l['rs'][1],int) and l['rs'][1]>=j and j>0: l['rs'][1]-=1
                    print('stop out of line',l['no'],len(l['s']),len(p))
                else: j+=1
            l['s']=[mp[v] for v in l['s']]
        N['walk']=[[mp[w[0]],mp[w[1]]]+w[2:] for w in N['walk'] if w[0] in mp and w[1] in mp]
        for q,v in N['sch'].items():
            if q=='n': N['sch'][q]={str(mp[int(a)]):b for a,b in v.items() if int(a) in mp}
        N['nodes']=[v for i,v in enumerate(N['nodes']) if i not in X]
        for v in N['nodes']:
            if v[0]=='东望公路' and v[3]=='b': v[0]='红岩峡谷南缘'
        json.dump(N,open('/tmp/h/site/net.json','w'),ensure_ascii=False,separators=(',',':'));print('stops now',len(N['nodes']))
