"""Bake the Xingchuan survey in its own Godot scene. Pass the 星川 folder first."""
import json
from pathlib import Path
import sys

import regions as r
import reg_land
import reg_roads
import reg_transit
import reg_track


def stage(folder,out):
    import struct
    import json
    d=folder/'四等星和屏幕'
    props=json.loads((d/'四等星_位置.json').read_bytes())['东西']
    sprites={}
    with (out/'plaza.bin').open('wb') as buf:
        for p in props:
            if '图' not in p:continue
            art=p['图']
            if art not in sprites:
                data=(d/'贴图'/art).read_bytes()
                sprites[art]=[buf.tell(),len(data)]
                buf.write(data)
            p['image']=sprites[art]
    (out/'plaza.json').write_text(json.dumps(props,ensure_ascii=False,separators=(',',':')),'utf8')


def shots():
    views={}
    def shot(key,x,y,u,v,h=1.65,z=4,fov=None):
        views[key]=[[x,r.topo.z(x,y)+h,y],[u,r.topo.z(u,v)+z,v]]
    shot('Village',25140,10838,25481,10363,414,18)
    shot('Survey',25623,10425,25623,10425,1970,0)
    for key in ('Cross','CrossNight'):
        shot(key,25414,10354,25395,10337,2.25,7.4)
    shot('Stage',25403,10344,25397.3,10338.1,1.68,2.35)
    shot('GinzaDusk',25454,10350,25395,10350,3.8,11.0)
    shot('SquareNight',25408,10367,25387,10324,15,13)
    shot('Theatre',25316,10130,25345,10130,2.2,6)
    shot('Station',25701,10351,25732,10350,2.25,8)
    shot('StationHigh',25685,10431,25744,10350,65,8)
    shot('South',25416,10519,25414,10352,34,10)
    shot('Hospital',25412,11060,25451,11060,5,9)
    views['Kitchen']=[[25605.45,12.06,10915.96],[25608.7,11.66,10918.64]]
    views['Clinic']=[[25441.3,12.94,11060.4],[25484.2,12.65,11060.4]]
    views['StageNight']=views['Stage']
    views['BlueHourDusk']=[[25403.7,18.15,10356.55],[25398.6,16.68,10338.28]]
    r.jsonfile(r.out/'views.json',views)


def houses():
    from star_homes import build
    build(r.D,r.topo,r.out)
    import star_marks
    star_marks.build(r.D,r.topo,r.out)


def bake(source,steps):
    r.D=source
    r.slug='star'
    r.PLACES['星川']=r.slug
    r.out=r.shared.ROOT/'game'/'town'/r.slug
    import reg_grove
    species=reg_grove._species
    def compatible(name,kind,*args,**kwargs):
        return species(name,{'tree':'round','maple':'redmaple','bamboo':'bamboo_t','jpine':'windpine'}.get(kind,kind),*args,**kwargs)
    reg_grove._species=compatible
    import reg_port
    reg_port.STONE['钢架']='65798a'
    reg_land.BASE['星川']='98ac77'
    reg_transit.WEAR['星川']=('lean','')
    import reg_homes
    reg_homes.PALETTES['星川']=('5c6b62',)
    reg_track.DATUM['星川']=22.6
    # Only the three high rail platforms meet the viaduct. The coach lanes stay at grade.
    from functools import lru_cache
    @lru_cache(None)
    def platforms(d):
        return [g for p,g in reg_track.features(d,'地块') if p['kind']=='platform' and g.centroid.x>25735]
    reg_track.decks=platforms
    maps=r.D/'地图'
    spec=json.loads((maps/'路面怎么铺.json').read_bytes())['地区'][0]['面']
    for key,label in [('柏油（大街）','大马路'),('柏油','街道'),('步道红砖','步道'),('巷子','巷子'),('人行道石板','人行道')]:
        if label in spec:reg_roads.DEFAULTS[key]=(reg_roads.DEFAULTS[key][0],spec[label]['颜色'][0][1:])
    # The station is a stacked interchange: do not lift the ground-level
    # concourse to the train platform datum ten metres overhead.
    import reg_thresholds
    original_surfaces=reg_thresholds._surfaces
    def ground_surfaces(d,t):
        import shapely as sh
        edges=[pair for pair in original_surfaces(d,t)[0] if pair[0]!='platform']
        return edges,sh.STRtree([g for _,g in edges])
    reg_thresholds._surfaces=ground_surfaces
    # Keep the spectators' apron open at the surveyed outdoor stage.
    import reg_yards
    source_rows=reg_yards._read
    def theatre_access(d,key):
        import shapely as sh
        gap=sh.Point(25397.3,10338.1).buffer(4.9)
        for p,g in source_rows(d,key):
            if key=='线状物' and p['kind']=='lowwall' and gap.intersects(g):
                for segment in sh.get_parts(g.difference(gap)):
                    if segment.length>.5:yield p,segment
            else:
                yield p,g
    reg_yards._read=theatre_access
    r.shots=shots
    r.homes=houses
    r.SURVEY_FIT.add('star')
    layers=['earth','views','streets','leaves','houses','town_traffic','yards','fixtures']
    if steps==['ornaments']:
        r.homes=lambda:None
        r.bake(['houses'])
    else:
        r.bake([s for s in steps if s!='ornaments'] or layers)
    if not steps or 'views' in steps:
        stage(source,r.out)
        scene=r.out.parent/'star.tscn'
        scene.write_bytes(scene.read_bytes().replace(b'/district.gd',b'/star.gd'))
    if not steps or 'ornaments' in steps:
        __import__('star_props').build(r.D,r.topo,r.out)


if __name__=='__main__':
    bake(Path(sys.argv[1]),sys.argv[2:])
