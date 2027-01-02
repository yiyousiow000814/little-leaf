"""Surveyed waterfronts. Heights are absolute metres; XY is the original map."""
from collections import Counter
from functools import lru_cache
from math import atan2,ceil,cos,dist,hypot,pi,sin,tau
from pathlib import Path
from random import Random
import json

import numpy as np
import shapely as sh
from shapely.geometry import LineString,Point,shape

from mesh import Frame,shade
from streets import _geometry,_triangles
import coast_port as port
from harbour_props import coral

BOATS=set('boat rowboat sailer trawler tug fireboat waterbus ferryboat ferryboat_s coaster lighter reefer dhow punt outrig dinghy'.split())
KINDS=set('boat rowboat sailer net trawler tug fireboat waterbus ferryboat ferryboat_s coaster lighter reefer dhow punt outrig dinghy buoy bollard ladder netrack ropecoil fishbox lifering drift portcrane hoist fishtable potstack lifejk anchor quaystep hull winch kelprack oars sailrolls sailcloth coral_a coral_b coral_c coral_d shells'.split())
PLOTS={'pier','quay','deck','reef','sandbar','shoal','riprap'}
KINDS.update('crane crane_b gantry pipearm scrap chute steam saltheap saltsack'.split())
KINDS.update(('cargoship','barge','stscrane'))
WOOD={'松木板':'b89061','涂焦油的木板':'735745','红木板':'a96d4f','竹排':'c8ad6a','旧灰木板':'91887b'}
STONE={'混凝土':'a7a598','石块':'a59684','珊瑚石':'dec59c'}


def _read(D,name):
    return json.loads((D/'地图'/name).read_bytes())


def _rows(D,name):
    for item in _read(D,name+'.geojson')['features']:
        yield item['properties'],shape(item['geometry'])


@lru_cache(maxsize=4)
def _plots(D):
    return [(p['kind'],g.buffer(0).simplify(.057)) for p,g in _rows(D,'地块')
            if p['kind'] in PLOTS or (p['kind']=='step' and D.name=='旧城区')]


def _level(k,topo,x,y):
    # Water houses sit at 1.60. Keep the continuous planks below their sill.
    h=topo.z(x,y)
    if topo._dir.parent.name=='西湾村' and k in ('deck','pier'):
        # The same longitudinal profile drives every cross-section, including
        # the joint and both edges. Never drape boards over the grass below.
        h=np.full_like(h,1.55,dtype=float)
        for a,axis,height in topo.slipways:
            dx,dy=x-a[0],y-a[1]
            u=(dx*axis[0]+dy*axis[1])/(axis@axis)
            side=np.abs(dx*axis[1]-dy*axis[0])/np.linalg.norm(axis)
            mask=(side<5.2)&(u>=.58)&(u<1.04)
            h=np.where(mask,1.55+(height-1.49)*(1-topo._fade(u,.58,1.)),h)
        return h
    if k=='deck':
        h=np.where(h<0,1.55,h+.055)
        if topo._dir.parent.name=='灯河港':
            h=np.where(y<12920,1.55,h)
    else:
        h=np.maximum(1.55,h+.055)
    if not topo.wet.is_empty:
        h=np.where(sh.contains_xy(topo.wet,x,y),np.maximum(h,topo.water(x,y)+.31),h)
    return h


def surface(D,topo):
    """Return the scalar floor sampler for harbour fixtures, shops and lamps."""
    rows=[(k,g.buffer(.418)) for k,g in _plots(Path(D)) if k in ('pier','deck','quay')]
    if not rows:
        return topo.z
    tree=sh.STRtree([g for k,g in rows])
    cap=None
    if Path(D).name=='灯河港':
        from _reg_docks import wall_surface
        cap=wall_surface(topo)
    def sample(x,y):
        h=topo.z(x,y)
        if cap is not None:
            h=max(h,cap(x,y))
        indices=tree.query(Point(x,y),predicate='intersects')
        return max(float(_level(rows[i][0],topo,x,y)) for i in indices) if len(indices) else h
    return sample


def _skin(obj,key,c,level,spacing=2.6,solid=True):
    tris=_triangles(obj,spacing)
    if not len(tris):
        return
    x,y=tris.reshape(-1,2).T
    z=level(x,y)
    _geometry(key,np.dstack((tris,z.reshape(-1,3))),c,solid)


# These guide lines only orient the individual boards along the bends.
# The survey polygon, including every landing, clips the actual walkable mesh.
_ISLAND=[
 [(6966,15117),(6973,15153),(6981,15173),(6995,15197),(7004,15206),(7015,15214),
  (7033,15223),(7054,15230),(7074,15235),(7108,15240),(7142,15248),(7160,15250),
  (7175,15249),(7185,15246),(7195,15240),(7202,15232),(7219,15201),(7224,15184)],
 [(7003,15206),(6994,15229),(6986,15242),(6978,15249),(6960,15261),(6952,15268),
  (6942,15281),(6935,15292),(6931,15302),(6929.5,15310),(6931,15319),(6938,15340)],
 [(7108,15240),(7116.5,15271),(7118,15280),(7116,15296),(7111,15313),(7102,15330),
  (7093,15339),(7075,15352),(7058,15360),(7040,15363),(7010,15364)],
 [(7102,15330),(7125,15348),(7138,15360),(7150,15374),(7168,15398)],
 [(7160,15250),(7176,15272),(7183,15281),(7199,15291),(7219,15299),(7232,15303),
  (7244,15304),(7255,15302),(7280,15294)]]
