"""Second pass on measured facade extents and the tower stairs in #740."""
import csv
from collections import Counter
from math import cos, sin, pi, hypot
import numpy as np
import entry
from entry_audit import decode
from entry_finish import encode
import large_plan as lp
import shapely as sh


def targets(root, baseline):
    with (root/'public/sites.csv').open(encoding='utf-8-sig') as stream:
        status={(r['地区'],r['编号']):r['通行层'] for r in csv.DictReader(stream)}
    cases=('首层高程不符','外墙范围不符','特殊楼梯另核')
    rows=[dict(r,初判=status[r['地区'],r['编号']]) for r in baseline if status[r['地区'],r['编号']] in cases]
    assert len(rows)==79
    return rows


# Surveyed exceptions, not an adjustable tolerance. Neither a conflicting
# outline nor a multi-owner floor is silently replaced with a rectangle.
conflicts={
    ('cherry','37'):'寺院实装台座高1.44，门在台座外缘，图纸门向内1.6',
    ('coast','2232'):'同号三段共用两层，左段无独立楼梯，须保留两处转折连接',
    ('coast','58'):'塔体实装底半径3.59，设计半径2.82，门贴不到现有塔壁',
    ('coast','63'):'实装半径4.07，图纸要求底半径3.26向上收分',
    ('coast','2421'):'实装八边亭墙面比图纸外扩约0.57，须核入口',
    ('maple','151'):'实装主墙顶10.1，低于四楼地板12.24',
    ('maple','171'):'上层收进实装在8.96，图纸在6.2，封板横穿梯间',
    ('oldcity','82'):'实装方塔宽11.12，高27.2，设计底宽15，最高层地板28.5',
}


def reconcile(row,house,e,meshes,local):
    slug,key=row['地区'],row['编号']
    level=house['位置']['一楼地板海拔']
    row.update(图纸首层=level,实装首层=e[1],高差=round(e[1]-level,3))
    skin=next(m for m in ('Walls','Stone','Paint') if m in meshes and
              not (slug=='coast' and key in ('58','63') and m!='Paint'))
    wall=local(meshes[skin])
    low,high=wall[:,:,2].min(1),wall[:,:,2].max(1)
    wall=wall[(low<1.5)&(high>1.95)&(high-low>1.8)]
    base=sh.union_all([lp.footprint(v) for v in house['体量']])
    def show(a):
        return ' '.join(f'{x:.2f}' for x in a)
    row.update(图纸范围=show(base.bounds),结构材质=skin)
    if len(wall):
        box=np.r_[wall[:,:,:2].min((0,1)),wall[:,:,:2].max((0,1))]
        row.update(游戏范围=show(box))
    if row['初判']=='首层高程不符':
        return '一楼抬高表已计入图纸，实装标高另有偏移'
    if (slug,key) in conflicts:
        return conflicts[slug,key]
    # Width and depth are measured on the load-bearing walls alone.
    # Trim, brackets, awnings and railings are not part of the footprint.
    assert len(wall) and np.max(np.abs(box-base.bounds))<.1,(slug,key,box,base.bounds)
    return None


def bridge_spiral(home):
    # The stair well is rectangular while the flight is round. The entrance
    # sector between the final and next riser belongs to the landing.
    for level in home.h['里面']:
        for q in level.get('楼梯',[]):
            if not q['从下面上来'] or q['式']!='螺旋':
                continue
            a,b,c,d=q['范围']
            angle={'S':-pi/2,'N':pi/2,'W':pi,'E':0}[q['口子']]
            radius=min(c-a,d-b)/2
            def pos(t,r):
                return (a+c)/2+cos(angle+t)*r,(b+d)/2+sin(angle+t)*r
            left,right=.35+q.get('一共转',5.6)-2*pi,.35
            poly=sh.Polygon([pos(t,r) for t,r in (
                (left,.12),(left,radius),(left,radius/cos(left)),
                (right,radius/cos(right)),(right,radius),(right,.12))])
            home.z=level['地板高']
            home.slab(poly,0,.14,*lp.PAVING[level['地面']])


