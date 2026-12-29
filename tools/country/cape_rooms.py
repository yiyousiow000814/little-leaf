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
from interior_bake import Home, WET, COPPER, PLASTER, TILE, PAPER, WOOD, OUT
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


def switchback(home):
    """Two nine-rise flights. The landing and the upper deck are the last treads."""
    floor,upper=home.h['里面']
    q,=floor.pop('楼梯')
    cut,=upper.pop('楼梯')
    assert q['范围']==cut['范围'] and q['式']=='回转' and q['口子']=='S'
    upper.setdefault('地板开口',[]).append(q['范围'])
    a,b,c,d=q['范围']
    w,step=q['每段宽'],q['每级深']
    n=q['级数']//2
    top=q['升高']
    assert n*2==q['级数'] and top==upper['地板高']
    dz=top/(2*n)
    far=b+(n-1)*step
    assert d-far>1
    box,rod=home.box,home.rod
    cap='b98b56' if home.h['编号']==2308 else 'b1824f'
    frame='805739'
    home.board((a,far,c,d),top/2-.235,.235,'ad7951',solid=True)
    home.board((a,far-.012,c-w,far+.035),top/2-.031,.032,cap)
    for side,(x,post) in enumerate(((a+w/2,a+w-.046),(c-w/2,c-w+.046))):
        points=[]
        for j in range(n-1):
            y=b+step*(j+.5)
            z=(2*n-j-1 if side else j+1)*dz
            depth=min(z,.275)
            box(x,y,z-depth*.5,w,step,depth,'a8774c',solid=True)
            nose=y+(.5 if side else -.5)*step
            box(x,nose,z-.018,w,.032,.035,cap)
            for px in [x-w/2+.055,x+w/2-.055]:
                box(px,nose,z+.001,.011,.011,.003,'54463c',COPPER,kind=1)
            end=j in (0,n-2)
            thick=.068 if end else .034
            box(post,y,z+.477,thick,thick,.954,frame)
            if end:
                box(post,y,z+.883,.082,.082,.032,cap,COPPER)
            points.append((post,y,z+.95))
            if side or j:
                box(post,y,z-.187,.047,step,.389,frame,solid=True)
        for offset in [0,.51]:
            rod((*points[0][:2],points[0][2]-offset),
                (*points[-1][:2],points[-1][2]-offset),
                .036 if not offset else .017,cap if not offset else frame)
        for edge in (x-w/2+.029,x+w/2-.029):
            rod((edge,points[0][1],points[0][2]-1.11),
                (edge,points[-1][1],points[-1][2]-1.11),.052,frame)
        # A continuous invisible guard between posts prevents stepping into the well.
        for p,r in zip(points,points[1:]):
            home.collider.append([post,p[1],post,r[1],min(p[2],r[2])-.95])
    for x in (a+.045,c-.045):
        box(x,d-.09,top*.25-.1175,.09,.145,top*.5-.235,frame)
    box((a+c)*.5,far+.055,top*.5-.25,c-a,.11,.06,frame)
    home.z=top
    home.guard([(a+.035,b-.044),(c-w+.042,b-.044)])
    box(c-w+.042,b-.044,.502,.082,.082,1.004,frame)
    rod((c-w+.042,b-.044,1.),(c-w+.046,b+step*.5,.95-dz),.036,cap)
    home.z=0
    home.totals['steps']+=2*n


def stories(home):
    """Re-used sheds have their own floor levels, but keep the prototype story."""
    h=home.h
    key=h['编号']
    b=home.box
    rod=home.rod
    home.z=0
    if h['里面'][0].get('楼梯'):switchback(home)
    if key==2021:
        # Empty bamboo perch on the windward side; polish on the stair rail.
        rod((-2.7,14.86,5.18),(1.84,14.86,5.18),.033,'ceac7b')
        for u in [-2.6,1.73]:
            rod((u,14.86,5.18),(u,14.86,6.18),.009,'a08663')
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