_YEFENG=[[(6749,15315),(6737.9,15345),(6738,15381),(6736,15393)],
         [(6723,15337.6),(6737.9,15345)],[(6714,15389),(6758,15396)]]


def _boards(g,level,c,rng,guide=None,bamboo=False):
    # Equidistant cuts between board centres fan the planks around curves.
    step=.159 if bamboo else .257
    if guide is None:
        verts=list(g.minimum_rotated_rectangle.exterior.coords)
        a,b=max(zip(verts,verts[1:]),key=lambda ab:dist(*ab))
        center=np.asarray(g.centroid.coords[0])
        v=(np.asarray(b)-np.asarray(a))*.51
        guide=[[center-v,center+v]]
    lines=[LineString(path) for path in guide]
    pts=np.concatenate([sh.get_coordinates(sh.line_interpolate_point(line,np.arange(.03,line.length,step)))
                        for line in lines])
    if len(pts)<2:
        return
    cells=sh.get_parts(sh.voronoi_polygons(sh.multipoints(pts),extend_to=g.envelope))
    boards=sh.intersection(sh.buffer(cells,-.006,join_style='mitre'),g)
    boards=boards[sh.area(boards)>.012]
    tris,idx=sh.get_parts(sh.constrained_delaunay_triangles(sh.segmentize(boards,2.35)),return_index=True)
    if not len(idx):
        return
    xy=sh.get_coordinates(tris).reshape(-1,4,2)[:,[0,2,1]]
    t=xy.reshape(-1,2).T
    v=np.dstack((xy,level(*t).reshape(-1,3)))
    colors=np.array([shade(c,rng.uniform(.91,1.075)) for _ in boards])
    # A corner cut within a fraction of a millimetre can collapse at export precision.
    u=v.astype('f4')
    good=np.linalg.norm(np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0]),axis=1)>1e-6
    _geometry('Timber',v[good],colors[idx[good]])


def _edge(g,level,topo,c,wood,bamboo):
    for section in sh.get_parts(g):
        if section.geom_type!='Polygon':
            continue
        ring=section.exterior
        path=list(ring.segmentize(2.45).coords)
        f=Frame(key='Timber' if wood else 'Stone')
        def edge(x,y):
            h=float(level(x,y))
            return (x,y,h),(x,y,h-.378 if wood else min(h-.34,topo.z(x,y)-.146))
        a,b=edge(*path[0])
        for xy in path[1:]:
            p,q=edge(*xy)
            if dist(a,p)>.008:
                f.q(a,b,q,p,shade(c,.726))
                if not wood:
                    f.rod((*a[:2],a[2]-.142),(*p[:2],p[2]-.142),.119,shade(c,1.04),n=5)
            a,b=p,q
        if not wood:
            continue
        n=ceil(ring.length/(2.52 if bamboo else 3.73))
        for i in range(n):
            x,y=ring.interpolate((i+.5)/n,normalized=True).coords[0]
            lower=topo.z(x,y)-.22
            h=float(level(x,y))
            if lower>=h-.33:
                continue
            f.rod((x,y,lower),(x,y,h-.033),.156,'776143' if bamboo else '694731',.129,7,True)
            f.rod((x,y,h-.447),(x,y,h-.338),.16,'caa66f' if bamboo else '503f36',n=7)


def _platform(k,g,topo,material,rng,guide=None):
    if g.area<.055:
        return
    wood=material in WOOD
    c=WOOD[material] if wood else STONE[material]
    def level(x,y):
        return _level(k,topo,x,y)
    if wood:
        recess=.165 if topo._dir.parent.name=='西湾村' else .023
        _skin(g,'Timber',shade(c,.596),lambda x,y:level(x,y)-recess,2.25)
        _boards(g,level,c,rng,guide,material=='竹排')
    else:
        _skin(g,'Stone',c,level,1.66)
    _edge(g,level,topo,c,wood,material=='竹排')


def _shore(k,g,topo,rng):
    if k in ('reef','shoal','sandbar'):
        # Follow the surveyed bed and feather the dry edge of the sand banks.
        def level(x,y):
            h=topo.z(x,y)+.039
            if k!='sandbar':
                return h
            inset=sh.distance(sh.points(x,y),g.boundary)
            return np.maximum(h,np.clip(inset*.17-.18,-.18,.328))
        _skin(g,'Stone',{'reef':'80b5a4','shoal':'b5bda0','sandbar':'f3dbac'}[k],level,2.96,k=='sandbar')
    elif k=='riprap':
        for part in sh.get_parts(g):
            for j in range(ceil(part.exterior.length/1.51)):
                x,y=part.exterior.interpolate(j*1.51).coords[0]
                f=Frame(x,y,max(.04,topo.z(x,y)),j*.79,'Stone')
                f.ball(0,0,.211,rng.uniform(.711,1.157),rng.choice(['837d73','a2907c','ad9c85']),.907,.78,6)
    else:
        _skin(g,'Stone','c0aa91',lambda x,y:topo.z(x,y)+.065,1.4)


