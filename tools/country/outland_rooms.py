"""Build #740's dispersed interiors and local props after outland_furnish.py.

python tools/country/outland_rooms.py DESIGN
"""
import csv
import json
from pathlib import Path
import struct
import sys
import zlib
from collections import Counter

import numpy as np
import shapely as sh

from cape_rooms import (Cape, Contacts, STORE, OUT, ROOT, add_record,
                        data, furnish, large_plan, publish)
from interior_bake import DIRT, WOOD

DOC=ROOT/'docs/design/godot3d/homes/outland'
AREA='outland'


def source(base):
    plans={}
    for folder,n in [('散屋',543),('三间小车坊',3)]:
        directory=base/'城外/房子'/folder
        records=json.loads((directory/'大房子.json').read_bytes())
        if folder=='散屋':
            records=[h for h in records if h['编号']!=13330]
        assert len(records)==n
        for h in records:
            key=h['编号']
            assert key not in plans and h['地图编号']==[key]
            p=h['位置']
            a,b=p['往右']
            assert p['往屋里']==[b,-a] and abs(a*a+b*b-1)<.0002
            plans[key]=h
    assert len(plans)==546 and plans[13330]['名字']=='沙舟车坊'
    return plans


def adapt(raw):
    h=large_plan.normalize(raw,AREA)
    if h['编号']==13108:
        # The auxiliary bedroom's original south window lies in the passage.
        # Move its reveal with the frame and repair the 7cm strip beside the
        # doorway, including both wall bands and the decorative sill.
        ground=h['里面'][0]
        for window in [*ground['窗'],*h['外观']['窗']]:
            if window['面']=='S' and window['在']==8.45 and window['中']==-1.38:
                window['中']=-.2
        for band in ground['墙']:
            if not (band['底']>=1. and band['顶']<=2.05):continue
            part=next(q for q in band['块'] if q['体量']==2)
            wall=large_plan.polygon(part['形']) | sh.box(-1.79,8.5,-.97,8.75)
            wall-=sh.box(-.6,8.4,.2,8.8)
            part['形']=[[list(p.exterior.coords)]+[list(r.coords) for r in p.interiors]
                        for p in sh.get_parts(wall) if p.area>1.e-7]
    for floor in h['里面']:
        for post in floor.get('柱',[]):
            if post['料']=='stone':
                post['料']='#cfc3a8'
        # Several households have two bedrooms of the same name.
        # Preserve the measured transforms but use the containing room for
        # ceiling/door registration and future local prop placement.
        for room in floor['房间']:
            same=[r for r in floor['房间'] if r['名']==room['名']]
            if len(same)==1 or room is not same[0]:continue
            for item in list(room['家具']):
                m=sh.box(*item['范围']).centroid
                which=min(same,key=lambda r:sh.box(*r['范围']).distance(m))
                if which is not room:
                    room['家具'].remove(item)
                    which['家具'].append(item)
    return h


def connect_annex(home):
    """A single gate spans both facing skins. Carry it through the wing."""
    h=home.h
    face={13108:'N',13247:'E',13433:'E'}.get(h['编号'])
    if face is None:return
    floor=h['里面'][0]
    door=next(d for d in floor['门'] if d.get('面')==face)
    north=face=='N'
    side=1 if north else 0
    near=h['体量'][0]['范围'][2+side]
    far=h['体量'][1]['范围'][side]
    assert 0<far-near<=.501
    x,w=door['中'],door['宽']
    def rectangle(a,b,l,r):
        return (a,l,b,r) if north else (l,a,r,b)
    cut=sh.box(*rectangle(x-w/2,x+w/2,near-.36,far+.36))
    for band in floor['墙']:
        if band['底']>=door['高']:continue
        assert band['顶']<=door['高']
        for part in band['块']:
            region=large_plan.polygon(part['形'])-cut
            part['形']=[[list(p.exterior.coords)]+[list(r.coords) for r in p.interiors]
                        for p in sh.get_parts(region) if p.area>1.e-7]
            assert large_plan.polygon(part['形']).intersection(cut).area<1.e-6
    home.board(rectangle(x-w/2,x+w/2,near,far),-.125,.129,'b78654',solid=True)


