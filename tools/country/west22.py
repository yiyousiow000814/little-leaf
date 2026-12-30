"""Local West Bay structures from #740. Run at repo root with Python + shapely 2."""
import sys
import json
from pathlib import Path
import numpy as np
import shapely as sh
from shapely.geometry import shape
import westbay as w
from roadbridges import Mesh, Bake, UP, unit

w.DESIGN = '4e1b9fef'
w.DOC = Path('docs/design/godot3d/homes/round22/west')
OUTPUT = w.T/'roadbridges'
HOUSES = ['11464','11465','11469','11470','11481','11482']
PIERS = [2084,2105,2366,2388,2410,2430,2450]
SHAFT = '9e9687'
TRIM = 'c1b8a7'
SHADOW = '79766e'
ROAD = next(r for r in w.source('道路高度.json')['道路'] if r['名字']=='西湾公路')
P = np.array(ROAD['线形'])
S = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]
HOMES = {str(f['properties']['id']): f for f in w.source('房子.geojson')['features']}
ROADS = w.source('路面.geojson')['features']
PAVED = sh.union_all([shape(g['geometry']) for g in ROADS if g['properties']['material'] in ('柏油（公路）','人行道石板')])
ASPHALT = sh.union_all([shape(g['geometry']) for g in ROADS if g['properties']['material']=='柏油（公路）'])


def terrain():
    with (w.T/'atlas/full.bin').open('rb') as f:
        dem = np.frombuffer(w.block(f),'<f4').reshape(2934,4668)
    with (w.T/'atlas'/w.PAGE).open('rb') as f:
        detail = np.frombuffer(w.block(f),'<f4').copy()
    for layer in w.LAYERS:
        for rows in w.samples((w.T/(layer+'.bin')).read_bytes()):
            detail[rows['f0']] = rows['f1']
    def ground(p):
        q = np.atleast_2d(p)[:,:2]
        return w.sample(dem,(q-3.)/6.)+w.sample(detail.reshape(769,769),q-w.ORIGIN)
    return ground


def axis(t):
    return np.stack([np.interp(t,S,col) for col in P.T],axis=-1)


def frame(t):
    d = axis(t+1.)-axis(t-1.)
    d[...,2] = 0.
    return axis(t),unit(np.cross(UP,d))


def slab(m,ring,base,colour,cap=False):
    m.ring(np.array([base,ring]),colour,True)
    if cap:
        m.quad(*ring,colour)
        m.quad(*base[::-1],colour)


def piers(bake,ground):
    rows=[]
    for t in PIERS:
        m=Mesh()
        c,l=frame(t)
        f=np.cross(l,UP)
        dx=np.array([-4.5,4.5,4.5,-4.5])
        dt=np.array([-.7,-.7,.7,.7])
        top=axis(t+dt)[:,2]-1.2
        q=c+l*dx[:,None]+f*dt[:,None]
        q[:,2]=top
        # Entire underside embedded even on the cross-slope, with a small
        # internal lap into the longitudinal girder to close the sloping seam.
        grid=np.array([c+i*l+j*f for i in np.linspace(-4.5,4.5,37) for j in np.linspace(-.7,.7,9)])
        low=float(ground(grid).min())-.37
        base=q.copy()
        base[:,2]=low
        slab(m,q+UP*.04,base,SHAFT,True)
        for drop,height,expand,paint in [(.18,.16,.09,TRIM),(.26,.07,.045,SHADOW)]:
            head=q+expand*(np.sign(dx)[:,None]*l+np.sign(dt)[:,None]*f)-drop*UP
            slab(m,head+height*UP,head,paint,True)
        bake.add('路西湾横墙'+str(t),m)
        rows.append([t,*np.round(c,3),round(float(ground(c)[0]),3),round(c[2]-1.2,3),
                     round(low,3),round(float(ground(grid).min())-low,3)])
    w.emit('piers.csv','里程 东 南 桥面 实测地面 梁底 基底 最浅埋深',rows)


def outer(t,c,side):
    # Width of the connected pavement, including laybys, measured from the
    # centreline. Branch streets keep their own ground. Beyond the village
    # paving tile the country road has a single raised shoulder.
    ray=sh.LineString([c[:2],(c+side*12.)[:2]])
    hit=ray.intersection(PAVED)
    if hit.is_empty or t<2127:
        return 8.35 if np.dot(side,frame(t)[1])<0. else 6.
    p=sh.get_coordinates(hit)
    return np.clip(np.max((p-c[:2])@side[:2])-.08,6.,11.76)


