# the last steps: a snow road edge, the foot of the 长桥镇 ring, the landing by the ticket house
import shapely,numpy as np
def _pl(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
Z=[]
for x,y,r in((6541,1133,14),(20978,7547,8),(21588,11858,9),(21577,11860,5)):
    p=Point(x,y);C=p.buffer(r);D=p.buffer(r+20);mg=[(k,i) for k in S['m'] for i in range(len(S['m'][k])) if S['m'][k][i].intersects(D)];wi=[i for i in range(len(S['w'])) if S['w'][i].intersects(D)];fi=[i for i in range(len(S['f'])) if S['f'][i].intersects(D)]
    U=unary_union([S['m'][k][i].intersection(D).buffer(.03) for k,i in mg]+[S['w'][i].intersection(D).buffer(.03) for i in wi]+[S['f'][i].intersection(D).buffer(.03) for i in fi])
    F=U.buffer(14 if r==14 else 3 if x==20978 else 1.2 if r==6 else 7,quad_segs=24).buffer(-14.02 if r==14 else -3.01 if x==20978 else -1.21 if r==6 else -7.02,quad_segs=24);A=_pl(F.difference(U).intersection(C),.03);A=[a.difference(unary_union([b['g'] for b in BL if b['g'].distance(p)<30]+[z['g'] for z in AR if z['k'] in('pier','deck','wharf','sea') and z['g'].distance(p)<30])) for a in A];A=[v for a in A for v in _pl(a,.03)]
    print(x,y,[round(a.area,2) for a in A],len(mg),len(wi))
    for a in A:
        a=a.buffer(.05);nw=[i for i in wi if S['w'][i].buffer(.1).intersection(a).area>.25*a.length*.1];sc=[(S['w'][i].buffer(.2).intersection(a).area,('w',i)) for i in wi]+[(S['m'][k][i].buffer(.2).intersection(a).area,(k,i)) for k,i in mg]
        if not sc: continue
        v,(k,i)=max(sc);L=S['w'] if k=='w' else S['m'][k];g=unary_union([L[i],a.difference(unary_union([S['m'][q][j] for q,j in mg if (q,j)!=(k,i)]+[S['w'][j] for j in wi if ('w',j)!=(k,i)]))]).buffer(.02).buffer(-.02);L[i]=max(_pl(g),key=lambda v:v.area)
    if A:
        B=unary_union([a.buffer(.12) for a in A]);n=[]
        U2=unary_union([S['m'][k][i].intersection(D).buffer(.03) for k,i in mg]+[S['w'][i].intersection(D).buffer(.03) for i in wi]).buffer(-.03);kill=B.difference(U2.buffer(.02))
        for g in S['ed']:
            if g.distance(B)<.05:
                d=g.difference(B);n+=[u for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>.2]
            else: n.append(g)
        M=unary_union([S['m'][k][i].intersection(D).buffer(.03) for k,i in mg]).buffer(-.03);e=M.boundary.intersection(B).difference(D.boundary.buffer(.1));e=shapely.line_merge(e) if e.geom_type=='MultiLineString' else e
        S['ed']=n+[u for u in getattr(e,'geoms',[e]) if u.geom_type=='LineString' and u.length>.2];Z.append([x,y,9])
json.dump(Z,open('/tmp/bt/z248.json','w'))
