"""Compile the countryside field survey without moving vector geometry.

python tools/country/meadows.py path/to/docs/design/world/codex
All coordinates in metres. Rows are oriented per parcel, not per streaming tile.
"""
import csv
import json
import math
from pathlib import Path
import sys
from collections import Counter, defaultdict
import struct
import zlib

import numpy as np
from PIL import Image, ImageDraw
import shapely as sh
from shapely.geometry import shape

OUT = Path(__file__).resolve().parents[2]/"game/terrain/meadows"
DOC = Path(__file__).resolve().parents[2]/"docs/design/godot3d/homes/meadows"
TILE = 96
SCALE = 4
SIZE = TILE*SCALE
# Pigment, surface treatment, plot types in ground-to-canopy order.
PALETTE = [
("aba763",0,"farm"), ("b8a66b",0,"terr1 terr2 terr3 bund"),
("91af63",0,"garden jgarden lawn glade pkisle pasture park graze grass_p damgrass knoll knoll9 repair"),
("809756",0,"mossbed moss leafbed"), ("bd995e",2,"fallow"),
("b09777",0,"dumpyard quarry quarry2 dam riprap"), ("eee4cd",0,"piste floe"),
("d4b57a",0,"sandp sandbar sandlot spot"), ("cab893",0,"court court_d yard plaza step slab dvc dvf dvs dvp"),
("b5a789",0,"gravel gravelc shingle gravelbar stall_k dvg raked"), ("877966",0,"asphalt parking testtrack testskid stall_a dvd"),
("b38b6b",0,"stall_b dvb dve"), ("9ba87c",0,"dvl stall_g"), ("d8b87e",0,"stall_s"),
("d4c2a2",0,"pkwalk walk platform quay"), ("af875c",0,"pier deck boardwalk chute"),
("cdac6c",0,"tact"), ("58705d",0,"teab"), ("b58254",0,"nursery"),
("8fa951",0,"fr_apple fr_young fr_cherry fr_pear fr_grape fr_plum fr_peach fr_persimmon fr_chestnut fr_apricot"),
("bcae6b",0,"date1 date2 date3"), ("98b959",3,"green bean paddyg"),
("729c4e",4,"veg vegbed herb ferny"), ("d5aa4f",1,"wheat"),
("b3b55c",3,"paddy"), ("8db28c",3,"paddyw"),
("a5b356",5,"hayfield meadow flower"), ("89aa57",6,"longgrass reedbed filterbed"),
("c4b56a",2,"swath mown reedcut"),
("d78876",5,"flw_r pink1"), ("ccb95e",5,"flw_y"), ("848ac0",5,"flw_p"),
("89a6b5",5,"flw_b"), ("e5dca9",5,"flw_w"),
("c5c8ad",0,"saltrim drypan saltpan saltflat"),
("92bcb6",7,"brine0 brine1 brine2 brine3 clar clar2 leachpond2 mirror hotspring tidepool canalw"),
("738a73",0,"reef seagrass"), ("98c6b4",7,"shoal foam"),
("62adae",7,"water"), ("998568",8,"swale"), ("70a397",7,"ditch canal notch rill drain"), ("98744c",0,"skitrack"),
("587686",0,"solarfield"),
]
COLORS={code:(i,mode) for i,(_,mode,codes) in enumerate(PALETTE,1) for code in codes.split()}
# Not land-cover: artist overlays or abstract routes, not objects on the ground.
SKIP={"mist","cloud","oasis","ferry","cargo","seacable","power","hv","xbd"}
STROKES={"swale":.9,"ditch":.72,"rill":.48,"canal":2.48,"notch":.65,"drain":.52,"skitrack":.29}
STREAM="brook"
RECS=defaultdict(list)
ART=defaultdict(list)
ROWS=defaultdict(list)
COUNTS=defaultdict(Counter)
LENGTH=Counter()
BLOB=struct.Struct('<I')
DEM=None


def height(x,y):
    u=np.clip((x-3.)/6,0,DEM.shape[1]-1.001)
    v=np.clip((y-3.)/6,0,DEM.shape[0]-1.001)
    i=u.astype(np.int32)
    j=v.astype(np.int32)
    a=u-i
    b=v-j
    return (DEM[j,i]*(1-a)+DEM[j,i+1]*a)*(1-b)+(DEM[j+1,i]*(1-a)+DEM[j+1,i+1]*a)*b


