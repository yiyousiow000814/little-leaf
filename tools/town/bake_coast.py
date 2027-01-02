"""Bake the fishing town against the local #740 map extract."""
from pathlib import Path
import sys
import bake_town as shared
from bake_town import topo,mesh,geo,read,Archive,jsonfile
from collections import Counter

def locations():
    shots={}
    def place(name,x,y,u,v,high=1.7,aim=2):
        shots[name]=[[x,topo.z(x,y)+high,y],[u,topo.z(u,v)+aim,v]]
    place("Village",6610,12340,6440,11186,1260)
    place("Harbour",6512,11635,6435,11450,109)
    shots["Pier"]=[[6500,3.6,11539],[6470,12,11410]]
    shots["Night"]=shots["Pier"]
    place("Beach",6575,11463,6550,11442)
    place("Nets",6268,11225,6290,11193)
    place("Market",6462,11398,6487,11402,1.67,2.7)
    place("Tiles",6487,11414,6486,11402,4.5,3.5)
    place("Ice",6472,11399,6483,11405,1.57,1.1)
    place("Boulevard",6475.2,11433.6,6411,11400,1.65,4)
    place("Shutters",6338,11287,6367,11327,1.6,3.3)
    place("Shell",6420,11285,6466,11301)
    place("Shops",6592.2,11349.2,6562,11343)
    place("Stairs",6405.6,11312.3,6395,11329)
    place("Steps",6726,11389,6727,11404)
    place("North",6340,11040,6310,10840,135)
    place("Station",6111,10858,6150,10850,1.7,3.7)
    place("Park",6712,11274,6731,11269)
    shots["Tower"]=[[6304,6,11691],[6264,14,11681]]
    shots["Beacon"]=[[6577,12,11647],[6600,10,11675]]
    shots["StreetNight"]=[[6461,3.45,11551.4],[6471,3.9,11553]]
    shots["Weak"]=[[6377,3.45,11496],[6373.7,4.1,11502.5]]
    shots["Mended"]=[[6499,3.45,11511],[6503.5,4.45,11508.1]]
    shots["SeaLights"]=[[6477,2.25,11566],[6502,4,11515]]
    shots["Shade"]=[[6480,3.5,11557],[6468.5,5.206,11552.8]]
    shots["WeakLow"]=shots["Weak"]
    place("Workshop",6328,11068,6323,11091)
    place("Mooring",6566,11461,6570,11450,1.62,.71)
    place("Linen",6446,11215,6448,11208,1.55,3.75)
    place("Rope",6724,11364,6724,11355,1.65,3.3)
    place("Workyard",6545,11449,6538.7,11442,1.42,1.94)
    place("Pond",6818,11415,6811,11413,1.7,1.5)
    place("Basin",6813,11421,6813,11414,7.7,.1)
    place("FromLane",6806,11420,6814,11413,1.64,.0)
    place("Cove",6838,11359,6834,11329,24,.0)
    place("Netting",6585,11447,6570,11441,1.6,1.21)
    place("Mouth",5911,11086,5880,10999,72,2)
    place("Street",6313.3,11141.3,6306.5,11160.6)
    place("Fish",6477.16,11401.6,6477.4,11403.2,1.83,1.034)
    place("Uphill",6427,11268.8,6432,11254)
    place("Cord",6341.22,11227.28,6342.4,11227.7,1.12,.53)
    place("Cord2",6341.68,11226.55,6342.4,11227.7,1.07,.52)
    place("Cord3",6342.75,11226.36,6342.4,11227.7,1.02,.55)
    shots["Rust"]=[[6308.46,3.05,11690.42],[6307.72,3.59,11694.82]]
    shots["RustLow"]=[[6308.35,2.20,11694.02],[6307.88,1.988,11694.8]]
    shots["RustNight"]=shots["Rust"]
    shots["Patch"]=[[6524.6,4.63,11458.8],[6515.8,3.95,11451.5]]
    shots["Stern"]=[[6519.3,2.9,11459.1],[6516.28,2.85,11456.6]]
    shots["TornNet"]=[[6564.8,2.54,11449.7],[6567.1,2.38,11443.3]]
    shots["Shed"]=[[6768.4,7.5,11567.4],[6764.1,7.18,11565.5]]
    shots["ShedHigh"]=[[6768.4,10.5,11564.3],[6764.1,7.18,11565.5]]
    shots["ShedEnd"]=[[6764.3,7.1,11569.6],[6764.1,6.82,11565.5]]
    shots["ShedSouth"]=[[6764.3,7.1,11561.6],[6764.1,6.82,11565.5]]
    jsonfile(out/'views.json',shots)

