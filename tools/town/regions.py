"""Bake the external map extracts for PR 765. One command per place, optional named layers."""
import sys
from pathlib import Path
from collections import Counter
from math import hypot, cos, sin
import bake_town as shared
from bake_town import geo, read, mesh, topo, Archive, jsonfile

PLACES = dict(zip('热带岛屿 红岩村 旧城区 森林小镇 云端城市 雪山村庄 盐湾 石滩 茶坡 青榄村 海门村 西湾村 长滩村 盐田村 鹭湾村 半山驿 南灯村 风草村 风沙驿 苔径口 椰影岛'.split(),
                  'breeze kiln oldcity canopy cloud snow brine shingle tea olive seagate westbay strand pans heron ridge lantern windgrass sandpost moss coconut'.split()))

PLACES.update({'精灵森林':'sylvan','雾泉乡':'onsen','雪笠村':'kasa','千层湾':'sheaves','鹿鸣原':'antler','长桥镇':'viaduct','枫林城':'maple','白鹤城':'crane','樱花小镇':'cherry','灯河港':'fogport'})

def shots():
    views={}
    x,y,u,v=topo.bounds
    a,b=(x+u)/2,(y+v)/2
    span=max((u-x)*.7, v-y)
    def shot(label,x,y,u,v,h=1.63,z=2.6):
        views[label]=[[x,topo.z(x,y)+h,y],[u,topo.z(u,v)+z,v]]
    shot('Village',a,b+.42*span,a,b,.982*span)
    shot('Survey',a,b,a,b,span*1.2)
    roads=[(p,line) for p,line in geo('道路') if line.geom_type=='LineString' and line.length>15]
    roads.sort(key=lambda pair:pair[1].length*min(pair[0].get('width',4),6),reverse=True)
    from shapely import box,get_parts
    crop=box(x+4,y+4,u-4,v-4)
    roads=[(p,l) for p,r in roads for l in get_parts(r.intersection(crop)) if l.length>28]
    for i,(p,line) in enumerate(roads[:6]):
        shot('Lane'+str(i),*line.interpolate(.49,normalized=True).coords[0],*line.interpolate(line.length*.49+12).coords[0])
    for i,(p,g) in enumerate(geo('地标和店铺')):
        a,b=g.centroid.coords[0]
        shot('Spot'+str(i),a+13,b+22,a,b,9,1.6)
    j=0
    for p,g in geo('房子'):
        if not p.get('door') or p.get('place') not in (D.name,'欧洲旧城区'):continue
        a,b=p['door']
        dx,dy=a-g.centroid.x,b-g.centroid.y
        r=max(.1,hypot(dx,dy))
        if not (p.get('name') or j<3):continue
        shot('Front'+str(j),a+(9*dx+3*dy)/r,b+(9*dy-3*dx)/r,a,b)
        j+=1
        if j>=12:break
    if slug=='breeze':
        shot("Bay",7060,15408,7096,15211,60)
        shot("Wind",6375,14916,6436,14775,26)
        shot("Rain",6776,15228,6788,15220,1.66,2.52)
        shot("Canteen",6937,15071,6935,15052)
        shot("Sea",7106,15264,7108,15238,4.6)
        shot("Lane",6794,15196,6784,15178)
        shot("Weave",6788,15189,6784,15178)
        shot("Dusk",6776,15228,6788,15220)
        shot("Night",6788,15189,6784,15178)
        shot("Patch",6942,15076,6939.4,15072.7,1.3,.62)
        shot("Scull",6713,15320,6717,15315,1.45,.65)
    else:
        views['Night']=views.get('Front0',views.get('Lane0',views['Village']))
    if list(PLACES.values()).index(slug)>=6:
        import numpy as np
        points=[g.centroid.coords[0] for p,g in geo('房子') if p.get("place")==D.name]
        if points:
            cx,cy=np.median(points,axis=0)
            reach=max(42.,min(138.,np.percentile(np.hypot(*(np.asarray(points)-[cx,cy]).T),75)))
            shot('Centre',cx+.26*reach,cy+.78*reach,cx,cy,.76*reach,2)
            shot('Court',cx-.34*reach,cy-.40*reach,cx,cy,.40*reach,2.5)
    for p,g in geo('房子'):
        if p['id'] not in (8229,11462,11340,4643,3403,5183) or not p.get('door'):continue
        a,b=g.centroid.coords[0]
        dx,dy=p['door'][0]-a,p['door'][1]-b
        r=max(.1,hypot(dx,dy))
        z=topo.snow_floors.get(p['id'],topo.z(a,b))
        views['Base'+str(p['id'])]=[[a-20*dx/r+11*dy/r,z+3.6,b-20*dy/r-11*dx/r],[a,z-1,b]]
    from region_views import extra
    extra(slug,shot,views,topo)
    if slug=='sylvan':__import__('sylvan').views(shot,views)
    if slug=='snow':
        views['Sheepfold']=[[11477.3,277.56,3387.12],[11477.36,276.3,3373.98]]
        views['SheepfoldHill']=[[11460.,287.31,3382.42],[11478.24,277.51,3373.21]]
    jsonfile(out/'views.json',views)

