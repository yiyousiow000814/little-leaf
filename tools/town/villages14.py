"""Export the 14 village surveys and authored model inputs from #740, areas 43–56."""
import sys
import json
import re
import math
from pathlib import Path
from collections import defaultdict
import numpy as np

import regions as r
import reg_transit
import reg_thresholds

PLACES = dict(zip(
    '潮见村 染井村 杉下村 麦笛村 竹里村 风渡村 东角村 枫脚村 东望港 极光湾 松林牧场 北角渔港 雪口驿 雾松哨'.split(),
    'nori indigo cedar barley bamboo sail plum persimmon oyster aurora dairy fishnet snowgate resin'.split()))


def fallen_lamp(d):
    # The briefs specify rounded coordinates. Use the actual point on the street.
    text = (d/'说明.md').read_text('utf8')
    target = re.search(r'^- [^\n]*路灯[^\n]*?坐标约 \(([\d.]+),\s*([\d.]+)\)',text,re.M)
    if not target:
        return {}
    x,y = map(float,target.groups())
    lamps = [p.coords[0] for row,p in r.geo('小物件') if row['kind']=='lamp']
    if not lamps:
        return {}
    loc = min(lamps,key=lambda a:math.dist(a,(x,y)))
    if math.dist(loc,(x,y)) > 1:
        return {}
    return {loc:{'样子和原因':target[0].split('。')[0].removeprefix('- ')}}


def fit(d,t):
    # The authored reference already includes stairs and exact floor heights.
    # Do not run the older survey's entrance-raising heuristic here.
    t.snow_floors = {}
    t.bay_changes = []
    import walkable
    walkable.fit(d,t)
    if d.name=='竹里村':
        import villages14_stair
        villages14_stair.lower_apron(t,table(d)[12989]['位置'])
    return []


def table(d):
    result={i['编号']:i for i in json.loads((d/'房子'/(d.name+'.json')).read_bytes())}
    heights={key:z for key,z,*_ in json.loads((d/'地图'/'房子高度.json').read_bytes())['房子']}
    for key,row in result.items():
        row['位置']['一楼地板海拔']=heights[key]
    return result


def slot(key, materials):
    row=materials[key]
    if '料' in row:
        return 'Panel_'+'_'.join(str(x) for x in (int(round(row['每片宽']*1000)),int(round(row['每片高']*1000)),int(round(row['缝宽']*1000)),row['缝颜色'][1:]))
    if key.startswith('gls'):return 'Windows'
    if key.startswith('glo'):return 'PorchLight'
    if key in ('wood','woodd','rim','sof','fw'):return 'Timber'
    if key.startswith('wa'):return 'Walls'
    if key in ('brs','cop'):return 'Copper'
    return 'Joinery'


