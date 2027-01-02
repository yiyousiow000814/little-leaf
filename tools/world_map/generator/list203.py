# strips of old drives left behind: only those that lead from the pavement into a yard stay
import json,collections,math,shapely
C_=[t for t in PT if t[0][:4]=='cway'];P_=[Point(t[1],t[2]) for t in C_];tt=STRtree(P_);seen=set();G=[]
for i in range(len(C_)):
    if i in seen: continue
    q=[i];seen.add(i);g=[]
    while q:
        a=q.pop();g.append(a)
        for j in tt.query(P_[a],predicate='dwithin',distance=1.35):
            j=int(j)
            if j not in seen and C_[j][0]==C_[a][0] and abs(C_[j][3]-C_[a][3])<.05: seen.add(j);q.append(j)
    G.append(g)
wT=STRtree(S['w']+[u for v in S['m'].values() for u in v]);yT=STRtree([a['g'] for a in AR if a['k'] in('yard','court','court_d','asphalt','parking','sandlot','snowlot','schoolyard','plaza','plaza_d','gravelc','deck')]);dT=STRtree([a['g'] for a in AR if a['k'][:2]=='dv']+S['f']+[b['g'] for b in BL])
bad=set();Z=[];K=[]
for g in G:
    m=[P_[i] for i in g];L=unary_union(m).convex_hull
    big=max(((a.distance(b),a,b) for a in m for b in m),key=lambda z:z[0]);e=(big[1],big[2]);B=(L if L.geom_type!='Point' else L).buffer(1.0,cap_style=2) if L.geom_type!='Point' else L.buffer(1)
    w=[len(wT.query(p,predicate='dwithin',distance=1.1))>0 for p in e];y=[len(yT.query(p,predicate='dwithin',distance=1.1))>0 for p in e]
    ov=sum(dT.geometries[int(j)].intersection(B).area for j in dT.query(B,predicate='intersects'))/B.area
    gar=[a for a in AR if a['k'] in('garden','jgarden','lawn') and a['g'].intersects(B) and a['g'].intersection(B).area>.4*B.area]
    keep=((w[0] and y[1]) or (w[1] and y[0])) and big[0]>1 and ov<.25 and not gar and min(abs(L.centroid.x-a)+abs(L.centroid.y-b) for a,b in((23828,13124),(21186,7484)))<9
    c=L.centroid;(K if keep else Z).append([round(c.x),round(c.y),11])
    if not keep: bad|={id(C_[i]) for i in g}
PT[:]=[t for t in PT if id(t) not in bad]
print('groups',len(G),'gone',len(Z),'kept',len(K),K);json.dump(Z,open('/tmp/x/z203.json','w'));json.dump(K,open('/tmp/x/k203.json','w'))
