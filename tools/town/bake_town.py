"""Build one stream per layer. Input is an extracted docs/design/world/codex folder."""
import os,sys,math,struct,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:1]=[str(ROOT/'tools'/x) for x in ('town','wheat','shell')]
import numpy as np, shapely as sh
from shapely.geometry import shape
from PIL import Image,ImageDraw,ImageFilter
from collections import Counter
import topo,mesh
from stream import Archive,block,jsonfile

def read(name):
    return json.loads((M/name).read_text('utf-8-sig'))

def geo(name):
    for f in read(name+'.geojson')['features']:
        yield f['properties'],shape(f['geometry'])

def terrain(path,arid=False,coast=False):
    import streets
    x,y,x1,y1=topo.bounds
    w,h=x1-x,y1-y
    meta=dict(origin=[x,y],size=[w,h],place=D.name)
    land=Image.new('RGB',(w*2,h*2),'#ddb782' if arid else '#a7ba72')
    paint=ImageDraw.Draw(land)
    cols=dict(garden='a4b872',court='d6bb90',dvg='bfad89',walk='d0b08b',pkwalk='e1c69c',
        jgarden='98b467',dvf='cdba9c',lawn='9aba67',grass_p='91a55c',paved='c4afa1',
        plaza='d5bf9f',veg='a48355',sandp='e1cfa6',green='85a85b',gravelc='b7a88d',
        flower='b09359',water='ab9970',wheat='debc60',park='92af63',farm='b19251',
        parking='938b80',yard='c5a47d',asphalt='898784',slab='c0b8a6',site='ccb482',
        testtrack='968d7d',track='bf7653',filterbed='699d9c',court_d='c68c62',sandlot='dbbf8e',
        deck='996848',pier='996848',clar='85aaaa',pit='856550')
    if arid:
        cols.update(court_d='cea370',garden='c5ac70',oasis='a6b06c',date1='b39c5c',date2='aba563',
                    date3='af995d',walk='d7b282',plaza_d='d4b183',stall_k='bf8d60',stall_s='c19065',
                    sandlot='d4af78',court='d0ab7e',tact='cf9850',jgarden='a59758',lawn='b1ab6b')
    def fill(poly,col):
        for b in sh.get_parts(poly):
            if b.geom_type=='Polygon':
                paint.polygon([((u-x)*2,(v-y)*2) for u,v in b.exterior.coords],fill='#'+col)
    if coast:
        cols.update(sandlot='edd5aa',tact='dfab65',beach='f1d9ad',sandcourt='edcda4')
        for patch in sh.get_parts(topo.beach):
            fill(patch,'f4dbac')
            for ring in patch.interiors:
                fill(sh.Polygon(ring),'a7ba72')
    a=Archive(path,'earth')
    features=list(geo('地块'))
    for p,g in features:
        k=p['kind']
        fill(g,cols.get(k,'c8b393' if k.startswith('dv') else 'b8b47f'))
    mask=sh.STRtree([b for p,b in topo.paves])
    for p,g in features:
        k=p['kind']
        if coast and k=='pier':continue
        if (k in ('tact','sandp') and (arid or coast)) or k in ('deck','pier','walk','pkwalk','slab','track','asphalt','plaza','testtrack','parking') or k.startswith('dv'):
            if not g.is_valid:g=g.buffer(0)
            for ix in mask.query(g):
                surface=topo.paves[ix][1]
                if not surface.is_valid:surface=surface.buffer(0)
                if g.intersects(surface):g=g.difference(surface)
            g=__import__('parking_grade').trim(topo,g)
            if g.is_empty:continue
            v=streets._triangles(g,1.6)
            if not len(v):continue
            pos=streets._xyz(v,topo.z)
            if k in ('deck','pier'):
                pos[:,:,2]=np.maximum(pos[:,:,2],topo.water(*v.reshape(-1,2).T).reshape(-1,3)+.35)
            pos[:,:,2]+=.024
            grp='Timber' if k in ('deck','pier') else 'Asphalt' if k in ('asphalt','parking','testtrack','track') else 'Paving'
            streets._geometry(grp,pos,cols.get(k,'c9b188'))
    a.drain()
    meta['parking']=__import__('parking_grade').build(topo,D)
    a.drain()
    with (path/'ground.bin').open('wb') as f:
        block(f,np.asarray(land.filter(ImageFilter.GaussianBlur(.95 if arid else .62))))
        yy,xx=np.mgrid[y:y1+1,x:x1+1]
        dem=topo.ground(xx,yy).astype('<f4')
        block(f,dem)
    if not topo.wet.is_empty:
        v=streets._triangles(topo.wet.buffer(2. if coast else 1.7),1.25 if arid else 2.65)
        if len(v):
            pos=streets._xyz(v,topo.water)
            streets._geometry('Water',pos,'479ca8' if arid else '68b5b9')
            a.drain()
    if coast:
        from coast_boundary import extend
        extend(M,topo)
        from coast_boundary import fishponds
        meta["bowls"]=fishponds(topo)
        # Offshore apron, with no triangles beneath the rest of the town.
        sea=topo.sea.buffer(1.65).union(sh.box(x-3500,y-3500,x1+3500,y1+3500).difference(sh.box(x,y,x1,y1)))
        for b in sh.get_parts(sea):
            for t in sh.get_parts(sh.constrained_delaunay_triangles(b)):
                mesh.Frame(key='Tide').tri(*[(u,v,0.) for u,v in list(t.exterior.coords)[:3]],'489fb5')
        a.drain()
    meta['plots']=dict(Counter(p['kind'] for p,g in features))
    meta['survey']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(M.iterdir()) if f.is_file() and f.suffix in ('.geojson','.json','.png','.csv')}
    a.close(meta)