def canal_lights():
    # Only project windows near the quay. Position their ripples just beyond
    # the wall, so that the towpath does not swallow the whole reflection.
    import shapely as sh
    canal=sh.union_all([g for p,g in topo.plots if p['kind']=='canalw'])
    result=[]
    for x,y,h,tint in __import__('_reg_fog').lights.values():
        ray=sh.shortest_line(sh.Point(x,y),canal)
        if not 0 < ray.length <= 24:continue
        u,v=ray.coords[-1]
        result.append([u+2*(u-x)/ray.length,v+2*(v-y)/ray.length,h,tint])
    return result


def homes():
    import villages21
    if D.name in villages21.PLACES:
        return villages21.houses(sys.modules[__name__])
    import reg_homes,reg_trades
    houses=list(geo('房子'))
    objects=list(geo('小物件'))
    levels={k:v for k,*v in read('房子高度.json')['房子']}
    for k,z in getattr(topo,'snow_floors',{}).items():levels[k][0]=z
    reg_homes.configure(D,topo,houses,objects)
    reg_trades.configure(D,topo,houses,objects)
    import city_homes,facades5
    designer=city_homes if D.name in city_homes.COUNTS else facades5
    facade=designer.load(D)
    a=Archive(out,'houses')
    anchors={}
    for p,g in sorted(houses,key=lambda row:row[0]['id']):
        if p['kind']=='footbridge' or (slug=='canopy' and p['id']==44) or (slug=='viaduct' and p['id']==16627):continue
        k=p['id']
        if k in facade:
            levels[k][0]=designer.build(facade[k],topo.z)
        elif slug=='viaduct' and k==1993:
            from reg_transfer import inspection
            inspection(p,g,levels[k],objects)
        else:
            reg_homes.build(p,g,levels,topo.z)
            reg_trades.build(p,g,levels,topo.z)
        if slug=='snow' and k==8132:
            __import__('cliff_steps').porch(reg_homes.frontage(p,g,levels)['f'],topo)
        assert any(mesh.groups.values()),k
        anchors[str(k)]=[g.centroid.x,levels[k][0],g.centroid.y,0,0,p['parts'][0]['angle'],p['kind'],p.get('door')]
        a.drain(k if k else -1)  # Stream zero is world geometry.
    for i,h in reg_homes.platforms.items():
        if i not in facade and h is not None and str(i) in anchors:anchors[str(i)][1]=h
    market=reg_trades.street(D,topo)
    a.drain()
    a.close(dict(anchors=anchors,**({'antler_lamps':__import__('_reg_antler').antler_lamps} if slug=='antler' else {}),
                 tower_lights=getattr(__import__('_reg_antler'),'tower_lights',[]) if slug=='antler' else [],count=len(houses),shutters=getattr(reg_homes,'shutters',[]),
                 changes=getattr(reg_homes,'changes',[]),market=market,
                 ridges=__import__('_reg_maple').ridges if slug=='maple' else {},
                 clocks=__import__('_reg_docklands').clocks if slug in ('fogport','viaduct') else [],
                 thatch=__import__('_reg_sheaves').roof_stats if slug=='sheaves' else {},
                 turf=__import__('_reg_antler').metrics if slug=='antler' else {},
                 arms=__import__('_reg_viaduct').arms if slug=='viaduct' else {},
                 canal_lights=canal_lights() if slug=='fogport' else [],
                 beacon_windows=__import__('_reg_fog').lights if slug=='fogport' else {},
                 flights=__import__('_reg_crane').flights if slug=='crane' else {},
                 chimes=reg_homes.chimes,benches=reg_homes.benches,chimneys=reg_homes.chimneys))

