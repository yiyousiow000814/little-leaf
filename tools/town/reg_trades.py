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

KINDS={'awning','awning_b','awning_g','stall','coconuts','prop','sr_kettle','sr_lamp','sr_stew','sr_bread'}
KINDS.update(f'aw{i}_{j}' for i in 'ls' for j in range(8))
KINDS.update('st_'+name for name in ('veg','lamp','cloth','bread','fruit','fish','sweet','pickle','hot','spice','bloom','junk'))
_fixtures=[]
_layout=[]
_signs={}
district=''


def configure(D,topo,houses,objects):
    global district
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
        f=walls.along(edge,levels[k][0],'Props').sub(x,0)
        _signs[g.x,g.y]=f,w,k


def build(p,g,levels,z):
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
    if not reg_homes.is_shop(p):return False
    info=reg_homes.frontage(p,g,levels)
    f=info['f'].sub(0,0,key='Props')
    bays=info['bays']
    for j,(a,b) in enumerate(bays):
        showcase(f.sub((a+b)/2,-.442,.603),b-a-.133,p,j)
    if not bays:
        from _reg_windows import transom
        transom(f,info['width'],p)
    return True


def street(D,topo):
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
        if kind.startswith('sr_'):
            # Dedicated stock at the actual door, even if there is no bay.
            # The architecture pass handles roof vents at each roof datum.
            from _reg_windows import emblem
            emblem(_signs[g.x,g.y][0],kind)
        elif kind.startswith('aw'):
            t,w,k=_signs.get((g.x,g.y),(f,4.259,round(g.x)))
            c={'awning_b':'51869b','awning_g':'51846e','awning':'bd6644'}.get(kind,coast.paints[k%7])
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
