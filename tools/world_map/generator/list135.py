# houses that stand on the pavement get a shallower front, so that the pavement runs on past them; kerb and paving are drawn through
import math
import numpy as np,shapely
from shapely.geometry import Point,Polygon,LineString,box
from shapely.affinity import rotate,translate
from shapely.ops import unary_union,substring,linemerge
from shapely.strtree import STRtree
def _rect(q): return translate(rotate(box(-q[2]/2,-q[3]/2,q[2]/2,q[3]/2),q[4],origin=(0,0),use_radians=True),q[0],q[1])
_B=[b for b in BL if b.get('k') not in('footbridge','arcade','canopy','castlegate','silo') and b.get('parts')];_BT=STRtree([b['g'] for b in _B]);_WT=STRtree(S['w']);_rr=[r for r in RD if not r.get('gone') and r['c'] in('street','main','lane') and r['l'].length>=20]
_need={};_run=[]
for ri,r in enumerate(_rr):
    s=np.arange(1,r['l'].length-1,1.);p=shapely.line_interpolate_point(r['l'],s);q=shapely.line_interpolate_point(r['l'],s+.5);dx=shapely.get_x(q)-shapely.get_x(p);dy=shapely.get_y(q)-shapely.get_y(p);n=np.hypot(dx,dy)+1e-9
    for sd in(-1,1):
        hit=set();cov=None
        for f in(.7,):
            o=sd*(r['w']/2+f);P=shapely.points(shapely.get_x(p)-dy/n*o,shapely.get_y(p)+dx/n*o);a,bb=_BT.query(P,predicate='intersects')
            c=set(_WT.query(P,predicate='intersects')[0].tolist());cov=c if cov is None else cov&c
            for i,j in zip(a,bb):
                k=[t for t in range(max(0,i-25),min(len(P),i+26)) if t in c]
                if any(t<i for t in k) and any(t>i for t in k): hit.add(int(i));_need.setdefault(int(j),set()).add((ri,sd))
        if hit:
            for i in sorted(hit):
                u=max([t for t in range(max(0,i-25),i) if t in cov],default=i-3);v=min([t for t in range(i+1,min(len(s),i+26)) if t in cov],default=i+3);_run.append((ri,sd,float(s[max(0,u)]),float(s[min(len(s)-1,v)])))
print('houses on the pavement',len(_need))
_PT=STRtree([Point(p[1:3]) for p in PT]);_cut=0;_small=[];_kinds={}
for j,rs in _need.items():
    b=_B[j];old=b['g'];parts=[list(q) for q in b['parts']]
    for ri,sd in rs:
        r=_rr[ri];tw=r['w']/2+(1.25 if r['c']=='lane' else 1.6);Z=r['l']
        for q in parts:
            for _ in range(2):
                R=_rect(q);dd=Z.distance(R)
                if dd>=tw-.02: break
                # the side that looks at the road
                c,sn=math.cos(q[4]),math.sin(q[4]);sides=[(1,0,q[2]/2),(-1,0,q[2]/2),(0,1,q[3]/2),(0,-1,q[3]/2)]
                m=Z.interpolate(Z.project(Point(q[0],q[1])));vx,vy=m.x-q[0],m.y-q[1];L=math.hypot(vx,vy) or 1
                best=max(sides,key=lambda t:((t[0]*c-t[1]*sn)*vx+(t[0]*sn+t[1]*c)*vy)/L);nx,ny=best[0]*c-best[1]*sn,best[0]*sn+best[1]*c
                e=min(3.2,(tw-dd)/max(.6,(nx*vx+ny*vy)/L));k=2 if best[0] else 3
                o9=b.setdefault('_o',{}).setdefault((parts.index(q),k),q[k]);e=min(e,max(0,3.0-(o9-q[k])))
                if e<=.02: break
                if q[k]-e<3.6: _small.append((b['k'],b.get('a'),round(q[k],1),round(e,1)));e=max(0,q[k]-3.6)
                if e<=0: break
                side=(q[0]+nx*best[2],q[1]+ny*best[2]);q[k]-=e;q[0]-=nx*e/2;q[1]-=ny*e/2;_cut+=1
                if b.get('door') and abs((b['door'][0]-side[0])*nx+(b['door'][1]-side[1])*ny)<.7: b['door']=(b['door'][0]-nx*e,b['door'][1]-ny*e)
                for i in _PT.query(R.buffer(1.6),predicate='intersects'):
                    p=PT[int(i)];t=(p[1]-side[0])*nx+(p[2]-side[1])*ny
                    if (-1.3<t<1.5 or p[0].startswith('awning') and -2.2<t<1.5) and all(u is best or (p[1]-q[0]-nx*e/2)*(u[0]*c-u[1]*sn)+(p[2]-q[1]-ny*e/2)*(u[0]*sn+u[1]*c)-u[2]<t+(e if 0 else 0)+.05 for u in sides) and abs((p[1]-side[0])*-ny+(p[2]-side[1])*nx)<(q[3] if k==2 else q[2])/2+.3 and p[0] not in('grate','lamp','lampp','bench','hydrant','busbox','bs_old','kbay','car','car_w','car_r','car_y','car_g','car_v','car2') and not p[0].startswith('zeb'): PT[int(i)]=(p[0],p[1]-nx*e,p[2]-ny*e,*p[3:]);_kinds[p[0]]=_kinds.get(p[0],0)+1
    b['parts']=[tuple(q) for q in parts];b['g']=unary_union([_rect(q) for q in parts])