SURVEY_FIT = set('oldcity maple cloud cherry canopy snow breeze kiln brine shingle tea westbay strand pans heron ridge sandpost moss coconut fogport crane sheaves kasa antler'.split())

def objects():
    import reg_port,reg_yards,reg_roads,reg_transit,reg_grove,reg_trades,reg_wear,reg_props
    import things,coast_props,reg_misc,reg_banks
    skip={'roofsun','gdoor','bstep','roofgarden'}
    if slug=='onsen':skip.update(('springpool','sr_egg'))
    # These surveyed features live on the corresponding building anchors.
    if slug=='maple':skip.update(('roofgear','pagoda','helipad'))
    if slug=='crane':skip.update(('castlegate','omikuji'))
    if slug in ('cherry','fogport'):
        import _reg_traders
        skip.update(_reg_traders.KINDS)
    for group in (reg_port,reg_yards,reg_roads,reg_transit,reg_grove,reg_trades):
        skip.update(group.KINDS)
    if slug=='fogport':
        import _reg_cargo
        skip.update(('roofgear','solar'))
        _reg_cargo.build(topo)
    surface=reg_port.surface(D,topo)
    coast_props._ground=topo.z
    a=Archive(out,'fixtures')
    counts,missing=Counter(),Counter()
    for p,g in geo('小物件'):
        k=p['kind']
        x,y=g.coords[0]
        if k in skip or reg_wear.skip(D,p,x,y):continue
        if slug=='canopy' and k=='waterwheel':continue
        if slug=='canopy' and k=='stump' and (x,y)==(3450,7670):continue
        f=mesh.Frame(x,y,surface(x,y),p.get('angle',0),'Props')
        if slug=='onsen' and k=='wellhead':__import__('_reg_onsen').well(f)
        elif slug=='kasa' and __import__('_reg_kasa').fixture(p,f,topo):pass
        elif slug=='sheaves' and __import__('_reg_sheaves').fixture(p,f,topo):pass
        elif slug=='antler' and __import__('_reg_antler').fixture(p,f,topo):pass
        elif slug=='viaduct' and __import__('_reg_viaduct').fixture(k,f):pass
        elif slug in ('fogport','viaduct') and k=='cwayb':
            f.b(0,0,.596,1.02,.12,1.21,'63797d')
            f.b(0,0,1.21,1.047,.145,.067,'b6a88d')
            f.b(.48,0,.55,.068,.151,1.46,'685a4c')
        elif slug=='fogport' and _reg_cargo.fixture(p,f):pass
        elif not (reg_banks.fixture(D.name,p,f) or reg_props.fixture(p,f) or reg_misc.fixture(p,f) or coast_props.fixture(p,f) or things.fixture(p,f)):missing[k]+=1
        counts[k]+=1
    if slug=='viaduct':
        import _reg_viaduct
        _reg_viaduct.siding(topo)
    if slug=='antler':__import__('_reg_antler').meadows(topo)
    if slug=='sheaves':__import__('_reg_sheaves').extras(topo)
    if slug in SURVEY_FIT:
        jsonfile(out/'verges.json',__import__('walkable').edges(D,topo))
    data=reg_wear.build(D,topo)
    extra=__import__('_reg_onsen').extras(topo) if slug=='onsen' else {}
    a.drain()
    a.close(dict(**extra,counts=counts,missing=missing,repairs=data,rotors=reg_props.rotors,
                 bay_props=__import__('_reg_sheaves').shore_details if slug=='sheaves' else [],
                 low_lights=__import__('_reg_antler').low_lights if slug=='antler' else []))
    print('unhandled',missing)

