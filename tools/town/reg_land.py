"""Shared survey terrain for regions 12–34. Distances and heights in metres."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
from scipy.spatial import cKDTree
import shapely as sh


def setup(D, topo):
    """Use town sampling; the salt village's last pool is cut by the DEM edge."""
    if D.name != '盐田村':
        topo.setup(D)
        return
    # One corner pool touches the east and north boundaries. Clip the pooling
    # window to the available samples rather than extrapolating past the grid.
    t = topo
    t._dir = D/'地图'
    info = (t._dir/'先看这里.md').read_text('utf8')
    x,X,y,Y = map(int,re.search(r'范围：x (\d+) 到 (\d+)，y (\d+) 到 (\d+)',info).groups())
    t.bounds = x,y,X,Y
    t._size = Y-y+1,X-x+1
    t.paves = list(t._rows('路面'))
    rail = t._dir/'铁路高度.json'
    t._rail = json.loads(rail.read_bytes()) if rail.exists() else {}
    raw = t._expand(t._image('高度图_16位.png'))
    t._bed = raw.copy()
    t._foundations(t._bed)
    t._road,paved,walk = t._streets(t._bed)
    dist = edt(~paved)
    t._bed += (t._road-.11-t._bed)*t._fade(dist,1.,3.1)
    t._tracks(t._bed)
    pools = [g for p,g in t._rows('地块') if p['kind']=='water']
    t.wet = sh.union_all(pools)
    t._water = raw-.32
    for g in pools:
        cells = t._mask([(g,1)]) > 0
        delta = edt(~cells)
        stage = np.percentile(raw[cells],30)-.32
        nearby = paved & (delta<=2)
        if nearby.any():
            stage = min(stage,t._road[nearby].min()-.38)
        t._water += (stage-t._water)*t._fade(delta,3.,9.)
        t._bed += (stage+np.clip(delta*.53-.72,-.72,.24)-t._bed)*t._fade(delta,2.,8.)
    t.platforms = t._station(t._bed)
    t._bed -= np.maximum(0,t._bed-t._road+.11)*t._fade(dist,1.5,4.5)
    t._surface = np.where(paved | ((dist<=1.5)&(t._bed<t._road-.18)),t._road,t._bed)
    t._surface[walk] += .12


def _shore(name,t,frame):
    if t.sea.is_empty:
        t.beach = sh.Polygon()
        return
    shore = t.land.boundary.difference(frame.boundary.buffer(.01))
    width = {'热带岛屿':13.,'椰影岛':11.,'石滩':4.,'长滩村':17.,'鹭湾村':4.,'旧城区':3.}.get(name,7.)
    t.beach = shore.buffer(width)
    # Water houses and covered piers stand on posts. Their footprints belong
    # to the deck, never to the sea floor or the beach.
    ocean = t._mask([(t.sea,1)])>0
    source = t._expand(t._image('高度图_16位.png'))
    t._bed[ocean] = np.minimum(source[ocean],-.24)
    t._water[ocean] = 0.
    if shore.is_empty:
        return
    j,i = np.nonzero(t._mask([(shore.buffer(15),1)]))
    xy = np.column_stack((i+t.bounds[0],j+t.bounds[1]))
    dist = cKDTree(sh.get_coordinates(sh.segmentize(shore,.09))).query(xy)[0]
    sh.prepare(t.land)
    inside = sh.contains_xy(t.land,*xy.T)
    d = np.where(inside,dist,-dist)
    grade = np.clip(1.3/width,.09,.29)
    bed = t._bed[j,i]
    weight = t._fade(dist, max(1.5,width*.25), min(14.,width+4))
    value = bed+(grade*d-bed)*weight
    value = np.where(inside,np.maximum(value,np.minimum(.09*d,.24)),
                     np.minimum(value,np.maximum(.09*d,-.38)))
    if not t.wet.is_empty:
        near = edt(t._mask([(t.wet,1)])==0)[j,i]
        value += (bed-value)*t._fade(near,.5,3.5)
        # Join the last few metres of each outflow to the tide datum.
        change = t._water[j,i]*t._fade(dist,1.4,9.)
        value -= change*t._fade(near,1.5,5.)
        t._water[j,i] -= change
    t._bed[j,i] = np.where(inside,value,np.minimum(value,-.013))


