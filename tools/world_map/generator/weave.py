exec(open('/tmp/h/zig.py').read())
# a highway that crosses the same railway again and again within a few hundred metres is laid beside it instead (exec'd in build2.py after polish11)
from shapely.ops import substring as _sub13
def _offp(l,s,o):
    a,b,p=l.interpolate(max(0,s-4)),l.interpolate(min(l.length,s+4)),l.interpolate(s);dx,dy=b.x-a.x,b.y-a.y;m=math.hypot(dx,dy) or 1;return p.x-dy/m*o,p.y+dx/m*o
def _side(l,p):
    s=l.project(Point(p));q=l.interpolate(s);a,b=l.interpolate(max(0,s-4)),l.interpolate(min(l.length,s+4));return 1 if (b.x-a.x)*(p[1]-q.y)-(b.y-a.y)*(p[0]-q.x)>0 else -1
_nw=0
for _pass in range(2):
    for q in [r for r in roads if r['c'] in('hw','rural')]:
        for r in [r for r in rails if 'vz' in r]:
            if not q['l'].intersects(r['l']): continue
            x=q['l'].intersection(r['l']);S=sorted(q['l'].project(p.centroid) for p in getattr(x,'geoms',[x]));L=q['l'].length
            S=[s for s in S if r['vk'][int(np.argmin(abs(np.asarray(r['vs'])-r['l'].project(q['l'].interpolate(s)))))] not in(6,7)]
            gr=[]
            for s in S: gr[-1].append(s) if gr and s-gr[-1][-1]<620 else gr.append([s])
            g=next((g for g in gr if len(g)>1),None)
            if g is None: continue
            s0,s1=max(6,g[0]-130),min(L-6,g[-1]+130);A,B=q['l'].interpolate(s0),q['l'].interpolate(s1);a=_side(r['l'],(A.x,A.y));b=_side(r['l'],(B.x,B.y));best=None
            t0,t1=r['l'].project(A),r['l'].project(B);n=max(4,int(abs(t1-t0)/22))
            for sd in((a,) if a==b else (a,b)):
                for o in(26,34,44):
                    mid=[_offp(r['l'],t0+(t1-t0)*i/n,sd*o) for i in range(1 if sd==a else 3,n if sd==b else n-2)]
                    if len(mid)<2: continue
                    c=[p for p in _sub13(q['l'],max(0,s0-60),s0).coords][-3:]+mid+[p for p in _sub13(q['l'],s1,min(L,s1+60)).coords][:3];P=np.array(LineString(c).segmentize(9).coords);P=ndi.gaussian_filter1d(P,3.2,axis=0,mode='nearest');P[0]=c[0];P[-1]=c[-1];m=LineString(P)
                    w=q['w']/2+4;wet=m.buffer(w).intersection(WATER).area;hit=sum(1 for h in blds if abs(h['parts'][0][0]-A.x)<900 and abs(h['parts'][0][1]-A.y)<900 and h['g'].distance(m)<w);z=m.intersection(r['l']);nx=len(getattr(z,'geoms',[z])) if not z.is_empty else 0
                    cost=wet*2+hit*60+nx*200+o+(0 if LAND.contains(m) else 9e3);best=min(best,(cost,o,sd,m,nx,c),key=lambda v:v[0]) if best else (cost,o,sd,m,nx,c)
            if not best or best[4]>=len(g) or best[0]>3000: print('weave stays',q['n'],r['n'],len(g),best and best[:3]);continue
            old=_sub13(q['l'],s0-60 if s0>60 else 0,min(L,s1+60));u0,u1=q['l'].project(Point(best[3].coords[0])),q['l'].project(Point(best[3].coords[-1]))
            q['l']=LineString(list(_sub13(q['l'],0,u0).coords)[:-1]+list(best[3].coords)+list(_sub13(q['l'],u1,L).coords)[1:]);q['br']=[z for z in q.get('br') or [] if q['l'].distance(z.centroid)<2];_nw+=1
            for o in roads:                       # side roads follow the highway
                if o is q or o['c']=='ghost': continue
                for k in(0,-1):
                    e=Point(o['l'].coords[k])
                    if old.distance(e)<q['w']/2+3 and q['l'].distance(e)>1.5:
                        p=q['l'].interpolate(q['l'].project(e));c=list(o['l'].coords);c.insert(0,(p.x,p.y)) if k==0 else c.append((p.x,p.y));o['l']=LineString(c)
            print('highway beside the rails',q['n'],r['n'],len(g),'->',best[4],[round(v) for v in best[3].centroid.coords[0]])
print('weaves',_nw)
for l in lines:                                    # brooks do not run over the paved yards of the goods ports
    if l['k'] in('brook','stream','ditch') and any(a['k'] in('yard','asphalt','quay') and a['g'].area>4000 and l['l'].intersects(a['g']) for a in areas):
        d=l['l'].difference(unary_union([a['g'].buffer(3) for a in areas if a['k'] in('yard','asphalt','quay') and a['g'].area>4000 and l['l'].intersects(a['g'])]));d=max(getattr(d,'geoms',[d]),key=lambda u:u.length) if not d.is_empty else None
        if d is not None and d.length>12: print('brook into a culvert',round(l['l'].length),round(d.length));l['l']=d