RAIL={1926,1927,1928,13309,17351,17352,17353,17354}
def architecture_layer(path):
    import architecture,civic,trades
    houses=list(geo('房子'))
    props=list(geo('小物件'))
    levels={k:v for k,*v in read('房子高度.json')['房子']}
    for k,h in topo.snow_floors.items():levels[k][0]=h
    architecture.configure(houses,props)
    trades.setup(D)
    import facades5
    facades=facades5.load(D)
    a=Archive(path,'houses')
    anchors={}
    for p,g in sorted(houses,key=lambda r:r[0]['id']):
        k=p['id']
        if k in RAIL:continue
        if k in facades:levels[k][0]=facades5.build(facades[k],topo.z)
        elif not civic.build(p,g,levels,topo.z):
            architecture.build(p,g,levels,topo.z)
            trades.build(p,g,levels,topo.z)
        assert any(mesh.groups.values()),k
        base=levels[k][0]
        anchors[str(k)]=[g.centroid.x,base,g.centroid.y,0,0,p['parts'][0].get('angle',0),p['kind'],p.get('door')]
        a.drain(k)
    for k in sorted(set(facades)-set(levels)):
        h=facades[k]
        assert k//100 in levels
        z=facades5.build(h,topo.z)
        x,y=h['位置']['门面正中']
        anchors[str(k)]=[x,z,y,0,0,math.atan2(*h['位置']['往右'][::-1]),'annex',None]
        a.drain(k)
    meta=civic.grounds(D,topo.z,topo.water)
    a.drain()
    meta.update(anchors=anchors,transport=sorted(RAIL),count=len(houses))
    a.close(meta)

def fixtures(path):
    import trades,things
    trades.setup(D)
    skip=set('car car_r car_v car_w car_g car_y car_b car2 forklift bus van firetruck lorry ambulance gtruck coach_o coach_r digger lamp signal walksig bs_town bs_pole boom evpost psign paypost mapboard signpost lift stairs bufstop clockpole cport_v cport_w solcan sp_25 sp_35 sp_50 sp_70 tallreed bigfern bigclover round orange_t birch pine sakura olive ginkgo redmaple dropk dropw grate tactile refuge rtable zeb4 zeb5 zeb6 zeb7 zeb8 zeb9 zeb10 zeb11 stopline yield kbay bayb cbay bayg bay bayh baya lbay busbox arrow giveway greens flowerbed blooms hedge bush potrow herbs bgate cgate_g1 cgate_g2 cgate_w1 cgate_w2 cloth cloth_w fgate_o bstep gdoor roofsun roofgear roofgarden waterwheel'.split())
    omitted={(8993.3,7113.1),(8988.7,7113.1),(8996.7,7112.6),(9000.2,7112.3),(9001.1,7112.3),(8999.2,7112.4)}
    a=Archive(path,'fixtures')
    counts=Counter()
    missing=Counter()
    for i,(p,g) in enumerate(geo('小物件')):
        k=p['kind']
        if k in skip:continue
        x,y=g.coords[0]
        if (x,y) in omitted:continue
        h=topo.water(x,y) if k in ('duck','lily','rowboat','swanboat') else topo.z(x,y)
        if k in ('bollard','lifejk'):
            h=max(h,topo.water(x,y)+.35)+.024
        f=mesh.Frame(x,y,h,p.get('angle',0),'Props')
        if not (trades.fixture(p,f) or things.fixture(p,f)):missing[k]+=1
        counts[k]+=1
        if i%1700==0:a.drain()
    verges=__import__('walkable').edges(D,topo)
    a.drain()
    a.close(dict(verges=verges,counts=dict(counts),missing=dict(missing)))
    print('unhandled',missing)