def _canal(t):
    # The tidal channel is a separate feature, absent from the inland water
    # layer. Carve the bed only inside the surveyed banks. Keep the sea datum.
    g=sh.union_all([g for p,g in t.plots if p['kind']=='canalw'])
    x,y,X,Y=t.bounds
    mask=t._mask([(g,1)])>0
    yy,xx=np.nonzero(edt(~mask)<4.2)
    pts=sh.points(xx+x,yy+y)
    dist=sh.distance(pts,g.boundary)*np.where(sh.contains(g,pts),1.,-1.)
    weight=1.-t._fade(dist,-.4,1.1)
    b=t._bed[yy,xx]
    t._bed[yy,xx]=b+weight*np.minimum(0.,-1.4-b)
    t._water[yy,xx]=0.
    t.wet=t.wet.difference(g.buffer(.3))
    t.sea=t.sea.union(g)
    # Dock apron, seven steps and pile line. Do not let the DEM close off
    # the two submerged treads, or fill over the small timber landing.
    j,i=np.mgrid[12877-y:12955-y,23990-x:24087-x]
    u,v=i+x-24038.95,j+y-12927.85
    a,b=u*np.cos(.153)-v*np.sin(.153),u*np.sin(.153)+v*np.cos(.153)
    keep=[]
    for p,poly in t.plots:
        if p['kind']=='plaza' and 24000<poly.centroid.x<24070 and 12889<poly.centroid.y<12951:
            if poly.area<700:continue
            gap=sh.distance(poly,sh.points(x+i,y+j))
            t._bed[j,i]+=(1.52-t._bed[j,i])*t._fade(gap,.84,2.8)
        keep.append((p,poly))
    t.plots=keep
    q=t._bed[j,i]
    inset=t._fade(abs(a),22.,24.)*t._fade(abs(b-5.9),9.1,11.)
    t._bed[j,i]+=np.minimum(0.,-.68+.45*b-q)*inset