def houses():
    # Consume the same polygon stream as the source GLB exporter. Transform
    # door-local vertices once, retaining each owner's movable origin.
    d=r.D
    ref=d.parent/'共用'/'十四个村的房子'
    sys.path.insert(0,str(ref/'参考程序'))
    import 造型 as gen
    from villages14_inside import interior
    design=table(d)
    rooms={q['编号']:q for q in json.loads((d/'里面'/(d.name+'.json')).read_bytes())}
    arches=0
    specs=json.loads((ref/'造型输入'/(d.name+'.json')).read_bytes())
    materials=json.loads((ref/'材料.json').read_bytes())[d.name]
    owners={item['id']:item for item in specs['房子'] if item['main']}
    assert set(owners)=={k for k,v in design.items() if '另外给' not in v}
    if 12989 in owners:owners[12989]['step']=0
    anchors={}
    survey={p['id']:p for p,g in r.geo('房子')}
    stream=r.Archive(r.out,'houses')
    for key in gen.build(specs):
        info=design[key]
        face=info['位置']
        x,y=face['门面正中']
        u,v=face['往右']
        w,dz=face['往屋里']
        altitude=face['一楼地板海拔']
        main=owners[key]
        assert math.dist([u,v],[math.cos(main['a']),math.sin(main['a'])])<.001
        assert math.dist([-v,u],[-w,-dz])<.001
        if key==13490:
            # This canopy belongs to the timber pier below the cliff.
            import reg_port
            altitude=reg_port.surface(d,r.topo)(x+4*w,y+4*dz)
        base=np.array([x,altitude,y])
        axes=np.array([[u,0,v],[-w,0,-dz],[0,1,0]])
        anchor=[x,altitude,y,0,0,main['a'],info['种类'],survey[key].get('door')]
        frame=r.mesh.Frame(x,y,altitude,main['a'],'Timber')
        arches+=interior(gen.wk.M,frame,info,rooms.get(key),d.name)
        if key==12989:
            import villages14_stair
            villages14_stair.switchback(frame,r.topo)
        stream.drain(key)
        batch=defaultdict(list)
        for name,faces in gen.wk.M.items():
            points=np.array([(f[0],f[j],f[j+1]) for f in faces for j in range(1,len(f)-1)])
            if not points.size:continue
            tri=points@axes+base
            rgb=list(bytes.fromhex(materials[name]['颜色'][1:]))
            batch[slot(name,materials)].append((tri,np.broadcast_to(rgb,(len(tri),3))))
        for material,parts in batch.items():
            vertices,colours=(np.concatenate(arr) for arr in zip(*parts))
            normal=np.cross(vertices[:,2]-vertices[:,0],vertices[:,1]-vertices[:,0])
            ok=np.linalg.norm(normal,axis=1)>1.e-9
            if ok.any():stream.send(material,vertices[ok],colours[ok],owner=key)
        assert batch
        anchors[str(key)]=anchor
    assert set(map(int,anchors))==set(owners)
    from villages14_park import garages
    garages(d/'停车楼',stream,anchors,materials,slot)
    assert arches==(108 if d.name=='竹里村' else 0)
    stream.close(dict(anchors=anchors,count=len(anchors),pending=sorted(set(design)-set(map(int,anchors))),
                      arches=arches,portals=sum(len(q.get('新加外门',[])) for q in rooms.values())))


def views():
    views={}
    homes=list(table(r.D).values())
    xy=np.array([h['位置']['门面正中'] for h in homes])
    a,b=np.median(xy,axis=0)
    reach=np.percentile(np.hypot(*(xy-[a,b]).T),82)
    z=float(np.median([h['位置']['一楼地板海拔'] for h in homes]))
    views['Village']=[[a+reach*.45,z+reach*1.03,b+reach*.99],[a,z,b]]
    views['Court']=[[a-reach*.24,z+reach*.42,b-reach*.35],[a,z,b]]
    for h in homes:
        if '另外给' in h:continue
        f=h['位置']
        x,y=f['门面正中']
        u,v=f['往右']
        w,dz=f['往屋里']
        hgt=f['一楼地板海拔']
        gap=min(9.,max(5.,h.get('宽',8)*.67))
        xx,yy=x+3*u-gap*w,y+3*v-gap*dz
        elev=r.topo.z(xx,yy)
        views['Front'+str(h['编号'])]=[[xx,elev+1.64,yy],[x,hgt+2.68,y]]
    for j,(p,g) in enumerate(sorted(r.geo('道路'),key=lambda item:item[1].distance(__import__('shapely').Point(a,b)))):
        if g.geom_type!='LineString' or g.length<22:continue
        m=g.project(__import__('shapely').Point(a,b))
        t=min(max(0,m-9),g.length-18)
        x,y=g.interpolate(t).coords[0]
        u,v=g.interpolate(t+18).coords[0]
        views['Lane'+str(j)]=[[x,r.topo.z(x,y)+1.63,y],[u,r.topo.z(u,v)+2.42,v]]
        if j>=10:break
    for h in homes:
        if not h['名字'] or '另外给' in h:continue
        f=h['位置']
        x,y=f['门面正中']
        u,v=f['往右']
        w,dz=f['往屋里']
        gap=min(13.,max(7.8,h.get('宽',8)*.86))
        xx,yy=x-4*u-gap*w,y-4*v-gap*dz
        elev=r.topo.z(xx,yy)
        views['Shop'+str(h['编号'])+'Dusk']=[[xx,elev+1.63,yy],[x,f['一楼地板海拔']+2.2,y]]
    choices=dict(zip(PLACES.values(),[
        'Lane6 Front12359 Shop2488Dusk',
        'Lane5 Front2171 Shop12414Dusk',
        'Lane4 Front12910 Shop12916Dusk',
        'Lane2 Front12866 Shop12865Dusk',
        'Lane2 Front13007 Shop12958Dusk',
        'Lane0 Front12782 Shop12779Dusk',
        'Lane9 Front13031 Shop13023Dusk',
        'Lane2 Front12830 Shop2370Dusk',
        'Lane1 Front11827 Shop11838Dusk',
        'Lane2 Front11618 Shop2010Dusk',
        'Lane3 Front11966 Shop2481Dusk',
        'Lane5 Front11561 Shop11548Dusk',
        'Lane4 Front12033 Shop12020Dusk',
        'Lane4 Front11597 Shop2009Dusk']))
    keys=choices[r.slug].split()
    views={k:views[k] for k in ['Village','Court',*keys]}
    views['Night']=views[keys[1]]
    if r.slug=='sail':
        views['Tower']=[[21264,16.6,8086],[21235,23,8076]]
        views['Deck']=[[21293,21,7948],[21316,15,7953]]
    if r.slug in ('oyster','aurora','snowgate'):
        x,y={'oyster':(16384.1,5523.5),'aurora':(9945,744),'snowgate':(6782,1308)}[r.slug]
        h=r.topo.z(x,y)
        views['Grade']=[[x-15,h+14,y+14],[x,h,y]]
    if r.slug=='bamboo':
        views['Switchback']=[[21982.9,46.91,14284.23],[21973.26,43.6,14279.27]]
    if r.slug=='aurora':
        views['Load']=[[9948.1,47.56,755.5],[9957.6,45.82,759.0]]
    if r.slug=='snowgate':
        views['Red']=[[6782.1,44.2,1311.2],[6775.93,42.4,1316.96]]
        views['White']=[[6795.0,44.1,1317.31],[6801.31,42.1,1310.38]]
    r.jsonfile(r.out/'views.json',views)
    path=r.out.parent/(r.slug+'.tscn')
    path.write_bytes(path.read_bytes().replace(b'/district.gd',b'/villages14.gd'))


