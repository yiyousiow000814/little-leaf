# a change of paving lies on one straight row of flush stones, square across the road from kerb to kerb
def _pl(g,a=0): return [q for q in getattr(g,"geoms",[g]) if q.geom_type=="Polygon" and q.area>a]
def _cls(p):
    for k,v in S['m'].items():
        for i,g in enumerate(v):
            if g.distance(p)<.05: return k
    return None
def _row(x,y,off=0,rad=14,road=None,sw=None):
    p=Point(x,y);rs=sorted((r for r in RD if not r.get('gone') and r['c']!='ghost' and r['w']>3 and r['l'].distance(p)<8),key=lambda r:r['l'].distance(p));bst=None
    for r in rs:                                                          # the road whose paving differs before and behind
        s=r['l'].project(p);f=lambda d:_cls(r['l'].interpolate(min(max(0,s+d),r['l'].length)))
        for d in(6,9,12):
            if f(-d)!=f(d) and None not in(f(-d),f(d)) and d<s+3 and s+d<r['l'].length+3: bst=(r,s,f(-d),f(d));break
        if bst: break
    if not bst: print('row: no road',x,y,[(r['c'],r.get('n'),round(r['l'].length)) for r in rs]);return
    r,s,a,b=bst;s+=off;c=r['l'].interpolate(s);q0,q1=r['l'].interpolate(max(0,s-1.5)),r['l'].interpolate(min(r['l'].length,s+1.5));h=math.dist(q0.coords[0],q1.coords[0]);ux,uy=(q1.x-q0.x)/h,(q1.y-q0.y)/h
    D=c.buffer(rad);cut=LineString([(c.x-uy*30,c.y+ux*30),(c.x+uy*30,c.y-ux*30)]);hs={sg:Polygon([(c.x-uy*30,c.y+ux*30),(c.x+uy*30,c.y-ux*30),(c.x+uy*30+sg*ux*40,c.y-ux*30+sg*uy*40),(c.x-uy*30+sg*ux*40,c.y+ux*30+sg*uy*40)]) for sg in(1,-1)}
    w=r['w']/2+3;ty=LineString([r['l'].interpolate(max(0,s-rad)),*[r['l'].interpolate(s+t) for t in range(-rad+2,rad-1,2) if 0<s+t<r['l'].length],r['l'].interpolate(min(r['l'].length,s+rad))]).buffer(w,cap_style=2).intersection(D)
    out={k:[] for k in S['m']};add={a:[],b:[]}
    for k,v in S['m'].items():
        for g in v:
            if not g.intersects(ty): out[k].append(g);continue
            if k not in(a,b): out[k].append(g);continue
            out[k]+=_pl(g.difference(ty),.3);z=g.intersection(ty);add[a]+=_pl(z.intersection(hs[-1]).buffer(.01));add[b]+=_pl(z.intersection(hs[1]).buffer(.01))
    for k in(a,b):
        u=unary_union([v.buffer(.02) for v in add[k]]+[v.buffer(.02) for v in out[k] if v.intersects(ty.buffer(.1))]).buffer(-.02);out[k]=[v for v in out[k] if not v.intersects(ty.buffer(.1))]+_pl(u,.3)
    for k in S['m']: S['m'][k]=out[k]
    M=unary_union([g.intersection(D).buffer(.02) for k in S['m'] for g in S['m'][k] if g.intersects(D)]);ln=cut.intersection(M);ln=min(getattr(ln,'geoms',[ln]),key=lambda g:g.distance(c))
    n0=len(S['bo']);S['bo'][:]=[g for g in S['bo'] if not(g.distance(c)<rad-3 and g.intersects(ty.buffer(-.4)))]+[ln];print('row',r['c'],r.get('n'),'width',r['w'],'classes',a,b,'len',round(ln.length,1),'at',round(c.x,1),round(c.y,1),'old out',n0+1-len(S['bo']));Z.append([round(c.x,1),round(c.y,1),8])
Z=[]
for q in ((24227,13293),(11407,3307),(21395,12495),(15947,12951),(25392,11071),(26076,9458),(21362,12848),(10368,10272),(24239,6785),(24239,6813),(4269,11474)): _row(*q)
json.dump(Z,open('/tmp/bt/z250.json','w'))
