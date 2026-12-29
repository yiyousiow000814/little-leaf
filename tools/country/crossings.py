"""#740 open-country crossings and instanced fixtures in common map metres.
Run python tools/country/crossings.py <map>. The archive contains shared local
geometry only. No duplicate towns, trains, human figures or house shells.
"""
import sys
import json
import math
import csv
import zlib
import struct
from pathlib import Path
from collections import Counter, defaultdict
from random import Random
from math import atan2, cos, sin, hypot, pi, tau

import numpy as np
import shapely as sh
from shapely.geometry import shape
from PIL import Image
from scipy.ndimage import map_coordinates
import rails

ROOT=Path(__file__).resolve().parents[2]
for folder in ('shell','wheat','town'):
    sys.path.insert(0,str(ROOT/'tools'/folder))
import mesh
from mesh import Frame
import reg_props, reg_misc, coast_props, desert_props, things, reg_port
import reg_transit, town_traffic, oasis_transit
OUT=ROOT/'game/terrain/crossings'
REPORT=ROOT/'docs/design/godot3d/homes/crossings'
IRON,STEEL,WOOD,WHITE,GOLD,RED='354858','74878f','995f3c','f9eed0','edbc52','cd3b30'
MODES=('arrow tactile yield dropk dropw stopline grate refuge').split()
PEOPLE=set('skier person rodrow'.split())
TRAINS=set('railcar rescueloco cranecar flatcar fw_r fw_o fw_b fw_c fw_l'.split())
HOUSES=set('roofsun roofgear gdoor awning awning_g bstep chimney'.split())
GREEN=set('hedge round blooms palm pine sakura reed bush greens leaves olive flowerbed acacia birch glasswort shrub redmaple jpine bamboo_t orange_t flowers herbs banana'.split())
WET=reg_port.BOATS | set('turbine turbase buoy seal duck barge yakata raft raft_w raftboat lifeboat bulker logbarge cargoship kelp landstage lily'.split())
MARKS=set('bayg bayh bayb bay cbay giveway ruts helipad busbox'.split())


def read(path):
    return json.loads(path.read_bytes())


def unit(v):
    return v/max(1.e-12,np.linalg.norm(v))


def right(v):
    return np.array([-v[1],v[0]])


def at(points):
    return map_coordinates(dem,np.asarray(points).T[::-1]/6-.5,order=1,mode='nearest')


def height(p):
    return float(at([p])[0])


def flat(*_):
    return 0.


def record(name):
    # Godot uses Y up and clockwise faces. Keep one colour per 3 vertices.
    geometry=np.asarray(sum(mesh.groups.values(),[]),np.float32)
    assert geometry.size,name
    v=geometry[:,:3,[0,2,1]]
    n=np.cross(v[:,2]-v[:,0],v[:,1]-v[:,0])
    keep=np.linalg.norm(n,axis=1)>.000001
    data=v[keep].tobytes()+geometry[keep,3,:].astype('u1').tobytes()
    buf=zlib.compress(data,5)
    library[name]=[stream.tell(),len(buf),len(data)]
    stream.write(buf)
    mesh.groups.clear()
    mesh.collision.clear()


def place(name,pt,h,angle=0.,scale=1.,slope=None,detail=False):
    x,y=map(float,pt)
    key=math.floor(x/256),math.floor(y/256)
    entries=cells[key]
    item=[round(x,3),round(float(h),3),round(y,3),round(float(angle),5),round(float(scale),4)]
    if slope is not None:item.extend([round(float(n),5) for n in slope])
    entries[name].append(item)
    if detail:landmarks.add(name)


def road_mesh(x,y,radius):
    """Sample the *baked* street triangles. Keep rendering independent of
    all this work. A fresh map can first be baked without place indexes."""
    places=OUT.parent/'places'
    country=OUT.parent/'paving'
    def read_block(fp):
        raw,size=struct.unpack('<II',fp.read(8))
        return zlib.decompress(fp.read(size)) if size else b''
    def select(tri):
        low=np.min(tri,axis=1)
        hi=np.max(tri,axis=1)
        return tri[(low[:,0]<x+radius)&(hi[:,0]>x-radius)&
                   (low[:,2]<y+radius)&(hi[:,2]>y-radius)]
    if (places/'index.bin').is_file():
        with (places/'index.bin').open('rb') as f:
            paths,districts=json.loads(read_block(f))[:2]
        with (places/'atlas.bin').open('rb') as atlas:
            for area in districts.values():
                (u,v),(w,h)=area[:2]
                if not (u-radius<x<u+w+radius and v-radius<y<v+h+radius):continue
                for a,_,c,da,_,dc,kind,pos,skip,num,*_ in area[4]:
                    if kind!=1 or not(a-radius<x<a+da+radius and c-radius<y<c+dc+radius):continue
                    atlas.seek(pos+skip)
                    for key,start,_,n in struct.iter_unpack('<4I',atlas.read(16*num)):
                        if n==0:continue
                        file=ROOT/'game'/paths[key][0]
                        if file.stat().st_size!=paths[key][1]:
                            raise ValueError(f'Rebuild places.py before crossings.py. Stale {file}')
                        with file.open('rb') as fp:
                            fp.seek(start)
                            yield select(np.frombuffer(read_block(fp),'<f4').reshape(-1,3,3))
    if (country/'index.bin').is_file():
        for name,u,v,a,b,pos,size,_,n in struct.iter_unpack('<4s4f4I',(country/'index.bin').read_bytes()):
            if not(u-radius<x<a+radius and v-radius<y<b+radius):continue
            with (country/(name.decode().rstrip(chr(0))+'.bin')).open('rb') as fp:
                fp.seek(pos)
                blob=zlib.decompress(fp.read(size))
            p=np.frombuffer(blob,'<f4',n*3).reshape(-1,3)
            inds=np.frombuffer(blob,'<i4',offset=n*20).reshape(-1,3)
            materials=np.frombuffer(blob,'<f4',n*2,n*12).reshape(-1,2)
            yield select(p[inds[materials[inds[:,0],0]<9]])