def _bird_hide(topo):
    # Window strips on all four sides, with both walkways and ladders left clear.
    f=Frame(16729.1,10722.2,1.55,-.504,'Timber')
    for side in (-1,1):
        for i in range(8):
            s=f.sub((i-3.5)*.55,side*5.325)
            s.b(0,0,.553,.546,.077,1.106,'a87556' if i%2 else 'ae825f',True)
            s.b(0,0,1.679,.546,.077,.459,'a87556' if i%2 else 'ae825f')
            s.b(.228,0,1.276,.091,.082,.358,port.CEDAR)
        f.b(0,side*5.325,1.088,4.423,.263,.065,'724533')
        f.b(0,side*5.325,1.929,4.431,.157,.081,'724533')
        for sign in (-1,1):
            a=f.sub(side*2.811,3.375*sign)
            for i in range(4):
                t=(i-1.5)*.49
                a.b(0,t,.553,.094,.486,1.106,'996d4c',True)
                a.b(0,t,1.679,.094,.486,.459,'976447')
                a.b(0,t+.217,1.276,.095,.077,.358,port.CEDAR)
            a.b(0,0,1.929,.164,2.018,.081,'724533')


def _waterfront(D,topo):
    rng=Random(728)
    manifests=_read(D,'停车和过马路.json').get('码头',[])
    counts=Counter()
    rows=_plots(D)
    covered=sh.GeometryCollection()
    for k,g in sorted(rows,key=lambda row:row[0]!='deck'):
        counts[k]+=1
        if k not in ('deck','pier','quay'):
            _shore(k,g,topo,rng)
            continue
        guide=None
        if k=='deck':
            mat='旧灰木板' if D.name=='热带岛屿' else '松木板'
        elif k=='quay':
            mat='珊瑚石' if D.name in ('热带岛屿','盐湾') else '石块'
        else:
            entry=min(manifests,key=lambda m:g.distance(Point(m['x'],m['y'])),default=None)
            mat=entry['材料'] if entry else '松木板'
            if D.name=='热带岛屿':
                mat='松木板'
                if g.area>2000:
                    guide=_ISLAND
                elif g.area>800:
                    shore=sh.box(6700,15270,6770,15315.25)
                    _platform(k,g.intersection(shore),topo,'珊瑚石',rng)
                    g=g.difference(shore)
                    guide=_YEFENG
        _platform(k,g.difference(covered),topo,mat,rng,guide)
        covered=covered.union(g)
    if D.name=='鹭湾村':
        _bird_hide(topo)
    return dict(counts)


class _Marine(Frame):
    """Close tiny round buoys with one pole per side at far map coordinates."""
    def sub(self,x,y,z=0,a=0,key=None):
        return _Marine(*self.at(x,y,z),self.a+a,key or self.key)

    def ball(self,x,y,h,r,col,ry=1,rz=1,n=6):
        lo=(x,y,h-r*rz)
        hi=(x,y,h+r*rz)
        prev=None
        for a in (-.84,0,.84):
            ring=[(x+r*cos(a)*cos(j*tau/n),y+r*ry*cos(a)*sin(j*tau/n),h+r*rz*sin(a)) for j in range(n)]
            for j in range(n):
                if prev is None:
                    self.tri(lo,ring[j],ring[j-1],col)
                else:
                    self.q(prev[j-1],prev[j],ring[j],ring[j-1],col)
                if a>0:
                    self.tri(ring[j-1],ring[j],hi,col)
            prev=ring


def _shells(f,z,rng):
    for i in range(15):
        x,y=f.at(rng.uniform(-1.47,1.47),rng.uniform(-1.47,1.47))[:2]
        t=Frame(x,y,z(x,y)+.018,rng.uniform(0,tau),'Props')
        r=rng.uniform(.079,.164)
        c=rng.choice(['feebc3','ecab81','d59b88','fff2d7'])
        for j in range(9):
            a=(j-4)*.318
            t.rod((0,0,0),(r*sin(a),r*cos(a),r*.231),r*.097,shade(c,1-.13*(j%2)),r*.178,5)


def _canoe(f,k,w,d,c):
    if k=='outrig':
        port._boat(f,'rowboat',w,d*.397,c)
        for s in (-1,1):
            f.rod((s*w*.256,-.387,.453),(s*w*.256,1.69,.212),.059,port.OAK)
        f.rod((-w*.349,1.614,.136),(w*.349,1.614,.136),.155,port.OAK,.126,8)
        for s in (-1,1):
            f.rod((s*w*.349,1.614,.136),(s*w*.421,1.614,.288),.136,c,.04,6)
    elif k=='punt':
        port._boat(f,'dinghy',w,d,c)
        f.rod((-.424*w,.219,.475),(.456*w,.179,.781),.045,port.CEDAR)
    else:
        port._boat(f,k,w,d,c)


def _vessel(topo,f,k,w,d,c):
    x,y=f.x,f.y
    on_water=topo.sea.covers(Point(x,y)) or topo.wet.covers(Point(x,y))
    small=k in ('outrig','punt','rowboat','dinghy') or (k=='boat' and w<=7.7)
    free=.684 if small or k in ('dhow','sailer') else min(w*.093,2.525)
    if on_water:
        level=0 if topo.sea.covers(Point(x,y)) else topo.water(x,y)
    else:
        level=f.h+free*.428
    f=Frame(x,y,level,f.a,'Paint')
    if small:
        _canoe(f,'rowboat' if k=='boat' else k,w,d,c)
    else:
        _ship(f,k,w,d,c)
    return f,free


