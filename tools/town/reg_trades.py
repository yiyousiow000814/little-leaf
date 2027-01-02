"""Surveyed commercial fronts and freestanding market fixtures."""
import json
from pathlib import Path
from math import atan2, sin
from collections import Counter
import shapely as sh
from mesh import Frame
import architecture as walls
import coast_trades as coast
import reg_homes

KINDS={'sr_loom','sr_cake','awning','awning_b','awning_g','stall','coconuts','prop','sr_kettle','sr_lamp','sr_stew','sr_bread'}
KINDS.update(f'aw{i}_{j}' for i in 'ls' for j in range(9))
KINDS.update('st_'+name for name in ('veg','lamp','cloth','bread','fruit','fish','sweet','pickle','hot','spice','bloom','junk'))
_fixtures=[]
_layout=[]
_signs={}
_clearance=None
_roads=None
district=''


def configure(D,topo,houses,objects):
    global district,_clearance,_roads
    d=Path(D)
    if d.name!='地图':d=d/'地图'
    district=d.parent.name
    _layout.clear()
    _signs.clear()
    source=d/'街上的造型.json'
    if source.is_file():
        _layout.extend(json.loads(source.read_text(encoding='utf-8-sig')).get('东西',[]))
    _fixtures[:]=[(p,g) for p,g in objects if p['kind'] in KINDS]
    levels={k:r for k,*r in json.loads((d/'房子高度.json').read_bytes())['房子']}
    if district=='云端城市':
        _clearance=sh.STRtree([g for p,g in houses]+[g.buffer(1.24 if p['kind']=='gdoor' else .437)
                                 for p,g in objects if p['kind'] in ('gdoor','bench','lamp','pottedtree','bstep','crate','barrel')])
        _roads=sh.STRtree([sh.geometry.shape(v['geometry']).buffer(0) for v in json.loads((d/'路面.geojson').read_bytes())['features']
                           if '柏油' in v['properties']['material']])
    for k,height in getattr(topo,'snow_floors',{}).items():
        if k in levels:levels[k][0]=height
    tree=sh.STRtree([g for p,g in houses])
    for p,g in _fixtures:
        kind=p['kind']
        if kind.startswith('sr_'):
            hp,geom=houses[tree.nearest(g)]
            t=reg_homes.frontage(hp,geom,levels)['f'].sub(0,0,key='Props')
            _signs[g.x,g.y]=t,0,hp['id']
            continue
        if not kind.startswith('aw'):continue
        hp,geom=houses[tree.nearest(g)]
        k=hp['id']
        if geom.distance(g)>1.677:continue
        def score(edge):
            a,b=edge.coords
            return edge.distance(g)+1.431*abs(sin(atan2(b[1]-a[1],b[0]-a[0])-p['angle']))
        edges=[e for e in walls.edges(geom) if e.length>1.463]
        if not edges:continue
        edge=min(edges,key=score)
        w=min(edge.length-.171,(3.5 if kind.startswith('aws') else 5.)*p.get('scale',1))
        x=max(w/2+.082,min(edge.length-w/2-.082,edge.project(g)))
        base=reg_homes.frontage(hp,geom,levels)['base'] if district in ('长滩村','椰影岛') else levels[k][0]
        f=walls.along(edge,base,'Props').sub(x,0)
        _signs[g.x,g.y]=f,w,k


def build(p,g,levels,z):
    if district in ('长桥镇','鹿鸣原','千层湾'):return False
    if district in ('樱花小镇','灯河港'):
        import _reg_traders
        return _reg_traders.build(p,g,levels,z,reg_homes)
    if district in ('枫林城','白鹤城'):
        import _reg_shops
        return _reg_shops.build(p,g,levels,z,reg_homes)
    if district=='热带岛屿':
        if not reg_homes.is_shop(p):return False
        import _reg_banquet
        _reg_banquet.hall(reg_homes.frontage(p,g,levels),p['id'])
        return True
    if district=='红岩村' and reg_homes.is_shop(p):
        import _reg_pottery
        _reg_pottery.dress(reg_homes.frontage(p,g,levels),p['id'],z)
        return True
    from _reg_windows import showcase,hall
    if p['id'] in (2278,2339):
        hall(p,levels)
        return True
    from _reg_merchants import WORKSHOPS,OUTSIDE,workshop,outdoor
    k=p['id']
    if not reg_homes.is_shop(p) and k not in WORKSHOPS:return False
    info=reg_homes.frontage(p,g,levels)
    f=info['f'].sub(0,0,key='Props')
    if k in WORKSHOPS:
        workshop(f,k)
        return True
    if k in OUTSIDE:outdoor(info,f,k,z)
    if district=='云端城市':
        from _reg_merchants import rounded_stand
        rounded_stand(f,p,g,z,_clearance,_roads)
        return True
    bays=info['bays']
    for j,(a,b) in enumerate(bays):
        showcase(f.sub((a+b)/2,-.442,.603),b-a-.133,p,j)
    if not bays:
        from _reg_windows import transom
        transom(f,info['width'],p)
    return True


