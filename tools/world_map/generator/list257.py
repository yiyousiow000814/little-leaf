# the end of a small lane inside its pavement: a straight end with a row of flush stones, no fishtail
import shapely
from shapely.ops import substring as _ss
def _pp(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
_R=[r for r in RD if not r.get('gone') and r['c'] not in('ghost','path','trail','alley','track','ped')];_T=STRtree([r['l'] for r in _R]);_mk=[(k,i) for k in S['m'] for i in range(len(S['m'][k]))];_mg=[S['m'][k][i] for k,i in _mk];_mt=STRtree(_mg);_wt=STRtree(S['w']);_bl=STRtree([b['g'] for b in BL]);Z=[];jobs=[];why={}
_veh=STRtree([Point(t[1:3]) for t in PT if t[0].startswith('car') or t[0] in('van','lorry','gtruck','firetruck','ambulance')])
for r in _R:
    if r['c']!='lane' or r['l'].length<20 or r['w']>4.6: continue
    for e in(0,-1):
        p=Point(r['l'].coords[e]);L=r['l'].length;h=r['w']/2
        if len(_T.query(p,predicate='dwithin',distance=9))>1: continue
        C=p.buffer(7.5);J=[int(j) for j in _mt.query(C,predicate='intersects')];I=[int(i) for i in _wt.query(C,predicate='intersects')]
        if len(J)!=1 or not I: why['m/w']=why.get('m/w',0)+1;continue
        m=_mg[J[0]].intersection(C);w=unary_union([S['w'][i] for i in I]).intersection(C);ln=r['l'] if e else LineString(list(r['l'].coords)[::-1]);a=ln.interpolate(L-7);b=ln.interpolate(L);
        q=ln.interpolate(L-2.5);d=(b.x-q.x,b.y-q.y);n=math.hypot(*d) or 1;d=(d[0]/n,d[1]/n)
        s0=_ss(ln,L-7.5,L).buffer(h,cap_style=2)
        if m.area>1.3*s0.intersection(C).area+4: why['wide']=why.get('wide',0)+1;continue             # a place to turn stays
        # how far the paving runs on beyond the point of the line
        x=LineString([(b.x-d[0]*3,b.y-d[1]*3),(b.x+d[0]*6,b.y+d[1]*6)]).intersection(m.buffer(.02));reach=max((LineString([(b.x-d[0]*3,b.y-d[1]*3),v]).length for g in getattr(x,'geoms',[x]) if g.geom_type=='LineString' for v in g.coords),default=0)-3
        cap=min(reach,1.2);cp=(b.x+d[0]*cap,b.y+d[1]*cap);bey=Polygon([(cp[0]-d[1]*h,cp[1]+d[0]*h),(cp[0]+d[1]*h,cp[1]-d[0]*h),(cp[0]+d[1]*h+d[0]*1.4,cp[1]-d[0]*h+d[1]*1.4),(cp[0]-d[1]*h+d[0]*1.4,cp[1]+d[0]*h+d[1]*1.4)])
        if bey.intersection(w.union(m)).area<.62*bey.area or bey.intersection(w).area<.25*bey.area: why['open']=why.get('open',0)+1;continue
        st=LineString(list(_ss(ln,L-9,L).coords)+[cp] if cap>.05 else _ss(ln,L-9,L+cap).coords).buffer(h,cap_style=2,join_style=1);odd=m.symmetric_difference(st.intersection(C)).area
        if odd<.9: why['neat']=why.get('neat',0)+1;continue
        jobs.append((J[0],I,C,st,cp,d,h,p,r.get('n')))
kill=[];ned=[];nbo=[]
for j,I,C,st,cp,d,h,p,nm in jobs:
    k,i=_mk[j];g=S['m'][k][i];C2=C.buffer(-1.2);U=unary_union([S['w'][x] for x in I if S['w'][x] is not None]+[g]).intersection(C)
    S['w']+=[] ;stC=st.intersection(U.buffer(.05));o=g.intersection(C2);new=unary_union([g.difference(C2).buffer(.01),stC.intersection(C2).buffer(.01)]);new=max(_pp(new.buffer(.01).buffer(-.01)),key=lambda v:v.area);S['m'][k][i]=new
    left=unary_union([o.difference(stC)]+[]).buffer(.01)
    tgt=max(I,key=lambda x:S['w'][x].buffer(.2).intersection(left.buffer(.3)).area);un=unary_union([S['w'][tgt].buffer(.01),left]).buffer(-.01).difference(new);_q=sorted(_pp(un,.4),key=lambda v:-v.area);S['w'][tgt]=_q[0];S['w']+=_q[1:]
    for x in I:
        if x!=tgt and S['w'][x].intersects(new): _q=sorted(_pp(S['w'][x].difference(new),.4),key=lambda v:-v.area) or [S['w'][x]];S['w'][x]=_q[0];S['w']+=_q[1:]
    kill.append(C2);b=new.boundary.intersection(C2);W_=unary_union([S['w'][x] for x in I]);cl=LineString([(cp[0]-d[1]*h,cp[1]+d[0]*h),(cp[0]+d[1]*h,cp[1]-d[0]*h)]);b=b.difference(cl.buffer(.12)).intersection(W_.buffer(.06));b=shapely.line_merge(b) if b.geom_type=='MultiLineString' else b
    ned+=[v for v in getattr(b,'geoms',[b]) if v.geom_type=='LineString' and v.length>.25];nbo.append(cl);Z.append([round(p.x,1),round(p.y,1),11])
K=unary_union(kill);shapely.prepare(K)
def _cut(L_):
    o=[]
    for g in L_:
        if K.intersects(g): d=g.difference(K);o+=[v for v in getattr(d,'geoms',[d]) if v.geom_type=='LineString' and v.length>.25]
        else: o.append(g)
    return o
S['ed'][:]=_cut(S['ed'])+ned;S['bo'][:]=[g for g in S['bo'] if not K.contains(g.centroid)]+nbo
S['mo'][:]=[g for g in S['mo'] if not(g.length<9 and K.contains(g.centroid))]
print('lane ends made straight',len(jobs),why);json.dump(Z,open('/tmp/bt/z257.json','w'))