def bake(steps):
    global D
    if slug=='snow':
        import snow_garage
        with snow_garage.stage(D) as (staged,site):
            original,D=D,staged
            topo.snow_site=site
            try:return _bake(steps)
            finally:D=original
    return _bake(steps)


def _bake(steps):
    import reg_land
    shared.D=D
    shared.M=D/'地图'
    reg_land.setup(D,topo)
    reg_land.prepare(D,topo)
    if slug=='onsen':__import__('_reg_onsen').prepare(topo)
    import reg_track
    if slug!='sylvan':reg_track.cut(D,topo)
    import reg_roads
    reg_roads.prepare(D,topo)
    if slug in SURVEY_FIT:
        __import__('walkable').fit(D,topo)
    if slug=='onsen':__import__('_reg_onsen').finish(topo)
    import reg_thresholds
    if slug=='sylvan':__import__('sylvan').prepare()
    thresholds=[] if slug in ('kasa','onsen','sylvan') else reg_thresholds.fit(D,topo)
    import street_grade
    if D.name in street_grade.SLOPES:
        import reg_homes
        street_grade.fit(topo,D.name,reg_homes,thresholds)
        if slug=='snow':__import__('cliff_steps').adjust_house(topo,thresholds)
    if slug=='antler':__import__('antler_homes').fit(D,topo)
    if slug=='sheaves':__import__('_reg_sheaves').prepare(topo)
    if slug in ('oldcity','maple','cloud','viaduct','cherry'):__import__('cityqa_ground').fit(D,topo)
    if slug=='kasa':__import__('_reg_kasa').prepare(topo)
    __import__('parking_grade').fit(topo,D)
    # Street verge grading must not refill the cells cut for rice terraces.
    if slug=='kasa':
        import numpy as np
        np.minimum(topo._bed,topo.terrace_limit,out=topo._bed)
    out.mkdir(exist_ok=True)
    if not steps or 'earth' in steps:
        jsonfile(out/'thresholds.json',thresholds)
        jsonfile(out/'bays.json',getattr(topo,'bay_changes',[]))
    if not steps or 'views' in steps:
        (out.parent/(slug+'.tscn')).write_bytes((out.parent/'coast.tscn').read_bytes().replace(b'Coast',slug.title().encode()).replace(b'"coast"',('"'+slug+'"').encode()))
        if D.name in __import__('villages21').PLACES:
            scene=out.parent/(slug+'.tscn')
            scene.write_bytes(scene.read_bytes().replace(b'/district.gd',b'/villages14.gd'))
    for step in steps or ['earth','views','streets','leaves','houses','town_traffic','yards','fixtures']:
        print(step,flush=True)
        if step=='views':shots()
        elif step=='earth':reg_land.terrain(D,topo,out)
        elif step=='houses' and slug in ('sheaves','kasa','onsen','sylvan'):
            __import__('four_homes').bake(D,out)
        elif slug=='sylvan':__import__('sylvan').layer(step,out)
        elif step=='houses':homes()
        elif step=='fixtures':objects()
        else:
            a=Archive(out,step)
            module={'streets':'reg_roads','town_traffic':'reg_transit','yards':'reg_yards','leaves':'reg_grove'}[step]
            data=__import__(module).build(D,topo)
            a.drain()
            if step=='streets':
                import reg_port
                data['harbour']=reg_port.build(D,topo)
                a.drain()
            a.close(data)

if __name__=='__main__':
    D=Path(sys.argv[1])
    slug=PLACES[D.name]
    out=shared.ROOT/'game'/'town'/slug
    bake(sys.argv[2:])
