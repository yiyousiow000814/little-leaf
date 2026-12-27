# W['surf'] -> J['sf'], the joined road surface as the page wants it: every piece carries the number of the region whose ground it is made of
import math,json
from shapely.geometry import Polygon,Point,LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
from pavespec import R as REGION
_poly=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and not u.is_empty]
_line=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and not u.is_empty]
def zones(roads,jz=()):
    """one shape for every region; where a road crosses the border, the border runs square across the road"""
    L=list(REGION.values());Z=[None]*len(L);C=[(i,*r['中心'],r['半径']) for i,r in enumerate(L) if r['中心']]
    for i,x,y,q in C:
        g=Point(x,y).buffer(q,quad_segs=24)
        for j,u,v,s in C:
            d=math.dist((x,y),(u,v))
            if j==i or d>q+s: continue
            m=(d*d+q*q-s*s)/(2*d);a=math.atan2(v-y,u-x);ca,sa=math.cos(a),math.sin(a);p=(x+ca*m,y+sa*m);k=4000
            g=g.difference(Polygon([(p[0]-sa*k,p[1]+ca*k),(p[0]+sa*k,p[1]-ca*k),(p[0]+sa*k+ca*k,p[1]-ca*k+sa*k),(p[0]-sa*k+ca*k,p[1]+ca*k+sa*k)]))
        Z[i]=g
    done=[]
    for r in roads:
        if r['c'] not in('hw','ramp','main','street','rural','lane','path','ped','alley'): continue
        l=r['l']
        for i,x,y,q in C:
            if l.distance(Point(x,y))>q+20: continue
            for p in getattr(l.intersection(Z[i].exterior),'geoms',[l.intersection(Z[i].exterior)]):
                if p.is_empty or p.geom_type!='Point' or any(p.distance(o)<24 for o in done): continue
                s=l.project(p);a,b=l.interpolate(max(0,s-6)),l.interpolate(min(l.length,s+6));t=math.atan2(b.y-a.y,b.x-a.x);c,n=math.cos(t),math.sin(t);h=r['w']/2+5
                half=lambda k:Polygon([(p.x-n*h,p.y+c*h),(p.x+n*h,p.y-c*h),(p.x+n*h+c*k,p.y-c*h+n*k),(p.x-n*h+c*k,p.y+c*h+n*k)])
                A,B=half(13),half(-13)
                if Z[i].intersection(A).area<Z[i].intersection(B).area: A,B=B,A              # A lies inside
                j=next((j for j,_,_,_ in C if j!=i and Z[j].intersection(B).area>B.area*.3),None);Z[i]=Z[i].difference(B).union(A).buffer(0)
                if j is not None: Z[j]=Z[j].difference(A).union(B).buffer(0)
                done.append(p)
    for r in json.load(open('/tmp/h/roundabouts.json')):   # a roundabout is paved in one go: one region for the whole ring
        c=Point(r['x'],r['y']);D=c.buffer(r['半径']+12,48);i=next((i for i,g in enumerate(Z) if g is not None and g.contains(c)),None)
        Z=[g if g is None else (g.union(D) if k==i else g.difference(D)) for k,g in enumerate(Z)]
    for x,y,D in jz:                                       # a junction that is paved in one go belongs to one region as well
        c=Point(x,y);i=next((i for i,g in enumerate(Z) if g is not None and g.contains(c)),None)
        Z=[g if g is None else (g.union(D) if k==i else g.difference(D)) if g.intersects(D) else g for k,g in enumerate(Z)]
    return [(i,g) for i,g in enumerate(Z) if g is not None]