def join_flights(h):
    """Resolve contradictory landings locally, preserving all map coordinates."""
    floors=h['里面']
    changes=[]
    if h['编号']==13114:
        # Ground flight ended under guest room 2. Reuse the guest-floor opening
        # right over unused washroom space. Keep sink, WC and entrance intact.
        lower,upper=floors
        old=lower['楼梯'][0]
        new=upper['楼梯'][0]
        changes.append((1,old['范围'],new['范围'],old['口子'],new['口子']))
        lower['楼梯']=[dict(old,范围=new['范围'])]
        for r in lower['房间']:
            if r['名']=='楼梯':r['范围']=new['范围']
            if r['名']=='厕所':r['范围']=[.8,14.7,4.75,16.25]
        # Retain the two outside windows. Keep the new lintel over the
        # stair mouth and use open recesses off the corridor at both ends.
        for band in lower['墙']:
            for part in band['块']:
                if part['体量']!=1:continue
                wall=large_plan.polygon(part['形'])
                if band['底']<2.3:
                    wall-=sh.box(.64,16.41,.9,21.74)
                wall|=sh.box(.65,16.25,4.755,16.4)
                part['形']=[[list(p.exterior.coords)]+[list(r.coords) for r in p.interiors]
                            for p in sh.get_parts(wall) if p.area>1e-6]
    if h['里面的东西'] and len(floors)>1:
        # A centrifugal shift or a switched side of the spiral can leave a
        # solid slab above the top step. Use the lantern-room opening on all
        # levels, after checking room rings, the lantern and authored furniture.
        top=floors[-1]['楼梯'][0]
        slot=sh.box(*top['范围'])
        for i,f in enumerate(floors,1):
            stair=f['楼梯'][0]
            usable=sh.union_all([large_plan.polygon(r['形状']) for r in f['房间']])
            assert usable.covers(slot)
            assert not any(slot.intersection(sh.box(*q['范围'])).area>1.e-5 for q in f['家具'])
            if stair['范围']!=top['范围'] or stair['口子']!=top['口子']:
                changes.append((i,stair['范围'],top['范围'],stair['口子'],top['口子']))
                f['楼梯']=[dict(stair,范围=top['范围'],口子=top['口子'])]
    for i,(p,q) in enumerate(zip(floors,floors[1:])):
        step,=p['楼梯']
        end,=q['楼梯']
        assert step['范围']==end['范围'] and step['口子']==end['口子']
        dz=round(q['地板高']-p['地板高'],5)
        assert abs(step['升高']-dz)<.011
        p['楼梯']=[dict(step,升高=dz)]
    return changes


class Interior(Cape):
    def slab(self,polygon,z,thick,c,style=WOOD,alt=None,solid=True):
        # Keep the floor finish clear of the plinth, move collider with it.
        if z==0 and thick==.14:
            z=.004
        super().slab(polygon,z,thick,c,style,alt,solid)


class Hinges(list):
    """Try both swing directions on each jamb, keeping the opening fixed."""
    def __init__(self,key,volumes):
        super().__init__()
        self.key=key
        self.volumes=volumes
        self.flipped=[]
        self.edges=[]

    def append(self,leaf):
        x,z,y,axis,w,high,_=leaf
        if w>1.4:
            # Workshops use a pair of half-width leaves on the outer jambs.
            left=[x-w/4 if axis==0 else x,z,y+w/4 if axis else y,axis,w/2,high,0]
            right=[x+w/4 if axis==0 else x,z,y-w/4 if axis else y,axis,w/2,high,0]
            self._fit(left,(0,2))
            self._fit(right,(1,3))
        else:self._fit(leaf,range(4))

    def _fit(self,leaf,modes):
        x,z,y,axis,w,high,_=leaf
        close=self.volumes[(self.volumes[:,2]<z+high)&(self.volumes[:,5]>z+.01)]
        pt=np.array([x,-y])
        u=np.array([1,0] if axis==0 else [0,1])
        v=np.array([-u[1],u[0]])
        obstacles=[sh.box(*q[:2],*q[3:5]) for q in close
                   if np.max(np.maximum(q[:2]-pt,pt-q[3:5]))<w*1.6]
        def sweep(mode):
            side=1 if mode%2==0 else -1
            pivot=pt-u*side*(w*.5-.006)
            t=np.linspace(0,np.pi*.486,36)[:,None]
            edge=pivot+side*(w-.012)*(u*np.cos(t)+v*np.sin(t)*(1 if mode<2 else -1))
            area=sh.Polygon(np.vstack((pivot,edge))).buffer(.034,quad_segs=3)
            return sum(area.intersection(p).area for p in obstacles)
        best=min((sweep(i),i) for i in modes) if obstacles else (0.,modes[0])
        area,mode=best
        if mode:self.flipped.append(len(self))
        if area>.001:self.edges.append((self.key,len(self),round(area,5)))
        leaf[3]+=2*(mode%2)
        leaf[6]=int(mode>=2)
        super().append(leaf)