def views(path):
    shots={}
    def shot(name,x,y,u,v,height=1.67,up=1.7):
        shots[name]=[[x,topo.z(x,y)+height,y],[u,topo.z(u,v)+up,v]]
    shot('Valley',8760,8267,8730,7100,1930)
    shot('Boulevard',8985,7105,9135,7110)
    shot('Town',9020,7300,8990,7048,252)
    shot('Shop',9007,7105,8997,7118)
    shot('Market',9080,6972,9064,6992,8)
    shot('Station',9245,7110,9304,7115,6,5)
    shot('School',8656,7027,8626,7016,5,4)
    shot('Lake',8680,7564,8671,7295,202)
    shot('Watermill',8682,7468,8710,7482,6,3)
    shot('North',8440,7003,8420,6610,293)
    shot('Lane',8450,6710,8472,6710)
    shot('South',9124,8080,9160,7650,304)
    shot('Quay',9007,7489,9015,7471,5)
    shot('SouthStreet',9076,7742,9073,7704)
    shot('Freight',9457,7290,9335,7230,68)
    shot('Library',8855,6888,8859,6869,2.2,4)
    shot('Bell',9071,7144,9056,7130,3.5,7)
    shot('OldVine',8989,7079,8994,7072,2.3,2.6)
    shot('Willows',8739,7322,8671,7295,2)
    shot('Crafts',9094,7050,9102,7048)
    shot('Lights',9096,7124,9080,7153)
    shot('Hospital',9079,6710,9122,6721,4)
    shot('NewHomes',8429,6632,8400,6630)
    shot('MillBank',8698,7474,8710,7482,3.15,2.3)
    shot('SchoolGate',8570,7041,8603,7023,4,4)
    shot('Roads',8710,7890,8740,6790,1315)
    shot('Corner',9070,7106,9089,7106)
    shot('Tracks',9370,7102,9304,7121,17,6)
    shot('Civic',8837,6892,8825,6862,11,5)
    shot('Plaza',9069,7123,9055,7130,2,6)
    shot('Leafside',8717,7255,8680,7280,3.8)
    shot('Gardens',8507,7001,8581,6985,27)
    shot('Trains',9258,7104,9305,7114,1.7,4)
    shot('Workshop',9085,7047,9094,7029)
    shot('Night',9007,7105,8997,7118)
    jsonfile(path/'views.json',shots)

if __name__=='__main__':
    D=Path(sys.argv[1])
    M=D/'地图'
    path=ROOT/'game'/'town'/sys.argv[2]
    path.mkdir(exist_ok=True)
    topo.setup(D)
    import street_grade,architecture
    __import__('cityqa_ground').walkways(D,topo)
    rows=street_grade.fit(topo,D.name,architecture)
    __import__('cityqa_ground').fit(D,topo)
    __import__('parking_grade').fit(topo,D)
    if not sys.argv[3:] or 'earth' in sys.argv[3:]:
        jsonfile(path/'thresholds.json',rows)
    for step in sys.argv[3:] or ('earth','streets','town_traffic','houses','yards','leaves','fixtures','views'):
        print('building',step,flush=True)
        if step=='views':views(path)
        elif step=='earth':terrain(path)
        elif step=='houses':architecture_layer(path)
        elif step=='fixtures':fixtures(path)
        else:
            a=Archive(path,step)
            stats=__import__(step).build(D,topo)
            a.drain()
            a.close(stats)