def deck(bake,ground,fronts):
    for lo,hi in [(2059,2068),(2068,2127),(2127,2230),(2230,2346),(2346,2420),
                  (2420,2470),(2470,2568)]:
        m=Mesh()
        ts=np.arange(lo,hi+.25,.5)
        c,l=frame(ts)
        is_span=2068<=lo<2470
        half=5.82 if is_span else 6.2
        right=c+half*l
        left=c-half*l
        # Solid approach and fill are closed by both flank walls. The
        # 1.2 metre box girder never changes the playable road surface.
        if is_span:
            m.quad(left[:-1]-1.2*UP,left[1:]-1.2*UP,right[1:]-1.2*UP,right[:-1]-1.2*UP,SHADOW)
        else:
            # Close the entire retained earth prism on both ends, including
            # the shallow continuation at 2568. Change no nearby garden DEM.
            m.quad(left[:-1]-.155*UP,right[:-1]-.155*UP,right[1:]-.155*UP,left[1:]-.155*UP,'978573')
            for j in (0,-1):
                foot=min(c[j,2]-.31,ground(np.stack([left[j],c[j],right[j]])).min()-.55)
                m.quad(left[j]-.05*UP,right[j]-.05*UP,
                       right[j]+UP*(foot-c[j,2]),left[j]+UP*(foot-c[j,2]),SHAFT)
        for sign in [-1,1]:
            side=sign*l
            edge=c+side*half
            top=edge-.05*UP
            toe=edge-1.2*UP
            if not is_span:
                toe[:,2]=np.minimum(top[:,2]-.2,ground(edge)-.55)
            m.quad(top[:-1],top[1:],toe[1:],toe[:-1],SHAFT)
            width=np.array([outer(t,p,s) for t,p,s in zip(ts,c,side)])
            width=np.minimum.reduce([width[(np.arange(len(width))+i).clip(0,len(width)-1)]+.45*abs(i) for i in range(-4,5)])
            for o,b,h in fronts:
                # On the village side, keep a daylight gap all along a
                # neighbouring gable, including its projecting verge trim.
                local=(c[:,:2]-o)@b.T
                delta=side[:,:2]@b.T
                dist=(.225-local[:,1])/np.minimum(delta[:,1],-.001)
                x=local[:,0]+dist*delta[:,0]
                cap=dist+np.maximum(0,abs(x)-h-.32)*.55
                width=np.where((delta[:,1]<-.65)&(dist>0.)&(dist<11.),np.minimum(width,cap),width)
            width=np.maximum(width,half+.04)
            wing=c+side*width[:,None]
            m.quad(edge[:-1]-.33*UP,wing[:-1]-.33*UP,wing[1:]-.33*UP,edge[1:]-.33*UP,SHADOW)
            for z1,z2,paint in [(-.33,-.24,TRIM),(-.24,-.08,SHAFT),(-.08,-.025,TRIM)]:
                m.quad(wing[:-1]+z1*UP,wing[:-1]+z2*UP,wing[1:]+z2*UP,wing[1:]+z1*UP,paint)
            # Stone corbels get shallower at low embankments. The chamfer
            # runs up toward the soffit, outside the wall, never to a window.
            for j in range(4,len(ts)-1,8):
                if width[j]<half+.33:continue
                span=width[j]-.11
                q=c[j];s=side[j];f=np.cross(s,UP)
                z=.95 if is_span else max(.45,min(1.33,q[2]-ground(edge[j])[0]+.08))
                a=q+s*(half-.025)
                b=q+s*span
                ring=np.array([a-.318*UP,b-.318*UP,b-.455*UP,a-z*UP])
                slab(m,ring+f*.21,ring-f*.21,TRIM,True)
        bake.add('路西湾'+str(lo),m)

def walkway(bake,ground):
    # Pedestrian bridge 16722 used the former ground profile. Take the
    # existing mesh feet as datum and extend only their foundations down.
    prop=HOMES['16722']['properties']['parts'][0]
    phi=prop['angle']
    b=np.array([[np.cos(phi),np.sin(phi)],[-np.sin(phi),np.cos(phi)]])
    origin=np.array([prop['x'],prop['y']])
    v=np.vstack([v for _,kind,_,v in w.streams('town_traffic') if kind=='station'])
    local=(v[:,[0,2]]-origin)@b.T
    m=Mesh()
    rows=[]
    def footing(label,x,d,half,length,region):
        contact=v[region,1].min()
        ring=np.array([[-half,-length],[half,-length],[half,length],[-half,length]])
        xy=origin+np.array([x,d])@b+ring@b
        lid=np.column_stack([xy,np.repeat(contact+.018,4)])
        foot=lid.copy()
        foot[:,2]=ground(xy).min()-.48
        if foot[0,2]>contact:return
        slab(m,lid,foot,SHAFT,True)
        cap=lid.copy()
        cap[:,:2]+=.057*np.sign(ring)@b
        slab(m,cap-.028*UP,cap-.19*UP,TRIM,True)
        rows.append([label,*np.round(xy.mean(0),3),round(float(contact),3),round(foot[0,2],3)])
    for sign in [-1,1]:
        match=(local[:,0]*sign>8)&(local[:,0]*sign<12.5)
        footing('pillar',sign*9.935,0.,.4275,.605,match&(abs(local[:,1])<.7))
    for item in w.source('小物件.geojson')['features']:
        kind=item['properties']['kind']
        if kind not in ('fbstair','fblift'):continue
        x,d=(np.asarray(item['geometry']['coordinates'])-origin)@b.T
        if kind=='fblift':
            footing('lift',x,d,1.23,1.21,(abs(local[:,0]-x)<1.28)&(abs(local[:,1]-d)<1.24))
        else:
            end=2*d+prop['d']*.5
            footing('stair',x,end+.17,1.09,.32,(abs(local[:,0]-x)<1.19)&(abs(local[:,1]-end)<.12))
    assert len(rows)==6
    bake.add('路西湾天桥基座',m)
    w.emit('supports.csv','类型 中心东 中心南 原底高 石座底',rows)