def main():
    r.D=Path(sys.argv[1])
    r.PLACES.update(PLACES)
    r.slug=PLACES[r.D.name]
    r.out=r.shared.ROOT/'game'/'town'/r.slug
    import reg_land
    reg_land.BASE.update(dict(zip(PLACES,'9bbb74 9bbb74 86a563 bbb969 9bbb74 9eaf75 93ac75 a4ab6e 92a57a 98af82 99b67c 92a57a 98af82 86a563'.split())))
    # Only Wind Ferry and Snowgate lean now. The lower dent at East Port is
    # modelled over a straight shaft in the per-fixture wear pass.
    reg_transit.WEAR[r.D.name]=('lean' if r.D.name in ('风渡村','雪口驿') else 'ok','')
    reg_transit.defects=fallen_lamp
    reg_thresholds.fit=fit
    import reg_grove
    species=reg_grove._species
    def compatible(name,kind,*args,**kwargs):
        mapped={'jpine':'windpine','maple':'redmaple','bamboo':'bamboo_t'}.get(kind,kind)
        return species(name,mapped,*args,**kwargs)
    reg_grove._species=compatible
    import reg_banks,villages14_props,walkable
    reg_land.PLOTS.update(dye1='8299a9',dye2='6985a6',dye3='506e98',dye4='3b5475',graze='97b767',
                          hayfield='cfc075',swath='d4ae63',hotspring='85beac',glasspan='a8cac8')
    import streets
    streets._trails=walkable.risers
    fallback=reg_banks.fixture
    reg_banks.fixture=lambda name,p,f:villages14_props.add(p,f,r.topo) or fallback(name,p,f)
    reg_transit.KINDS.update(('fw_r','person','pagoda'))
    objects=r.objects
    def fixtures():
        r.jsonfile(r.out/'verges.json',walkable.edges(r.D,r.topo))
        objects()
    r.objects=fixtures
    r.homes=houses
    r.shots=views
    r.bake(sys.argv[2:])


if __name__=='__main__':
    main()