def tint(s):
    return np.frombuffer(bytes.fromhex(s),np.uint8).astype(np.float32)


def transport(src):
    """Roadbed and railway reserve. Keep rivers intact underneath bridges."""
    from rails import surveyed, within
    paths=[]
    def add(p, r, enabled):
        # Independent section envelopes avoid a giant rail bbox over the map.
        edges=np.diff(np.r_[False,enabled,False].astype(int))
        for a,b in zip(np.where(edges>0)[0],np.where(edges<0)[0]):
            for first in range(a,b,90):
                segment=p[first:min(first+90,b)+1,:2]
                paths.append(sh.LineString(segment).buffer(r,quad_segs=3))
    for line in surveyed(src):
        s=np.linspace(0,line.length,max(2,math.ceil(line.length)+1))
        mid=.5*(s[:-1]+s[1:])
        active=~within(mid,line.tunnels,-2.)&~within(mid,line.bridges,-1.)
        add(line.sample(s),5.2,active)
    for path in json.loads((src/'道路高度.json').read_bytes())['道路']:
        p=np.array(path['线形'])
        if len(p)<2:continue
        s=np.r_[0,np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1).cumsum()]
        mid=.5*(s[1:]+s[:-1])
        active=np.ones(len(mid),bool)
        for part in path['分段']:
            if part['位置']!='地面':
                active[(mid>part['起']+1)&(mid<part['止']-1)]=False
        add(p,path['宽']*.5+path['人行道宽']+.34,active)
    return sh.STRtree(paths)


def clear(piece,extra=0.):
    candidates=RESERVE.query(piece,predicate="dwithin",distance=extra)
    if not len(candidates):return piece
    band=sh.union_all(RESERVE.geometries[candidates])
    if extra:band=band.buffer(extra)
    return sh.difference(piece,band)


def plots(code,geom):
    if geom.area<1.e-7:return
    extent=sh.minimum_rotated_rectangle(geom)
    if extent.geom_type!="Polygon":return
    edges=np.diff(np.array(extent.exterior.coords),axis=0)
    dx,dy=edges[np.linalg.norm(edges,axis=1).argmax()]
    angle=np.arctan2(dy,dx)%np.pi
    label=(COLORS[code][0],round(angle*255/np.pi))
    if code.startswith("fr_") or code in ("date1","date2","date3","solarfield"):
        orchard(code,clear(geom,2.1),angle)
    geom=clear(geom)
    if geom.is_empty:return
    a,b,c,d=np.floor(np.array(geom.bounds)/TILE).astype(int)
    # Insert once per intersecting page, including holes. Avoid copying a
    # multi-kilometre river polygon into every page along its course.
    xs,ys=np.meshgrid(np.arange(a,c+1),np.arange(b,d+1))
    xs=xs.ravel()
    ys=ys.ravel()
    cells=sh.box(xs*TILE,ys*TILE,(xs+1)*TILE,(ys+1)*TILE)
    sh.prepare(geom)
    mask=sh.intersects(geom,cells)
    for i,j,cut in zip(xs[mask],ys[mask],sh.intersection(geom,cells[mask])):
        for item in sh.get_parts(cut):
            if item.geom_type=="Polygon" and item.area>.0001:
                base=np.array((i,j))*TILE
                def coords(r):
                    return ((np.array(r.coords)-base)*SCALE).astype(np.int32).ravel().tolist()
                RECS[(int(i),int(j))].append((label,coords(item.exterior),[coords(h) for h in item.interiors]))