def gutter(m,ridge,tip,outward):
    # Folded verge channel with a hem, two ears at each clip, no flat
    # decal on the gable. Open ends discharge at the sides of the house.
    key='4d6461'
    lip='89988b'
    front=np.r_[outward,0.]
    start=ridge-UP*.04
    finish=tip-UP*.04
    contour=np.array([[-.025,.016],[-.025,-.048],[-.012,-.084],
                      [.031,-.084],[.059,-.048],[.059,.02],[.052,.02],
                      [.052,-.047],[.029,-.076],[-.008,-.076],[-.018,-.047],[-.018,.016]])
    channel=contour[:,0,None]*front+contour[:,1,None]*UP
    m.ring(np.array([start+channel,finish+channel]),key,True)
    m.beam(start+channel[5],finish+channel[5],.017,.017,lip,8)
    direction=unit(finish-start)
    for a in np.linspace(.08,.95,1+int(np.linalg.norm(finish-start)/.87)):
        p=start+a*(finish-start)
        strap=np.array([p-UP*.047-front*.042,p-UP*.099-front*.019,
                        p-UP*.099+front*.038,p-UP*.049+front*.069,p+front*.069])
        m.ring(np.array([strap-.021*direction,strap+.021*direction]),lip)


def eaves(bake,patch):
    fronts=[]
    shifts=json.loads((w.ZIP/'westbay.bin').read_bytes()[4:4+int.from_bytes((w.ZIP/'westbay.bin').read_bytes()[:4],'little')])['shifts']
    rows=[]
    archive=list(w.streams('houses'))
    for key in HOUSES:
        prop=HOMES[key]['properties']['parts'][0]
        centre=np.array([prop['x'],prop['y']])
        u=prop['angle']
        sign=1 if key in HOUSES[4:] else -1
        b=np.array([[np.cos(u),np.sin(u)],[-np.sin(u)*sign,np.cos(u)*sign]])
        parts=[(at,kind,v) for at,kind,k,v in archive if k==key]
        walls=next(v for at,kind,v in parts if kind.startswith('Panel_7000'))
        # Measure the actual wall, independent of rounded plan corners.
        depth=((walls[:,[0,2]]-centre)@b[1]).max()
        origin=centre+depth*b[1]
        half=prop['w']*.5
        fronts.append((origin,b,half))
        m=Mesh()
        for at,kind,v in parts:
            loc=(v[:,[0,2]]-origin)@b.T
            x=abs(loc[:,0]);d=loc[:,1]
            verge=np.zeros(len(v),bool)
            if kind.startswith('Panel_260_300') or (kind=='Timber' and len(v)<150):
                verge=(d>.12)&(d<.18)
            if kind=='Joinery':
                verge=(d>.12)&(d<.18)&((x>half+.15)|((x<.035)&(v[:,1]>v[:,1].max()-.3)))
            retreat=np.where(verge,.05-d,0.)
            # Stow the high loading tackle under the verge. Move its rope
            # and pulley rigidly rather than squashing them into the beam.
            if kind=='Timber':retreat[(x<.1)&(d>.95)]=-.771
            if kind in ('Copper','Joinery'):retreat[(x<.1)&(d>.73)]=-.771
            if not retreat.any():continue
            moved=v.copy()
            moved[:,[0,2]]+=retreat[:,None]*b[1]
            patch('houses00.bin',at,v,moved)
            if not kind.startswith('Panel_260_300'):continue
            points=np.unique(moved[verge],axis=0)[:,[0,2,1]].astype(float)
            points[:,2]+=shifts[key]
            assert len(points)==3,(key,points)
            top=np.argmax(points[:,2])
            for j in range(3):
                if j!=top:gutter(m,points[top],points[j],b[1])
            dim=(points[:,:2]-origin)@b[1]
            assert abs(dim-.05).max()<.002
            rows.append([key,*np.round(origin,3),round(float(d[verge].max()),4),
                         round(float(dim.min()),4),round(float(dim.max()),4)])
        bake.add('路西湾檐沟'+key,m)
    assert len(rows)==6
    return fronts,rows


