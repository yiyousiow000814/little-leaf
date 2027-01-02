# kerbs: a small gap in the kerb where the carriageway has a tooth is closed with one straight stone; hand fixes
import math,json,shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,substring,linemerge
_src=open('/tmp/h/list271.py').read();exec(_src[_src.index('def _pp'):_src.index("r=min((r for r in RD")])
_E=[g for g in S['ed'] if g.length>1.2];_M=[(k,i) for k,v in S['m'].items() for i in range(len(v))];_MT=shapely.STRtree([S['m'][k][i] for k,i in _M]);_WT=shapely.STRtree(S['w']);_nw=len(S['w'])
_LT=shapely.STRtree(_oth:=[g for k in('bo','mo') for g in S[k]]);_ends=[];
for g in _E: _ends+=[Point(g.coords[0]),Point(g.coords[-1])]
_ET=shapely.STRtree(_ends);_AT=shapely.STRtree(_aa:=[a['g'] for a in AR if a['k'] in('parking','yard','court','court_d','sandlot','asphalt','dvg','dvp','dvb','dvs','plaza','deck','pier','snowlot')]);_FT=shapely.STRtree(S['f']);_edT=shapely.STRtree(S['ed'])
_DP=shapely.STRtree([Point(p[1],p[2]) for p in PT if p[0].startswith('drop')]);z272=[];_tt=[];z272b=[];_cm={};_cw={};done=set()
for i,p in enumerate(_ends):
    for j in _ET.query(p,'dwithin',distance=2.3):
        q=_ends[j];d=p.distance(q)
        if j<=i or d<.25 or i in done or j in done: continue
        ch=LineString([p,q]);mid=ch.interpolate(.5,True)
        if len(_LT.query(ch.buffer(.6),'intersects')) or len(_AT.query(ch,'dwithin',distance=.8)) or len(_FT.query(ch,'dwithin',distance=.8)): continue
        if len(_DP.query(mid,'dwithin',distance=3.4)): continue
        if any(S['ed'][t].distance(mid)<.05 for t in _edT.query(mid,'dwithin',distance=.05)): continue
        ms=[t for t in _MT.query(ch,'dwithin',distance=.3)]
        if len(ms)!=1: continue
        k,t=_M[ms[0]];m=S['m'][k][t]
        lo=_pp(shapely.clip_by_rect(m,mid.x-9,mid.y-9,mid.x+9,mid.y+9).buffer(0),.1);rg=[x for l_ in lo for x in [l_.exterior]+list(l_.interiors)]
        if not rg: continue
        b=min(rg,key=lambda r:r.distance(p)+r.distance(q));b=LineString(b.coords);u,v=sorted((b.project(p),b.project(q)));arc=substring(b,u,v)
        if arc.length>b.length/2: arc=LineString(list(substring(b,v,b.length).coords)+list(substring(b,0,u).coords)[1:])
        if b.distance(p)>.25 or b.distance(q)>.25 or arc.length>7 or arc.length<.3: continue
        tooth=Polygon(list(arc.coords)+[arc.coords[0]]).buffer(0) if len(arc.coords)>2 else Polygon()
        out=unary_union(_pp(tooth.intersection(shapely.clip_by_rect(m,mid.x-9,mid.y-9,mid.x+9,mid.y+9).buffer(0)),.01) or [Polygon()]);inn=unary_union(_pp(tooth.difference(shapely.clip_by_rect(m,mid.x-9,mid.y-9,mid.x+9,mid.y+9).buffer(0)),.01) or [Polygon()])
        if out.area>3 or inn.area>3: continue
        if arc.length<1.25*d:
            if arc.length>1.4 or d>.6: S['ed'].append(arc);done|={i,j};z272b.append([round(mid.x,1),round(mid.y,1),round(arc.length,1)])
            continue
        A_=_cm.setdefault((k,t),([],[]))
        if not out.is_empty: A_[0].append(out.buffer(.02))
        if not inn.is_empty: A_[1].append(inn.buffer(.02))
        if not inn.is_empty:
            for w in _WT.query(inn,'intersects'): _cw.setdefault(w,([],[]))[0].append(inn.buffer(.02))
        if not out.is_empty:
            o2=out.buffer(.12);ws=_WT.query(o2,'intersects')
            if len(ws): _cw.setdefault(max(ws,key=lambda w:shapely.clip_by_rect(_WT.geometries[w],*o2.bounds).buffer(0).intersection(o2).area),([],[]))[1].append(out.buffer(.03))
        _tt.append(unary_union([out,inn]).buffer(.06).difference(ch.buffer(.02)));S['ed'].append(ch);done|={i,j};z272.append([round(mid.x,1),round(mid.y,1),round(d,2),round(out.area,2),round(inn.area,2)])