class Hinges(list):
    """Retain the surveyed opening. If a door would hit a cupboard or bed,
    try the opposite jamb, opening into the adjacent room."""
    def __init__(self,key,boxes):
        super().__init__()
        self.key=key
        self.boxes=boxes
        self.flipped=[]

    def append(self,leaf):
        import shapely as sh
        x,z,y,axis,w,high,_=leaf
        index=len(self)
        super().append(leaf)
        if self.key==12183 and index==0:return  # sliding curtain
        obstacles=self.boxes[(self.boxes[:,2]<z+high)&(self.boxes[:,5]>z+.01)]
        a=np.array((x,-y))
        u=np.array((1,0) if axis==0 else (0,1))
        v=np.array((-u[1],u[0]))
        def contacts(sign):
            root=a-u*sign*(w*.5-.006)
            angles=np.linspace(0,np.pi*.48,32)[:,None]
            edge=root+sign*(w-.012)*(u*np.cos(angles)+v*np.sin(angles))
            sector=sh.Polygon(np.vstack((root,edge))).buffer(.033,quad_segs=3)
            nearest=np.maximum(np.maximum(obstacles[:,:2]-root,root-obstacles[:,3:5]),0)
            selected=obstacles[(nearest**2).sum(axis=1)<(w+.033)**2]
            return any(sh.box(*q[:2],*q[3:5]).intersects(sector) for q in selected)
        if contacts(1):
            assert not contacts(-1),(self.key,index)
            leaf[3]+=2
            self.flipped.append(index)