def _missing(D,dims,fleet):
    # Recorded mooring pairs without a point symbol. Only add the hulls
    # listed in the harbour register. Never duplicate a later point update.
    extra=[]
    if D.name=='旧城区':
        for i,x in enumerate((11122,11138,11154)):
            extra.append(('trawler',x,10509.,0,(port.RED,port.BLUE,port.GREEN)[i]))
    if D.name=='西湾村':
        # Offset to leave the slipway clear, with the rowboat's bow towards the ramp.
        extra.append(('rowboat',3400.9,10336.35,.0263,port.GOLD))
    added=[]
    for k,x,y,a,c in extra:
        if any(hypot(f.x-x,f.y-y)<4 for f,h in fleet):
            continue
        f=Frame(x,y,0,a,'Paint')
        w,d=dims[k][2:4]
        port._boat(f,k,w,d,c)
        fleet.append((f,.684 if k=='rowboat' else w*.093))
        added.append([k,x,y])
    return added


def _traffic(D,topo,fleet,floor):
    counts=Counter()
    paths=[]
    for p,line in _rows(D,'线状物'):
        k=p['kind']
        if k not in ('moorl','cargo','ferry'):
            continue
        counts[k]+=1
        if k=='moorl':
            if D.name=='灯河港':
                from _reg_docks import LEAN,TIED
                if line.coords[-1]==LEAN:
                    line=LineString([line.coords[0],TIED])
            if D.name=='西湾村' and line.coords[0] in ((3404.1,10334.2),(3400.3,10334.1)):
                u,v=line.coords[0]
                line=LineString([(u-1.3,v+2.2),line.coords[-1]])
            port._moor(line,fleet,floor)
        else:
            clipped=line.intersection(sh.box(*topo.bounds))
            paths.append(dict(kind=k,name=p.get('name',''),paths=[list(g.coords) for g in sh.get_parts(clipped)
                                                                    if g.geom_type=='LineString']))
    return dict(counts),paths


def _ladder(f,s,topo,edges,floor,rng):
    pt=Point(f.x,f.y)
    if edges.is_empty or pt.distance(edges)>1.35:
        return port._fixtures(f,'ladder',s,topo,floor,rng)
    x,y=sh.shortest_line(pt,edges).coords[-1]
    d=hypot(x-f.x,y-f.y)
    h=floor(x,y)
    if d>.04:
        # The 34 house ladders sit a metre beyond the outer deck edge.
        # Span that distance with the last few boards, retaining the survey point.
        f=Frame(f.x,f.y,h,atan2(x-f.x,f.y-y),'Timber')
        n=ceil(d/.221)
        for i in range(n):
            f.b(0,-(i+.5)*d/n,-.066,1.147,d/n-.007,.132,'b78e62' if i%2 else 'ad8156',True)
        for sign in (-1,1):
            f.b(sign*.431,-d/2,-.197,.122,d+.239,.169,port.CEDAR)
    port._fixtures(f,'ladder',s,topo,floor,rng)