def shell_overlay(path,slug,doors,designs):
    # Keep all existing wall vertices and source attributes. Hollow only
    # the inside of the stone course; the original facade stays intact.
    if slug not in ('oldcity','maple'):
        return
    catalog,patches=decode(path,True)
    d=entry.base/slug
    survey=entry.places.read_json(d/'houses.json')
    rings=Counter()
    floors=Counter()
    for i,stream in enumerate(survey['streams']):
        store=d/f'houses{i:02}.bin'
        name=store.relative_to(entry.ROOT/'game').as_posix()
        with store.open('rb') as f:
            for mat,rawkey in stream:
                key=str(rawkey)
                off=f.tell()
                if key not in doors or mat not in ('Stone','Walls'):
                    for _ in range(4):entry.places.read(f,False)
                    continue
                x,y,z,c,s=doors[key][0][1:6]
                pos,norm,col=(entry.places.read(f) for _ in range(3))
                assert not entry.places.read(f,False)
                tri=np.column_stack((pos.reshape(-1,3),norm.reshape(-1,3),col.reshape(-1,4))).reshape(-1,3,10)
                heights=tri[:,:,1]-y
                planar=np.ptp(heights,axis=1)<.0005
                spans,parts=patches.get((name,off),([],[]))
                skip=np.zeros(len(tri),bool)
                for lo,hi in zip(spans[::2],spans[1::2]):
                    skip[lo:hi]=True
                if slug=='oldcity':
                    h=designs[key]
                    site=h['位置']
                    a,b,r,t=h['体量'][0]['范围']
                    radius=(r-a)/2
                    x,z=site['门面正中']
                    u,v=site['往屋里']
                    x,z=x+u*(t+b)/2,z+v*(t+b)/2
                    dist=np.hypot(tri[:,:,0]-x,tri[:,:,2]-z)
                    hit=planar&(heights[:,0]>1)&(heights[:,0]<10)&(dist.min(1)<.04)&(dist.max(1)>radius)
                    changed=[]
                    for face in tri[hit]:
                        mid=int(np.argmin(np.hypot(face[:,0]-x,face[:,2]-z)))
                        a,b,o=np.roll(face,-mid-1,axis=0)
                        def inside(p):
                            weight=(radius-.085)/hypot(p[0]-x,p[2]-z)
                            return o+(p-o)*weight
                        changed.extend([[a,b,inside(b)],[a,inside(b),inside(a)]])
                    rings[key]+=int(hit.sum())
                else:
                    # Hide the duplicate plinth caps inside the new ground slab.
                    size=np.abs(np.linalg.det(tri[:,1:,[0,2]]-tri[:,:1,[0,2]]))/2
                    hit=planar&(np.abs(heights[:,0])<.001)&(size>10.)
                    changed=tri[hit].copy()
                    changed[:,:,1]-=.035 if mat=='Stone' else .067
                    floors[key]+=int(hit.sum())
                if not hit.any():continue
                assert not skip[hit].any()
                spans=np.flatnonzero(np.diff(np.r_[0,(skip|hit).astype(int),0])).tolist()
                parts.append((-1,np.asarray(changed,dtype='<f4')))
                patches[name,off]=(spans,parts)
    if slug=='oldcity':
        assert set(rings)==set(doors) and all(v==32 for v in rings.values()),rings
    print('inner caps',rings,'plinths',floors,flush=True)
    path.write_bytes(encode(catalog,patches))

def school(wings):
    """Bake all three 2232 wings into one stream record, in the left wing basis."""
    import interior_bake as ib
    import indoor_stairs as steps
    import zlib
    from math import atan2
    from shapely.affinity import affine_transform

    key='2232'
    assert len(wings)==3
    left=next(h for h in wings if '左边' in h['名字'])
    plan=ib.Home(left,'coast')
    point=left['位置']
    ox,oz=point['门面正中']
    a,b=point['往右']
    y=point['一楼地板海拔']
    gates=[]
    pieces=[]
    rooms=openings=0
    for wing in wings:
        site=wing['位置']
        x,z=site['门面正中']
        c,s=site['往右']
        assert y==site['一楼地板海拔']
        assert [f['地板高'] for f in wing['里面']]==[0,3.2]
        # Local +u is right, +v into the school. Godot uses -v for local z.
        angle=atan2(s*a-c*b,c*a+s*b)
        ca,sa=cos(angle),sin(angle)
        dx=(x-ox)*a+(z-oz)*b
        dz=-(x-ox)*b+(z-oz)*a
        shift=np.array([dx,0,dz])
        R=np.array([[ca,0,-sa],[0,1,0],[sa,0,ca]])
        h=lp.normalize(wing,'coast')
        part=ib.Home(h,'coast')
        for j,f in enumerate(h['里面']):
            rooms+=len(f['房间'])
            openings+=len(f['门'])
            f['房间']=[]
            lp.emit(part,f,j)
        for q in h['外面的东西']+h['里面的东西']:
            if q['东西']!='多边形块':continue
            p=sh.Polygon(q['点'][0])
            part.z=0
            part.slab(p,q['底']+q['高'],q['高'],*lp.timber(q['料']))
            if q['底']==2.4:
                # The matching upper corridor uses the top of the surveyed
                # lintel; support the same gap in the ground floor too.
                part.slab(p,0,.14,*lp.PAVING[h['里面'][0]['地面']])
        for u,v,_,door,style in entry.doors(h):
            if door['面']=='S':
                gates.append([key,x+u*c+v*s,y,z+u*s-v*c,c,s,door['宽'],door['高'],style])
        for q in part.doors:
            q[:3]=(R@q[:3]+shift).tolist()
            q[3]-=angle/(pi/2)
            plan.doors.append(q)
        for q in part.collider:
            if len(q)==2:
                kind,i=q
                plan.collider.append([kind,i+len(plan.mesh[kind])//80])
            else:
                def move(u,v):
                    return ca*u+sa*v+dx,-sa*u+ca*v-dz
                plan.collider.append([*move(*q[:2]),*move(*q[2:4]),q[4]])
        for i,chunk in enumerate(part.mesh):
            data=np.frombuffer(chunk,'<f4').reshape(-1,20)
            m=data[:,:12].reshape(-1,3,4)
            m[:]=R@m
            m[:,:,3]+=shift
            plan.mesh[i].extend(data.tobytes())
        pieces.append(affine_transform(lp.footprint(h['体量'][0]),[ca,sa,-sa,ca,dx,-dz]))
    assert len(gates)==4 and len(plan.doors)==28
    assert all(p.intersection(q).area<.01 for i,p in enumerate(pieces) for q in pieces[:i])
    plan.h={'里面':[]}
    payload,_=plan.export()
    flights,n,issues=steps.inspect(payload)
    assert flights==2 and n==36 and not issues,(flights,n,issues)
    poly=sh.union_all(pieces)
    u,v,r,t=poly.bounds
    rec=[key,ox,y,oz,a,b,t-v,r-u,0,0,len(payload),2,rooms,openings,n,*poly.bounds]
    return rec,gates,zlib.compress(payload,4)