def surface_near(x,y,radius):
    data=list(road_mesh(x,y,radius))
    if not data:return lambda pt,fallback:fallback
    v=np.concatenate(data).astype(float)
    a,b,c=v.transpose(1,0,2)
    u=b-a
    v=c-a
    norm=u[:,0]*v[:,2]-u[:,2]*v[:,0]
    valid=np.abs(norm)>1e-7
    norm[~valid]=1.
    def z(pt,fallback):
        dx=pt[0]-a[:,0]
        dy=pt[1]-a[:,2]
        s=(dx*v[:,2]-dy*v[:,0])/norm
        t=(dy*u[:,0]-dx*u[:,2])/norm
        h=a[:,1]+s*u[:,1]+t*v[:,1]
        m=valid&(s>=-1.e-4)&(t>=-1.e-4)&(s+t<=1.0001)&(np.abs(h-fallback)<2.)
        return float(h[m].max()) if m.any() else fallback
    return z


def crossing_records(folder):
    sources=read(folder/'铁路高度.json')['铁路和道路交叉']
    routes=rails.read_routes(folder)
    roads=read(folder/'道路.geojson')['features']
    lines=[shape(a['geometry']) for a in roads]
    near=sh.STRtree(lines)
    report=[]
    # Survey has paired records from different map revisions. Keep both IDs
    # under the physical crossing, never two barriers on the same approach.
    links={4:2,30:31,47:46}
    for i,row in enumerate(q for q in sources if '平交' in q['方式']):
        xy=np.array([row['x'],row['y']])
        pt=sh.Point(xy)
        route=min(routes,key=lambda a:a.line.distance(pt)+(0 if a.name==row['铁路'] else .18))
        s=route.dist(xy)
        q=route.sample([s-.5,s,s+.5])
        d=unit(q[2,:2]-q[0,:2])
        n=right(d)
        centre=q[1,:2]
        z=q[1,2]
        j=near.nearest(pt)
        line=lines[j]
        gap=line.distance(pt)
        gate='栏杆' in row['方式']
        road=roads[j]['properties']
        wid=road.get('width') or (6.4 if gate else 3.)
        note='保留'
        if i in links:note=f'合用 {links[i]}，地图两条记录靠得太近'
        elif gap>1.:note='道路中线未通过，等地图核对'
        report.append([i,row['铁路'],row['公路'],*xy,row['方式'],round(wid,2),round(gap,2),round(z,3),note])
        if i in links or gap>1.:continue
        t=line.project(pt)
        tangent=unit(np.subtract(line.interpolate(min(t+1.,line.length)).coords[0],line.interpolate(max(t-1.,0)).coords[0]))
        if tangent@n<0:tangent=-tangent
        skew=(tangent@d)/max(.17,tangent@n)
        half=(wid+.6)/2*math.sqrt(1.+skew**2)
        plank=Frame()
        # Half gauge .72 m, rail head half-width .035 m, inner & outer groove .060 m.
        for lo,hi in [(-2.4,-.815),(-.625,.625),(.815,2.4)]:
            steps=np.linspace(lo,hi,math.ceil((hi-lo)/.196)+1)
            for j0,(a,b) in enumerate(zip(steps,steps[1:])):
                col=['b9895d','c8996a','ab7955','bc8959','b18461'][j0%5]
                b-=.004
                def corner(y,sign):
                    u=skew*y+half*sign
                    q=route.sample([s+u-.1,s+u,s+u+.1])
                    p=q[1,:2]+right(unit(q[2,:2]-q[0,:2]))*y-centre
                    return (*p,q[1,2]-z-.003)
                last=None
                for side in np.linspace(-1,1,math.ceil(half/1.4)+1):
                    va,vb=corner(a,side),corner(b,side)
                    if last:
                        l,r=last
                        plank.q(l,va,vb,r,col)
                        for u,v in ((l,va),(vb,r)):
                            plank.q(u,(*u[:2],u[2]-.131),(*v[:2],v[2]-.131),v,'724938')
                    last=va,vb
        ground_at=surface_near(*centre,max(30.,2*half+6))
        angles=[]
        for sign in [-1,1]:
            forward=tangent*sign
            side=right(forward)
            left=-side*(wid*.5+.38)
            # Offset perpendicular to the track, allowing clearance at an acute angle.
            lane=wid*.5 if wid>4.3 else wid
            clearance=max((left@n)*sign,((left+side*(lane+.38))@n)*sign)
            offset=(4.2+clearance)/abs(forward@n)
            pos=centre-forward*offset+left
            angle=atan2(side[1],side[0])
            reference=float(row['轨面高'])
            h=ground_at(pos,reference)
            pub=Frame(*(pos-centre),h-z,angle)
            pub.b(0,0,-.09,.51,.55,.38,'b7afa2')
            pub.rod((0,0,.01),(0,0,2.74),.081,IRON,.065,10)
            for j1 in range(4):
                pub.rod((0,0,.2+j1*.44),(0,0,.42+j1*.44),.084,GOLD,n=8)
            for sign2 in [-1,1]:
                pub.rod((-.59,.13,2.59-sign2*.38),(.59,.13,2.59+sign2*.38),.092,WHITE,n=4)
            pub.rod((0,0,2.86),(0,0,3.08),.176,IRON,.072,12)
            pub.rod((0,0,2.86),(0,0,2.9),.18,GOLD,n=12)
            if not gate:continue
            pub.b(0,.014,.73,.326,.343,.887,'657684')
            pub.b(.221,.102,.952,.524,.242,.228,'4c5c64')
            pub.rod((.436,.078,1.),(.436,.345,1.),.126,IRON,n=12)
            pub.rod((.436,.346,1.),(.436,.373,1.),.052,GOLD,n=10)
            pub.b(0,.032,1.965,.829,.177,.398,IRON)
            for x in [-.204,.204]:
                pub.rod((x,.114,1.965),(x,.219,1.965),.157,'182b38',.149,12)
                pub.rod((x,.22,1.965),(x,.23,1.965),.116,'732f26',n=12)
                pub.b(x,.237,2.12,.306,.244,.042,IRON)
            line=centre-forward*(offset+1.2/abs(forward@n))
            last=None
            for u in np.linspace(.41,lane-.19,math.ceil(lane/.24)+1):
                p=line+side*(u-wid/2)
                va,vb=[(*(pt-centre),ground_at(pt,reference)-z+.012)
                       for pt in (p-.135*forward,p+.135*forward)]
                if last:plank.q(*last,vb,va,'efe7c8')
                last=va,vb
            angles.append([*map(float,pos),h,angle,lane-.086])
        key='cross_%02d'%i
        record(key)
        place(key,centre,z,detail=True)
        barriers[key]=[i,angles]
    assert len(report)==62
    write_csv('crossings.csv',['编号','铁路','公路','地图 x','地图 y','方式','近路宽','离路中线','实测轨高','处理'],report)
    return report