def build(D,topo):
    import reg_wear
    D=Path(D)
    decks=_waterfront(D,topo)
    floor=surface(D,topo)
    edges=sh.union_all([g.boundary for k,g in _plots(D) if k in ('deck','pier','quay')])
    dims=json.loads((D.parent/'共用'/'小物件名称和大小.json').read_bytes())['物件']
    counts=Counter()
    fleet=[]
    for p,pt in _rows(D,'小物件'):
        k=p['kind']
        if k not in KINDS:
            continue
        x,y=pt.coords[0]
        if reg_wear.skip(D,p,x,y):
            continue
        counts[k]+=1
        if D.name=='雾泉乡' and k=='steam':continue
        a,s=p.get('angle',0),p.get('scale',1)
        rng=Random(f'{k}:{x}:{y}')
        if k.startswith('coral_'):
            # Four distinct reef families. The sea fan spreads along local Y.
            t=Frame(x,y,topo.z(x,y),a+(pi/2 if k=='coral_d' else 0),'Props')
            coral(t,k,s*{'coral_a':.667,'coral_b':1.34,'coral_c':.986,'coral_d':1.045}[k],rng)
            continue
        f=_Marine(x,y,floor(x,y),a,'Props')
        if D.name=='灯河港':
            import _reg_docks as docks
            if k in ('cargoship','barge'):
                ship=Frame(x,y,0,a,'Paint')
                free=docks.freight(ship,k,*[v*s for v in dims[k][2:4]])
                fleet.append((ship,free))
                continue
            if k=='stscrane':
                docks.ship_crane(f,s,floor)
                continue
            if k=='quaystep':
                docks.ferry_stairs(f,s)
                continue
            if k=='bollard' and (x,y) in (docks.LEAN,docks.TIED):
                docks.mooring_post(f,(x,y)==docks.LEAN)
                continue
        if k in BOATS:
            w,d=[v*s for v in dims[k][2:4]]
            c=rng.choice([port.GREEN,port.WHITE,port.BLUE,port.RED,port.GOLD])
            if D.name=='千层湾' and k=='rowboat':
                import _reg_sheaves as bay
                c=bay.dye(bay.boats[x,y])
            fleet.append(_vessel(topo,f,k,w,d,c))
            if D.name=='灯河港' and k=='punt':
                t=fleet[-1][0].sub(-w*.326,0,key='Timber')
                t.rod((0,0,.21),(0,0,1.85),.038,port.CEDAR,n=6)
                f.sub(-w*.326,0,t.h-f.h,key='PorchLight').ball(0,0,1.84,.141,'ffd27a',1,1.25,8)
                t.rod((0,0,1.981),(0,0,2.025),.111,port.DARK,.067,7)
            if D.name=='灯河港' and k=='fireboat':
                for u in (-.24*w,.21*w):
                    f.b(u,0,.127,.489,d*.986,.263,port.CEDAR)
                    for side in (-1,1):
                        f.rod((u,side*.416*d,-.11),(u,side*.357*d,.834),.123,port.OAK,n=4)
        elif k=='shells':
            _shells(f,floor,rng)
        elif k=='ladder' and D.name=='雪笠村':
            # The bicycle shed is reserved. Rest its ladder on the ground
            # until a wall exists to support it. Keep its survey centre.
            for side in (-1,1):
                x=side*.42*s
                ends=[(x,y,topo.z(*f.at(x,y)[:2])-f.h+.047) for y in (-1.2*s,1.2*s)]
                f.rod(*ends,.044,'754934')
            for y in np.linspace(-s,s,7):
                ends=[(x,y,topo.z(*f.at(x,y)[:2])-f.h+.046) for x in (-.42*s,.42*s)]
                f.rod(*ends,.034,'bf925a')
        elif k=='ladder':
            _ladder(f,s,topo,edges,floor,rng)
        elif k=='steam' and D.name=='枫林城' and (x,y)==(25786.,7600.):
            # The hot spring is a natural vent, without an industrial chimney.
            for j in range(6):
                t=j*.338
                f.ball(.168*sin(j),.349*t,.248+t,.31+.073*j,'e5ebdc',1.214,.731,8)
        elif k=='buoy' and (topo.sea.covers(pt) or topo.wet.covers(pt)):
            f.h=0 if topo.sea.covers(pt) else topo.water(x,y)
            port._fixtures(f,k,s,topo,floor,rng)
        else:
            _equipment(f,k,s,topo,floor,rng)
            if D.name=='灯河港' and k=='hull' and y>13300:
                docks.school_deck(f,s,floor)
    added=_missing(D,dims,fleet)
    lines,routes=_traffic(D,topo,fleet,floor)
    stats=dict(counts=dict(counts),plots=decks,lines=lines,routes=routes,additional_hulls=added)
    if D.name=='枫林城':
        from _reg_rivers import maple
        stats.update(maple(D/'地图',topo))
    elif D.name=='白鹤城':
        from _reg_rivers import white_cranes
        stats.update(white_cranes(topo))
    elif D.name=='樱花小镇':
        from _reg_docks import cherry
        stats.update(cherry(topo))
    elif D.name=='灯河港':
        from _reg_docks import lamp_harbour,repair_seams
        repair_seams()
        stats.update(lamp_harbour(topo))
    return stats


def _sailing(f,k,w,d,c):
    # A high lateen yard on the salt boats, shorter fore-and-aft rig at the yacht club.
    lateen=k=='dhow'
    beam=d*.37 if lateen else d
    port._boat(f,'dinghy',w,beam,c)
    mast=.113*w
    h=w*(.821 if lateen else .904)
    f.rod((mast,0,.317),(mast,0,h),.093,port.CEDAR,.054,7)
    f.rod((mast,0,h-.25),(w*.445,0,.772),.024,port.TWINE,n=4)
    for side in (-1,1):
        f.rod((mast,0,h-.362),(-.326*w,beam*.32*side,.633),.018,port.DARK,n=4)
    if lateen:
        a,b,e=(.407*w,0,1.6),(-.294*w,0,h*1.17),(-.41*w,-.33,1.48)
        f.rod(a,b,.076,port.OAK)
    else:
        a,b,e=(mast,0,1.46),(mast,0,h-.344),(-.378*w,-.19,1.46)
        f.rod(a,e,.067,port.OAK)
        f.tri((mast+.168,0,h*.824),(w*.434,0,.973),(mast+.226,-.332,1.406),'fbe1b1')
    def cloth(u,v):
        x,y,z=[a[i]*(1-v)*(1-u)+b[i]*v+e[i]*(1-v)*u for i in range(3)]
        return x,y-.07*w*sin(u*pi)*(1-v),z
    for i in range(8):
        for j in range(6):
            u,v=i/8,j/6
            left=cloth(u,v)
            right=cloth(u+.125,v)
            tone=('f6ddb4' if lateen else 'fff4d7') if j!=1 else c
            if j<5:
                f.q(left,right,cloth(u+.125,v+1/6),cloth(u,v+1/6),shade(tone,1-.042*(i%2)))
            else:
                f.tri(left,right,b,tone)