def walk(fronts,rows,patch):
    def move(v):
        out=v.copy()
        for origin,b,half in fronts:
            x,d=((out[:,[0,2]]-origin)@b.T).T
            # Displace only the outer margin. The vehicular edge and
            # centreline stay anchored, even at the narrowest corner.
            band=w.smooth((half+.57-abs(x))/.39)
            gap=.105 if half==3.7 else .195
            shift=gap*w.smooth((1.02-d)/.95)*band*w.smooth((d+.62)/.54)
            # Continue around the two returns where a footpath bends
            # between homes. Do not flatten small kerb triangles.
            lateral=.061*w.smooth((d+1.1)/.54)*w.smooth((.48-d)/.36)
            lateral*=w.smooth((.24-abs(abs(x)-half))/.19)*np.sign(x)
            out[:,[0,2]]+=shift[:,None]*b[1]+lateral[:,None]*b[0]
        return out
    for pos,k,_,v in w.streams('streets'):
        if pos not in (617413,1067020):continue
        moved=move(v)
        def normals(points):
            tris=points.reshape(-1,3,3)
            return np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
        old,new=normals(v),normals(moved)
        assert ((old*new).sum(1)>=0).all(), 'inverted pavement'
        assert not np.any((np.linalg.norm(new,axis=1)<1e-6)&(np.linalg.norm(old,axis=1)>=1e-6))
        patch('streets00.bin',pos,v,moved)
        if k=='Sidewalk':
            def polygon(p):
                return sh.union_all(sh.polygons(p[:,[0,2]].reshape(-1,3,2)))
            before=polygon(v)
            after=polygon(moved)
    for row,(o,b,half) in zip(rows,fronts):
        shape0=shape(HOMES[row[0]]['geometry'])
        assert after.intersection(shape0).area<1e-7
        widths=[]
        for x in np.linspace(-half,half,101):
            wall=o+x*b[0]
            ray=sh.LineString([wall,wall+4.*b[1]])
            crossing=ray.intersection(ASPHALT)
            if crossing.is_empty:continue
            end=sh.Point(wall).distance(crossing)
            span=sh.LineString([wall,wall+end*b[1]])
            widths.append(span.intersection(after).length)
        row.extend([round(before.distance(shape0),4),round(before.intersection(shape0).area,5),
                    round(after.distance(shape0),4),round(after.intersection(shape0).area,5),
                    round(min(widths),3),round(np.median(widths),3)])
    w.emit('eaves.csv','房屋 檐中东 檐中南 原出檐 新出檐下限 新出檐上限 旧人行道距屋 旧交叠面积 新人行道距屋 新交叠面积 最窄铺面 中位铺面',rows)


def main():
    w.DOC.mkdir(parents=True,exist_ok=True)
    edits={}
    owners={}
    def patch(name,offset,raw,moved):
        active=np.any(raw!=moved,axis=1)
        record=edits.setdefault(name,{})
        record[offset]=[[int(i),float(moved[i,0]),float(moved[i,2])] for i in np.where(active)[0]]
        if name=='houses00.bin':
            for a,b in zip(raw[active],moved[active]):owners[bytes(a)]=b
    bake=Bake()
    bake.shard=822
    fronts,rows=eaves(bake,patch)
    walk(fronts,rows,patch)
    ground=terrain()
    piers(bake,ground)
    walkway(bake,ground)
    deck(bake,ground,fronts)
    # Skyline cells use exactly the same source coordinates as near roof
    # panels. Match only those vertices, never another building's shell.
    with (w.ZIP/'index.bin').open('rb') as index:
        areas=json.loads(w.block(index))[1]['westbay'][4]
    with (w.ZIP/'atlas.bin').open('rb') as f:
        for row in areas:
            if row[6]!=0 or not row[8]:continue
            f.seek(row[7])
            v=np.frombuffer(w.block(f),'<f4').reshape(-1,3)
            moved=np.array([owners.get(bytes(point),point) for point in v])
            if np.any(moved!=v):patch('far',row[7],v,moved)
    outputs={OUTPUT/'spans822.bin':bake.blob,OUTPUT/'west22.json':w.packed(bake.index),
             w.ZIP/'west22.json':w.packed(edits)}
    for path,data in outputs.items():
        if '--verify' in sys.argv:assert path.read_bytes()==data,path
        else:path.write_bytes(data)
        print(path,len(data))
    print('groups',len(bake.index),'triangles',bake.triangles,'records',sum(map(len,edits.values())))


if __name__=='__main__':
    main()