class _ShallowAwning(Frame):
    # Keep the valance and its wall brackets clear of narrow traffic lanes.
    def __init__(self,f,depth):
        super().__init__(f.x,f.y,f.h,f.a,f.key)
        self.depth=depth

    def at(self,x,y,z=0):
        return super().at(x,y*self.depth,z)


def _cloth_school(f,scale,z):
    # The awning on the salt flat has no wall, so all four corners need posts.
    from trades_stock import seat
    w,k=5.*scale,round(f.x)
    d=1.222+.132*sin(k*.389)
    t=f.sub(0,-d/2)
    coast.shadecloth(t,w,'bf6949',k)
    for side in (-1,1):
        x=side*(w/2-.097)
        for y,h in ((0.,2.789),(d-.047,2.336)):
            ground=z(*t.at(x,y)[:2])-t.h
            t.rod((x,y,ground-.128),(x,y,h),.061,'805539',n=7)
            t.rod((x,y,h-.412),(x-.387*side,y,h),.032,'a57850',n=6)
            for i in range(3):
                b=h-.111+i*.033
                t.rod((x,y,b),(x,y,b+.028),.071,'dbb778',n=8)
    for j in range(3):
        x,y=(j-1)*1.359,.088*sin(j*3.733)
        u=f.sub(x,y,z(*f.at(x,y)[:2])-f.h,.062*sin(j*1.915))
        seat(u,.867,.358,'ba8653')
        v=u.sub(.027,-.007,.36,.147-.097*j)
        v.b(0,0,.009,.328,.201,.017,'537470')
        for side in (-1,1):
            v.b(.078*side,0,.021,.149,.189,.011,'f7e6be')
        v.rod((.207,.065,.014),(.256,-.09,.014),.009,'c85a37',n=6)


def street(D,topo):
    if district in ('樱花小镇','灯河港'):
        import _reg_traders
        return _reg_traders.street(D,topo)
    stats=Counter()
    if district=='热带岛屿':
        import _reg_banquet
        stats.update(_reg_banquet.commons(_layout,topo.z))
    if district=='红岩村':
        import _reg_pottery
        stats.update(_reg_pottery.drying(_layout,topo.z))
    if not _fixtures:return dict(stats)
    import reg_port
    ground=reg_port.surface(D,topo)
    for p,g in _fixtures:
        kind=p['kind']
        f=Frame(g.x,g.y,ground(g.x,g.y),p.get('angle',0),'Props')
        if district in ('枫林城','白鹤城'):
            import _reg_shops
            # sr_loom and sr_cake are part of the full building, with the
            # courtyard, shop curtains and stock anchored to its floor.
            if kind.startswith('aw'):
                t,w,k=_signs[g.x,g.y]
                _reg_shops.awning(t,w,k,kind,district=='白鹤城')
            elif kind.startswith('st_'):
                _reg_shops.stall(f,kind,ground)
            stats[kind]+=1
            continue
        if kind.startswith('sr_'):
            # Dedicated stock at the actual door, even if there is no bay.
            # The architecture pass handles roof vents at each roof datum.
            from _reg_windows import emblem
            emblem(_signs[g.x,g.y][0],kind)
        elif district=='盐湾' and kind=='awning' and (g.x,g.y) not in _signs:
            _cloth_school(f,p.get('scale',1.),ground)
        elif kind.startswith('aw'):
            t,w,k=_signs.get((g.x,g.y),(f,4.259,round(g.x)))
            c={'awning_b':'51869b','awning_g':'51846e','awning':'bd6644'}.get(kind,coast.paints[k%7])
            if k in (11426,12674,12671):
                t=_ShallowAwning(t,(.939 if k==11426 else .809)/(1.222+.132*sin(k*.389)))
            coast.shadecloth(t,w,c,k)
        elif kind=='prop':coast.propeller(f,round(f.x))
        elif district=='热带岛屿' or kind=='coconuts':
            import _reg_banquet
            _reg_banquet.stall(f,kind,round(f.y))
        else:
            import trades
            trades.market(f,kind[3:] if kind.startswith('st_') else 'fruit',p.get('scale',1.),round(g.x+g.y),None)
        stats[kind]+=1
    return dict(stats)