def _ship(f,k,w,d,c):
    if k in ('sailer','dhow'):
        _sailing(f,k,w,d,c)
        return
    if k in ('ferryboat','waterbus'):
        port._boat(f,'ferryboat_s',w,d,'287691' if k=='waterbus' else '35735e')
        if k=='ferryboat':
            for y in (-d*.37,d*.37):
                for x in (-.187*w,-.037*w):
                    f.rod((x-1.58,y,4.49),(x+1.58,y,4.49),.418,'ef8638',n=8)
            f.b(w*.295,0,2.82,.74,d*.75,1.01,port.WHITE)
        return
    if k=='reefer':
        port._boat(f,'coaster',w,d,'447e98')
        f.b(.072*w,0,3.0,.535*w,.77*d,2.027,'d3e3dc')
        for i in range(5):
            x=w*(.108*i-.131)
            f.b(x,0,4.035,4.548,d*.741,.132,'859da8')
            for s in (-1,1):
                f.b(x,s*d*.389,3.3,2.88,.116,.716,port.WHITE)
                for j in range(3):
                    f.b(x,s*d*.397,3.091+j*.21,2.694,.109,.085,'58757f')
        return
    port._boat(f,k,w,d,port.RED if k=='fireboat' else c)
    h=min(.093*w,2.525)*.762+.049
    if k=='fireboat':
        for x in (-.306*w,.366*w):
            f.rod((x,0,h),(x,0,h+.887),.166,port.RED)
            sign=-1 if x<0 else 1
            f.rod((x-.13*sign,0,h+.768),(x+1.11*sign,0,h+1.16),.176,port.RED,.102,8)
            f.rod((x+.98*sign,0,h+1.121),(x+1.15*sign,0,h+1.17),.122,port.GOLD)
    elif k=='tug':
        for side in (-1,1):
            for i in range(5):
                x=(i-2.37)*w*.129
                y=side*d*(.441 if i in (0,4) else .478)
                def pt(j):
                    return x+.433*cos(tau*j/10),y,h-.292+.433*sin(tau*j/10)
                for j in range(10):
                    f.rod(pt(j),pt(j+1),.174,'2b3d48',n=5)
        f.b(-.327*w,0,h+.317,1.061,1.136,.664,'3b5559')
        f.rod((-.327*w,0,h+.58),(-.327*w,0,h+1.41),.12,port.GOLD)
    elif k=='lighter':
        for i in range(3):
            for j in (-1,1):
                x=w*(i*.116-.29)
                f.b(x,.726*j,h+.574,1.558,1.313,1.148,port.OAK)
                for s in (-1,1):
                    f.b(x+.57*s,.726*j,h+.574,.124,1.331,1.17,port.CEDAR)


def _ribs(f,s,z,school=False):
    """Open shipyard frames and the slipway sled cut to the local grade."""
    w,d=23.8*s,7.5*s
    def run(u):
        return z(*f.at(u,0)[:2])-f.h
    a,b=run(-w*.46),run(w*.46)
    def keel(u):
        return .92+(a+b)*.5+(b-a)*u/.92+.733*(u*2)**4
    for side in (-1,1):
        for i in range(12):
            u,v=i/12-.5,(i+1)/12-.5
            x,y=u*w,side*d*.31
            f.rod((x,y,run(x)+.148),(v*w,y,run(v*w)+.148),.203,'675341',n=4)
    prev=None
    for i in range(21):
        u=i*.05-.5
        x=w*u
        h=keel(u)
        span=d*.5*(1-(abs(u)*2)**2*(.58 if u<0 else .942))
        rib=[]
        for j in range(-4,5):
            t=j/4
            rib.append((x,span*sin(t*1.397),h+(1-cos(t*1.397))*d*.559))
        for j in range(8):
            if school and i in (9,10) and j<2:
                continue
            f.rod(rib[j],rib[j+1],.123,port.OAK,n=4)
        if prev:
            for j in (0,2,4,6,8):
                if school and 9<=i<=11 and j==0:
                    continue
                f.rod(prev[j],rib[j],.222 if j==4 else .116,port.CEDAR,n=4)
            for j in (2,3,4,5,6):
                if j<6 or i<11:
                    f.q(prev[j],prev[j+1],rib[j+1],rib[j],shade(port.OAK,.76+(j%2)*.138))
            if school:
                for j in (0,1,7):
                    if j<2 and 9<=i<=11:
                        continue
                    f.q(prev[j],prev[j+1],rib[j+1],rib[j],port.BLUE if j in (0,7) else port.WHITE)
        if i%4==2:
            f.rod((x,0,run(x)-.216),(x,0,h),.288,port.CEDAR,n=4,solid=True)
            for side in (-1,1):
                y=side*d*.31
                f.rod((x,y,z(*f.at(x,y)[:2])-f.h-.141),rib[4+2*side],.173,'926440',n=4)
        prev=rib


def _gantry(f,s):
    # Travelling portal, lattice jib, counterweight and twin hoist wires.
    c='b96340'
    for side in (-1,1):
        f.b(0,side*2.04,.271,4.221,.613,.546,port.DARK,True)
        for x in (-1.72,1.72):
            f.rod((x,side*2.04,.364),(x*.517,side,5.869),.351,c,n=4,solid=True)
        f.rod((-1.72,side*2.04,.495),(.916,side,5.869),.132,c,n=4)
    f.b(0,0,5.996,4.116,3.451,.569,port.DARK)
    f.rod((0,0,6.017),(0,0,6.853),1.431,'e5bb79',n=12)
    f.b(-1,0,7.191,6.535,3.074,.657,c)
    f.b(-3.141,0,8.56,1.971,2.954,2.624,'685e5a')
    f.b(.033,-.672,8.531,2.229,1.854,2.155,'ddb258')
    f.b(.033,-.672,8.799,2.259,1.89,1.021,'304d5b')
    f.b(.033,-.672,9.637,2.561,2.108,.175,port.WHITE)
    def boom(i,t):
        return .785+1.749*i,t*(.68-i*.034),7.496+i*1.036
    for side in (-1,1):
        f.rod(boom(0,side),boom(10,side),.134,c,n=5)
        f.rod((-.194,side*.944,7.184),(-2,side*.71,14.658),.151,c,n=5)
        f.rod((-2,side*.71,14.658),boom(8,side),.049,port.DARK)
        f.rod(boom(10,side),(18.275,side*.26,7.643),.042,port.DARK)
    for i in range(10):
        f.rod(boom(i,1),boom(i,-1),.107,c,n=4)
        f.rod(boom(i,(-1)**i),boom(i+1,(-1)**(i+1)),.076,'e5a75a',n=4)
    f.b(18.275,0,7.436,.514,.746,.598,port.GOLD)
    for j in range(6):
        def hook(t):
            return 18.275+.298*sin(t),0,6.81+.298*cos(t)
        f.rod(hook(j*pi/4),hook((j+1)*pi/4),.079,port.DARK,n=6)