def prepare(D, topo):
    t = topo
    t.floor_overrides=[]
    t.slipways=[]
    frame = sh.box(*t.bounds)
    t.land = sh.union_all([g for p,g in t._rows('海岸线')]).intersection(frame)
    t.sea = frame.difference(t.land)
    t.wet = t.wet.intersection(t.land)
    t.plots = list(t._rows('地块'))
    if D.name=='枫林城':
        # The footprint of the glazed arcade includes an unpaved lawn in the
        # map export. Run one stone aisle between the two banks of stalls.
        halls=[g for p,g in t._rows('房子') if p['kind']=='arcade']
        floor=sh.union_all(halls).buffer(.12).difference(t.wet)
        t.plots.append(({'kind':'slab','name':'锦街市场'},floor))
    terrain = t._surface == t._bed
    _shore(D.name,t,frame)
    if D.name=='灯河港':_canal(t)
    t.salt=[]
    if D.name=='盐湾':
        for p,g in t.plots:
            if p['kind']!='mirror':
                continue
            distance=edt(t._mask([(g,1)])==0)
            level=round(float(np.median(t._bed[distance==0])),2)
            target=level+np.clip(.065*distance-.124,-.124,.065)
            t._bed+=(target-t._bed)*t._fade(distance,3.,7.)
            t.salt.append((g,level))
    if D.name=='森林小镇':
        import _reg_mill
        _reg_mill.prepare(D,t)
    for p,g in t.plots:
        if p['kind']=='ice':
            height = 306.5 if p.get('name')=='镜面冰场' else 307.
            delta = edt(t._mask([(g,1)])==0)
            t._bed += (height-.045-t._bed)*t._fade(delta,1.5,4.)
    for p,g in t.plots:
        if p['kind']=='platform' and D.name in ('旧城区','雪山村庄'):
            cap={'旧城区':88.81,'雪山村庄':256.25}[D.name]
        elif p['kind'] in ('pier','deck') and g.intersects(t.sea):
            cap=1.49
        else:
            continue
        a,b,c,d = g.bounds
        sl = np.s_[max(0,int(b)-t.bounds[1]-4):min(t._bed.shape[0],int(d)-t.bounds[1]+5),
                   max(0,int(a)-t.bounds[0]-4):min(t._bed.shape[1],int(c)-t.bounds[0]+5)]
        j,i = np.mgrid[sl]
        dist = sh.distance(g,sh.points(i+t.bounds[0],j+t.bounds[1]))
        bed = t._bed[sl]
        if D.name=='西湾村' and p['kind'] in ('deck','pier'):
            # The landward half is a slipway, not a flat cut at sea level.
            # Use one datum on the shared pier, then rise to meet dry land.
            tx,ty=i+t.bounds[0],j+t.bounds[1]
            if p['kind']=='deck':
                near=np.array(sorted(list(g.exterior.coords)[:4],key=lambda q:q[1]))
                a,b=near[:2].mean(axis=0),near[2:].mean(axis=0)
                axis=b-a
                u=((tx-a[0])*axis[0]+(ty-a[1])*axis[1])/(axis@axis)
                height=max(1.49,float(t.z(*b))-.06)
                t.slipways.append((a,axis,height))
                cap=1.49+(height-1.49)*(1-t._fade(u,.58,1.))
                bed+=(np.where(u<.58,np.minimum(bed,1.365),cap-.125)-bed)*t._fade(dist,1.36,4.9)
            else:
                bed-=np.maximum(0,bed-1.365)*t._fade(dist,1.42,5.)
            continue
        bed -= np.maximum(0,bed-cap)*t._fade(dist,1.42,3.4)
    t._surface[terrain] = t._bed[terrain]
    if D.name=='灯河港':
        import _reg_cargo
        _reg_cargo.prepare(t)


# Closely related settlements share materials, not their ground palettes.
BASE = {'精灵森林':'709852','雾泉乡':'94af73','雪笠村':'98b56a','千层湾':'9db96c','热带岛屿':'9abb73','红岩村':'c5845c','旧城区':'a9b677','森林小镇':'86a563',
        '云端城市':'98af82','雪山村庄':'f1f2ed','盐湾':'d7b991','石滩':'a8b282',
        '茶坡':'95b568','青榄村':'b5bb76','海门村':'a8b277','西湾村':'93aa6e',
        '长滩村':'adc17f','盐田村':'c6c081','鹭湾村':'99b67c','半山驿':'9fad71',
        '南灯村':'c1bd79','风草村':'bbb969','风沙驿':'dfb784','苔径口':'84a46a',
        '椰影岛':'97bb72','枫林城':'a4ab6e','白鹤城':'93ac75','樱花小镇':'9bbb74','灯河港':'92a57a','鹿鸣原':'a6be70','长桥镇':'9eaf75'}
PLOTS = dict(court='d6bb90',dvg='bfad89',walk='d0b08b',pkwalk='e1c69c',
        jgarden='94ad6b',dvf='cdba9c',lawn='9aba67',grass_p='91a55c',paved='c4afa1',
        plaza='d5bf9f',veg='a48355',sandp='e1cfa6',green='85a85b',gravelc='b7a88d',
        flower='b09359',water='ab9970',wheat='cebc60',park='92af63',farm='b19251',
        parking='938b80',yard='b99d74',asphalt='898784',slab='c0b8a6',site='ccb482',
        testtrack='968d7d',track='bf7653',filterbed='699d9c',court_d='d2ad7c',sandlot='dfc493',
        sand='e7ce9a',shingle='b9ae9c',reef='8da69c',ice='baddec',snowlot='ecefe9',
        piste='f2f3ed',herb='8da262',vegbed='987a4e',mossbed='7c9254',teab='78994d',
        fr_coco='a8ba73',fr_cocoy='b4bf77',fr_apple='98a669',fallow='c3a673',paddy='afbe62',
        copra='d5bd81',paddyg='bed670',paddyw='79b6ac',reedbed='92aa69',saltflat='efdebf',
        saltrim='dab3a0',mirror='f7deda',knoll='aaba72',quarry='ad684b',quarry2='bf7552',
        vine='9ca863',tact='e2ae65',sandbar='e7d7af',pasture='98ad64',moss='829957')