class Contacts:
    """Cape-only registration. Read the actual production meshes, including
    attached chairs, rather than assuming the survey rectangle bounds them."""
    def __init__(self,cat):
        self.cat=cat
        self.cache={}
        self.rows=[]

    def vertices(self,name):
        if name not in self.cache:
            offset,n,size,*_=self.cat[name]
            part=self.cat[name][7] if len(self.cat[name])>7 else ''
            with (STORE/f'meshes{part or ""}.bin').open('rb') as f:
                f.seek(offset)
                raw=zlib.decompress(f.read(n))
            assert len(raw)==size
            i=0
            pos=[]
            while i<size:
                _,verts,faces=struct.unpack_from('<III',raw,i)
                pos.append(np.frombuffer(raw,'<f4',count=verts*3,offset=i+12).reshape(-1,3))
                i+=12+40*verts+4*faces
            assert i==size
            self.cache[name]=np.concatenate(pos).astype(float)
        return self.cache[name]

    def fit(self,h,layout):
        source=[(f,r,item) for f in h['里面'] for r in f['房间'] for item in r['家具']]
        boxes=[]
        staged=[]
        for place,(level,room,item) in zip(layout,source,strict=True):
            model,x,z,v,angle,*extra=place
            assert model==item['型号']
            ax,ay=extra[:2] or (1.,1.)
            cs,sn=math.cos(angle),math.sin(angle)
            px,pz,py=self.vertices(model).T
            # Three bedrooms have exactly the listed clearance between the
            # bed and the wardrobe. Only the decorative bed edging exceeds it.
            if h['编号'] in (12201,12222,12233) and model.startswith('双人床_'):
                ax,ay=1.5/np.ptp(px),2./np.ptp(py)
                place[5:]=[round(float(ax),7),round(float(ay),7),0,0]
            xy=np.column_stack((x+px*ax*cs+py*ay*sn,-v+px*ax*sn-py*ay*cs))
            lo,hi=xy.min(0),xy.max(0)
            bounds=np.array(room['范围'])
            shift=np.maximum(bounds[:2]-lo,0)-np.maximum(hi-bounds[2:],0)
            shift[abs(shift)<.0001]=0
            if h['编号']==12181 and x<-2 and model.startswith('玩具箱_'):
                # The lid opens above the bedside table unless moved along its wall.
                shift[1]=.385
            boxes.append([*lo,z+pz.min(),*hi,z+pz.max()])
            staged.append((shift,room,pz,xy))
        boxes=np.array(boxes)
        shifts=np.array([q[0] for q in staged]).reshape((-1,2))
        # Find a minimum-displacement arrangement in each rectangular room.
        # Use full chair/rope extents and retain each pair's ordering. Do not
        # pull freestanding pieces through a neighbour just to meet a wall.
        from scipy.optimize import linprog
        by_room={}
        for i,(_,room,*_) in enumerate(staged):
            by_room.setdefault(id(room),[]).append(i)
        for ids in by_room.values():
            n=len(ids)
            if n<2:continue
            items=boxes[ids]
            expected=shifts[ids]
            bounds=np.asarray(staged[ids[0]][1]['范围'])
            low=(bounds[:2]-items[:,:2]).flatten()
            high=(bounds[2:]-items[:,3:5]).flatten()
            if (low>high+.0001).any():continue
            rows=[]
            rhs=[]
            violated=False
            for j in range(n):
                for k in range(j):
                    if min(items[j,5],items[k,5])-max(items[j,2],items[k,2])<.002:continue
                    delta=np.stack((items[j,:2]-items[k,3:5],items[k,:2]-items[j,3:5]))
                    if delta.max()>.7:continue
                    sign,axis=np.unravel_index(delta.argmax(),delta.shape)
                    to_right,to_left=(j,k) if not sign else (k,j)
                    row=np.zeros(2*n)
                    row[2*to_left+axis]=1.
                    row[2*to_right+axis]=-1.
                    violated|=row @ expected.ravel()>delta.max()+.0001
                    rows.append(row)
                    rhs.append(delta.max())
            if violated:
                eye=np.eye(2*n)
                a=np.block([[np.array(rows),np.zeros((len(rows),2*n))],[eye,-eye],[-eye,-eye]])
                result=linprog(np.r_[np.zeros(2*n),np.ones(2*n)],A_ub=a,
                    b_ub=np.r_[rhs,np.zeros(4*n)],
                    bounds=[(l,max(l,u)) for l,u in zip(low,high)]+[(0,.325)]*(2*n))
                if result.success:
                    shifts[ids]=result.x[:2*n].reshape(-1,2)
        for i,(place,(_,room,pz,xy)) in enumerate(zip(layout,staged)):
            name=place[0]
            shift=shifts[i]
            shift[abs(shift)<.0001]=0
            boxes[i,:2]+=shift
            boxes[i,3:5]+=shift
            limits=np.asarray(room['范围'])
            over=max(0.,max(limits[:2]-boxes[i,:2]),max(boxes[i,3:5]-limits[2:]))
            place[1]=round(place[1]+float(shift[0]),6)
            place[3]=round(place[3]-float(shift[1]),6)
            floor=0.
            if h.get('_large_plan'):
                if '地面' in room:floor=.005
            elif '地' in room:floor=.004
            elif room['类'] in WET:floor=.005
            # Lift on a carpet only if every bearing point stands on it.
            base=pz.min()
            if '地毯' in room:
                a,b,c,d=room['地毯']['范围']
                feet=xy[pz<base+.001]+shift
                if ((feet>=[a,b])&(feet<=[c,d])).all():floor=.018
            dz=0. if base>.1 else floor-float(base)
            place[2]=round(place[2]+dz,6)
            boxes[i,[2,5]]+=dz
            self.rows.append([h['编号'],room['名'],name,*np.round([*shift,dz,over,*(place[5:7] or [1.,1.])],6)])
        assert not any(q[6]>.0001 for q in self.rows[-len(layout):])
        for i,current in enumerate(boxes):
            for j in range(i):
                if source[i][1] is not source[j][1]:continue
                overlap=np.minimum(current[3:],boxes[j,3:])-np.maximum(current[:3],boxes[j,:3])
                assert overlap.min()<.001,(h['编号'],i,j,overlap)
        return boxes