def _equipment(f,k,s,topo,floor,rng):
    if k=='saltheap':
        for i in range(3):
            x,y=rng.uniform(-.58,.58)*s,rng.uniform(-.52,.52)*s
            r=(1.705-.344*i)*s
            h=(1.847-.345*i)*s
            f.rod((x,y,-.546*s),(x,y,h),r*1.29,('e8ddcd','fff1d6','f4e7d9')[i],.135*s,9)
            f.rod((x,y,h*.656),(x,y,h+.034*s),r*.424,'fef5e9',.124*s,9)
    elif k=='saltsack':
        for i in range(5):
            x=(i%3-1)*.86+(0 if i<3 else .43)
            h=.385 if i<3 else .853
            f.ball(x,0,h,.466,'e1cb9f' if i%2 else 'e5d5ae',1.167,.831,8)
            f.rod((x,-.453,h+.104),(x,-.691,h+.116),.173,'b8915c',.103,7)
            f.rod((x,-.59,h+.107),(x,-.641,h+.109),.135,'76624b',n=7)
    elif k=='chute':
        for side in (-1,1):
            for t in (-1,1):
                x=side*2.528
                bottom=floor(*f.at(x,t*.491)[:2])-f.h-.134
                f.rod((x,t*.491,bottom),(x,t*.491,1.453-x*.377),.083,port.CEDAR,n=5)
            f.rod((-3,side*.566,2.722),(3,side*.566,.475),.126,port.OAK,n=5)
        f.q((-3,-.566,2.596),(3,-.566,.348),(3,.566,.348),(-3,.566,2.596),'ba9b62')
    elif k=='scrap':
        for i in range(14):
            g=f.sub(rng.uniform(-1.619,1.619),rng.uniform(-1.227,1.227),.11+i*.067,rng.uniform(0,pi))
            c=rng.choice(['93593d','6f7774','3e5762','c58550'])
            if i%3:
                g.rod((-1.132,0,0),(1.011,.074,.172),.137,c,n=7)
            else:
                g.b(0,0,0,1.621,.827,.098,c)
                g.b(0,-.377,.17,1.621,.071,.338,c)
    elif k=='pipearm':
        f.rod((0,0,-.214),(0,0,2.718),.263,port.DARK,n=9,solid=True)
        path=[(0,0,2.372),(2.146,0,4.177),(5.41,0,3.324),(6.59,0,1.176)]
        for a,b in zip(path,path[1:]):
            f.rod(a,b,.124,'e39839',n=7)
            f.rod((a[0],-.326,a[2]),(a[0],.326,a[2]),.22,port.DARK,n=8)
        f.rod(path[-1],(6.97,0,.458),.166,'363f4a',n=7)
    elif k=='gantry':
        w,d,h=12.03*s,3.81*s,11.86*s
        for side in (-1,1):
            x=w*side
            for sign in (-1,1):
                y=sign*d
                bottom=floor(*f.at(x,y)[:2])-f.h
                f.b(x,y,bottom+.367,1.21,.769,.823,port.DARK,True)
                f.rod((x,y,bottom+.45),(x,sign*.461,h),.374,'cf6e3a',n=4,solid=True)
            f.rod((x,-d,.614),(x,d,.614),.263,'864d39',n=4)
            f.b(0,side*.561,h,w*2.23,.534,.868,'cb6339')
            f.rod((.231*w,side*.383,h),(.231*w,side*.383,h*.379),.042,port.DARK)
        f.b(w*.231,0,h+.432,1.814,2.12,.566,port.DARK)
        f.b(w*.231,0,h*.37,.838,1.033,.67,port.GOLD)
    elif k=='steam':
        h=7.21
        f.rod((0,0,-.32),(0,0,h),.388,'887869',.274,9)
        f.rod((0,0,h-.431),(0,0,h+.033),.347,'595e5d',n=9)
        for j in range(5):
            t=j*.728
            f.ball(.253*t*t,.104*sin(t*2),h+.28+t,.312+s*t*.239,
                   ('d7dfde','e4e9e6','f6efe0')[j%3],1.131,.937,7)
    elif k=='crane_b':
        # Survey legend: crane_b is a shore bird, not a lifting crane.
        for side in (-1,1):
            f.rod((-.125,side*.085,-.066),(.049,side*.059,.774),.023,'57423a',n=5)
            f.rod((-.146,side*.078,.077),(.087,side*.106,.044),.022,'725342',n=5)
            f.ball(-.117,side*.133,.778,.241,'4c5557',.541,.694,7)
        f.ball(.046,0,.821,.269,port.WHITE,.731,.854,8)
        f.rod((.212,0,.854),(.098,0,1.196),.103,port.WHITE,.067,7)
        f.rod((.098,0,1.196),(.222,0,1.487),.073,port.WHITE,.052,7)
        f.ball(.227,0,1.483,.102,port.WHITE,.874,.912,7)
        f.ball(.221,0,1.544,.065,port.RED,.926,.58,7)
        f.rod((.288,0,1.465),(.591,0,1.392),.043,'c59551',.007,5)
    elif k=='portcrane':
        _gantry(f,s)
    elif k=='hull':
        _ribs(f,s,floor,topo._dir.parent.name=='灯河港' and f.y>13300)
    elif k=='anchor':
        g=f.sub(0,0,key='Iron')
        g.rod((-1.31*s,0,.188),(1.39*s,0,.188),.106*s,port.DARK,n=6)
        g.rod((-.786*s,-1.17*s,.188),(-.786*s,1.17*s,.188),.101*s,port.DARK)
        for j in range(10):
            def eye(i):
                return (-1.497+.248*sin(i*tau/10))*s,.248*s*cos(i*tau/10),.198
            g.rod(eye(j),eye(j+1),.063*s,'785548',n=5)
        for side in (-1,1):
            g.rod((1.392*s,0,.188),(.832*s,side*s,.339),.144*s,port.DARK,.094*s,6)
            g.tri((.442*s,side*1.275*s,.526),(1.051*s,side*1.156*s,.294),
                  (.697*s,side*.704*s,.327),port.DARK)
    elif k=='lifejk':
        for i in (-1,1):
            f.b(.722*i,0,.739,.079,.081,1.518,port.CEDAR)
        f.b(0,0,1.481,1.679,.097,.076,port.OAK)
        for x in (-.496,0,.496):
            for side in (-1,1):
                f.b(x+side*.109,0,1.184,.194,.281,.699,'f18443')
                f.b(x+side*.109,0,1.297,.198,.292,.083,port.WHITE)
            f.b(x,0,1.016,.421,.296,.046,port.DARK)
    elif k=='quaystep':
        for j in range(13):
            h=(.134-f.h)*j/12
            f.b(.356*j-.166,0,h-.199,.361,5.076,.399,'8b8d85' if j>8 else 'baa68c',True)
    elif k=='potstack':
        for i in range(5):
            x=(i-1)*1.074 if i<3 else (i-3.5)*1.074
            u=f.sub(x,0,.715 if i>2 else 0)
            for side in (-1,1):
                for j in range(5):
                    u.b(0,side*.642,.113+j*.121,.993,.069,.084,port.OAK)
                    u.b(side*.472,0,.113+j*.121,.069,1.257,.081,port.OAK)
                for j in (-1,1):
                    u.b(side*.366,j*.651,.379,.086,.082,.737,port.CEDAR)
            u.rod((0,0,.546),(0,0,.714),.23,'435a57',.133,8)
    elif k=='winch':
        f.b(0,0,.142,1.943,1.372,.281,port.DARK,True)
        f.rod((0,-.526,.697),(0,.526,.697),.324,port.TWINE,n=12)
        for s in (-1,1):
            f.rod((0,s*.502,.697),(0,s*.607,.697),.517,port.BLUE,n=12)
            f.b(0,s*.652,.524,.437,.089,.746,'52656a')
        f.rod((0,.716,.697),(.47,.716,.963),.047,port.DARK)
        f.rod((.47,.716,.963),(.47,.916,.963),.074,port.OAK)
    elif k=='oars':
        for i in (-1,1):
            f.rod((-1.016,i*.247,.079),(.687,i*.134,.089),.043,port.OAK)
            f.rod((.574,i*.14,.09),(1.163,i*.119,.109),.06,port.CEDAR,.116,5)
    elif k=='kelprack':
        for y in (-.803,.803):
            for x in (-2.479,2.479):
                f.b(x,y,.782,.119,.119,1.917,port.CEDAR)
            f.b(0,y,1.673,5.38,.123,.122,port.OAK)
            for j in range(18):
                x=(j-8.5)*.267
                c=rng.choice(('993e41','872e39','b4554b','71353c'))
                for i in range(4):
                    yy=y+.106*sin(i*2+j)
                    q=y+.106*sin((i+1)*2+j)
                    h=1.697-.316*i
                    f.q((x-.097,yy,h),(x+.092,yy,h),(x+.104,q,h-.316),(x-.075,q,h-.316),c)
    elif k=='sailrolls':
        for i in range(4):
            y=(i-1.5)*.406
            f.rod((-1.806,y,.215),(1.806,y,.215),.207,'eed8ad',n=9)
            for x in (-1,1):
                f.rod((x,y,.215),(x+.091,y,.215),.224,'9d7449',n=9)
    elif k=='sailcloth':
        def pt(x,y):
            return x,y,floor(*f.at(x,y)[:2])-f.h+.051
        for j in range(7):
            x=j-3.5
            y=1.381-.348*j
            f.q(pt(x,-1.407),pt(x+1,-1.407),pt(x+1,y-.348),pt(x,y),'f9e6bb' if j%2 else 'e8cda2')
    else:
        port._fixtures(f,k,s,topo,floor,rng)