HARD = {'walk','pkwalk','tact','sandp','slab','track','asphalt','plaza','testtrack','parking','ice'}


def _colour(s):
    return np.array(list(bytes.fromhex(s)),np.float32)


def _ground_image(name,t):
    x,y,X,Y = t.bounds
    h = t._bed
    sy,sx = np.gradient(h)
    gradient = np.hypot(sx,sy)
    rock = {'红岩村':'a76247','雪山村庄':'a5abb8','云端城市':'8a9291',
            '森林小镇':'7c8260','风沙驿':'bb8659','盐湾':'be996c'}.get(name,'988e78')
    if name=='雪山村庄':
        blend = (1-t._fade(gradient,2.2,3.2))[...,None]
    else:
        blend = (1-t._fade(gradient,.38,1.18))[...,None]
    base = _colour(BASE[name])
    rgb = base+(_colour(rock)-base)*blend
    if name=='红岩村':
        # Low contrast, unequal beds along the escarpment, mapped by elevation.
        strata = (np.sin(h*.73)+.55*np.sin(h*1.86)+.43*np.sin(h*3.3))
        rgb += blend*strata[...,None]*6.
    yy,xx = np.ogrid[y:Y+1,x:X+1]
    mottling = np.sin(xx*.062+yy*.046)*np.cos(yy*.108)+np.cos(.19*xx-.11*yy)*.52
    if name=='海门村':
        rgb += (_colour('9e8c98')-base)*t._fade(xx-x+12*mottling,72,226)[...,None]
    rgb += (mottling*3.1)[...,None]
    if name=='雪笠村':
        rgb+=(_colour('aa9b70')-rgb)*t.bank_tint[...,None]*.76
    if name=='雾泉乡':rgb+=(_colour('e9d8bd')-rgb)*t.calcite[...,None]*.96
    if not t.beach.is_empty:
        dry = _colour('c9bfaa' if name=='石滩' else 'f0d8a6')
        wet = _colour('a59d8a' if name=='石滩' else 'c9ae83')
        tone = dry+(wet-dry)*t._fade(h,.14,.47)[...,None]
        alpha = gaussian_filter(t._mask([(t.beach,1)]).astype(np.float32),1.32)
        rgb += (tone-rgb)*alpha[...,None]
    image = Image.fromarray(rgb.clip(0,255).astype(np.uint8)).resize(((X-x)*2,(Y-y)*2),Image.Resampling.BILINEAR)
    draw = ImageDraw.Draw(image)
    for p,g in t.plots:
        k=p['kind']
        if name=='千层湾' and k.startswith('paddy'):continue
        if name=='精灵森林' and k=='deck':continue
        col=PLOTS.get(k,'c8b393' if k.startswith('dv') else None)
        if name=='雪山村庄' and (k in ('parking','yard','walk','pkwalk') or k.startswith('dv')):
            col='e7edf3'
        if name=='千层湾' and k=='farm':col='a6b370'
        if name=='雪笠村' and (k=='farm' or k.startswith('paddy')):col='9eae61'
        if not col:
            continue
        for poly in sh.get_parts(g):
            if poly.geom_type!='Polygon' or poly.is_empty:
                continue
            def ring(line):
                return [((u-x)*2,(v-y)*2) for u,v in line.coords]
            if poly.interiors:
                a,b,c,e=poly.bounds
                sl=(int((a-x)*2),int((b-y)*2),int((c-x)*2)+1,int((e-y)*2)+1)
                mask=Image.new('L',(sl[2]-sl[0],sl[3]-sl[1]))
                brush=ImageDraw.Draw(mask)
                for line,colour in [(poly.exterior,255)]+[(hole,0) for hole in poly.interiors]:
                    brush.polygon([(u-sl[0],v-sl[1]) for u,v in ring(line)],fill=colour)
                image.paste('#'+col,sl,mask)
            else:
                draw.polygon(ring(poly.exterior),fill='#'+col)
    return np.asarray(image.filter(ImageFilter.GaussianBlur(.65)))