def casings(home,boxes,curtains):
    """Return reveals into the window jamb. Keep runs behind cupboards flush."""
    h=home.h
    home.z=0.
    for q in h['外观']['窗']:
        side=q['面']
        axis='WSEN'.index(side)
        along=1-axis%2
        inward=1 if axis<2 else -1
        body=(-h['宽']/2,0,h['宽']/2,h['深'])
        if q.get('块'):body=h['旁边的块'][q['块']-1]['范围']
        wall=q.get('墙厚',.4)
        edge=q.get('在',body[axis])+wall*inward
        x,w=q['中'],q['宽']
        z=h['里面'][q['层']-1].get('地板高',0.)+q['底']
        high=q['高']
        def pt(u,v,h):
            p=edge+inward*v
            return (u,p,h) if along==0 else (p,u,h)
        def trim(u,v,h,length,depth,height,tone):
            home.box(*pt(u,v,h),length,depth,height,tone,ang=along*math.pi/2)
        lo=np.array(pt(x-w*.5-.09,-.02,z-.07))
        hi=np.array(pt(x+w*.5+.09,.145,z+high+.1))
        crowded=len(boxes) and np.any(((boxes[:,:3]<np.maximum(lo,hi)) &
                                        (boxes[:,3:]>np.minimum(lo,hi))).all(axis=1))
        proud=-.009 if crowded else .033
        for row in curtains:
            if abs(row[3]-furnish.FACING[side])>1.e-4:continue
            center=(row[0],-row[2])
            if abs(center[along]-x)>.005 or abs(center[1-along]-edge)>.01:continue
            if not z<row[1]<z+high+.22:continue
            if crowded:
                # Where there is a stove, wardrobe or shelf, hang the cloth
                # between the reveals so neither the fabric nor rail clips it.
                row[0],depth,_=pt(x,-.157,0)
                row[2]=-depth
                row[4]=round(w-.31,4)
                row[1]=z+min(high-.064,row[1]-z)
                row[5]=round(min(row[5],row[1]-z-.065),4)
            else:
                for sign in [-1,1]:
                    u=x+sign*(w/2+.152)
                    home.rod(pt(u,0,row[1]),pt(u,.053,row[1]),.012,'655242',COPPER)
            break
        frame='976b49' if q['式']!='石框十字格窗' else 'ae9473'
        lip=wall*.48+proud
        trim(x,proud-lip/2,z-.018,w+.126,lip,.056,frame)
        trim(x,proud-.034,z+high+.017,w+.118,.071,.058,frame)
        for sign in (-1,1):
            u=x+sign*(w/2+.018)
            trim(u,proud-.029,z+high/2,.055,.065,high-.004,frame)
            if '挡风' in q and not crowded:
                # A small bent hook, fixed to the jamb rather than the curtain rail.
                at=z+.22
                u-=sign*.022
                hook=u-sign*.037
                home.rod(pt(u,.002,at),pt(hook,.002,at),.011,'604d3b',COPPER)
                home.rod(pt(hook,.002,at),pt(hook,.002,at+.06),.008,'604d3b',COPPER)
                home.rod(pt(hook,.002,at+.06),pt(hook+.016*sign,.002,at+.068),.008,'604d3b',COPPER)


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
    # Godot keeps the previous stream open during Windows camera captures.
    import time
    for attempt in range(61):
        try:
            partial.replace(path)
            return
        except PermissionError:
            if attempt==60:raise
            time.sleep(.5)


def compile_rooms(base,preview=False):
    if not preview:import cape_marks
    topo=Topo(base)
    record=json.loads((ROOT/'game/terrain/cape/index.json').read_bytes())
    cat=json.loads((STORE/'catalog.json').read_bytes())
    contacts=Contacts(cat)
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
        boxes=contacts.fit(h,inside)
        house.doors=Hinges(h["编号"],boxes)
        casings(house,boxes,curtains)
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
        if house.doors.flipped:print('reverse pivots',key,house.doors.flipped)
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
    with (DOC/'fitting.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('编号 房间 型号 U校正 V校正 Z校正 剩余越界 X倍率 Z倍率'.split())
        writer.writerows(contacts.rows)
    print('registration',sum(any(q[3:5]) for q in contacts.rows),sum(abs(q[5])>.0001 for q in contacts.rows),sum(q[6]>.0001 for q in contacts.rows))
    print('entrance issues',[c for c in checks if max(c[4:6])>=0 or c[6]])
    print(len(entries),'IDs',len(refs),'models',np.sum([q[5:] for q in audit],axis=0))


if __name__=='__main__':
    compile_rooms(sys.argv[1], '--preview' in sys.argv)
