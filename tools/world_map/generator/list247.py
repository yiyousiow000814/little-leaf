# steps in the outer edge of pavements, lanes and boardwalks are drawn out into one gentle line
import shapely,numpy as np
_K=[(k[0],k[1]) for k in json.load(open('/tmp/bt/kk247.json'))]+[(16016,13181),(6247,14857),(16020,13173)]
_b=STRtree([b['g'] for b in BL]);_mk=[(k,i) for k in S['m'] for i in range(len(S['m'][k]))];nf=nc=0;Z=[]
def _pl(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
for x,y in _K:
    C=Point(x,y).buffer(8);D=Point(x,y).buffer(26);mg=[(k,i) for k in S['m'] for i in range(len(S['m'][k])) if S['m'][k][i].intersects(D)];wi=[i for i in range(len(S['w'])) if S['w'][i].intersects(D)];fi=[i for i in range(len(S['f'])) if S['f'][i].intersects(C)]
    if not mg and not wi:
        for i in fi:                                                       # a path or boardwalk alone: its outline is averaged along the way
            g=S['f'][i];c0=g.exterior;n=max(8,int(c0.length/.25));P=np.array([c0.interpolate(j*c0.length/n).coords[0] for j in range(n)]);w=24;Q=sum(np.roll(P,s,0) for s in range(-w,w+1))/(2*w+1);d=np.hypot(P[:,0]-x,P[:,1]-y);f=np.clip((9-d)/4,0,1)[:,None];h=Polygon(P*(1-f)+Q*f,[r.coords for r in g.interiors]).buffer(0)
            if h.geom_type=='Polygon' and abs(h.area-g.area)<4: S['f'][i]=h;nf+=1;Z.append([x,y,14])
            else: print('path refused',x,y,h.geom_type,round(h.area-g.area,1))
        continue
    U=unary_union([S['m'][k][i].intersection(D).buffer(.03) for k,i in mg]+[S['w'][i].intersection(D).buffer(.03) for i in wi]+[S['f'][i].intersection(D).buffer(.03) for i in fi])
    F=U.buffer(9,quad_segs=24).buffer(-9.02,quad_segs=24);A=[q for q in _pl(F.difference(U).intersection(C),.05) if q.area<9 and q.distance(Point(x,y))<3.5]
    A=[q for q in A if not len(_b.query(q.buffer(-.05),predicate='intersects'))]
    if A:
        q=unary_union([v.buffer(.05) for v in A]).difference(unary_union([S['m'][k][i] for k,i in mg]+[S['f'][i] for i in fi]))
        nw=[i for i in wi if S['w'][i].distance(q)<.1]
        if nw:
            i=max(nw,key=lambda i:S['w'][i].buffer(.3).intersection(q).area);g=unary_union([S['w'][i],q]).buffer(.02).buffer(-.02);p=_pl(g,.3)
            if p: S['w'][i]=max(p,key=lambda v:v.area);nf+=1;Z.append([x,y,11])
        elif mg:
            k,i=min(mg,key=lambda m:S['m'][m[0]][m[1]].distance(q));g=unary_union([S['m'][k][i],q]).buffer(.02).buffer(-.02);p=_pl(g,.3)
            if p: S['m'][k][i]=max(p,key=lambda v:v.area);nf+=1;Z.append([x,y,11])
    # the convex corner that is left
    U=unary_union([S['m'][k][i].intersection(D).buffer(.03) for k,i in mg]+[S['w'][i].intersection(D).buffer(.03) for i in wi]+[S['f'][i].intersection(D).buffer(.03) for i in fi])
    nar=1.9 if not wi else 3;O=U.buffer(-nar,quad_segs=24).buffer(nar,quad_segs=24);R=[q for q in _pl(U.difference(O.buffer(.02)).intersection(C),.02) if q.area<1.5 and q.distance(Point(x,y))<4]
    if R:
        q=unary_union(R).buffer(.02)
        for i in wi:
            if S['w'][i].intersects(q):
                p=_pl(S['w'][i].difference(q),.3)
                if p: S['w'][i]=max(p,key=lambda v:v.area);nc+=1
        if not wi:
            for k,i in mg:
                if S['m'][k][i].intersects(q): S['m'][k][i]=max(_pl(S['m'][k][i].difference(q)) or [S['m'][k][i]],key=lambda v:v.area);nc+=1
print('steps drawn out',nf,'corners off',nc,'of',len(_K));json.dump(Z,open('/tmp/bt/z247.json','w'))