def _hardscape(t, district, bed=None):
    import streets
    surfaces=[g for p,g in t.paves]
    tree=sh.STRtree(surfaces)
    layers=t.plots
    if district=='雾泉乡':
        # Surveyed pedestrian strips lie inside the station forecourts.
        # Keep only the visible polygon, not two coplanar sets of triangles.
        cover=sh.GeometryCollection()
        layers=[]
        rank={'tact':0,'pkwalk':1,'walk':2,'plaza':4,'parking':5}
        for p,g in sorted(t.plots,key=lambda pair:rank.get(pair[0]['kind'],3)):
            k=p['kind']
            if k not in HARD and not k.startswith('dv'):continue
            top=g.difference(cover)
            if top.area>.001:layers.append((p,top))
            cover=cover.union(g)
    for p,g in layers:
        k=p['kind']
        if k not in HARD and not k.startswith('dv'):
            continue
        for idx in tree.query(g,predicate='intersects'):
            g=g.difference(surfaces[idx])
        g=__import__('parking_grade').trim(t,g)
        try:
            v=streets._triangles(g,1.65)
        except sh.errors.GEOSException:
            # Clipped edges that coincide to floating precision can leave
            # zero-width spikes. Snap only the affected slab to a mm grid.
            v=streets._triangles(sh.set_precision(sh.make_valid(g),.001),1.65)
        if not len(v):
            continue
        if district=='雾泉乡':
            # Refine the hill approaches, not flat parking aprons.
            if k!='parking':v=streets._split(v,.62)
        pos=streets._xyz(v,t.z)
        if district=='雪山村庄' and k.startswith('dv') and bed is not None:
            # The driveway mesh has already been clipped around the parking
            # pads. Follow only the change under the new gallery floor.
            xy=v.reshape(-1,2).T
            cut=t._sample(bed,*xy)-t._sample(t._bed,*xy)
            pos[:,:,2]+=cut.reshape(v.shape[:2])
        pos[:,:,2]+=.024
        key='Asphalt' if k in ('asphalt','parking','testtrack','track') else 'Paving'
        if district=='鹿鸣原' and k=='plaza':key='SandRoad'
        if k=='ice':
            pos[:,:,2]=306.5 if p.get('name')=='镜面冰场' else 307.
            key='Rink'
        if district=='雪山村庄' and (k in ('parking','walk','pkwalk') or k.startswith('dv')):
            streets._geometry('SandRoad',pos,'e7edf3')
        else:
            streets._geometry(key,pos,PLOTS.get(k,'c8b393'))


def _atlas():
    """Read just the contiguous elevation field of the checked-in world bake."""
    import struct
    import zlib
    with (Path(__file__).resolve().parents[2]/'game/terrain/archipelago.bin').open('rb') as fp:
        def read():
            raw,packed=struct.unpack('<II',fp.read(8))
            blob=zlib.decompress(fp.read(packed))
            assert raw==len(blob)
            return blob
        meta=json.loads(read())
        assert meta['spacing']==6
        return np.frombuffer(read(),'<f4').reshape(meta['rows'],meta['width'])


