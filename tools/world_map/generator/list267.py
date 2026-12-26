# the edges of footpaths run evenly beside the middle of the path: bumps, bites and leftover strips go
import math,json,shapely
import numpy as np
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union,substring
def _pp(g,a=0): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
_R=[r for r in RD if not r.get('gone') and r['l'].length>2];_T=shapely.STRtree([r['l'] for r in _R]);_f=shapely.STRtree(S['f']);_new={};_EX=[]
_OB=[b['g'].buffer(.1) for b in BL]+[a['g'] for a in AR if a['k'] in('water','pond','lake','pool','paddy','garden','jgarden','veg','vegbed','pkisle','parking','stall_s')]+[l['l'].buffer(.15) for l in LN if l['k'] in('wall','fence','hedge','stonewall','whitewall','lowwall','mudwall','adobewall','hoard','rope')]+[r['l'].buffer(2.2) for r in W['rails']]+[g for m in S['m'].values() for g in m]+list(S['w'])
_O=shapely.STRtree(_OB);_YA=shapely.STRtree([a['g'] for a in AR if a['k'] in('plaza','pkwalk','asphalt','deck','pier','platform','step','parking')]);z267=[];n=[0]*4
def med(a,k):
    p=np.pad(a,k,mode='edge');return np.median(np.lib.stride_tricks.sliding_window_view(p,2*k+1),axis=1)
def rough(g,z):
    # how angular the edge is: a smooth bend spreads its turn over many steps, a corner or a notch does not
    b=g.boundary.intersection(z);b=shapely.line_merge(b) if b.geom_type=='MultiLineString' else b;e=0
    for q in getattr(b,'geoms',[b]):
        if q.geom_type!='LineString' or q.length<2: continue
        m=max(3,int(q.length/.7));c=shapely.get_coordinates(shapely.line_interpolate_point(q,np.linspace(0,q.length,m+1)));v=np.diff(c,axis=0);a=np.arctan2(v[:,1],v[:,0]);da=(np.diff(a)+math.pi)%(2*math.pi)-math.pi;e+=float((da**2).sum())
    return e,len(_pp(g.intersection(z),.3))