def surfenc(S,D,roads=()):
    def e(c,q=20):                                       # half decimetres, delta coded
        o=[];x=y=0
        for u,v in c:
            a,b=int(round(u*q)),int(round(v*q));o+=[a-x,b-y];x,y=a,b
        return o
    pg=lambda g:[e(orient(g.simplify(.02)).exterior.coords)]+[e(i.coords) for i in orient(g.simplify(.02)).interiors if i.length>.5]
    Z=zones(roads,S.get('jz',()));T=STRtree([g for _,g in Z]);wild=len(REGION)-1;ed=[]
    def cut(gs):
        o={}
        for g in gs:
            q=T.query(g,predicate='intersects');rest=g
            for i in q:
                n,z=Z[i]
                if z.contains(g): o.setdefault(n,[]).append(g);rest=None;break
                x=g.intersection(z)
                for u in _poly(x):
                    if u.area>.05: o.setdefault(n,[]).append(u)
                rest=rest.difference(z)
            if rest is not None: o.setdefault(wild,[]).extend(u for u in _poly(rest) if u.area>.05)
        return [[int(n),[pg(u) for u in v]] for n,v in sorted(o.items())]
    m=[[int(k),n,v] for k,gs in S['m'].items() for n,v in cut([g for g in gs if g.area>.05])]
    al=[g for gs in S['m'].values() for g in gs];q=STRtree(al)
    for _,z in Z:                                        # a band of stone, level with the road, where one region ends
        for r in _line(z.boundary) or []:
            hit=q.query(r,predicate='intersects')
            if len(hit): x=unary_union([al[i] for i in hit]).intersection(r);x=linemerge(x) if hasattr(x,'geoms') else x;ed+=[l for l in _line(x) if 2<l.length<40 and not any(l.hausdorff_distance(b)<2.5 for b in S['bo'])]
    
    _t=open('/tmp/h/site/pavedata.js').read();_PV,_=json.JSONDecoder().raw_decode(_t[_t.index('{'):]);_PV=_PV['r'];ml=[(int(k),g) for k,gs in S['m'].items() for g in gs];mt=STRtree([g for _,g in ml])
    def look(x,y):                                       # what one sees on the ground here
        p=Point(x,y);c=next((ml[int(i)][0] for i in mt.query(p,predicate='within')),None)
        if c is None: return None
        if c==5: return 'c5'
        z=next((Z[int(i)][0] for i in T.query(p,predicate='within')),wild);r=_PV[z]['s'];return r[2 if c==1 else 1 if c==2 else 1 if c==3 and r[1][0]=='柏油' else 0]
    def alike(a,b):                                      # asphalt meets asphalt without a band of setts; so does the same paving in the same colour
        if a=='c5' or b=='c5': return a==b
        h=lambda v:[int(v[i:i+2],16) for i in(1,3,5)]
        return a[0]==b[0] and (a[0]=='柏油' or math.dist(h(a[3][0]),h(b[3][0]))<26)
    keep=[];gone=0;bl=[]
    def across(l):                                       # a band runs from kerb to kerb; a scrap along the edge of the road is none
        c=l.interpolate(.5,normalized=True);x,y=l.coords[0],l.coords[-1];h=math.dist(x[:2],y[:2]) or 1;e=((y[0]-x[0])/h,(y[1]-x[1])/h);X=LineString([(c.x-e[0]*14,c.y-e[1]*14),(c.x+e[0]*14,c.y+e[1]*14)]);W=unary_union([al[i].buffer(.06) for i in q.query(X,predicate='intersects')]);X=X.intersection(W);u=max((v.length for v in _line(X) if v.distance(c)<.8),default=0);return u and l.length>u*.62
    n_=len(S['bo'])+len(ed);S=dict(S);S['bo']=[l for l in S['bo'] if across(l)];ed=[l for l in ed if across(l)];print('scraps of bands',n_-len(S['bo'])-len(ed))
    for l in list(S['bo'])+ed:
        x,y=l.coords[0],l.coords[-1];h=math.dist(x[:2],y[:2]) or 1;d=(-(y[1]-x[1])/h,(y[0]-x[0])/h);o=l.interpolate(.5,normalized=True);v=[]
        for sg in(1,-1): v.append(next((u for u in(look(o.x+d[0]*sg*f,o.y+d[1]*sg*f) for f in(1.5,3,5)) if u is not None),None))
        if None not in v and alike(*v):
            gone+=1;h2=lambda t:[int(t[i:i+2],16) for i in(1,3,5)]
            if v[0]!='c5' and v[0][0]=='柏油' and math.dist(h2(v[0][3][0]),h2(v[1][3][0]))>4:       # the two asphalts run into each other over 2 x 16 m
                w=l.length/2+4;t=(-d[1],d[0])
                for sg,oc in((1,v[1]),(-1,v[0])):
                    R_=Polygon([(o.x+t[0]*w,o.y+t[1]*w),(o.x-t[0]*w,o.y-t[1]*w),(o.x-t[0]*w+d[0]*sg*16,o.y-t[1]*w+d[1]*sg*16),(o.x+t[0]*w+d[0]*sg*16,o.y+t[1]*w+d[1]*sg*16)])
                    for i in mt.query(R_,predicate='intersects'):
                        if ml[int(i)][0]==5: continue
                        for u in _poly(ml[int(i)][1].intersection(R_)):
                            if u.area>.5: bl.append([e(orient(u).exterior.coords),round(o.x,1),round(o.y,1),round(d[0]*sg,3),round(d[1]*sg,3),oc[3][0]])
            continue
        keep.append(l)
    print('bands where nothing changes',gone,'colours that run into each other',len(bl));S=dict(S);S['bo']=keep;print('regions',len(Z),'bands between regions',len(ed))
    return dict(own=[[n,c,[pg(u) for u in v]] for n,c,v in S.get('own',[])],bl=bl,w=cut(S.get('w',[])),m=m,f=cut(S['f']),d=D,**{k:[e(l.simplify(.02).coords) for l in S[k]] for k in('ed','pa','bo','mo')},fl=[e(l.simplify(.02).coords) for l in S.get('fl',[])],mk=[[t,e(l.simplify(.04).coords)] for t,l in S['mk']])
if __name__=='__main__':                                 # only the surface again, in the page data that is there
    import pickle,json
    W=pickle.load(open('/tmp/h/world.pkl','rb'));J=json.load(open('/tmp/h/site/world.json'));J['sf']=surfenc(W['surf'],0,W['roads']);json.dump(J,open('/tmp/h/site/world.json','w'),ensure_ascii=False,separators=(',',':'))