def orchard(code,shape_,angle):
    # Fruit planting rows and aligned palm or panel stands. The local lattice
    # is fixed to world coordinates so chunks never duplicate edge specimens.
    typ=2 if code=='solarfield' else 1 if code.startswith('date') else 0
    pitch,step=((5.8,5.0),(6.6,6.0),(4.2,5.4))[typ]
    if shape_.is_empty:return
    x0,y0,x1,y1=shape_.bounds
    u,v=np.cos(angle),np.sin(angle)
    corners=np.array([[x0,y0],[x0,y1],[x1,y0],[x1,y1]])
    basis=np.array([[u,-v],[v,u]])
    rotated=corners@basis
    lo=np.floor(rotated.min(axis=0)/[pitch,step])
    hi=np.ceil(rotated.max(axis=0)/[pitch,step])
    ix,iy=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1))
    points=np.stack((ix.ravel()*pitch,iy.ravel()*step),axis=1)@basis.T
    core=shape_.buffer(-1.22)
    sh.prepare(core)
    x,y=points[sh.contains_xy(core,points[:,0],points[:,1])].T
    z=height(x,y)
    phase=np.sin(x*34.33+y*9.11)
    col={"fr_apple":0,"fr_plum":1,"fr_cherry":2,"fr_pear":3,"fr_peach":4,"fr_apricot":5,"fr_young":6}.get(code,3)
    for xx,yy,zz,r in zip(x,y,z,phase):
        i,j=int(xx//TILE),int(yy//TILE)
        ROWS[i,j].append((typ,xx,zz,yy,angle if typ==2 else r*3,.7 if col==6 else 1+r*.083,col))


def solids(code,geometry,p):
    # Closed or open profiles are swept along supplied centrelines. Each
    # segment belongs to one page, with shared cross sections at page edges.
    q=np.array(geometry.coords)[:,:2]
    q=q[np.r_[True,np.linalg.norm(np.diff(q,axis=0),axis=1)>.001]]
    if len(q)<2:return
    span=np.linalg.norm(np.diff(q,axis=0),axis=1)
    path=np.r_[0,np.cumsum(span)]
    thick=p.get('thick',.22)
    high=p.get('height',1.16)
    tea=code=='tea'
    stream=code in STROKES
    step=2.1 if tea else 1.65 if stream else 1.85 if code=='fence' else 2.3
    n=math.ceil(path[-1]/step)
    dist=np.linspace(0,path[-1],n+1)
    if not stream:
        # Do not round off any surveyed corner beyond 2 cm.
        if len(q)>2:
            turn=np.diff(q,axis=0)/span[:,None]
            keep=np.r_[False,np.linalg.norm(np.diff(turn,axis=0),axis=1)>.026,False]
            dist=np.unique(np.r_[dist,path[keep]])
    x,y=np.array([np.interp(dist,path,c) for c in q.T])
    dx,dy=np.gradient(x),np.gradient(y)
    length=np.hypot(dx,dy).clip(.0001)
    nx,ny=-dy/length,dx/length
    z=height(x,y)
    profiles=[]
    def rect(half,bottom,top,col,tag=0,off=0):
        profiles.append(([(off-half,bottom),(off-half,top),(off+half,top),(off+half,bottom),(off-half,bottom)],col,tag))
    def rail(a,b,c,color):rect(a,b,c,color)
    post=None
    if code=='tea' or code=='hedge':
        w=.58 if tea else thick/2
        h=.88 if tea else high
        profiles.append(([(-w*.66,-.12),(-w,h*.35),(-w*.88,h*.79),(-w*.42,h),(.23*w,h*1.01),(.80*w,.85*h),(w,.46*h),(.72*w,-.12)],'6e9844' if tea else '618956',1))
    elif code in ('fence','windnet','safenet','scaffold'):
        post=max(.055,thick*.5)
        for th in (.36,.81):
            rail(.034,high*th-.056,high*th+.056,'ad774b')
        if code!='fence':
            for th in (.18,.54,.68,.97):rail(.011,high*th-.012,high*th+.012,'997159')
    elif code in ('cable','lift','rope2','moorl','pipe','upipe'):
        z0={'cable':7.4,'lift':4.5,'rope2':.96,'moorl':.56,'pipe':.39,'upipe':.24}[code]
        r=.104 if 'pipe' in code else .031
        profiles.append(([(r*np.cos(a),z0+r*np.sin(a)) for a in np.linspace(0,np.pi*2,7)],'6e756a',0))
    elif stream:
        if code=='skitrack':return
        gap=STROKES[code]*.5
        for side in (-1.,1.):
            profiles.append(([(gap*side*.88,-.042),(gap*side,.065),(gap*side+.11*side,.051),(gap*side+.19*side,-.08)],'b1a37c' if code=='swale' else '968564',0))
    elif code=='narrow':
        rect(1.22,-.09,.14,'9d7050')
        for side in (-1,1):rect(.054,1.03,1.14,'94633f',off=side*1.15)
    else:
        w=thick*.5
        rect(w,-.26,high,'d4b089' if code in ('mudwall','adobewall') else 'dddacd' if code=='whitewall' else 'a89b86',2)
        rect(w+.023,high-.05,high+.044,'cebe9d',0)
    for profile,color,material in profiles:
        uv=np.asarray(profile)
        xs=x[:,None]+uv[None,:,0]*nx[:,None]
        ys=y[:,None]+uv[None,:,0]*ny[:,None]
        zs=z[:,None]+uv[None,:,1]
        if material==1:
            zs=zs+np.sin(xs*1.934+ys*3.145)*.041
        if stream:zs=height(xs,ys)+uv[None,:,1]
        verts=np.stack((xs,zs,ys),axis=-1)
        brightness=np.clip(1+.055*np.sin(x*.68+y*.55)+.022*np.sin(x*3.71-y*2.71),.88,1.1)
        tint_row=np.array([.65,.73,.9,1.018,1.08,.924,.8,.65]) if material==1 else np.ones(len(uv))
        rgba=np.empty((len(z),len(uv),4),np.uint8)
        rgba[:,:,:3]=(tint(color)*brightness[:,None,None]*tint_row[None,:,None]).clip(0,255)
        rgba[:,:,3]=material
        mid=np.floor(np.column_stack((x[:-1]+x[1:],y[:-1]+y[1:]))/(2*TILE)).astype(int)
        limits=np.r_[0,1+np.flatnonzero((mid[1:]!=mid[:-1]).any(axis=1)),len(mid)]
        for a,b in zip(limits,limits[1:]):
            ART[tuple(mid[a])].append((verts[a:b+1],rgba[a:b+1]))
    if post is not None:
        for xx,yy,zz,theta in zip(x,y,z,np.arctan2(dy,dx)):
            ROWS[int(xx//TILE),int(yy//TILE)].append((3,xx,zz,yy,theta,post,high))

def paint(k):
    # One discrete kind/heading pair per cell. Drawing complex outlines before
    # small plots keeps planting beds over the farm which contains them.
    im=Image.new("LA",(SIZE,SIZE))
    brush=ImageDraw.Draw(im)
    for tag,ext,holes in sorted(RECS.get(k,[]),key=lambda q:q[0][0]):
        if not holes:
            brush.polygon(ext,fill=tag)
        else:
            mask=Image.new('L',im.size)
            b=ImageDraw.Draw(mask)
            b.polygon(ext,fill=255)
            for h in holes:b.polygon(h,fill=0)
            im.paste(tag,(0,0,SIZE,SIZE),mask)
    return im.tobytes()


def geometry(k):
    positions=[]
    color=[]
    indices=[]
    total=0
    for v,c in ART.get(k,[]):
        n,m=v.shape[:2]
        positions.append(v.reshape(-1,3))
        color.append(c.reshape(-1,4))
        ix=(np.arange(n-1)[:,None]*m+np.arange(m-1)[None,:]+total).ravel()
        indices.append((ix[:,None]+np.array([0,m,m+1,0,m+1,1])).ravel())
        total+=n*m
    return (np.concatenate(positions).astype('<f4').tobytes(),(np.concatenate(color).astype('<f4')/255.).tobytes(),
            np.concatenate(indices).astype('<i4').tobytes())


def limits(k):
    i,j=np.array(k)*16
    region=DEM[max(0,j-1):j+17,max(0,i-1):i+17]
    if not region.size:return [-200,1800]
    lo=int(region.min())-3
    return [lo,int(region.max())+6-lo]


def package():
    index={}
    page=0
    bank=bytearray()
    def flush():
        (OUT/f'land{page}.bin').write_bytes(bank)
    for k in sorted(RECS.keys()|ART.keys()|ROWS.keys()):
        parts=[paint(k) if k in RECS else b'']
        parts.extend(geometry(k) if k in ART else [b'']*3)
        rows=np.asarray(ROWS.get(k,[]),dtype=np.float32).reshape(-1,7)
        for t in range(4):
            block=rows[rows[:,0]==t]
            buffer=np.zeros((len(block),16),np.float32)
            if len(block):
                x,z,y,a,r,h=block[:,1:].T
                c,s=np.cos(a),np.sin(a)
                sc=r if t!=3 else r*2
                buffer[:,0]=sc*c
                buffer[:,2]=-sc*s
                buffer[:,5]=r if t!=3 else h+.2
                buffer[:,8]=sc*s
                buffer[:,10]=sc*c
                buffer[:,3]=x;buffer[:,7]=z;buffer[:,11]=y
                buffer[:,12]=h/7.
                buffer[:,13]=.5+.5*np.sin(x*1.11+y*1.43)
            parts.append(buffer.tobytes())
        raw=b''.join(BLOB.pack(len(p))+p for p in parts)
        code=zlib.compress(raw,4)
        if len(bank)+len(code)>36000000:
            flush()
            page+=1
            bank.clear()
        sow=any(COLORS[x][1] in (1,3,4,5,6) for x in set_by_tile[k])
        index[str(k[0])+','+str(k[1])]=[page,len(bank),len(code),len(raw),sow,*limits(k)]
        bank.extend(code)
    flush()
    info=dict(tile=TILE,res=SIZE,palette=[[c,m] for c,m,_ in PALETTE],pages=index)
    (OUT/'index.json').write_text(json.dumps(info,separators=(',',':')),encoding='utf8')
    print('pages',len(index),'banks',page+1,'total',sum(p.stat().st_size for p in OUT.glob('land*.bin')))


set_by_tile=defaultdict(set)


def main(D):
    global DEM, RESERVE
    base=D/'城外'
    RESERVE=transport(base/'全图')
    DEM=np.asarray(Image.open(base/'全图/高度图_16位.png'),np.float32)/50.-200.
    OUT.mkdir(parents=True,exist_ok=True)
    DOC.mkdir(parents=True,exist_ok=True)
    tiles=json.loads((base/'格子.json').read_bytes())['格子']
    audit=[]
    for name,info in sorted(tiles.items(),key=lambda k:k[1]['次序']):
        counts=COUNTS[name]
        for kind in ['地块','线状物']:
            path=base/'格子'/name/(kind+'.geojson')
            data=json.loads(path.read_bytes())['features'] if path.exists() else []
            assert len(data)==info.get(kind,0),(name,kind,len(data),info.get(kind,0))
            for f in data:
                p=f['properties']
                k=p['kind']
                q=shape(f['geometry'])
                if q.is_empty or (name=='A1' and q.bounds[2]<3 and q.bounds[3]<3):
                    counts['placeholder']+=1
                    continue
                if k in SKIP:
                    counts['delegated']+=1
                    continue
                if kind=='地块':
                    counts['plots']+=1
                    for g in sh.get_parts(sh.make_valid(q) if not q.is_valid else q):
                        if g.geom_type=='Polygon':plots(k,g)
                else:
                    counts['lines']+=1
                    LENGTH[k]+=q.length
                    if k==STREAM:
                        counts['brooks']+=1
                        continue # The explicit water polygon already follows this surveyed channel.
                    if k in STROKES:
                        plots(k,q.buffer(STROKES[k]*.5,quad_segs=3))
                    route=q if k in ('cable','lift') else clear(q,.55)
                    for item in sh.get_parts(route):
                        if not item.is_empty and item.geom_type=='LineString':solids(k,item,p)
        audit.append([name,info['次序'],info.get('地块',0),info.get('线状物',0),counts['plots'],counts['lines'],counts['brooks'],counts['placeholder'],counts['delegated']])
        print(name,audit[-1],flush=True)
    by_palette={v[0]:k for k,v in COLORS.items()}
    for tile,items in RECS.items():
        set_by_tile[tile].update(by_palette[tag[0]] for tag,_,_ in items)
    package()
    with (DOC/'tiles.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.writer(f)
        writer.writerow('格名 次序 地块原数 线原数 地块 线 含溪流 零点占位 交其他层及非实体'.split())
        writer.writerows(audit)
    print('summary',np.sum([x[2:] for x in audit],axis=0),LENGTH)


if __name__=='__main__':
    main(Path(sys.argv[1]))