rej=[]
for r in _R:
    if r['c'] not in('path','alley','trail','ped') or r['l'].length<9 or any(r.get(k) for k in('tn','un')): continue
    l=r['l'];h=r['w']/2;L=l.length;N=int(L/.5);t=np.linspace(0,L,N+1);P=list(shapely.line_interpolate_point(l,t))
    near=[_R[i]['l'] for i in _T.query(l,'dwithin',distance=h+4) if _R[i] is not r];ok=np.array([4<v<L-4 for v in t])
    if near: d=shapely.distance(np.array(P,object),unary_union(near));ok&=d>h+3.6
    for k in('br','oa','ov'):
        for z in r.get(k) or []:
            try: ok&=~((t>float(z[0])-3)&(t<float(z[1])+3))
            except Exception: ok[:]=False
    if len(_YA.geometries): _q=np.zeros(N+1,bool);_q[_YA.query(np.array(P,object),'dwithin',distance=h+.35)[0]]=True;ok&=~_q
    if ok.sum()<16: continue
    fi=[i for i in _f.query(l.buffer(h),'intersects')];
    if not fi: continue
    _bb=l.buffer(h+5).bounds;g=unary_union([shapely.clip_by_rect(_new.get(i,S['f'][i]).buffer(0),*_bb) for i in fi]).buffer(0).intersection(l.buffer(h+4.5));nx=np.zeros(N+1);ny=np.zeros(N+1);OL=np.full(N+1,np.nan);OR=np.full(N+1,np.nan)
    J0=np.nonzero(ok)[0];PA=shapely.get_coordinates(shapely.line_interpolate_point(l,np.maximum(0,t-.6)));PB=shapely.get_coordinates(shapely.line_interpolate_point(l,np.minimum(L,t+.6)));q_=np.hypot(*(PB-PA).T);q_[q_==0]=1;nx=-(PB-PA)[:,1]/q_;ny=(PB-PA)[:,0]/q_;PC=shapely.get_coordinates(np.array(P,object))
    for sg,A in((1,OL),(-1,OR)):
        ln=shapely.linestrings(np.stack([PC[J0],PC[J0]+np.stack([nx[J0],ny[J0]],1)*sg*(h+4)],1));x=shapely.intersection(ln,g)
        for j,z in zip(J0,x):
            v=[u.length for u in getattr(z,'geoms',[z]) if u.geom_type=='LineString' and u.length and u.distance(P[j])<.05]
            if v: A[j]=v[0]
    good=ok&~np.isnan(OL)&~np.isnan(OR);J=np.nonzero(good)[0]
    if len(J)<16: continue
    for run in np.split(J,np.nonzero(np.diff(J)!=1)[0]+1):
        if len(run)<16: continue
        a,b=OL[run],OR[run];ma=np.clip(med(a,9),h*.7,h*1.4);mb=np.clip(med(b,9),h*.7,h*1.4);dv=np.maximum(abs(a-ma),abs(b-mb));bad=np.nonzero(dv>.28)[0]
        if not len(bad): continue
        for grp in np.split(bad,np.nonzero(np.diff(bad)>8)[0]+1):
            i0,i1=max(0,grp[0]-5),min(len(run)-1,grp[-1]+5)
            if i1-i0<6 : continue
            # begin and end where the edge is even
            wl=ma[i0:i1+1].copy();wr=mb[i0:i1+1].copy();m=len(wl)
            for e,(q0) in((0,i0),(m-1,i1)):
                for w_,raw in((wl,a[q0]),(wr,b[q0])):
                    if abs(raw-w_[e])<.8:
                        for c in range(min(5,m)): k=c if e==0 else m-1-c;w_[k]=raw+(w_[k]-raw)*c/5
            js=run[i0:i1+1];c=[(P[j].x,P[j].y) for j in js];lf=[(p[0]+nx[j]*v,p[1]+ny[j]*v) for p,j,v in zip(c,js,wl)];rt=[(p[0]-nx[j]*v,p[1]-ny[j]*v) for p,j,v in zip(c,js,wr)]
            nw=unary_union([shapely.MultiPoint([lf[q],lf[q+1],rt[q+1],rt[q]]).convex_hull.buffer(.012) for q in range(m-1)]);big=max(a[i0:i1+1].max(),b[i0:i1+1].max())+.12
            old=LineString(c).buffer(big,cap_style=2)
            if any(_OB[i].intersection(nw).area>_OB[i].intersection(LineString(c).buffer(h*.98,cap_style=2)).area+.05 for i in _O.query(nw,'intersects')): n[1]+=1;continue
            i=max(fi,key=lambda i:_new.get(i,S['f'][i]).intersection(nw).area);G=_new.get(i,S['f'][i]);u=unary_union([G.difference(old.difference(nw)).buffer(.012),nw.buffer(.012)]).buffer(-.012);_z=old.buffer(1.5);u=unary_union([u]+_pp(u.intersection(_z).buffer(.3).buffer(-.31).intersection(old.buffer(.8))));ps=_pp(u,.3)
            if not ps or sorted(v.area for v in ps)[-1]<G.area-old.area-25: n[2]+=1;continue
            _zw=old.buffer(1.2);_e0,_c0=rough(G,_zw);_e1,_c1=rough(shapely.MultiPolygon(ps),_zw)
            if _e1>.75*_e0 or _c1>_c0: p=P[js[m//2]];rej.append([round(p.x,1),round(p.y,1),round(_e0,2),round(_e1,2)]);continue
            _new[i]=max(ps,key=lambda v:v.area);_EX+=[v for v in ps if v is not _new[i] and v.area>1 and any(_R[k]['l'].intersection(v).length>1 for k in _T.query(v,'intersects'))];n[0]+=1;p=P[js[m//2]];z267.append([round(p.x,1),round(p.y,1),round(float(dv[grp].max()),2)])
for i,g in _new.items(): S['f'][i]=g
S['f']+=_EX;print('pieces kept',len(_EX),[round(v.area) for v in _EX])
# bites: the surface is nowhere narrower than the path itself
_nb=0;_f=shapely.STRtree(S['f']);z267b=[]
for r in _R:
    if r['c'] not in('path','alley','trail','ped') or r['l'].length<9 or any(r.get(k) for k in('tn','un')): continue
    l=r['l'];h=r['w']/2;b=substring(l,2.5,l.length-2.5).buffer(h-.03,cap_style=2);fi=[i for i in _f.query(b,'intersects')]
    if not fi: continue
    i=max(fi,key=lambda i:S['f'][i].intersection(b).area);miss=b.difference(unary_union([S['f'][k] for k in fi]))
    for q in _pp(miss,.12):
        if q.area>6 or q.buffer(-.09).is_empty or l.distance(q)<.03 : continue
        if any(hasattr(v,'distance') and v.distance(q)<2 for k in('br','oa','ov') for v in r.get(k) or []) or any(not hasattr(v,'distance') for k in('oa','ov') for v in r.get(k) or []): continue
        q=q.buffer(.06)
        if any(_OB[k].intersection(q).area>.02 for k in _O.query(q,'intersects')): continue
        ps=_pp(unary_union([S['f'][i],q]),.3)
        if len(ps)!=1: continue
        S['f'][i]=ps[0];_nb+=1;z267b.append([round(q.centroid.x,1),round(q.centroid.y,1),round(q.area,2)])
print('bites filled',_nb,sorted(z267b,key=lambda q:-q[2])[:14])
print('left as they were',len(rej));json.dump(rej,open('/tmp/bt/z267r.json','w'));print('edges made even',n[0],'no room',n[1],'pieces',n[2]);json.dump(sorted(z267,key=lambda q:-q[2]),open('/tmp/bt/z267.json','w'))

