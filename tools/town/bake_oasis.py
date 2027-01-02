"""Desert district exterior. Source and generated files are independent of Leaf Town."""
from pathlib import Path
import sys
import bake_town as shared
from bake_town import topo,mesh,geo,read,Archive,jsonfile
from collections import Counter

def locations():
    shots={}
    def place(name,x,y,u,v,high=1.7,aim=2):
        shots[name]=[[x,topo.z(x,y)+high,y],[u,topo.z(u,v)+aim,v]]
    place("Village",13900,8268,14012,7665,593)
    place("Garden",14077,7620,14034,7370,197)
    place("Wall",13702,7701,13733,7696,3,4)
    place("SouthGate",13994,8057,13996,8026,1.8,4)
    place("Well",14102,7702,14101,7691,3.55,.1)
    place("Wells",14087,7717,14107,7690,28)
    place("Dusk",14109,7704,14101,7691,3.45,.33)
    place("Camels",14079,7859,14091,7853)
    place("Caravan",14006,7864,14018,7830)
    place("Canal",14037,7770,14041,7756)
    place("Rugs",13938,7764,13939,7750)
    place("Market",13926,7779,13945,7781,39,0)
    place("Spices",13896,7657,13899,7651)
    place("Street",14043,7644,14078,7642)
    place("Shade",14043,7644,14055,7637)
    place("Hall",14238,7707,14218,7690,2.3,5)
    place("Roof",14246,7658,14218,7690,29,6)
    place("Lake",13985,7420,14079,7391,3,0)
    place("Dates",13928,7392,13914,7404,4.2)
    place("Lane",14119,7781,14134,7741)
    place("Night",14119,7781,14134,7741)
    place("Station",14228,8168,14228,8187,2.2,4)
    place("StationHigh",14335,8158,14210,8200,84)
    place("Watering",14088,7676,14094,7681,1.73,1.3)
    place("TwoWells",14113,7708,14100,7690,6,.1)
    place("Bazaar",13935,7740,13938,7725,1.62,1.3)
    place("ShadeWalk",13935,7768,13934,7744,1.6,1.55)
    place("Shop",13907,7657,13898,7651)
    place("Riverside",14172,7503,14161,7425,7.2)
    place("Overlook",13972,7447,14076,7347,65,1)
    place("Dunes",14249,7480,14280,7482,26)
    place("Train",14258,8210,14217,8208,10)
    place("SpiceRoad",14047,7641,14028,7641)
    place("StreetNight",13940,7777,13937,7757)
    place("OldTown",14066,7843,13994,7678,145)
    place("Brook",13909,7406,13935,7389,1.85,1.4)
    place("GardenPath",13974,7402,14010,7398,2.2,1.1)
    place("Carpet",13936,7756,13947,7763)
    place("Palms",14031,7770,14047,7712,2,2)
    place("Sand",13928,7928,14072,7665,132,1)
    jsonfile(out/'views.json',shots)

def buildings():
    import adobe,spices,oasis_wall as rampart,oasis_transit as traffic
    houses=list(geo('房子'))
    levels={k:v for k,*v in read('房子高度.json')['房子']}
    for k,h in topo.snow_floors.items():levels[k][0]=h
    adobe.configure(houses,list(geo('小物件')))
    spices.setup(D)
    import facades5
    facade=facades5.load(D)
    a=Archive(out,'houses')
    anchors={}
    for p,g in sorted(houses,key=lambda r:r[0]['id']):
        k=p['id']
        if k in traffic.IDS:continue
        if k in (2238,2266,2267,2293):continue  # Contiguous compounds use the same parent.
        if k in facade:levels[k][0]=facades5.build(facade[k],topo.z)
        elif k in (108,13364,13365):
            __import__('facade_wells').build(p,levels[k][0])
        elif k in rampart.IDS:
            assert rampart.build(p,g,levels,topo.z)
        else:
            adobe.build(p,g,levels,topo.z)
            spices.build(p,g,levels,topo.z)
        assert any(mesh.groups.values()),k
        anchors[str(k)]=[g.centroid.x,levels[k][0],g.centroid.y,0,0,p['parts'][0]['angle'],p['kind'],p.get('door')]
        a.drain(k)
    meta=rampart.grounds(D,topo)
    meta.update(anchors=anchors,transport=sorted(traffic.IDS),count=len(houses))
    a.drain()
    a.close(meta)

def fixtures():
    import spices,things,desert_props
    import oasis_water,oasis_yards,oasis_roads,oasis_transit,oasis_grove
    groups=[oasis_water,oasis_yards,oasis_roads,oasis_transit,oasis_grove]
    skip={'roofsun','gdoor','bstep'}
    for group in groups:
        skip.update(group.KINDS)
    spices.setup(D)
    desert_props.setup(D,topo)
    a=Archive(out,'fixtures')
    counts=Counter()
    missing=Counter()
    for p,g in geo('小物件'):
        k=p['kind']
        if k in skip:continue
        x,y=g.coords[0]
        h=topo.water(x,y) if k=='boat' else topo.z(x,y)
        if k=='bench' and 14163<=x<=14293 and 8191.7<=y<=8227.3:h=oasis_transit.deck_z(x)
        f=mesh.Frame(x,y,h,p.get('angle',0),'Props')
        if not (spices.fixture(p,f) or desert_props.fixture(p,f) or things.fixture(p,f)):missing[k]+=1
        counts[k]+=1
    spice_stats=spices.street(topo.z)
    drink=desert_props.add_drinker(topo)
    verges=__import__('walkable').edges(D,topo)
    a.drain()
    a.close(dict(verges=verges,counts=dict(counts),missing=dict(missing),market=spice_stats,drink=drink))
    print('unhandled',missing,flush=True)

def bake(D,steps):
    import oasis_water
    shared.D=D
    shared.M=D/'地图'
    topo.setup(D)
    oasis_water.prepare(D,topo)
    import street_grade,adobe
    out.mkdir(exist_ok=True)
    __import__('cityqa_ground').walkways(D,topo)
    rows=street_grade.fit(topo,D.name,adobe)
    __import__('cityqa_ground').fit(D,topo)
    __import__('facade_wells').sink(geo('房子'),topo,{k:v for k,*v in read('房子高度.json')['房子']})
    __import__('parking_grade').fit(topo,D)
    if not steps or 'earth' in steps:
        jsonfile(out/'thresholds.json',rows)
    for step in steps or ['views','earth','streets','town_traffic','houses','fixtures','yards','leaves']:
        print('building',step,flush=True)
        if step=='views':locations()
        elif step=='earth':shared.terrain(out,arid=True)
        elif step=='houses':buildings()
        elif step=='fixtures':fixtures()
        else:
            a=Archive(out,step)
            module={'streets':'oasis_roads','town_traffic':'oasis_transit','yards':'oasis_yards','leaves':'oasis_grove'}[step]
            data=__import__(module).build(D,topo)
            a.drain()
            if step=='streets':
                data['waterworks']=oasis_water.build(D,topo)
                a.drain()
            a.close(data)

if __name__=='__main__':
    D=Path(sys.argv[1])
    out=shared.ROOT/'game'/'town'/'oasis'
    bake(D,sys.argv[2:])
