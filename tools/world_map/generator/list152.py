# every road over water gets its parapets, the green verge stops at the bank; a bridge that has no water below any more is no bridge
import shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
def ps(g,t='Polygon'): return [p for p in getattr(g,'geoms',[g]) if p.geom_type==t]
WAT=[a['g'] for a in AR if a['k']=='water']+pickle.load(open('/tmp/bt/water152.pkl','rb'));WT=STRtree(WAT)
SF=S['w']+[g for m in S['m'] for g in S['m'][m]];SFT=STRtree(SF);PA=[g for g in S['pa'] if g.geom_type=='LineString'];PAT=STRtree(PA);BT_=STRtree([b['g'] for b in BL]);RW=STRtree([r['l'] for r in W['rails'] if not r.get('gone')]);MR=STRtree([r['l'] for r in RD if not r.get('gone')])
def _sp(u):                                                             # no hooks: cut where the line turns sharply
    c=list(u.simplify(.2).coords);o=[[c[0]]]
    for a,b,d in zip(c,c[1:],c[2:]+[None]):
        o[-1].append(b)
        if d is not None:
            t=abs((math.atan2(d[1]-b[1],d[0]-b[0])-math.atan2(b[1]-a[1],b[0]-a[0])+math.pi)%(2*math.pi)-math.pi)
            if t>.95: o.append([b])
    q=[LineString(p) for p in o];m=max(v.length for v in q);return [v for v in q if v.length>4 or v.length==m]
seen=[];FI=[];rmv=set();new=[];X=[]
hl=W['hwy']['l'].buffer(17)
for i,r in enumerate(RD):
    if r.get('gone') or r['c'] not in('lane','main','street','rural','hw') or r['l'].length<4: continue
    tn=unary_union(r['tn']).buffer(3) if r.get('tn') else None
    for j in WT.query(r['l'],predicate='intersects'):
        x=r['l'].intersection(WAT[int(j)])
        for c in ps(x,'LineString'):
            if c.length<1 or (tn is not None and tn.intersects(c)): continue
            m=c.interpolate(.5,normalized=True)
            if c.length>45: continue                                    # the long bridges have their own drawing
            if any(m.distance(q)<4 for q in seen): continue
            seen.append(m);z=c.buffer(r['w']/2+9,cap_style=1);w=unary_union([shapely.clip_by_rect(WAT[int(k)],*z.bounds) for k in WT.query(z)]).intersection(z)
            s=unary_union([shapely.clip_by_rect(SF[int(k)],*z.buffer(6).bounds) for k in SFT.query(z.buffer(6))]).buffer(.06).buffer(-.06)
            s=max(ps(s),key=lambda g:g.intersection(c.buffer(1)).area,default=None)
            if s is None: continue
            s=Polygon(s.exterior).buffer(-.3).buffer(.6).buffer(-.3);s=max(ps(s),key=lambda g:g.area,default=None)
            if s is None: continue
            wc=[p for p in ps(w) if p.distance(c)<1];
            if not wc: continue
            fl=s.buffer(4,join_style=2).buffer(-4,join_style=2).difference(s).intersection(unary_union(wc).buffer(2.2))   # a bite in the pavement over the water is closed
            fl=[p for p in ps(fl) if p.area>1.2 and len(STRtree(S['w']).query(p,predicate='dwithin',distance=.5)) and not len(BT_.query(p,predicate='intersects'))]
            if fl: S['w']+=[p.buffer(.05) for p in fl];FI.append((round(m.x),round(m.y),round(sum(p.area for p in fl))));s=unary_union([s]+[p.buffer(.12) for p in fl]);s=max(ps(s),key=lambda g:g.area)
            e=s.buffer(.16).exterior.intersection(unary_union(wc).buffer(1.5)).intersection(z)
            e=linemerge(e) if e.geom_type=='MultiLineString' else e;k0=0
            for v in ps(e,'LineString'):
                if v.length<2.4 or v.length>40: continue
                if v.interpolate(.5,normalized=True).distance(unary_union(wc))>.6: continue
                q=PAT.query(v,predicate='dwithin',distance=1.4)
                if len(q):
                    cov=v.intersection(unary_union([PA[int(k)].buffer(1.6) for k in q])).length/v.length
                    if cov>.8 or any(PA[int(k)].length>v.length+8 for k in q): continue
                    rmv|={id(PA[int(k)]) for k in q}                            # a short or shifted one is drawn anew over the whole width of the water
                a0,a1=v.coords[0],v.coords[-1]
                if v.length>1.45*math.dist(a0,a1): continue
                if hl.intersects(v): continue
                for u in ps(v,'LineString'):
                    if u.length>2.4 and not len(BT_.query(u,predicate='dwithin',distance=.3)) and not len(RW.query(u,predicate='dwithin',distance=1.5)) and not any(RD[int(k)]['l'].distance(u)<.3 for k in ()): new+=_sp(u);k0+=1
            X.append((r['c'],round(m.x),round(m.y),round(c.length),k0))
# a path that meets the road at the bridge keeps its gap
PTH=STRtree([r['l'].buffer(r['w']/2+.3) for r in RD if not r.get('gone') and r['c'] in('path','trail','track','alley','steps') and r['l'].length>2]);ok=[]
for l in new:
    q=PTH.query(l,predicate='intersects');d=l.difference(unary_union([PTH.geometries[int(k)] for k in q])) if len(q) else l
    ok+=[v for v in ps(d,'LineString') if v.length>1.8]
_n=unary_union(ok).buffer(1.8);kpo=[g for g in S['pa'] if id(g) in rmv and g.intersection(_n).length<.7*g.length];rmv-={id(g) for g in kpo}   # an old one goes only where a new one stands
S['pa'][:]=[g for g in S['pa'] if id(g) not in rmv]+ok;print('filled',FI,'old ones redrawn',len(rmv))
n=0;o=[]
for l in LN:                                                            # verges, hedges and fences do not run over the water beside a road
    if l['k']=='swale':
        q=WT.query(l['l'],predicate='intersects')
        if len(q):
            b=l['l'].bounds;d=l['l'].difference(unary_union([shapely.clip_by_rect(WAT[int(k)],b[0]-3,b[1]-3,b[2]+3,b[3]+3) for k in q]).buffer(1.6));n+=1
            for v in ps(d,'LineString'):
                if v.length>2.5: o.append({**l,'l':v})
            continue
    o.append(l)
LN[:]=o
print('crossings',len(X),'parapets',len(new),len(ok),'verges cut',n,'without',[x for x in X if x[4]==0][:30]);__import__('json').dump([[x[1],x[2],8] for x in X if x[4]],open('/tmp/x/z152.json','w'))