def _island_edge(t,texture,atlas):
    """Keep every boundary sample. Only the non-playable ring uses the wider atlas."""
    import streets
    from mesh import Frame
    from scipy.spatial import Delaunay
    from scipy.ndimage import map_coordinates
    x,y,X,Y=t.bounds
    for start,end,normal in [((x,y),(X,y),(0,-1)),((X,y),(X,Y),(1,0)),
                             ((X,Y),(x,Y),(0,1)),((x,Y),(x,y),(-1,0))]:
        a,b=np.array(start),np.array(end)
        length=int(np.linalg.norm(b-a))
        axis=(b-a)/length
        rows=[]
        depth=0
        while depth<=5200:
            stride=1 if not depth else 6 if depth<148 else 13 if depth<580 else 27 if depth<1680 else 61
            n=int(np.ceil((length+2*depth)/stride))+1
            rows.append(a+np.linspace(-depth,length+depth,n)[:,None]*axis+depth*np.array(normal))
            depth+=stride
        pts=np.vstack(rows)
        u,v=pts.T
        dist=np.hypot(u-u.clip(x,X),v-v.clip(y,Y))
        dem=map_coordinates(atlas,[(v-3)/6,(u-3)/6],order=1,mode='nearest')
        w=t._fade(dist,0.,39.)
        heights=w*t.ground(u.clip(x,X),v.clip(y,Y))+(1-w)*dem
        assert np.max(np.abs(heights[:length+1]-t._bed[(v[:length+1]-y).astype(int),
                                                         (u[:length+1]-x).astype(int)]))<.002
        indices=Delaunay(pts).simplices
        tri=np.column_stack((pts,heights))[indices]
        east,south,z=tri.mean(axis=1).T
        brink=texture[np.clip(((south-y)*2).astype(int),0,texture.shape[0]-1),
                      np.clip(((east-x)*2).astype(int),0,texture.shape[1]-1)]
        slope=np.ptp(tri[:,:,2],axis=1)/np.maximum(1.,np.linalg.norm(np.ptp(tri[:,:,:2],axis=1),axis=1))
        mottling=np.cos(.037*east+.027*south)+np.sin(.021*east-.031*south)
        meadow=_colour('aec271')+mottling[:,None]*6
        trees=(1.-t._fade(z+mottling*6,9.,41.))[:,None]
        land=meadow*(1.-trees)+(_colour('547f68')+mottling[:,None]*5)*trees
        cliff=(1.-t._fade(slope,.29,.7))[:,None]
        land=land*(1.-cliff)+_colour('82908a')*cliff
        beach=t._fade(z,.88,4.5)[:,None]
        land=land*(1.-beach)+_colour('e7d2a6')*beach
        far=(1.-t._fade(dist[indices].mean(axis=1),135.,1920.))[:,None]
        land=land*(1.-far)+_colour('7996a5')*far
        seam=t._fade(dist[indices].mean(axis=1),0.,41.)[:,None]
        streets._geometry('Foothills',tri,brink*seam+land*(1.-seam))
        if t.sea.is_empty:
            # Only cover the outer ring; the survey's streams and lots own the centre.
            sea=Frame(key='Tide')
            p,q=rows[0][0],rows[0][-1]
            r,s=rows[-1][-1],rows[-1][0]
            sea.q((*p,0),(*q,0),(*r,0),(*s,0),'489fb5')