def _ap(g,c):
    if c[0]: g=max(_pp(g.difference(unary_union(c[0])),.05),key=lambda x:x.area,default=g)
    if c[1]: g=max(_pp(unary_union([g]+c[1])),key=lambda x:x.area)
    return g
for (k,t),c in _cm.items(): S['m'][k][t]=_ap(S['m'][k][t],c)
for w,c in _cw.items(): S['w'][w]=_ap(S['w'][w],c)
_TT=shapely.STRtree(_tt);_ne=[]
for g in S['ed']:
    h_=_TT.query(g,'intersects') if len(_tt) else []
    if len(h_)==0: _ne.append(g)
    else: _ne+=_ls(g.difference(unary_union([_tt[t] for t in h_])),.12)
S['ed'][:]=_ne
print('kerb line continued',len(z272b),z272b[:5]);print('kerb gaps closed',len(z272),sorted(z272,key=lambda q:-q[3]-q[4])[:20]);json.dump(z272,open('/tmp/bt/z272.json','w'))
def chord(a,b,wd=1.8,R=3.2):
    # the kerb from a to b becomes one straight line, pavement behind it
    c=LineString([a,b]);d=c.buffer(R,cap_style=2);ms=[(k,i,g) for k,v in S['m'].items() for i,g in enumerate(v) if g.intersects(d)];M=unary_union([shapely.clip_by_rect(g,*d.bounds).buffer(0) for _,_,g in ms])
    sd=[c.buffer(s*R,single_sided=True) for s in(1,-1)];sd.sort(key=lambda q:-q.intersection(M).area);road,off=sd
    k,i,g=max(ms,key=lambda o:o[2].intersection(d).area);x=off.intersection(M);y=road.difference(M)
    for K,I,G in ms:
        if G.intersects(off): S['m'][K][I]=max(_pp(G.difference(off)),key=lambda q:q.area)
    S['m'][k][i]=max(_pp(unary_union([S['m'][k][i].buffer(.01),y.buffer(.02)]).buffer(-.01)),key=lambda q:q.area)
    side=1 if c.buffer(R,single_sided=True).equals(off) or c.buffer(R,single_sided=True).intersection(off).area>1 else -1
    st=c.buffer(side*wd,single_sided=True).union(x);st=st.difference(unary_union([b_['g'].buffer(.1) for b_ in BL if b_['g'].distance(st)<1]+[S['m'][k][i]]))
    ws=[j for j,g in enumerate(S['w']) if g.intersects(c.buffer(R))]
    for j in ws: S['w'][j]=max(_pp(S['w'][j].difference(road),.1),key=lambda q:q.area,default=S['w'][j])
    j=max(ws,key=lambda j:S['w'][j].intersection(st.buffer(.2)).area);S['w'][j]=max(_pp(unary_union([S['w'][j].buffer(.02),st.buffer(.02)]).buffer(-.02)),key=lambda q:q.area)
    for q in range(len(S['ed'])-1,-1,-1):
        if S['ed'][q].intersects(d): z=_ls(S['ed'][q].difference(d),.15);S['ed'][q:q+1]=z
    S['ed'].append(c);print('chord',[round(v) for v in a],round(x.area,1),round(y.area,1))
chord((18570.2,7376.35),(18576.5,7369.65))
# 东望港: even edges round the bend of the path beside the tanks
p_=Point(16375.6,5376.9);r=min((r for r in RD if not r.get('gone') and r['c']=='path'),key=lambda r:r['l'].distance(Point(16375.2,5378.3)));l=r['l'];s_=l.project(Point(16375.2,5378.3));a_,b_=s_-3,s_+3
sm=_chk([l.interpolate(a_).coords[0],l.interpolate(s_).coords[0],l.interpolate(b_).coords[0]]);r['l']=LineString(list(substring(l,0,a_).coords)[:-1]+list(sm)+list(substring(l,b_,l.length).coords)[1:]);l=r['l']
D_=substring(l,max(0,s_-7),s_+4).buffer(3.4,cap_style=2);n_=l.buffer(1.62).intersection(D_);i_=max(range(len(S['f'])),key=lambda i:S['f'][i].intersection(D_).area if S['f'][i].intersects(D_) else 0);print('bend path w',r['w'],round(S['f'][i_].intersection(D_).area,1),round(n_.area,1))
S['f'][i_]=max(_pp(unary_union([S['f'][i_].difference(D_).buffer(.02),n_.buffer(.02)]).buffer(-.02)),key=lambda q:q.area)
