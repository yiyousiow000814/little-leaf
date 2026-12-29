"""Compile South Cape room and furniture streams. Run after cape_furnish.py.
python tools/country/cape_rooms.py <#740 codex directory>
"""
import csv
import json
import math
from pathlib import Path
import struct
import sys
import zlib
from collections import Counter

import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/town'))
from interior_bake import Home, COPPER, PLASTER, TILE, PAPER, WOOD, OUT
import furnish
import large_plan
from cape import Topo, rows, anchor

DOC=ROOT/'docs/design/godot3d/homes/cape-rooms'
AREA='cape'
STORE=furnish.TARGET


def data(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode('utf8')


def add_record(blob,source):
    packed=zlib.compress(source,5)
    span=[len(blob),len(packed),len(source)]
    blob.extend(packed)
    return span


def stories(home):
    """Re-used sheds have their own floor levels, but keep the prototype story."""
    h=home.h
    key=h['编号']
    b=home.box
    rod=home.rod
    home.z=0
    if key==2021:
        # Empty bamboo perch on the windward side; polish on the stair rail.
        rod((-2.7,14.86,5.18),(1.84,14.86,5.18),.033,'ceac7b')
        for u in [-2.6,1.73]:
            rod((u,14.86,5.18),(u,14.86,6.18),.009,'a08663')
        rod((-2.014,16.29,1.36),(-2.014,17.47,2.205),.035,'b1824f',COPPER)
    elif key==2166:
        # The four wood samples attach to moving door leaves in rooms.gd.
        for i in range(4):
            x=-8.38+i*2.5
            b(x,5.4,.011,.125,.076,.006,'634735',PLASTER,kind=1)
            for j in range(4):
                b(x+.032*(j-1.5),5.46-.005*(j-1.5)**2,.011,.021,.028,.006,'694933',kind=1)
    elif key==2299:
        # Ferry office clock above the sheltered ticket window. No lettering.
        for y,r,tone in [(.467,.255,'6f503c'),(.486,.225,'e8dcaf')]:
            rod((3.6,y,2.33),(3.6,y+.022,2.33),r,tone)
        for j in range(12):
            angle=math.pi*j/6
            rod((3.6+.179*math.sin(angle),.51,2.33+.179*math.cos(angle)),
                (3.6+.201*math.sin(angle),.51,2.33+.201*math.cos(angle)),.006,'554539')
        for dx,dz in [(-.105,.061),(.042,-.162)]:
            rod((3.6,.517,2.33),(3.6+dx,.517,2.33+dz),.011,'374242')
        for v in [1.04,2.43]:
            for z in [.255,.34]:
                rod((-3.967,v,z),(-3.941,v,z),.018,'c29756',COPPER)
    elif key==2308:
        # Leave the drop opening clear. Fold up the hinged cover and hang an old net.
        b(-.68,5.68,3.76,1.76,.04,1.12,'a0794c')
        for x in [-1.41,-.29]:
            rod((x-.091,5.68,3.23),(x+.091,5.68,3.23),.033,'705134',COPPER)
        for k in range(12):
            u=1.47+k*.127
            for m in range(9):
                x=u+.052*(m%2)
                z=2.29-m*.132-.054*math.sin(k*.44)
                for off in [-1,1]:
                    rod((x,11.49,z),(x+off*.066,11.49,z-.132),.005,'516451')
    elif key==2467:
        # Two rack shelves, each with ten differently painted family pails.
        for v in [2.57,4.64]:
            b(2.55,v,1.04,.095,.088,2.08,'945839')
        for j in range(4):
            z=.18+.456*j
            b(2.49,3.61,z,.399,2.18,.055,'a47349')
            for i in range(5):
                y=2.79+.41*i
                c=['be7950','73896e','657ea1','a64b3f','b9a068'][(i+2*j)%5]
                b(2.48,y,z+.161,.316,.316,.272,'b38958',kind=1)
                b(2.48,y,z+.301,.323,.323,.011,'685841',kind=1)
                b(2.48,y,z+.308,.284,.284,.007,'664533',kind=1)
                b(2.321,y,z+.162,.031,.133,.066+.01*j,c,kind=3)
                rod((2.32,y-.05,z+.166),(2.32,y-.102,z+.138),.013,c)
                rod((2.32,y-.05,z+.166),(2.32,y-.102,z+.195),.013,c)
                b(2.305,y+.03,z+.17,.009,.012,.012,'423a38',kind=3)
    elif key==12183:
        b(1.018,4.866,.064,.209,.209,.112,'88adb7',kind=3)
        b(1.018,4.866,.108,.186,.186,.015,'eee2ca',kind=1)
        for i in range(7):
            y=3.01+i*.228
            rod((2.99,y,1.66),(2.89,y,1.66),.011,'7c624b')
            rod((2.93,y,1.57),(2.887,y,1.57),.089,['729ba5','e0b85c','bf7454'][i%3],PLASTER)
            rod((2.885,y,1.57),(2.879,y,1.57),.071,'efe0c1',PLASTER)
    elif key==12186:
        # Unlettered ledger, stitched spine and a beach pebble.
        b(-1.97,.567,1.43,.47,.089,.29,'795336')
        for i in range(5):
            b(-1.97,.628+i*.003,1.431,.411,.004,.249,'f3e4cb',PAPER)
        b(-1.97,.653,1.437,.01,.008,.248,'ae9972')
        for j in [-1,1]:b(-1.97+.167*j,.657,1.54,.018,.018,.018,'ae7736',kind=3)
        b(1.85,1.37,1.185,.121,.109,.068,'857c73',PLASTER,kind=3)
    elif h['名字']=='放单车的小棚':
        b(-1.014,1.48,1.44,.18,.17,.232,'687e87',COPPER,kind=1)
        rod((-1.014,1.48,1.55),(-.953,1.49,1.69),.012,'977138',COPPER)
    elif h['名字']=='工具棚':
        b(.582,.197,1.03,.39,.026,.082,'ab8055')
        rod((.571,.196,1.03),(.986,.193,1.03),.021,'855535')
    else:
        assert '花盆' in h['名字']
        b(0,2.329,1.48,.722,.152,.044,'9f6840')
        for i in range(4):
            x=-.25+.16*i
            b(x,2.327,1.59,.142,.037,.181,'cbad7b',PAPER,ang=.025*i)
            b(x,2.297,1.59,.077,.016,.07,['ba6558','6e8854','d7c761','9285bb'][i],kind=3)

def cook(home,layout):
    # Shared coastal stove mesh has its outlet 82.5 mm behind the local origin.
    # Join its crown to the masonry chimney in the loft, above the visible ceiling.
    top=home.h['里面'][0]['净高']
    chimney=home.h['外观']['烟囱'][0]
    hub=(chimney['u'],chimney['v'],top+.252)
    flues=0
    for item in layout:
        if not item[0].startswith('小铁炉'):continue
        x,z,y,a=item[1:5]
        x-=.0825*math.sin(a)
        y=.0825*math.cos(a)-y
        home.rod((x,y,top-.035),(x,y,top+.108),.056,'51453f',COPPER)
        home.rod((x,y,top+.108),hub,.056,'51453f',COPPER)
        flues+=1
    if flues:home.rod(hub,(*hub[:2],chimney['顶']-.32),.073,'544d46',COPPER)
    return flues


class Cape(Home):
    def slab(self,polygon,z,thick,c,style=WOOD,alt=None,solid=True):
        # A slanted triangular basis would skew the checkered floors. Keep UVs
        # and the grain aligned across both sides of the long loft opening.
        import shapely as sh
        for piece in sh.get_parts(polygon):
            if piece.area<1.e-6:continue
            if not piece.equals(piece.envelope):
                coords=sh.get_coordinates(piece)
                edges=np.diff(coords,axis=0)
                axis=(abs(edges)<1.e-7).any(axis=1)
                horizontal=piece.interiors or axis.all()
                if not horizontal:
                    super().slab(piece,z,thick,c,style,alt,solid)
                    continue
                x,y,X,Y=piece.bounds
                stops=np.unique(coords[:,1])
                strips=[f for a,b in zip(stops,stops[1:])
                        for f in sh.get_parts(piece.intersection(sh.box(x,a,X,b))) if f.area>1.e-6]
            else:strips=[piece]
            for f in strips:
                if f.equals(f.envelope):self.board(f.bounds,z-thick,thick,c,style,alt,solid=solid)
                else:super().slab(f,z,thick,c,style,alt,solid)

    def guard(self,line):
        if self.h['编号']!=2308 or len(line)!=2:
            return super().guard(line)
        # The repair loft specifies 1 m handrails with posts every half metre.
        p,q=line
        for z in (.51,1.):
            self.rod((*p,z),(*q,z),.028,'8a6a4b')
        self.collider.append([*p,*q,self.z])
        n=math.ceil(math.dist(p,q)/.5)
        for i in range(n):
            at=[a+(b-a)*i/n for a,b in zip(p,q)]
            self.rod((*at,0),(*at,1),.024,'8a6a4b')

    def flat(self,r,f):
        # Add the 71 local household stories before the room slabs are emitted.
        # Adjacent volumes in this survey share a threshold, not a second door leaf.
        super().flat(r,f)
        for door in r['内门']:
            if door['种']!='门':continue
            m,v=door['中'],door['在']
            x,y=(m,v) if door['向']=='u' else (v,m)
            if not any(abs(x-g[0])<.022 and abs(y+g[2])<.022 for g in self.doors):
                self.doors.append([x,0,-y,int(door['向']=='v'),door['宽'],door['高'],0])


def test_entry(topo,h):
    """Sweep the 58-centimetre doorway, then check the indoor surface for bare land."""
    import shapely as sh
    floor=h['里面'][0]
    door=next(d for d in h['外观']['门'] if d['面']=='S')
    front=door['中']
    z=h['位置']['一楼地板海拔']
    p=h['位置']
    u,v=np.meshgrid(np.linspace(front-.29,front+.29,13),np.linspace(.09,.78,13))
    def probe(u,v):
        x,y=p['门面正中']
        r,s=p['往右']
        return topo.ground(x+r*u+s*v,y+s*u-r*v)-z
    peak=probe(u,v).max()
    assert door['宽']>=.58 and door['高']>=1.82,(h['编号'],door)
    blocked=[]
    sweep=sh.box(front-.29,.01,front+.29,.76)
    for room in floor['房间']:
        for q in room['家具']:
            if q.get('范围') and sh.box(*q['范围']).intersects(sweep):blocked.append(q['型号'])
    high=-1e3
    for r in floor['房间']:
        a,b,c,d=r['范围']
        u,v=np.mgrid[a+.005:c:.12,b+.005:d:.12]
        high=max(high,probe(u,v).max())
    return [h['编号'],front,door['宽'],door['高'],round(float(peak),4),round(float(high),4),' '.join(blocked)]


def publish(path,payload):
    if path.exists() and path.read_bytes()==payload:return
    partial=path.with_suffix(path.suffix+".new")
    partial.write_bytes(payload)
    partial.replace(path)


def compile_rooms(base,preview=False):
    if not preview:import cape_marks
    topo=Topo(base)
    record=json.loads((ROOT/'game/terrain/cape/index.json').read_bytes())
    cat=json.loads((STORE/'catalog.json').read_bytes())
    entries=[]
    index={}
    room_bank=bytearray()
    furniture_bank=bytearray()
    refs=Counter()
    audit=[]
    checks=[]
    for kind,h in rows(topo):
        key=str(h['编号'])
        ref=anchor(kind,h)
        assert np.allclose(record['anchors'][key][:6],ref[:6],atol=1.e-5,rtol=0),key
        if kind=='large':h=large_plan.normalize(h,AREA)
        checks.append(test_entry(topo,h))
        house=Cape(h,AREA)
        inside,curtains=furnish.items(h)
        outside=[furnish.placement(p,p.get('底',0),3.2) for p in h.get('外面的东西',[]) if p['东西']=='家具']
        if kind=='large':
            stories(house)
            marks=len(h['痕迹'])
            pipes=0
        else:
            marks=cape_marks.add(house) if not preview else 0
            if not preview:assert marks==len(h['痕迹']),key
            house.z=0.
            pipes=cook(house,inside)
        payload,metrics=house.export()
        pos=h['位置']
        x,y=pos['门面正中']
        z=pos['一楼地板海拔']
        extents=[(-h['宽']/2,0,h['宽']/2,h['深'])]
        extents.extend(r['范围'] for f in h['里面'] for r in f['房间'])
        bb=[fn(e[i] for e in extents) for i,fn in enumerate((min,min,max,max))]
        assert len(inside)==sum(len(r.get('家具',[])) for f in h['里面'] for r in f['房间'])
        span=add_record(room_bank,payload)
        entries.append([key,x,z,y,*pos['往右'],h['深'],h['宽'],*span,*metrics,*bb])
        index[key]=add_record(furniture_bank,data([inside,curtains]))
        if outside:index[key+'_yard']=add_record(furniture_bank,data([outside,[]]))
        refs.update(p[0] for p in inside+outside)
        audit.append([key,h['名字'] or '住家',x,y,z,*metrics,len(house.doors),len(inside),len(outside),len(curtains),pipes,marks])
    assert len(entries)==len(set(q[0] for q in entries))==92
    assert len(refs)==264 and not refs.keys()-cat.keys(),refs.keys()-cat.keys()
    head=data(entries)
    publish(OUT/'cape.bin',struct.pack('<I',len(head))+head+room_bank)
    publish(STORE/'cape.bin',furniture_bank)
    publish(STORE/'cape.json',data(index))
    regions=json.loads((STORE/'regions.json').read_bytes())
    regions[AREA]=sorted({slot for name in refs for slot in cat[name][6]})
    publish(STORE/'regions.json',data(regions))
    DOC.mkdir(parents=True,exist_ok=True)
    with (DOC/'rooms.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('编号 名称 门面X 门面Y 一层标高 层数 房间 门洞 踏步 内门扇 室内家具 户外家具 窗帘 烟管 痕迹'.split())
        writer.writerows(audit)
    with (DOC/'entrance.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('编号 门心u 净宽 净高 门口地形相对一楼最高值 室内地形相对一楼最高值 门口相交家具'.split())
        writer.writerows(checks)
    print('entrance issues',[c for c in checks if max(c[4:6])>=0 or c[6]])
    print(len(entries),'IDs',len(refs),'models',np.sum([q[5:] for q in audit],axis=0))


if __name__=='__main__':
    compile_rooms(sys.argv[1], '--preview' in sys.argv)