def _horizon(name,t,texture):
    """Join each metre on the perimeter. Progressively coarser strips take the
    terrain beyond the viewing distance, keeping the survey area unchanged."""
    if name in ('长桥镇','鹿鸣原','千层湾','雪笠村','雾泉乡','精灵森林'):
        return _island_edge(t,texture,_atlas())
    import streets
    from scipy.spatial import Delaunay
    x,y,X,Y=t.bounds
    for start,end,normal in [((x,y),(X,y),(0,-1)),((X,y),(X,Y),(1,0)),
                             ((X,Y),(x,Y),(0,1)),((x,Y),(x,y),(-1,0))]:
        a,b=np.array(start),np.array(end)
        length=int(np.linalg.norm(b-a))
        axis=(b-a)/length
        points=[]
        for depth,stride in [(0,1),(4,4),(14,8),(37,16),(80,24),(152,42),
                             (296,61),(506,82),(825,118),(1286,162),(2015,231),(3020,362)]:
            n=int(np.ceil((length+2*depth)/stride))+1
            points.append(a+np.linspace(-depth,length+depth,n)[:,None]*axis+depth*np.array(normal))
        xy=np.vstack(points)
        vs=Delaunay(xy).simplices
        edge=t.ground(*xy.T)
        u,v=xy.T
        dist=np.hypot(u-u.clip(x,X),v-v.clip(y,Y))
        sea=not t.sea.is_empty
        # Beyond a cropped island, return the outer headlands to the sea.
        oceanic=name in ('热带岛屿','椰影岛')
        target=-12. if oceanic else np.median(t._bed)
        ridge=np.sin(u*.008+v*.003)*np.cos(v*.005)-.38*np.sin(u*.013-v*.011)
        amplitude=0 if oceanic else min(96.,max(8.,np.ptp(t._bed)*.21))
        if sea and not oceanic:
            target=np.where(edge<0,-12.,target)
            amplitude=np.where(edge<0,0.,amplitude)
        weight=1-t._fade(dist,4.,178. if oceanic else 720.)
        heights=edge+weight*(target+amplitude*ridge-edge)
        tri=np.column_stack((xy,heights))[vs]
        centres=tri.mean(axis=1)
        tint=texture[np.clip(((centres[:,1]-y)*2).astype(int),0,texture.shape[0]-1),
                     np.clip(((centres[:,0]-x)*2).astype(int),0,texture.shape[1]-1)]
        fade=t._fade(dist[vs].mean(axis=1),0.,46.)[:,None]
        colour=tint*fade+_colour(BASE[name])*(1-fade)
        if oceanic:
            colour[centres[:,2]<1.12]=_colour('e9d4aa')
        streets._geometry('Foothills',tri,colour)


def _waters(t,archive):
    import streets
    from mesh import Frame
    x,y,X,Y=t.bounds
    for g,level in t.salt:
        v=streets._triangles(g.buffer(2.6),3.)
        xy=np.full((*v.shape[:2],1),level)
        streets._geometry('SaltMirror',np.concatenate((v,xy),axis=2),'e0dcdf')
    import crane_moat
    ordinary=crane_moat.surfaces(t,t.wet)
    if not ordinary.is_empty:
        v=streets._triangles(ordinary.buffer(2.),.85 if hasattr(t,'bank_tint') else 2.65)
        if len(v):
            streets._geometry('Water',streets._xyz(v,t.water),'6ab5b8')
            archive.drain()
    if not t.sea.is_empty:
        beyond=sh.box(x-4200,y-4200,X+4200,Y+4200).difference(sh.box(x,y,X,Y))
        sea=t.sea.buffer(1.65).union(beyond)
        frame=Frame(key='Tide')
        for part in sh.get_parts(sea):
            for g in sh.get_parts(sh.constrained_delaunay_triangles(part)):
                frame.tri(*[(a,b,0.) for a,b in list(g.exterior.coords)[:3]],'489fb5')


def _clouds(t):
    """The six surveyed cloud patches crest above the broader southwest bank."""
    import streets
    x,y,X,Y=t.bounds
    vs=streets._triangles(sh.box(x-940,y-640,X+650,Y+950),36.)
    def level(u,v):
        # The lowest residence starts at 438.3 m. Keep the cloud deck down
        # until the wind shader lifts it toward the lower ring.
        h=428.+2.2*np.sin(.018*u+.007*v)+1.3*np.cos(.016*v)
        h-=120.*(1-t._fade(u-v*.38,12920.,13350.))
        for p,g in t.plots:
            if p['kind']=='cloud':
                cx,cy=g.centroid.coords[0]
                h+=6.*np.exp(-((u-cx)**2+(v-cy)**2)/(g.area+900.))
        return h
    streets._geometry('CloudBank',streets._xyz(vs,level),'fbf8f1')