def buildings():
    import coast_homes,coast_trades,coast_beacons as rampart,coast_port,coast_transit as traffic
    houses=list(geo('房子'))
    levels={k:v for k,*v in read('房子高度.json')['房子']}
    for k,h in topo.snow_floors.items():levels[k][0]=h
    coast_homes.configure(houses,list(geo('小物件')))
    coast_trades.setup(D)
    import facades5
    facade=facades5.load(D)
    a=Archive(out,'houses')
    anchors={}
    for p,g in sorted(houses,key=lambda r:r[0]['id']):
        k=p['id']
        if k in traffic.IDS:continue
        if k in facade:levels[k][0]=facades5.build(facade[k],topo.z)
        elif k in coast_port.IDS:assert coast_port.canopy(p,g,levels,topo.z)
        elif k in rampart.IDS:
            assert rampart.build(p,g,levels,topo.z)
        else:
            coast_homes.build(p,g,levels,topo.z)
            coast_trades.build(p,g,levels,topo.z)
        assert any(mesh.groups.values()),k
        anchors[str(k)]=[g.centroid.x,levels[k][0],g.centroid.y,0,0,p['parts'][0]['angle'],p['kind'],p.get('door')]
        a.drain(k)
    meta=dict(elevations=coast_homes.changes)
    coast_homes.ropes(topo.z)
    meta.update(anchors=anchors,transport=sorted(traffic.IDS),count=len(houses))
    a.drain()
    a.close(meta)

def fixtures():
    import coast_trades,things,coast_props
    import coast_port,coast_yards,coast_roads,coast_transit,coast_grove
    groups=[coast_port,coast_yards,coast_roads,coast_transit,coast_grove]
    skip={'roofsun','gdoor','bstep'}
    for group in groups:
        skip.update(group.KINDS)
    coast_trades.setup(D)
    coast_props.setup(D,topo)
    surface=coast_port.surface(D,topo)
    a=Archive(out,'fixtures')
    counts=Counter()
    missing=Counter()
    for p,g in geo('小物件'):
        k=p['kind']
        if k in skip:continue
        x,y=g.coords[0]
        h=surface(x,y)
        if k=='bench' and 6139<=x<=6162 and 10817<=y<=10887:h=coast_transit.deck_z(x,y)
        f=mesh.Frame(x,y,h,p.get('angle',0),'Props')
        if not (coast_trades.fixture(p,f) or coast_props.fixture(p,f) or things.fixture(p,f)):missing[k]+=1
        counts[k]+=1
    spice_stats=coast_trades.street(topo.z)
    verges=__import__('walkable').edges(D,topo)
    a.drain()
    a.close(dict(verges=verges,counts=dict(counts),missing=dict(missing),market=spice_stats))
    print('unhandled',missing,flush=True)

def bake(D,steps):
    import coast_port
    shared.D=D
    shared.M=D/'地图'
    topo.setup(D)
    import coast_topo,coast_roads,coast_homes
    coast_topo.prepare(D,topo)
    coast_roads.prepare(D,topo)
    import street_grade
    out.mkdir(exist_ok=True)
    __import__('cityqa_ground').walkways(D,topo)
    rows=street_grade.fit(topo,D.name,coast_homes)
    __import__('cityqa_ground').fit(D,topo)
    __import__('parking_grade').fit(topo,D)
    if not steps or 'earth' in steps:
        jsonfile(out/'thresholds.json',rows)
    coast_homes.configure(list(geo("房子")),list(geo("小物件")))
    for step in steps or ['views','earth','streets','town_traffic','houses','fixtures','yards','leaves']:
        print('building',step,flush=True)
        if step=='views':locations()
        elif step=='earth':shared.terrain(out,coast=True)
        elif step=='houses':buildings()
        elif step=='fixtures':fixtures()
        else:
            a=Archive(out,step)
            module={'streets':'coast_roads','town_traffic':'coast_transit','yards':'coast_yards','leaves':'coast_grove'}[step]
            data=__import__(module).build(D,topo)
            a.drain()
            if step=='streets':
                data['harbour']=coast_port.build(D,topo)
                a.drain()
            a.close(data)

if __name__=='__main__':
    D=Path(sys.argv[1])
    out=shared.ROOT/'game'/'town'/'coast'
    bake(D,sys.argv[2:])