def register(h,inside,ct):
    boxes=[]
    source=[(room,q) for level in h['里面'] for room in level['房间'] for q in room['家具']]
    for place,(room,item) in zip(inside,source,strict=True):
        key,x,z,v,angle,*extra=place
        ax,ay=extra[:2] or (1.,1.)
        u,e,w=ct.vertices(key).T
        # Keep wall-mounted and suspended models at their authored elevation.
        # A negative wheel radius in the 炉边 mock would sink into the floor.
        dz=.004
        if abs(e.min())<.025 or key.startswith('炉边墩子'):
            dz-=float(e.min())
        place[2]=round(z+dz,6)
        cs,sn=np.cos(angle),np.sin(angle)
        xz=np.column_stack((x+u*ax*cs+w*ay*sn,-v+u*ax*sn-w*ay*cs,e+place[2]))
        lo,hi=xz[:,:2].min(0),xz[:,:2].max(0)
        wall=np.asarray(room['范围'])
        if ((wall[:2]-lo)>.001).any() or ((hi-wall[2:])>.001).any():
            # Preserve item centres and the survey's front/back convention.
            # Imported variants can include a chair, rails, or a hearth apron
            # overhanging their reserved rectangle. Fit only protruding axes.
            at=np.array([x,-v])
            limits=np.maximum(0,np.minimum((at-wall[:2])/np.maximum(at-lo,.0001),
                                           (wall[2:]-at)/np.maximum(hi-at,.0001)))
            limits=np.minimum(1.,limits)
            # Some GLBs (notably firewood and mantelpieces) have an
            # off-centre pivot. Register their visible centre first so the
            # asymmetric lip doesn't force the whole prop to half its width.
            delta=np.where(limits<.8,at-(hi+lo)*.5,0.)
            lo+=delta
            hi+=delta
            limits=np.maximum(0,np.minimum((at-wall[:2])/np.maximum(at-lo,.0001),
                                           (wall[2:]-at)/np.maximum(hi-at,.0001)))
            limits=np.minimum(1.,limits)
            assert min(limits)>.45,(h['编号'],key,limits)
            # A chair can project 32cm beyond the dimensions listed for a
            # table. Where free space permits, tuck the whole set toward
            # the free side instead of compressing the chairs against it.
            offset=np.zeros(2)
            if key.startswith(('饭桌_','小饭桌_','写字桌_','矮桌和坐垫_','地毯桌椅_')):
                neighbours=[sh.box(*other['范围']) for other in room['家具'] if other is not item]
                for f in h['里面']:
                    if not any(r is room for r in f['房间']):continue
                    for door in f['门']:
                        x0,y0=door['中'],door['在']
                        if door['向']!='u':x0,y0=y0,x0
                        neighbours.append(sh.Point(x0,y0).buffer(.5*door['宽']+.41))
                    neighbours.extend(sh.box(*st['范围']) for st in f.get('楼梯',[]))
                for factor in (1.,.96,.92,.88,.84,.8,.76,.72):
                    proposed=np.maximum(factor,limits)
                    left=at+(lo-at)*proposed
                    right=at+(hi-at)*proposed
                    shift=np.maximum(0,wall[:2]-left)-np.maximum(0,right-wall[2:])
                    if np.any(left+shift<wall[:2]-.0001) or np.any(right+shift>wall[2:]+.0001):continue
                    moved=sh.box(*(left+shift),*(right+shift))
                    if any(moved.intersection(a).area>.0001 for a in neighbours):continue
                    offset=shift
                    limits=proposed
                    break
            scale=limits if abs(cs)>.5 else limits[::-1]
            ax*=scale[0]
            ay*=scale[1]
            place[5:]=[round(float(ax),7),round(float(ay),7),*(extra[2:] or [0,0])]
            place[1]=round(float(x+delta[0]*limits[0]+offset[0]),6)
            place[3]=round(float(v-delta[1]*limits[1]-offset[1]),6)
            xz[:,:2]=at+(xz[:,:2]-at+delta)*limits+offset
        boxes.append([*xz.min(0),*xz.max(0)])
    return np.asarray(boxes).reshape(-1,6)


def verify(payload):
    header=struct.unpack_from('<I',payload)[0]
    counts,colliders,lights,doors=json.loads(payload[4:4+header])
    raw=payload[4+header:]
    assert len(raw)==sum(counts)*80 and np.isfinite(np.frombuffer(raw,'<f4')).all()
    for row in colliders:
        assert len(row)==5 or 0<=row[1]<counts[row[0]]
    return len(doors),len(lights),len(colliders)