def terrain(D,topo,out):
    from stream import Archive,block
    x,y,X,Y=topo.bounds
    out=Path(out)
    archive=Archive(out,'earth')
    texture=_ground_image(D.name,topo)
    with (out/'ground.bin').open('wb') as fp:
        block(fp,texture)
        bed=topo._bed.astype('<f4')
        if D.name=='雪山村庄' and (D/'房子设计/房子').is_dir():
            # Cut only the exported substrate. Street and parking plane
            # sampling, including wheel contact and approach grades, is frozen.
            from city_alpine import clear_gallery
            clear_gallery(D,topo,bed)
        if D.name in ('雾泉乡','雪笠村','精灵森林') and (D/'房子设计/房子').is_dir():
            from inside_grade import lower
            lower(bed,(x,y),D)
        block(fp,bed)
    if D.name!='精灵森林':_hardscape(topo,D.name,bed)
    archive.drain()
    pads=__import__('parking_grade').build(topo,D)
    archive.drain()
    _horizon(D.name,topo,texture)
    archive.drain()
    _waters(topo,archive)
    if D.name=='云端城市':
        _clouds(topo)
    rotors={}
    if D.name=='森林小镇':
        import _reg_mill
        rotors=_reg_mill.build(topo)
    archive.drain()
    m=D/'地图'
    meta=dict(origin=[x,y],size=[X-x,Y-y],place=D.name,rotors=rotors,
              plots=dict(Counter(p['kind'] for p,g in topo.plots)),
              survey={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(m.iterdir())
                      if f.suffix in ('.geojson','.json','.png','.csv')})
    if pads:meta['parking']=pads
    if topo.floor_overrides:
        meta['floor_overrides']=topo.floor_overrides
    archive.close(meta)
    return meta


def fit_snow(topo, snow_floors):
    """Stitch corrected porch levels to Furnace Street without moving its grade."""
    if not snow_floors:
        return
    t=topo
    if t._dir.parent.name!='雪山村庄':
        raise ValueError('Snow-eave height corrections belong to the mountain village')
    heights={int(k):float(v) for k,v in snow_floors.items()}
    buildings=list(t._rows('房子'))
    changed=[(p,g) for p,g in buildings if p['id'] in heights]
    original={k:h for k,h,*_ in json.loads((t._dir/'房子高度.json').read_bytes())['房子']}
    t.floor_overrides=[dict(id=p['id'],xy=p.get('door') or list(g.centroid.coords[0]),
          source=original[p['id']],floor=heights[p['id']]) for p,g in changed]
    if len(changed)!=len(heights) or not np.isfinite(list(heights.values())).all():
        raise ValueError('Check adjusted building IDs and elevations')
    fixed=[g for p,g in buildings if p['id'] not in heights]
    fixed.extend(g for p,g in t.plots if p['kind'] in ('water','ice','platform'))
    clear=edt(t._mask((g,1) for g in fixed)==0)
    roads=t._mask((g,1) for p,g in t.paves)>0
    kerb=edt(~roads)
    ids=t._mask((g,n) for n,(p,g) in enumerate(changed,1))
    dist,near=edt(ids==0,return_indices=True)
    levels=np.array([0.]+[heights[p['id']]-.14 for p,g in changed],np.float32)
    pad=levels[ids[tuple(near)]]
    pad+=(gaussian_filter(pad,2.2)-pad)*(1-t._fade(dist,.45,3.))
    weight=t._fade(dist,.8,14.)*(1-t._fade(clear,.3,4.8))
    weight[ids>0]=1.
    weight[roads]=0.
    ground=t._surface==t._bed
    t._bed+=(pad-t._bed)*weight
    near_pavement=(kerb<=1.45)&(weight>0)
    t._bed[near_pavement]=np.minimum(t._bed[near_pavement],t._road[near_pavement]-.105)
    t._surface[ground]=t._bed[ground]