print('fronts set back',_cut,'too shallow',_small[:8],'moved with them',_kinds)
# paving and kerb
_BG=STRtree([b['g'] for b in BL if b.get('k') not in('footbridge','arcade','canopy','castlegate')]);_bg=[b['g'] for b in BL if b.get('k') not in('footbridge','arcade','canopy','castlegate')];_M=[g for m in S['m'] for g in S['m'][m]];_MT=STRtree(_M);_new=[]
for ri,sd,a,c in sorted(set(_run)):
    r=_rr[ri];l=substring(r['l'],max(0,a-1.5),min(r['l'].length,c+1.5))
    if l.length<1: continue
    w=r['w']/2+(1.35 if r['c']=='lane' else 1.7);g=l.buffer(sd*w,single_sided=True,cap_style=2).difference(l.buffer(r['w']/2-.03,cap_style=2))
    g=g.difference(unary_union([_bg[int(i)] for i in _BG.query(g)])).difference(unary_union([_M[int(i)] for i in _MT.query(g)]));_new+=[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>.15]
U=unary_union([g.buffer(.04) for g in _new]);U=[u for u in getattr(U,'geoms',[U])]
_wt=STRtree(S['w']);_ht={int(i) for u in U for i in _wt.query(u,predicate='dwithin',distance=.1)};z=unary_union([g.buffer(.06) for g in U]+[S['w'][i].buffer(.06) for i in _ht]).buffer(-.06)
S['w'][:]=[g for i,g in enumerate(S['w']) if i not in _ht]+[Polygon(k.exterior,[h for h in k.interiors if Polygon(h).area>1]) for k in getattr(z,'geoms',[z])]
_ET=STRtree(S['ed']);_ne=0
for u in U:
    k=[int(i) for i in _MT.query(u,predicate='dwithin',distance=.3)]
    e=unary_union([_M[i].boundary for i in k]).intersection(u.buffer(.3)) if k else None
    if e is None or e.is_empty: continue
    e=e.difference(unary_union([S['ed'][int(i)] for i in _ET.query(u.buffer(1))]).buffer(.35)) if len(_ET.query(u.buffer(1))) else e
    e=linemerge(e) if e.geom_type=='MultiLineString' else e
    for v in getattr(e,'geoms',[e]):
        if v.geom_type=='LineString' and v.length>1: S['ed'].append(v);_ne+=1
print('paving',len(U),round(sum(u.area for u in U)),'kerb pieces',_ne)
# the house at the river end of 西大路 stands on the pavement and over the water: both ends back
_b=[b for b in BL if b.get('a')==('河畔小路',25) and b['parts'][0][3]>12.5]
for b in _b:
    x,y,w,h,a,*t=b['parts'][0];ux,uy=-math.sin(a),math.cos(a);x-=ux*(1.7-.9)/2;y-=uy*(1.7-.9)/2;b['parts']=[(x,y,w,h-2.6,a,*t)];b['g']=_rect(b['parts'][0]);b['door']=(b['door'][0]-ux*1.7,b['door'][1]-uy*1.7);r=min((r for r in _rr if r.get('n')=='河畔小路'),key=lambda r:r['l'].distance(b['g']));s0=r['l'].project(b['g'].centroid);l=substring(r['l'],s0-14,s0+14);sd=1 if LineString([l.coords[0],l.coords[-1]]).length and ((l.coords[-1][0]-l.coords[0][0])*(b['g'].centroid.y-l.coords[0][1])-(l.coords[-1][1]-l.coords[0][1])*(b['g'].centroid.x-l.coords[0][0]))>0 else -1
    g=l.buffer(sd*(r['w']/2+3.2),single_sided=True,cap_style=2).difference(b['g'].buffer(.02)).difference(unary_union([m for m in _M if m.distance(b['g'])<30]));g=unary_union([u for u in getattr(g,'geoms',[g]) if u.distance(b['g'])<3]);k=[i for i,q in enumerate(S['w']) if q.distance(g)<.1];z=unary_union([g.buffer(.06)]+[S['w'][i].buffer(.06) for i in k]).buffer(-.06);S['w'][:]=[q for i,q in enumerate(S['w']) if i not in k]+list(getattr(z,'geoms',[z]));print('house 25',b['parts'][0][:5],round(g.area))