def compile_rooms(base, marks_only=False):
    plans=source(base)
    large_plan.PAVING.update(earth=('a98f68',DIRT),pale=('d2ae7c',WOOD))
    cat=json.loads((STORE/'catalog.json').read_bytes())
    ct=Contacts(cat)
    import outland_marks
    audit=[]
    marks=[]
    changes=[]
    index={}
    entries=[]
    rooms=bytearray()
    props=bytearray()
    refs=Counter()
    registration=[]
    for raw in plans.values():
        h=adapt(raw)
        key=str(h['编号'])
        for level,old,new,a,b in join_flights(h):
            changes.append([key,h['名字'],*h['位置']['门面正中'],level,*old,a,*new,b])
        inside,curtains=furnish.items(h)
        yard=[furnish.placement(q,q['底'],3.2) for q in h['外面的东西'] if q['东西']=='家具']
        for p in yard:
            if p[0].startswith('炉边墩子'):
                p[2]=round(p[2]-float(ct.vertices(p[0])[:,1].min()),6)
        before=[p[:] for p in inside]
        volumes=register(h,inside,ct)
        for p,q in zip(before,inside):
            if p[5:7]!=q[5:7] or p[1]!=q[1] or p[3]!=q[3]:
                registration.append([key,p[0],p[1],-p[3],q[1],-q[3],*q[5:7]])
        assert len(inside)==sum(len(f['家具']) for f in h['里面'])
        home=Interior(h,AREA)
        home.doors=Hinges(h['编号'],volumes)
        home.mark_obstacles=volumes
        home.mark_layout=inside
        placed=outland_marks.add(home,marks)
        assert not home.collider
        home.z=0
        connect_annex(home)
        payload,metrics=home.export()
        totals=verify(payload)
        assert not home.doors.edges,home.doors.edges
        pos=h['位置']
        x,y=pos['门面正中']
        z=pos['一楼地板海拔']
        extents=[q['范围'] for q in h['体量']]
        bb=[fn(e[i] for e in extents) for i,fn in enumerate((min,min,max,max))]
        height=max(f['层高']+f['地板高'] for f in h['里面'])
        span=add_record(rooms,payload)
        entries.append([key,x,z,y,*pos['往右'],h['深'],h['宽'],*span,*metrics,*bb,height])
        index[key]=add_record(props,data([inside,curtains]))
        if yard:index[key+'_yard']=add_record(props,data([yard,[]]))
        refs.update(p[0] for p in inside+yard)
        audit.append([key,h['名字'],x,y,z,*metrics,*totals,len(inside),len(yard),
                      len(home.doors.flipped),sum('形状' in r for f in h['里面'] for r in f['房间']),placed])
    assert not refs.keys()-cat.keys()
    assert len(marks)==sum(len(h["痕迹"]) for h in plans.values())
    head=data(entries)
    for key,_,_,_,_,_,_,_,i,size,n,*_ in entries:
        assert len(zlib.decompress(rooms[i:i+size]))==n
    for key,(i,size,n) in index.items():
        raw=zlib.decompress(props[i:i+size])
        assert len(raw)==n and all(v[0] in cat for v in json.loads(raw)[0])
    if marks_only:
        # Never replace a shared furniture registry during a trace-only bake.
        assert (STORE/'outland.bin').read_bytes()==props
        assert json.loads((STORE/'outland.json').read_bytes())==json.loads(data(index))
    else:
        publish(STORE/'outland.bin',props)
        publish(STORE/'outland.json',data(index))
        regions=json.loads((STORE/'regions.json').read_bytes())
        regions[AREA]=sorted({s for name in refs for s in cat[name][6]})
        publish(STORE/'regions.json',data(regions))
    publish(OUT/'outland.bin',struct.pack('<I',len(head))+head+rooms)
    DOC.mkdir(parents=True,exist_ok=True)
    with (DOC/'rooms.csv').open('w',newline='',encoding='utf-8-sig') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('编号 名称 门面X 门面Y 地板海拔 层数 房间 门洞 踏步 内门扇 灯 碰撞件 家具 院内摆件 换向门扇 非矩形 痕迹'.split())
        out.writerows(audit)
    with (DOC/'marks.csv').open('w',newline='',encoding='utf-8-sig') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('编号 序号 设计原文 状态 实现部分 实例数 位置 u v z'.split())
        out.writerows(marks)
    with (DOC/'stairs.csv').open('w',newline='',encoding='utf-8-sig') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('编号 名称 地图X 地图Y 层 旧U1 旧V1 旧U2 旧V2 旧朝向 新U1 新V1 新U2 新V2 新朝向'.split())
        out.writerows(changes)
    with (DOC/'fit.csv').open('w',newline='',encoding='utf-8-sig') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('编号 型号 旧轴U 旧轴V 新轴U 新轴V 横向倍率 纵向倍率'.split())
        out.writerows(registration)
    print(len(entries),'ids',len(refs),'models',len(index)-len(entries),'yards',len(rooms),len(props),'bytes')
    print(np.sum([row[5:] for row in audit],axis=0))


if __name__=='__main__':
    compile_rooms(Path(sys.argv[1]),'--marks-only' in sys.argv[2:])
