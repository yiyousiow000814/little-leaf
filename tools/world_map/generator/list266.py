# service yards behind a pavement get a lowered kerb where lorries drive in
import math,json,shapely
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
_K=('垃圾站','变电','消防','水龙屋','巡守','水厂','净水','污水','泵','厂','电站','维修','修理','车坊','收集','货场','车行','仓库','车库')
_YK={'court','court_d','yard','gravelc','asphalt','deck','slab','sandlot','snowlot','flagst','gravel','plaza'}
_A=[a for a in AR if a['k'] in _YK or a['k'][:2]=='dv'];_AT=shapely.STRtree([a['g'] for a in _A]);_M=[g for v in S['m'].values() for g in v];_MT=shapely.STRtree(_M);_W=shapely.STRtree(S['w']);_F=shapely.STRtree(S['f'])
_B=shapely.STRtree([b['g'] for b in BL]);_L=[l['l'] for l in LN if l['k'] in('whitewall','lowwall','fence','hedge','mudwall','stonewall','adobewall','hoard','rope','rope2','wall')];_LT=shapely.STRtree(_L);_P=[Point(p[1],p[2]) for p in PT];_PT=shapely.STRtree(_P)
_E=shapely.STRtree([Point(r['l'].coords[e][:2]) for r in RD if not r.get('gone') and r['c'] in('lane','street','main','rural','avenue','ave','road') for e in(0,-1)]);_RL=shapely.STRtree([r['l'].buffer(4) for r in RD if not r.get('gone') and r['c'] in('hw','ramp','motorway')]);_ST={'bench','bin','bikes','planter','tuft','stone','blooms','bush','flowerbed','bikerack','pottedtree','box','crate','barrel'}
_n=[0]*4;z266=[];dead=set();seen=set()
for c in [p for p in W['pois'] if any(k in str(p.get('n') or '') for k in _K) and '巴士' not in p['n'] and '精灵' not in p['n']]:
    q=Point(c['x'],c['y']);y=[_A[i] for i in _AT.query(q,'dwithin',distance=4) if _A[i]['k'] in _YK and 40<_A[i]['g'].area<20000]
    if not y: continue
    ya=min(y,key=lambda a:(a['g'].distance(q)>0,a['g'].area));y=ya['g']
    if id(ya) in seen: continue
    seen.add(id(ya));y2=unary_union([y]+[_A[i]['g'] for i in _AT.query(y.buffer(.4),'intersects') if _A[i]['k'][:2]=='dv'])
    ms=[_M[i] for i in _MT.query(y,'dwithin',distance=6.5)]
    if not ms: _n[2]+=1;continue
    if any(m.distance(y2)<.5 and m.buffer(.6).intersection(y2).area>1.2 for m in ms): _n[1]+=1;continue
    if any(PT[i][0] in('dropk','dropw') and LineString([_P[i],(_P[i].x+math.cos(PT[i][3])*7,_P[i].y+math.sin(PT[i][3])*7)]).intersects(y2) for i in _PT.query(y2,'dwithin',distance=8)): _n[1]+=1;continue
    best=None
    for m in ms:
        R=m.exterior;rg=R.intersection(y.buffer(7))
        for part in getattr(rg,'geoms',[rg]):
            if part.is_empty or part.geom_type!='LineString': continue
            s0=0
            while s0<part.length:
                k=part.interpolate(s0);s0+=.7;s=R.project(k);a,b,e=R.interpolate((s-2.4)%R.length),k,R.interpolate((s+2.4)%R.length);d=math.dist(a.coords[0],e.coords[0])
                if d<4.75: continue
                nx,ny=-(e.y-a.y)/d,(e.x-a.x)/d
                if m.contains(Point(k.x+nx,k.y+ny)): nx,ny=-nx,-ny
                ry=LineString([(k.x,k.y),(k.x+nx*7,k.y+ny*7)]);i=ry.intersection(y)
                if i.is_empty or i.length<.5: continue
                D=i.distance(k);w3=LineString([(k.x+nx*.3,k.y+ny*.3),(k.x+nx*(D+4),k.y+ny*(D+4))]).buffer(2.3,cap_style=2)
                if w3.intersection(y).area<12 or _B.query(w3,'intersects').size or _LT.query(w3,'intersects').size or _RL.query(k,'intersects').size: continue
                if not any(S['w'][j].distance(k)<.4 for j in _W.query(k,'dwithin',distance=.4)): continue
                C=[(PT[j][0],_P[j].distance(k),j) for j in _PT.query(k,'dwithin',distance=10)]
                if any(t[:3]=='zeb' and x<6.5 or t in('xing','stopline','signal','giveway') and x<6 or t=='tactile' and x<5 or t[:3]=='bs_' and x<9.5 for t,x,_ in C): continue
                hard=[(t,j) for t,x,j in C if _P[j].distance(w3)<.5 and t not in _ST and t not in('grate','drain','stain','ruts','arrow')]
                if any(t in('hydrant','lamp','gaslamp','pole','pylon','psign','sign') or t[:2]=='sp' or t[:3]=='car' for t,j in hard): continue
                v=k.distance(y.centroid)+D+2*len(hard)+(6 if _E.query(k,'dwithin',distance=7).size else 0)
                if best is None or v<best[0]: best=(v,k,nx,ny,D,w3,[j for t,x,j in C if _P[j].distance(w3)<.4 and t in _ST])
    if not best: _n[3]+=1;print('  none',c['n'],round(q.x),round(q.y));continue
    v,k,nx,ny,D,w3,rm=best;dead|=set(rm);PT.append(('dropw',round(k.x+nx*1.45,2),round(k.y+ny*1.45,2),round(math.atan2(ny,nx),4),1));_n[0]+=1;z266.append([round(k.x,1),round(k.y,1)])
    gap=w3.difference(unary_union([y]+[S['w'][j] for j in _W.query(w3,'intersects')]+[S['f'][j] for j in _F.query(w3,'intersects')]+ms))
    if .15<gap.area<25: u=unary_union([y.buffer(.03),gap.buffer(.03)]).buffer(-.03);ya['g']=u if u.geom_type=='Polygon' else max(u.geoms,key=lambda g:g.area)
PT[:]=[p for i,p in enumerate(PT) if i not in dead]
print('lowered kerbs',_n[0],'open already',_n[1],'no road near',_n[2],'no room',_n[3]);json.dump(z266,open('/tmp/bt/z266.json','w'))