def write_csv(name,head,rows):
    with (REPORT/name).open('w',encoding='utf-8-sig',newline='') as fp:
        csv.writer(fp,lineterminator='\n').writerows([head,*rows])

def towers(D,folder):
    network=read(folder/'电力.json')
    footprints=[shape(o['geometry']) for file in (*D.glob('*/地图/房子.geojson'),*(D/'城外/格子').glob('*/房子.geojson'))
                for o in read(file)['features']]
    index=sh.STRtree(footprints)
    roads=[shape(v['geometry']) for v in read(folder/'道路.geojson')['features']]
    near=sh.STRtree(roads)
    points={}
    crosses=[]
    edges=[]
    for route in network['高压线']:
        x=np.asarray(route['线'],float)
        assert route['塔']==len(x)
        for j,v in enumerate(x):
            key=tuple(v)
            if key in points:continue
            direction=unit(x[min(len(x)-1,j+1)]-x[max(0,j-1)])
            q=v.copy()
            gap=footprints[index.nearest(sh.Point(v))].distance(sh.Point(v))
            if gap<25.:
                # Keep the line direction. Seek the closest legal footing
                # within a small ring around a terminal or intermediate mast.
                choices=[]
                for d in np.arange(1.,32.,.5):
                    for t in np.arange(48)*tau/48:
                        delta=d*np.array([cos(t),sin(t)])
                        site=sh.Point(v+delta)
                        if footprints[index.nearest(site)].distance(site)<25.15:continue
                        if roads[near.nearest(site)].distance(site)<6.:continue
                        choices.append((abs(delta@right(direction)),v+delta))
                    if choices:break
                if choices:q=min(choices,key=lambda a:a[0])[1]
            actual=footprints[index.nearest(sh.Point(q))].distance(sh.Point(q))
            ground=max(.95,max(at([q+u*right(direction)+v*direction for u in [-2.45,2.45] for v in [-2.45,2.45]])))
            points[key]=(q,right(direction),ground)
            crosses.append([route['名'],*v,*np.round(q,3),round(ground,3),round(gap,3),round(actual,3)])
    assert len(points)==227
    # Use the same road / terrain grading as the rendered map, including
    # stations and cuttings. Read each terrain tile once per group of feet.
    feet=np.asarray([pt+2.45*(d*u+right(d)*v) for pt,d,_ in points.values()
                     for u in (-1,1) for v in (-1,1)])
    footing=terrain(feet).reshape(-1,4)
    for i,(key,(pt,d,z)) in enumerate(points.items()):
        z=max(.95,float(footing[i].max()))
        # White Crane saddle. A taller concrete plinth keeps the steel at 28m
        # while clearing the surveyed hill between these two adjacent towers.
        if key in ((26658,12294),(26568,12204)):z+=2.8
        points[key]=(pt,d,z)
        crosses[i][5]=round(z,3)
    f=Frame()
    # Four tapered legs, staggered diamond bracing and two crossarm levels.
    levels=[0.,4.2,8.4,12.3,16.,20.,23.8,27.7]
    radii=[2.45,1.95,1.5,1.11,.84,.73,.56,.28]
    for j in range(4):
        side=f.sub(0,0,0,pi/2*j)
        for i,(low,high) in enumerate(zip(levels,levels[1:])):
            a,b=radii[i:i+2]
            side.rod((a,a,low),(b,b,high),.123 if i<3 else .083,'556b6f',n=4)
            side.rod((-a,a,low),(a,a,low),.058,'759092',n=4)
            for m in [-1,1]:
                side.rod((m*a,a,low),(-m*b,b,high),.049,'627779',n=4)
        side.b(2.45,2.45,-.49,.85,.85,1.83,'b7b6a5')
        side.b(2.45,2.45,.34,1.,1.,.25,'cecbba')
    f.b(0,0,27.82,.66,.66,.36,'a4b0ae')
    for sign in [-1,1]:
        for h,length in ((23.8,4.5),(27.,3.35)):
            f.rod((0,0,h),(sign*length,0,h),.113,'607b80',n=4)
            for dy in [-.6,.6]:
                f.rod((0,dy,h-1.68),(sign*length,0,h),.081,'718987',n=4)
            f.rod((sign*length,0,h),(sign*length,0,h-1.35),.039,IRON,n=6)
            for i in range(8):
                z=h-.165*i-.12
                f.rod((sign*length,0,z),(sign*length,0,z+.08),.149,'8fb4a5',.086,8)
    record('mast')
    for i,(pt,d,z) in enumerate(points.values()):
        place('mast',pt,z,atan2(d[1],d[0]),detail=True)
        for sign in [-1,1]:
            for side in [-1,1]:
                foot=2.45*(d*sign+right(d)*side)
                gap=z-footing[i,(sign+1)+(side+1)//2]
                f.rod((*foot,-gap-1.25),(*foot,.2),.73,'a4a99e',.57,8)
        if height(pt)<0:f.b(0,0,-.31,6.48,6.48,.81,'c1c0b0')
        record(f'footing_{i}')
        place(f'footing_{i}',pt,z,detail=True)
    samples=[]
    for route in network['高压线']:
        for x,y in zip(route['线'],route['线'][1:]):
            v,l,a=points[tuple(x)]
            w,r,b=points[tuple(y)]
            if r@l<0:r=-r
            mid=(v+w)/2
            base=(a+b)*.5
            span=np.linalg.norm(v-w)
            minimum=1.e4
            sag=min(.028*span,5.1)
            anchor=[]
            for side,ht in ((-4.5,22.45),(4.5,22.45),(3.35,25.65),(-3.35,25.65)):
                start=v+l*side
                end=w+r*side
                anchor.append((start,end,ht))
                k=np.linspace(0.,1.,max(8,int(span*3)))
                floor=np.maximum(at(np.linspace(start,end,len(k))),0)
                slack=np.linspace(a,b,len(k))+ht-floor-9.2
                sag=min(sag,np.min(slack/np.maximum(4*k*(1-k),.001)))
            sag=max(.18,sag)
            for start,end,ht in anchor:
                k=np.linspace(0.,1.,25)
                xy=np.linspace(start,end,len(k))
                z=np.linspace(a,b,len(k))+ht-sag*4*k*(1-k)
                points3=np.column_stack([xy-mid,z-base])
                for m,n in zip(points3,points3[1:]):
                    f.rod(m,n,.033,'334a54',n=3)
                u=np.linspace(0.,1.,max(14,int(span*4)))
                samples.append(np.column_stack([np.linspace(start,end,len(u)),np.interp(u,k,z)]))
            name=f'wire_{len(edges)}'
            record(name)
            place(name,mid,base,detail=True)
            edges.append([route['名'],*np.round(v,2),*np.round(w,2),round(span,2),round(sag,2),round(minimum,3)])
    tracks=np.concatenate(samples)
    floor=np.maximum(terrain(tracks[:,:2]),0.)
    water=np.asarray(Image.open(folder/'水面高度图_16位.png'),np.float32)/50.-200.
    floor=np.maximum(floor,map_coordinates(water,tracks[:,:2].T[::-1]/6.-.5,order=1,mode='nearest'))
    ranges=np.cumsum([0]+[len(u) for u in samples[:-1]])
    minima=np.minimum.reduceat(tracks[:,2]-floor,ranges).reshape(-1,4).min(axis=1)
    for i,gap in enumerate(minima):edges[i][-1]=round(float(gap),3)
    assert np.min(minima)>=9.,np.min(minima)
    assert min(t[-1] for t in crosses)>=25.
    write_csv('towers.csv',['线路','原 x','原 y','实际 x','实际 y','地面','原离房子','现在离房子'],crosses)
    write_csv('spans.csv',['线路','起 x','起 y','止 x','止 y','跨距','弧垂','最小净高'],edges)
    print('Masts',len(points),'short',sum(x[-1]<25. for x in crosses),'spans',len(edges),'low',[x for x in edges if x[-1]<9])
    return network


def leaf(f,rng,k):
    if k in ('greens','blooms','flowers','reed','leaves','flowerbed','glasswort','herbs'):
        for j in range(9 if k=='reed' else 19):
            g=f.sub(rng.uniform(-.71,.71),rng.uniform(-.73,.73),0,rng.random()*tau)
            h=rng.uniform(.16,.47)*(2.5 if k=='reed' else 1.)
            for sign in [-1,1]:
                g.tri((-.09,0,-.063),(.09,0,-.063),(.066,sign*h*.37,h),rng.choice(['7f9d56','a2b254','567b48']))
            if k in ('blooms','flowers','flowerbed','herbs'):
                g.rod((0,0,-.1),(0,0,h),.014,'688542',n=3)
                g.ball(0,0,h,.08,rng.choice(['fcf2d2','e7ac38','f5be99']),.93,.63,4)
        return
    if k=='palm' or k=='banana':
        a=4.81 if k=='palm' else 2.33
        for i in range(9):
            f.rod((.37*(i/9)**2,0,a*(i/9)-.11),(.37*((i+1)/9)**2,0,a*(i+1)/9),.248-i*.012,'987857',.207-i*.012)
        for j in range(12):
            g=f.sub(.37,0,a,j*2.4)
            v=1.32 if j<8 else 2.42
            for m in range(4):
                def at_leaf(i,w):
                    t=i/4
                    return (t*2.74,w*.31*sin(t*pi),v*t-1.94*t*t)
                for sign in [-1,1]:
                    g.q(at_leaf(m,0),at_leaf(m,sign),at_leaf(m+1,sign),at_leaf(m+1,0),rng.choice(['5f9446','427445','8eb957']))
        return
    if k in ('pine','jpine'):
        f.rod((0,0,-.58),(0,0,6.7),.25,'784f3f',.065)
        for j in range(6):
            f.rod((0,0,1.26+j*.87),(0,0,3.7+j*.71),2.1-j*.242,['325f50','48775e','5f8865'][j//2],.068,n=10)
        return
    bush=k in ('hedge','bush','shrub','olivepot')
    height0=.46 if bush else 4.45
    width=1.18 if bush else 2.22
    color={'sakura':['e797a1','facdb9','efb8b5'],'redmaple':['b94735','cd6336','e48349'],'olive':['647a47','899752','a0ae69']}.get(k,['537943','7c9b4c','92af58'])
    if not bush:f.rod((0,0,-.58),(.14,.03,height0),.238,'744c3a',.09,7)
    for j in range(7):
        a=j*tau/6.
        x,y=width*.66*cos(a),width*.66*sin(a)
        z=height0+rng.uniform(-.19,.16)*width
        if j==6:x,y,z=0,0,height0+.54*width
        if not bush:f.rod((.08,0,2.1),(x,y,z),.102,'835436',.048,5)
        things.oval(f,x,y,z,width*.75,width*.72,width*(.52 if bush else .75),color[2 if j==6 else j%3],7)
        if k=='orange_t':
            for m in range(3):f.ball(1.93*x,1.93*y,z-.3*m,.12,'ffa342')

def island(f,k,rng):
    # Surveyed landmark in the centre of a roundabout, no text or logo.
    i=int(k[3:])
    f.rod((0,0,-.64),(0,0,.15),3.45,'a69c7c',3.41,28)
    f.rod((0,0,.15),(0,0,.24),3.29,'94a85d' if i!=15 else 'dbbf89',n=28)
    if i==1:
        for j in range(3):
            g=f.sub(1.24*cos(j*tau/3),1.24*sin(j*tau/3),.2,j*tau/3)
            g.ball(0,0,.68,.78,'d6c7b1',.76,.93,10)
            g.ball(.49,0,1.28,.46,'e3d7bf',n=10)
            for side in [-1,1]:
                g.ball(.37,side*.17,1.77,.154,'e3d7bf',.85,2.84,8)
                g.ball(.85,side*.266,1.33,.056,IRON)
    if i==4:
        for j in range(21):
            g=f.sub(0,0,.26,j*tau/21)
            g.b(1.,0,.26,.38,.34,.57,'ba9a70')
            g.rod((2.4,0,0),(2.4,0,rng.uniform(.46,1.68)),.199,'5f8e69',.153)
        f.rod((0,0,.16),(0,0,.62),.91,'4d9092',n=16)
    if i in (5,11):
        f.rod((0,0,0),(0,0,3.2),1.1 if i==5 else .63,'ddccad',.73 if i==5 else .35,12)
        f.rod((0,0,3.17),(0,0,3.4),1.,RED,n=12)
        if i==5:
            f.rod((0,0,3.35),(0,0,4.48),.66,'ffd786',n=10)
            f.rod((0,0,4.46),(0,0,5.1),1.,RED,.1,10)
    if i in (7,22):
        for j in range(1 if i==7 else 3):
            a=j*tau/3
            leaf(f.sub(1.8*cos(a) if i==22 else 0,1.8*sin(a) if i==22 else 0,.21,a),rng,'sakura' if i==7 else 'redmaple')
    if i==8:
        f.rod((0,0,0),(0,0,5),.117,WOOD,.064)
        for j in range(10):
            f.rod((j*.24,0,4.51-.058*j),((j+1)*.24,0,4.452-.058*j),.36-j*.021,RED if j%2 else WHITE,.339-j*.021,10)
    if i in (12,21):
        for j in range(8):
            g=f.sub(0,0,.22,j*pi/4)
            h=rng.uniform(1.43,2.39)
            g.rod((2,0,0),(2,0,h),.073,WOOD)
            if i==12:
                g.b(2,0,h,.47,.58,.65,['bd6440','4d8e8d',GOLD][j%3])
                g.b(2,0,h+.38,.66,.74,.12,WOOD)
                g.rod((2,0,h),(2.247,0,h),.096,IRON,n=10)
            else:g.ball(2,0,h,.281,'fdc677',1.,1.39,9)
    if i==13:
        for a in [-1,1]:
            f.rod((-1.42,.56*a,.34),(1.42,.56*a,.34),.076,IRON)
            f.rod((1.42,.56*a,.34),(1.84,.56*a,.68),.076,IRON)
            for b in [-1,1]:f.b(b,.56*a,.57,.13,.12,.62,WOOD)
        for j in range(6):f.b(0,.22*j-.55,.91,2.66,.204,.131,'be865c')
    if i in (15,31):
        for j in range(9):
            r=.42+j*.284
            for t in range(32):
                def node(a):return r*cos(a*pi/16),r*sin(a*pi/16),.265 if i==15 else .37
                f.rod(node(t),node(t+1),.045 if i==15 else .137,'c49f66',n=4)
    if i==16:reg_props.fixture({'kind':'redrock','scale':1.4},f)
    if i==17:f.rod((-2.5,0,.92),(2.4,.2,1.03),.69,'8d755d',.47,9)
    if i==18:
        f.rod((0,0,.4),(0,0,3.45),.17,IRON)
        f.rod((-1.32,0,2.54),(1.32,0,2.54),.127,STEEL)
    if i in (18,19):
        for sign in [-1,1]:
            for j in range(10):
                def pt(t):
                    if i==19:return (sign*2.12*cos(1.47*t),0,.11+3.94*sin(1.47*t))
                    return (sign*1.93*t,0,.42+1.13*t*t)
                f.rod(pt(j*.1),pt((j+1)*.1),.26-.016*j,WHITE if i==19 else IRON,n=8)
    if i==23:
        for j in range(13):
            x=(j-6)*.4
            f.rod((x-.21,0,.44),(x+.21,0,.44),1.1-x*x*.142,'855039',n=10)
    if i==27:
        for x in [-1,0,1]:
            for y in [-1,0,1]:leaf(f.sub(x*1.53,y*1.53,.23),rng,'flowers')
    if i==28:
        for sign in [-1,1]:
            f.rod((sign,0,.14),(sign,0,1.04),.92,'b7ad94',n=14)
            f.rod((sign,0,1.10),(sign,0,1.46),.87,'8c8d7d',n=14)


def unusual(f,k,rng,dims):
    if k.startswith('rb_'):island(f,k,rng)
    elif k in GREEN:leaf(f,rng,k)
    elif k=='turbase':
        f.rod((0,0,-4),(0,0,1.14),7.7,'8e9ca6',6.8,20)
        f.rod((0,0,1.14),(0,0,2.64),3.58,GOLD,2.68,16)
    elif k=='turbine':
        f.rod((0,0,1.84),(0,0,53.6),1.92,'e7ede8',1.12,16)
        f.rod((-2.17,0,53.6),(3.4,0,53.6),1.55,'f1ebd8',1.2,12)
        f.ball(3.26,0,53.6,1.49,'d1dfe2')
        record('turbine')
        for j in range(3):
            a=j*tau/3+.35
            def point(t,r):return (0,t*cos(a)-r*sin(a),t*sin(a)+r*cos(a))
            for l,m,w,v in [(0,6,.45,1.06),(6,27,1.06,.38),(27,33,.38,.14)]:
                f.q(point(l,w),point(l,-w),point(m,-v),point(m,v),WHITE if l<27 else RED)
                f.rod(point(l,0),point(m,0),w*.25,'b4c5c8',v*.25,n=6)
    elif k in MARKS:
        if k=='giveway':
            for j in range(10):f.tri((.57*j-2.78,-.27,.036),(.57*j-2.37,-.27,.036),(.57*j-2.57,.27,.036),WHITE)
        elif k=='ruts':
            for y in [-.74,.74]:f.b(0,y,.014,4.,.23,.028,'aa8963')
        else:
            w,d=(dims[k][2:] if k in dims and dims[k][2] else (12.,3.8))
            c='f1d59a' if k=='busbox' else WHITE
            for side in [-1,1]:
                f.b(side*(w-.12)*.5,0,.022,.09,d-.12,.018,c)
                f.b(0,side*(d-.12)*.5,.024,w-.12,.09,.019,c)
                if k in ('bayg','bayh'):
                    f.b(.74*side,2.32,.072,.89,.18,.185,'9b997f')
                    f.b(.74*side,2.24,.105,.46,.021,.087,GOLD)
            if k=='bayh':things.ring(f.sub(0,0,.041),.84,.75,'99c8e8')
    elif k in ('cow','seal','crow'):
        if k=='cow':
            f.ball(0,0,1.15,1.,'e7cca3',.48,.57,10)
            f.ball(.38,.26,1.27,.396,'885338',.66,.86)
            f.ball(1.02,0,1.41,.43,'85503c',.82,.91)
            f.ball(1.34,0,1.21,.22,'d89f87',1.23,.74)
            for side in [-1,1]:
                f.rod((1.,.2*side,1.68),(.96,.44*side,1.93),.087,WHITE,.026)
                for a in [-1,1]:f.rod((.62*a,.25*side,0),(.62*a,.25*side,1.16),.087,'81543f',.138)
        else:
            c='283341' if k=='crow' else '6e7d7e'
            h=.22 if k=='crow' else .91
            f.ball(0,0,h*.61,h,c,.62,.67)
            f.ball(h*.88,0,h,h*.41,c)
            f.rod((h,0,h),(1.62*h,0,h),.15*h,c,.032)
    elif k in ('sospole','cctv','detframe','busbar','damgate','beacon','gantry','clararm','taps','aerator'):
        if k in ('detframe','busbar','damgate','gantry'):
            span=4.58 if k!='busbar' else 2.53
            h=6.7 if k=='detframe' else 3.6
            for sign in [-1,1]:
                f.rod((0,sign*span,-.76),(0,sign*span,h),.181,STEEL)
            f.b(0,0,h,.43,2*span+.38,.42,GOLD if k=='damgate' else STEEL)
            for j in [-1,0,1]:
                f.b(0,1.28*j,h-.35,.34,.32,.45,IRON)
                if k=='damgate':f.b(0,2.91*j,1.16,.49,2.86,3.6,'567f77')
        elif k in ('clararm','aerator','taps'):
            f.rod((0,0,-.61),(0,0,1.2),.14,STEEL)
            f.rod((-.54,0,1.17),(.71,0,1.17),.112,IRON)
            f.rod((.71,0,1.17),(.71,0,.94),.109,IRON)
        else:
            h=3.78 if k=='cctv' else 1.44
            f.rod((0,0,-.45),(0,0,h),.075,IRON)
            if k=='cctv':
                f.rod((0,0,h),(.92,0,h),.063,STEEL)
                f.b(.82,0,h+.13,.47,.217,.247,WHITE)
                f.rod((1.05,0,h+.11),(1.12,0,h+.11),.097,IRON)
            else:
                f.b(0,0,h,.38,.26,.58,'e97935')
                f.b(0,.13,h,.24,.037,.27,IRON)
                f.b(0,.17,h,.11,.035,.19,WHITE)
    elif k in ('bgate','fgate','fgate_o','barrier') or k.startswith('cgate_'):
        w=(dims[k][2] or 3.4)*.5
        tone=WOOD if 'w' in k or k.startswith('fgate') else '447468'
        for sign in [-1,1]:
            f.b(sign*w,0,.61,.16,.16,1.78,WOOD)
            g=f.sub(sign*w,0,0,1.38*sign if k=='fgate_o' else 0.)
            for h in [.35,.92]:g.b(-sign*w*.5,0,h,w,.066,.11,tone)
            g.rod((0,0,.29),(-sign*w,0,.95),.059,tone,n=4)
    elif k.startswith('cont_'):
        c=dict(w='cec9b8',b='587994',g='628777',r='a94d3b',y='dfac4b')[k[5]]
        for j in range(2 if k.endswith('2') else 1):
            f.b(0,0,1.25+2.5*j,6.02,2.32,2.48,c)
            for y in [-1.17,1.17]:
                for x in range(-10,11):f.b(.291*x,y,1.25+2.5*j,.067,.052,2.32,mesh.shade(c,.82))
    else:return False
    return True


class Dry:
    z=staticmethod(flat)
    water=staticmethod(flat)
    sea=sh.box(-1,-1,1,1)
    wet=sea


def template(k,dims,seed):
    f=Frame()
    rng=Random(k+str(seed))
    p={'kind':k,'scale':1.}
    tt=town_traffic
    if unusual(f,k,rng,dims):return
    if k.startswith('coral_'):reg_port.coral(f,k,1.,rng)
    elif k in reg_port.BOATS:reg_port._vessel(Dry(),f,k,*dims[k][2:],'53978e')
    elif k in ('barge','cargoship','bulker','logbarge'):
        import _reg_docks
        _reg_docks.freight(f,'barge' if k in ('barge','logbarge') else 'cargoship',*dims[k][2:])
    elif k in ('lamp','gaslamp'):tt.light(f,rng)
    elif k in tt.CARS:tt.car(f,k,1.,flat,rng,True)
    elif k in tt.HEAVY or k in ('coach_g','coach_b'):tt.heavy(f,k if k in tt.HEAVY else 'bus',flat)
    elif k in ('digger','forklift'):tt.machine(f,k)
    elif k.startswith('bs_'):reg_transit.shelter(f,k,flat,rng)
    elif k.startswith('bik'):reg_transit.cycles(f,k,flat,rng)
    elif k in ('tilecan','snowcan','woodcan'):reg_transit.canopies(f,k,flat,rng)
    elif k in ('cport_w','cport_v','cport_g','solcan'):tt.canopy(f,k,flat,rng)
    elif k.startswith('sp_'):
        if k=='sp_60':
            from _reg_bridge_cities import speed60
            speed60(f)
        else:tt.speed(f,k[-2:])
    elif k=='shells':reg_port._shells(f,flat,rng)
    elif k=='stscrane':
        import _reg_docks
        _reg_docks.ship_crane(f,1.,flat)
    elif k=='clothcan':oasis_transit.cloth(f,Dry(),rng)
    elif k in reg_transit.reg_alpine.KINDS:reg_transit.reg_alpine.gear(f,k,1.,flat,rng)
    elif k in reg_transit.KINDS:oasis_transit.facilities(f,k,1.)
    else:
        for kit in (reg_props,reg_misc,coast_props,desert_props,things):
            if kit.fixture(p,f) and mesh.groups:return
        if k in reg_port.KINDS:reg_port._equipment(f,k,1.,Dry(),flat,rng)
        else:extras(f,k,rng,dims)

def extras(f,k,rng,dims):
    w,d=dims[k][2:]
    if k in ('raft','raft_w','raftboat','rafted','landstage','kelp'):
        for i in range(21):
            y=(i-10)*d/21
            if k=='kelp':f.rod((-w*.5,y,0),(w*.5,y,.03),.075,'53684d')
            else:f.b(0,y,.11,w,d/21-.023,.31,mesh.shade(WOOD,.89+rng.uniform(0,.36)))
        for x in [-w*.42,w*.42]:f.b(x,0,.05,.3,d+.4,.4,'655744')
    elif k in ('yakata','lifeboat','wreck'):
        reg_port._ship(f,'tug' if k=='lifeboat' else 'coaster',w,d,'db6f32' if k=='lifeboat' else '887057')
    elif k in ('cloth','linen','cloth_w','omikuji','loom'):
        w=w or 2.4
        for x in [-w/2,w/2]:f.rod((x,0,-.5),(x,0,2.22),.062,WOOD)
        f.rod((-w/2,0,2.1),(w/2,0,2.1),.024,IRON)
        n=16 if k=='omikuji' else 6
        for j in range(n):
            x=w*((j+.5)/n-.5)
            a=w*.442/n
            h=1.8 if k=='omikuji' else rng.uniform(.27,.68)
            c=rng.choice(['f3c697','f7e1bd','81adba']) if k=='cloth' else WHITE
            for l in range(5):
                t=lambda u,z:(x-a+2*a*u/5,sin(u*1.5)*.09+(2.1-z)*.1,z)
                f.q(t(l,h),t(l+1,h),t(l+1,2.1),t(l,2.1),c)
    elif k in ('stall','st_fruit','feeder','stretcher'):
        h=.52 if k=='stretcher' else 1.
        for x in [-w*.41,w*.41]:
            for y in [-d*.39,d*.39]:f.b(x,y,h/2,.099,.099,h+.19,WOOD)
        f.b(0,0,h,w,d,.18,WOOD if k!='stretcher' else WHITE)
        if k in ('stall','st_fruit'):
            for x in [-w*.46,w*.46]:f.rod((x,0,0),(x,0,2.64),.064,WOOD)
            for i in range(9):
                f.b((i-4)*w/9,0,2.59,w/9,d+.43,.13,WHITE if i%2 else RED)
                for j in range(3):
                    f.ball((i-4)*w/11,(j-1)*.26,1.19,.127,rng.choice([GOLD,RED,'73a844']),n=8)
    elif k in ('solar','reedstack','saltrow','potrow','olivepot'):
        if k=='solar':
            for x in [-1.81,1.81]:f.rod((x,0,-.88),(x,0,1.25),.072,STEEL)
            def q(x,y):return x,y,1.25-y*.337
            for j in range(6):
                x=(j-3)*w/6
                f.q(q(x,-d/2),q(x+w/6-.03,-d/2),q(x+w/6-.03,d/2),q(x,d/2),'446b8b')
                f.rod(q(x,-d/2),q(x,d/2),.026,STEEL)
        elif k in ('potrow','olivepot'):
            for i in range(5):
                f.rod(((i-2)*.43,0,0),((i-2)*.43,0,.33),.142,'b86338',.21,8)
                f.ball((i-2)*.43,0,.408,.198,'779b49')
            if k=='olivepot':leaf(f,rng,'olive')
        else:
            for i in range(5):
                x=(i-2)*(1.5 if k=='saltrow' else .65)
                f.rod((x,0,-.15),(x,0,rng.uniform(.84,1.44)),.866,WHITE if k=='saltrow' else 'c9a55b',.18,10)
    elif k=='torii':
        for side in [-1,1]:f.rod((side*2.8,0,-.83),(side*2.58,0,5.82),.248,RED)
        for h in (4.38,5.57):f.b(0,0,h,7.65,.46,.33,RED)
        f.b(0,0,5.88,w,.73,.23,IRON)
    elif k in ('coil','qanat'):
        for i in range(16):
            angle=tau*i/16
            r=w*.34
            f.sub(0,0,0,angle).b(r,0,.44,r*.48,r*.41,.9,STEEL if k=='coil' else 'b7936c')
        f.rod((0,0,0),(0,0,.09),w*.31,'454349')
    elif k in ('wagon','dozer','roller','cartrans','reach'):
        if k=='cartrans':town_traffic.heavy(f,'lorry',flat)
        elif k in ('dozer','reach','roller'):town_traffic.machine(f,'digger' if k=='dozer' else 'forklift')
        else:
            f.b(0,0,.87,w,d,.85,IRON)
            for x in [-.85,.85]:f.rod((x,-.764,.302),(x,.764,.302),.309,STEEL,n=10)
    elif k=='beamstack':
        for i in range(4):f.b(0,0,i*.23+.125,w,d,.21,STEEL)
    elif k.startswith('bale_'):f.b(0,0,.51,w,d,1.,{'b':'6b7e85','r':'ac675d','g':'719773'}[k[-1]])
    elif k.startswith('trash'):
        for i in range(16):
            f.ball(rng.uniform(-w*.41,w*.41),rng.uniform(-d*.36,d*.36),.24,.51,rng.choice(['817a6c','9f937c','58665a']))
    else:raise KeyError(k)

def terrain(points):
    # Add the same centimetre-quantised grades as the streamed terrain.
    base=at(points)
    tiles=defaultdict(list)
    for i,(x,y) in enumerate(points):tiles[int((x-3)//768),int((y-3)//768)].append(i)
    for (i,j),idx in tiles.items():
        file=OUT.parent/'atlas'/f'{i}_{j}.bin'
        if not file.exists():continue
        with file.open('rb') as fp:
            _,n=struct.unpack('<II',fp.read(8))
            delta=np.frombuffer(zlib.decompress(fp.read(n)),'<f4').reshape(769,769)
        base[idx]+=map_coordinates(delta,(points[idx]-[i*768+3,j*768+3]).T[::-1],order=1,mode='nearest')
    return base


def objects(D):
    F=D/'城外/全图'
    dims=read(D/'共用/小物件名称和大小.json')['物件']
    cells97=read(D/'城外/格子.json')['格子']
    tree=sh.STRtree([shape(i['geometry']) for i in read(F/'铁路.geojson')['features']])
    survey=read(F/'铁路高度.json')['铁路和道路交叉']
    gatepts=[sh.Point(i['x'],i['y']) for i in survey if '平交' in i['方式']]
    bridge={tuple(v) for v in read(OUT/'bridge_devices.json')}
    assert len(bridge)==80
    water=np.asarray(Image.open(F/'水面高度图_16位.png'),np.float32)/50.-200.
    records=[]
    groups=defaultdict(Counter)
    for tile,desc in sorted(cells97.items(),key=lambda item:item[1]['次序']):
        group=groups[tile]
        if not desc.get('小物件'):continue
        rows=read(D/'城外/格子'/tile/'小物件.geojson')['features']
        assert len(rows)==desc['小物件']
        for item in rows:
            p=item['properties']
            k=p['kind']
            x,y=item['geometry']['coordinates']
            # Keep a complete tactile strip at the south-loop bus stop.
            if k=='lamp' and (x,y)==(5312.36,9160.79):x,y=5314.95,9158.65
            reason=''
            if k in PEOPLE:reason='人物按要求暂缓'
            elif k in TRAINS:reason='车辆等铁路新设计'
            elif k in HOUSES:reason='依附城外房屋，保留坐标'
            elif k in MODES or k.startswith('zeb'):reason='道路层'
            elif (k,x,y) in bridge:reason='铁路桥层'
            elif k=='boom' and min(pt.distance(sh.Point(x,y)) for pt in gatepts)<18.:reason='并入平交道'
            elif k=='xing':reason='旧道口标记位于轨道上，周边无路'
            elif k=='boom' and hypot(x-16446.9,y-12311.7)<8.:reason='半岛线已改铁路上跨，取消栏杆'
            elif k in GREEN|{'rock','stone','rocks','pebbles'} and tree.geometries[tree.nearest(sh.Point(x,y))].distance(sh.Point(x,y))<4.:
                reason='轨道四米保护区'
            if not reason:reason='直接放置'
            group[reason]+=1
            records.append((tile,k,x,y,p['angle'],p['scale'],reason))
    assert len(records)==33627 and len(groups)==97
    locations=np.array([[x,y]for _,_,x,y,*_ in records],float)
    # A local tangent plane lets tyres and the paint on the shoulder follow the grade.
    positions=np.vstack([locations,locations+[.5,0],locations-[.5,0],locations+[0,.5],locations-[0,.5]])
    levels=terrain(positions)
    waterline=map_coordinates(water,locations.T[::-1]/6.-.5,order=1,mode='nearest')
    z,x1,x2,y1,y2=levels.reshape(5,-1)
    seen=Counter()
    blocked=[]
    for i,(tile,k,x,y,a,s,reason) in enumerate(records):
        if reason!='直接放置':
            if not reason.endswith('层'):blocked.append([tile,k,x,y,a,s,reason])
            continue
        variant=seen[k]%3 if k in GREEN|{'rock','rocks','stone','tuft'} else 0
        name=k if not variant else f'{k}_{variant}'
        if name not in library:
            template(k,dims,variant)
            record('rotor' if k=='turbine' else name)
        seen[k]+=1
        h=z[i]
        if k in WET:h=max(h,waterline[i],0.)
        slope=None
        if k in MARKS|set(town_traffic.CARS)|set(town_traffic.HEAVY)|{'rocks','pebbles','stone','reed','tuft','flowerbed','blooms','hedge'}:
            slope=np.clip([x1[i]-x2[i],y1[i]-y2[i]],-.45,.45)
        if k in ('busbox','giveway','cbay'):h+=.105
        if k.startswith('coral_'):
            if k=='coral_d':a+=pi/2
            s*={'coral_a':.667,'coral_b':1.34,'coral_c':.986,'coral_d':1.045}[k]
        place(name,[x,y],h,a,s,slope,k in ('turbine','turbase'))
    cols=sorted(set(v[-1] for v in records))
    write_csv('movement.csv',['种类','原 x','原 y','实际 x','实际 y','原因'],[['lamp',5312.36,9160.79,5314.95,9158.65,'避开黄色提示砖，沿同一侧人行道退让']])
    write_csv('inventory.csv',['格子','总数']+cols,[[key,sum(row.values())]+[row[col] for col in cols]for key,row in groups.items()])
    write_csv('deferred.csv',['格子','种类','x','y','角度','比例','原因'],blocked)
    print('objects',Counter(v[-1]for v in records),'distinct',len(seen))
    return dict(seen)


def bake(D):
    global cells,library,landmarks,barriers,dem,stream
    F=D/'城外/全图'
    REPORT.mkdir(parents=True,exist_ok=True)
    OUT.mkdir(parents=True,exist_ok=True)
    dem=np.asarray(Image.open(F/'高度图_16位.png'),dtype=float)/50.-200.
    cells=defaultdict(lambda:defaultdict(list))
    library={}
    landmarks=set()
    barriers={}
    with (OUT/'library.bin.tmp').open('wb') as stream:
        reports=crossing_records(F)
        n=towers(D,F)
        stats=objects(D)
        assert stream.tell()<45_000_000
    archive={'version':'7aa07995','meshes':library,'barriers':barriers,
             'power':n,'fixtures':stats,'landmarks':dict.fromkeys(sorted(landmarks),1),
             'crossings':reports}
    with (OUT/'pages.bin.tmp').open('wb') as fp:
        pages={}
        for (x,y),groups in sorted(cells.items()):
            packet=json.dumps(groups,separators=(',',':')).encode()
            pages[f'{x}_{y}']=[fp.tell(),len(packet)]
            fp.write(packet)
        archive['pages']=pages
        assert fp.tell()<45_000_000
    (OUT/'index.json.tmp').write_text(json.dumps(archive,ensure_ascii=False,indent=1)+'\n','utf-8')
    for name in ('library.bin','pages.bin','index.json'):
        (OUT/(name+'.tmp')).replace(OUT/name)
    print('templates',len(library),'pages',len(cells),'barriers',len(barriers),'landmarks',len(landmarks))


if __name__=='__main__':
    bake(Path(sys.argv[1]))
