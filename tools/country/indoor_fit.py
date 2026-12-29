"""Audit #740 surveyed entrances and actual Godot room packets.
python tools/country/indoor_fit.py <codex folder> <working directory> [--apply]
"""
import sys,json,struct,zlib,csv,math
from pathlib import Path
from collections import Counter
from functools import lru_cache
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/town'))
from interior_check import records, OUT
STORE=OUT.parent/'furnish'
REPORT=ROOT/'docs/design/godot3d/homes/fit'
CAT=json.loads((STORE/'catalog.json').read_bytes())


def ids(base,slug):
    if slug=='cape':
        import large_plan
        # These are building-local coordinates. The elevation uplift was
        # already folded into #740 and is deliberately not applied here.
        for rel in ('房子/南角.json','大房子/大房子.json'):
            for design in json.loads((base/'城外/房子/南角'/rel).read_bytes()):
                for pose in design.get('同样的还有',[design['位置']]):
                    h=dict(design,位置=pose,编号=pose.get('编号',design['编号']))
                    yield large_plan.normalize(h,'cape') if rel.startswith('大') else h
    else:
        yield from records(base,slug)


def gates(h):
    f=h['里面'][0]
    doors=h.get('外观',{}).get('门') or [q for q in f.get('门',[]) if q.get('大门')]
    if not isinstance(doors,list) or not doors:
        for q in f.get('门',[]):
            if q.get('种')=='大门':
                x,y=q['中']
                yield [x,y,0.,(q['朝']-90)/90,q['宽'],q['高']]
    else:
        for q in doors:
            if q.get('面')=='X' and q.get('墙') and q.get('层',1)==1:
                a,b,c,d=q['墙']
                yield [q['中'],q['在'],0.,math.atan2(d-b,c-a)*2/math.pi,q['宽'],q.get('高',2.)]
                continue
            if q.get('层',1)!=1 or q.get('面') not in ('W','S','E','N'):continue
            i='WSEN'.index(q['面'])
            a,b=q['中'],q.get('墙在',q.get('在'))
            if isinstance(a,list):continue
            if b is None:
                if q.get('块') and q['块']<=len(h.get('旁边的块',[])):
                    b=h['旁边的块'][q['块']-1]['范围'][i]
                elif '深' in h and '宽' in h:
                    b=[-h['宽']/2,0,h['宽']/2,h['深']][i]
                elif i==1:b=0.
                else:continue
            x,y=(b,a) if i%2==0 else (a,b)
            yield [x,y,0.,i-1,q['宽'],q.get('高',2.)]


def packets(slug):
    raw=(OUT/(slug+'.bin')).read_bytes()
    offset=4+struct.unpack_from('<I',raw)[0]
    index=json.loads(raw[4:offset])
    data=(STORE/(slug+'.bin')).read_bytes()
    plan=json.loads((STORE/(slug+'.json')).read_bytes())
    for row in index:
        start=offset+row[8]
        interior=zlib.decompress(raw[start:start+row[9]])
        k=4+struct.unpack_from('<I',interior)[0]
        count,collision,_,leaves=json.loads(interior[4:k])
        items=[]
        if row[0] in plan:
            a,n,_=plan[row[0]]
            items=json.loads(zlib.decompress(data[a:a+n]))[0]
        yield row,items,leaves,interior,k,count,collision


@lru_cache(None)
def model(name):
    meta=CAT[name]
    part=meta[7] if len(meta)>7 else ''
    with (STORE/f'meshes{part or ""}.bin').open('rb') as f:
        f.seek(meta[0])
        blob=zlib.decompress(f.read(meta[1]))
    pos=[]
    i=0
    while i<len(blob):
        _,n,t=struct.unpack_from('<III',blob,i)
        pos.append(np.frombuffer(blob,'<f4',offset=i+12,count=n*3).reshape(-1,3))
        i+=12+40*n+4*t
    vertices=np.concatenate(pos)
    return [*vertices.min(0).tolist(),*vertices.max(0).tolist()]


def box(item):
    name,x,z,y,angle,*extra=item
    a,b,c,d,e,f=model(name)
    u,v=extra[:2] or [1,1]
    cs=math.cos(angle)
    sn=math.sin(angle)
    mx=x+(a+d)*.5*u*cs+(c+f)*.5*v*sn
    my=-y+(a+d)*.5*u*sn-(c+f)*.5*v*cs
    rx=(d-a)*.5*u*abs(cs)+(f-c)*.5*v*abs(sn)
    ry=(d-a)*.5*u*abs(sn)+(f-c)*.5*v*abs(cs)
    return [mx-rx,my-ry,z+b,mx+rx,my+ry,z+e]


# Keep all measurements in plan coordinates, +u right, +v towards rear.
# The 58 cm by 1.82 m passage matches the entry checks in cape_clearance.
@lru_cache(None)
def basis(axis):
    s=math.sin(axis*math.pi/2)
    c=math.cos(axis*math.pi/2)
    return c,s


def nearby(boxes,x,y,z,radius,h):
    if not len(boxes):return []
    return np.flatnonzero((boxes[:,2]<z+h)&(boxes[:,5]>z+.032)&
        (boxes[:,0]<x+radius)&(boxes[:,1]<y+radius)&
        (boxes[:,3]>x-radius)&(boxes[:,4]>y-radius))


def blocked(boxes,gate,outer=False):
    x,y,z,axis,w,h=gate
    c,s=basis(axis)
    near=nearby(boxes,x,y,z,max(1.38,1.25*w),max(1.82,h))
    result=[]
    for i in near:
        a,b,l,d,e,k=boxes[i]
        X,Y=(a+d)/2-x,(b+e)/2-y
        u=X*c+Y*s
        v=-X*s+Y*c
        r=(abs(c)*(d-a)+abs(s)*(e-b))*.5
        t=(abs(s)*(d-a)+abs(c)*(e-b))*.5
        front=abs(u)<r+min(.29,w*.48) and v+t>(.005 if outer else -.41) and v-t<(1.025 if outer else .41) and l<z+1.82
        hits=0
        if not outer:
            # Four hinge/face combinations in the local door frame. Preserve
            # the actual length and allow 3.4 cm for the trim and sweep.
            for bit,(hinge,side) in enumerate(((1,1),(-1,-1),(-1,1),(1,-1))):
                U=hinge*u+w*.5-.006
                V=side*v
                A=max(U-r,0)
                B=max(V-t,0)
                if U+r<.044*B-.034 or V+t<-.034:continue
                if A*A+B*B<(w+.022)**2:hits|=1<<bit
        if outer and abs(u)<r+.211 and v+t>-1.32 and v-t<.005 and l<z+1.82:front=True
        if front or hits:result.append((int(i),bool(front),hits))
    return result


def inspect(slug,ids,output):
    count=Counter()
    for row,items,leaves,raw,k,forms,collision in packets(slug):
        key=row[0]
        gates=ids[key]
        count.update(dict(houses=1,items=len(items),doors=len(leaves),entries=len(gates),no_gates=int(not gates)))
        boxes=np.asarray([box(item) for item in items])
        active=[]
        for j,q in enumerate(gates):
            hits=blocked(boxes,q,True)
            if hits:
                count['blocked_entry']+=1
                active.append(['e',j,q,hits])
        for j,(x,z,y,axis,w,h,_) in enumerate(leaves):
            if (slug,key,j)==('cape','12183',0):continue
            q=[x,-y,z,axis,w,h]
            hits=blocked(boxes,q)
            if not hits:continue
            bits=0
            for i,front,mask in hits:bits|=mask
            if any(f for i,f,m in hits):count['blocked_inside']+=1
            if bits&1:count['hit']+=1
            if bits==15:count['landlocked']+=1
            if bits&1 or any(f for i,f,m in hits):active.append(['i',j,q,hits])
        if active:
            output[key]=[gates,active]
    return count


def survey_packets():
    # This archive covers the 56 districts plus Cape. Other survey batches
    # have independent packet layouts and are not overwritten by this fit.
    return sorted(p for p in OUT.glob('*.bin') if p.stem!='outland')


def scan(base,folder):
    folder.mkdir(parents=True,exist_ok=True)
    totals=Counter()
    for path in survey_packets():
        slug=path.stem
        places={str(h['编号']):list(gates(h)) for h in ids(base,slug)}
        out={}
        counts=inspect(slug,places,out)
        totals.update(counts)
        (folder/(slug+'.json')).write_text(json.dumps([counts,out]),encoding='utf8')
        print(slug,*counts.values(),flush=True)
    print(totals)


def colliders(raw,k,counts,collision):
    ids=[v[1] for v in collision if len(v)==2 and v[0]==0]
    arr=np.frombuffer(raw,dtype='<f4',offset=k,count=counts[0]*20).reshape((-1,20))[ids]
    center=arr[:,[3,11,7]]*[1,-1,1]
    dims=np.abs(arr[:,[0,2,8,10,5]])
    radii=.5*np.column_stack((dims[:,0]+dims[:,1],dims[:,2]+dims[:,3],dims[:,4]))
    return np.column_stack((center-radii,center+radii))[radii[:,2]>.05]


def volume(a,all_boxes):
    return np.maximum(np.minimum(a[3:],all_boxes[:,3:])-np.maximum(a[:3],all_boxes[:,:3]),0).prod(axis=1)


def proposals(q,b,outer):
    x,y,_,axis,w,h=q
    c,s=basis(axis)
    if min(abs(c),abs(s))>.001:
        return [(a*step,b*step) for step in (.05,.11,.17,.23,.31,.41,.55) for a,b in ((c,s),(-c,-s),(-s,c),(s,-c))]
    moves=[]
    j=int(abs(s)>.5)
    for dim,center in ((j,(x,y)[j]),(1-j,(x,y)[1-j])):
        for way in [1,-1]:
            if dim==j:extras=[min(.29,w*.48),w/2+.033]
            elif outer:extras=[1.026,1.325]
            else:extras=[.05,.413,w+.033]
            for extra in extras:
                val=center+way*(extra+.008)-b[dim+(3 if way<0 else 0)]
                if .001<way*val<.78:moves.append((val,0) if not dim else (0,val))
    return sorted(moves,key=lambda d:abs(d[0])+abs(d[1]))


def refine(boxes,items,gate,outer,walk=False):
    """Resolve conservative candidates on projected, transformed mesh triangles.
    Keep all triangles straddling a height limit (the more conservative side).
    Check the knob at its real height as well as the whole door slab."""
    import shapely as sh
    x,y,z,axis,w,h=gate
    c,s=basis(axis)
    details=[]
    cx,cy=np.cos(np.linspace(0,.486*math.pi,40)),np.sin(np.linspace(0,.486*math.pi,40))
    for i,front,bits in blocked(boxes,gate,outer):
        model_name,mx,mz,my,ang,*scale=items[i]
        triangles=surfaces(model_name)
        span=triangles[:,:,1]+mz-z
        low,high=span.min(axis=1),span.max(axis=1)
        ax,ay=scale[:2] or [1.,1.]
        u,v=triangles[:,:,0]*ax,-triangles[:,:,2]*ay
        du=mx-x+u*math.cos(ang)-v*math.sin(ang)
        dv=-my-y+u*math.sin(ang)+v*math.cos(ang)
        p=np.stack((c*du+s*dv,c*dv-s*du),axis=-1)
        def collides(shape,start,end):
            a,b,d,e=shape.bounds
            keep=(low<end)&(high>start)&(p[:,:,0].min(1)<d)&(p[:,:,0].max(1)>a)&(p[:,:,1].min(1)<e)&(p[:,:,1].max(1)>b)
            if not keep.any():return False
            sh.prepare(shape)
            return bool(sh.intersects(shape,sh.polygons(p[keep])).any())
        radius=.19 if walk else .29
        back=.19 if walk else .211
        reach=.995 if walk else 1.025
        front=front and (collides(sh.box(-radius,.005 if outer else -.41,radius,reach if outer else .41),.032,1.82) or
                         outer and collides(sh.box(-back,-1.32,back,.005),.032,1.82))
        if not walk and not outer and bits:
            for bit,(hand,side) in enumerate(((1,1),(-1,-1),(-1,1),(1,-1))):
                if not bits&(1<<bit):continue
                x0=-hand*(w*.5-.006)
                edge=np.column_stack((x0+hand*(w-.012)*cx,side*(w-.012)*cy))
                sector=sh.Polygon(np.vstack(([x0,0.],edge))).buffer(.029)
                if collides(sector,.0,h-.018):continue
                # Handle tips, bounded to the lever end of the door.
                hardware=sh.LineString(np.column_stack((x0+hand*(w-.139)*cx,side*(w-.139)*cy))).buffer(.125)
                if not collides(hardware,.949,1.051):bits&=~(1<<bit)
        if front or bits:details.append((i,front,bits))
    return details


@lru_cache(maxsize=64)
def surfaces(name):
    meta=CAT[name]
    part=meta[7] if len(meta)>7 else ''
    with (STORE/f'meshes{part or ""}.bin').open('rb') as f:
        f.seek(meta[0])
        raw=zlib.decompress(f.read(meta[1]))
    chunks=[]
    i=0
    while i<len(raw):
        _,n,t=struct.unpack_from('<III',raw,i)
        verts=np.frombuffer(raw,'<f4',offset=i+12,count=n*3).reshape(-1,3)
        triangles=np.frombuffer(raw,'<u4',offset=i+12+40*n,count=t).reshape(-1,3)
        chunks.append(verts[triangles])
        i+=12+40*n+4*t
    return np.concatenate(chunks).astype(float)



def candidates(item,key):
    """Local edits for the compact plan families in the #740 furnishings.
    Only shorten a freestanding piece along its free axis. Preserve the
    fixed back of cabinets, booth seats, counters and partitions."""
    name=item[0].split('_')[0]
    def step(*args):
        for dx,dy in args:yield dx,dy,1.,1.
    def smaller(z=True,axis=0,side=1):
        b=box(item)
        for ratio in np.arange(.99,.799,-.01):
            sx=ratio if not z else 1.
            sz=ratio if z else 1.
            c=box(item[:5]+[sx,sz])
            a=axis+(3 if side==1 else 0)
            dx=(b[a]-c[a]) if axis==0 else 0.
            dy=(b[a]-c[a]) if axis==1 else 0.
            yield dx,dy,sx,sz
    if name=='饭桌':
        yield from step((0,-.03),(0,-.05),(0,-.10))
    if name=='写字桌':
        yield from step(*[(0,v) for v in [.15,.28,.38,.45,.5]])
        yield from smaller()
    if name=='写字台':
        yield from smaller(True,0,-1)
    if name=='粮缸':
        for r in [1.,.98,.95,.92,.90,.88,.86,.84,.82,.8]:
            for dy in range(1,24):
                yield 0,-dy*.01,r,r
        # In these two narrow kitchens use the empty bay beside the stove.
        if key=='3554':yield -.995,.14,1.,1.
        if key=='9505':yield 0.,-.083,.76,.76
    if name=='土灶':
        yield from smaller(False,1,-1)
    if name=='书桌':
        if abs(item[4])>3.0:
            yield from step(*[(-v,0) for v in [.05,.10,.15,.25,.31]])
            yield from smaller(True,1,-1)
        elif item[4]>0:yield from smaller(True,0,-1)
        else:
            for r in np.arange(.99,.8,-.01):
                for s in (1.,.94,.91,.87,.84):
                    yield .30*(1-r),-.60*(1-s)-.064,s,r
            yield from smaller()
    if name=='玩具箱':yield from smaller(True,0,-1)
    if name=='卡座':yield from smaller(True,0,-1)
    if name=='长椅':
        for z in [1,item[6] if len(item)>6 else 1]:
            for v in np.arange(1,72)*.01: yield 0,v,1,z
    if name=='厕所隔间':yield from smaller(True,1,-1)
    if name=='信箱墙':
        yield from step(*[(0,v) for v in np.arange(1,72)*.01])
        yield from smaller()


def ease_threshold(i,q,outer,boxes,walls,items,paths,offsets,key):
    """Test actual occupied triangles and reject new box overlaps.
    Preserve the other door sweeps and the prior width of nearby passages."""
    b=boxes[i]
    obs=np.vstack([np.delete(boxes,i,0),walls])
    obs=obs[(obs[:,5]>b[2]+.032)&(obs[:,2]<b[5]-.004)]
    old=volume(b,obs)
    rel=[(g,o) for g,o in paths if g!=q and g[2]<b[5] and g[2]+g[5]>b[2] and
         b[0]-2.6<g[0]<b[3]+2.6 and b[1]-2.6<g[1]<b[4]+2.6]
    item=items[i]
    dx0,dv0=offsets[i][1:3] if i in offsets else (0.,0.)
    if item[0].startswith('小铁炉_') and len(item)>8 and item[7]<0:
        # The shader already shortens the pipe. Clip the corresponding
        # CPU mesh too, so a false solid doesn't protrude upstairs.
        top=np.where(surfaces(item[0])[:,:,1]>item[8]-.001,
                     surfaces(item[0])[:,:,1]+item[7],surfaces(item[0])[:,:,1]).max()
        if item[2]+top<q[2]:
            boxes[i,5]=item[2]+top
            offsets[i]=[i,dx0,dv0,item[0],item[6],item[5],'flue']
            return [0.,0.,item[5],item[6],'flue']
    allowed=[(g,o,sum(m for _,_,m in blocked(b[None],g,o))) for g,o in rel]
    for trial in candidates(item,key):
        dx,dy,sx,sz=[round(float(n),6) for n in trial]
        cand=item[:5]+[sx,sz,0.,0.]
        cand[1]+=dx
        cand[3]-=dy
        a=np.array(box(cand))
        if (volume(a,obs)>old+1.e-6).any():continue
        if any(f for _,f,m in refine(a[None],[cand],q,outer)):continue
        if any(f or m&~mask for g,o,mask in allowed for _,f,m in refine(a[None],[cand],g,o)):continue
        boxes[i]=a
        items[i]=cand
        change=[i,round(dx0+dx,6),round(dv0-dy,6),item[0]]
        # Sparse flag enables real-mesh collision on these instances only.
        offsets[i]=change+[sz,sx,'mesh']
        return [dx,dy,sx,sz,'mesh']


def remedy(packet,gates,active,slug,stats,left,adjustments):
    row,items,leaves,raw,k,counts,collision=packet
    key=row[0]
    boxes=np.array([box(item) for item in items])
    paths=[(d,True) for d in gates]
    paths.extend(([x,-y,z,axis,w,h],False) for x,z,y,axis,w,h,_ in leaves)
    walls=colliders(raw,k,counts,collision)
    pivots=[]
    offsets={}
    # The two diagonal shop doors have a wall immediately behind the
    # upholstered seats. Reduce the depth of these two instances only,
    # keeping their backs flush, to free the actual central walk line.
    if slug=='star' and key in ('7256','7273'):
        i,depth,name=(33,1.58,'卡座_C@城') if key=='7256' else (10,.41,'长椅_B@城')
        assert items[i][0]==name
        span=boxes[i,3]-boxes[i,0]
        offsets[i]=[i,round(float(depth-span)/2,6),0,name,round(float(depth/span),7)]
        boxes[i,3]=boxes[i,0]+depth
    if (slug,key)==('dukou','2096'):
        # A 3.4 m loading bay is also traversed away from its centre line.
        assert items[20][0]=='箱子堆_C@眠'
        offsets[20]=[20,.47,0,items[20][0]]
        boxes[20,[0,3]]+=.47
    # Try a local nudge before changing which jamb carries a door.
    for kind,j,gate,hits in active:
        outer=kind=='e'
        bits=0
        for i,front,flags in hits:bits|=flags
        for i,front,flags in hits:
            if not (front or bits==15):continue
            if any(token in items[i][0] for token in ('铁炉','火炉','烟囱')):continue
            b=boxes[i]
            same=(boxes[:,2]<b[5])&(boxes[:,5]>b[2])
            same[i]=False
            obstacles=np.concatenate((boxes[same],walls[(walls[:,2]<b[5]-.004)&(walls[:,5]>b[2]+.032)]))
            close=obstacles[((obstacles[:,:2]<b[3:5]+.66)&(obstacles[:,3:5]>b[:2]-.66)).all(axis=1)]
            old=volume(b,close)
            related=[(q,e) for q,e in paths if q[2]<b[5] and q[2]+q[5]>b[2] and
                b[0]-2.6<q[0]<b[3]+2.6 and b[1]-2.6<q[1]<b[4]+2.6]
            if i in offsets:continue
            near_gate=blocked(boxes,gate,outer)
            others=0
            for who,_,mask in near_gate:
                if who!=i:others|=mask
            for u,v in proposals(gate,b,outer):
                test=b+[u,v,0,u,v,0]
                if (volume(test,close)>old+1.e-5).any():continue
                new=blocked(test[None],gate,outer)
                if new and (new[0][1] or (new[0][2]|others)==15):continue
                if any(front or flags&1 for q,e in related if q!=gate
                       for _,front,flags in blocked(test[None],q,e)):continue
                boxes[i]=test
                offsets[i]=[i,round(u,6),round(-v,6),items[i][0]]
                break
    for i,dx,dv,_name,*zoom in offsets.values():
        items[i][1]+=dx
        items[i][3]+=dv
        if zoom:items[i].extend([1,zoom[0],0,0])
    for kind,j,q,_ in active:
        outer=kind=='e'
        if not any(front for _,front,_ in blocked(boxes,q,outer)):continue
        for i,front,_ in refine(boxes,items,q,outer):
            if not front:continue
            patch=ease_threshold(i,q,outer,boxes,walls,items,paths,offsets,key)
            if patch:
                adjustments.append([slug,key,kind,j,*q[:3],i,items[i][0],*patch])
    for kind,j,q,_ in active:
        hits=blocked(boxes,q,kind=='e')
        union=0
        for _,_,m in hits:union|=m
        if union==15 or any(f for _,f,_ in hits):
            hits=refine(boxes,items,q,kind=='e')
        front=[items[i][0] for i,status,_ in hits if status]
        if front:
            stats['left_'+kind]+=1
            # Evaluate the actual player envelope in addition to the wider
            # 58 cm design clearance. Only test offsets inside this doorway.
            c,s=basis(q[3])
            reach=min(q[4]/2-.2,.35)
            trial=np.linspace(-reach,reach,13) if reach>0 else [0]
            free=None
            for side in sorted(trial,key=abs):
                x,y,z,axis,_,height=q
                probe=[x+side*c,y+side*s,z,axis,.403,height]
                if not any(f for _,f,_ in refine(boxes,items,probe,kind=='e',walk=True)):
                    free=round(float(side),4)
                    break
            if free is None:stats['narrow_'+kind]+=1
            left.append([slug,key,kind,j,*q[:3],' '.join(front),free])
        bits=0
        for _,_,mask in hits:bits|=mask
        if bits&1:
            candidates=[m for m in (2,1,3) if not bits&(1<<m)]
            if candidates:
                # Ignore the door's own jambs. Reject an alternate hand if
                # it would newly sweep through a perpendicular wall.
                close=nearby(walls,*q[:3],1.6*q[4],q[5]-.06)
                if len(close):
                    blocked_mask=0
                    for i,front,mask in blocked(walls[close],q):
                        if not mask&1:blocked_mask|=mask
                    candidates.sort(key=lambda m:bool(blocked_mask&(1<<m)))
                pivots.append([j,candidates[0]])
            else:
                stats['left_swing']+=1
                left.append([slug,key,'swing',j,*q[:3],' '.join(items[i][0] for i,_,_ in hits)])
    stats['flips']+=len(pivots)
    stats['nudges']+=len(offsets)
    return [pivots,list(offsets.values())]


def solve(folder,apply):
    adjustments=[]
    totals=Counter(left_e=0,left_i=0,left_swing=0,narrow_i=0,narrow_e=0)
    result={}
    unresolved=[]
    summary=[]
    for path in survey_packets():
        slug=path.stem
        init,affected=json.loads((folder/(slug+'.json')).read_bytes())
        stats=Counter(init)
        plan={}
        if slug=="dukou":affected.setdefault("2096",[[],[]])
        if affected:
            for packet in packets(slug):
                key=packet[0][0]
                if key not in affected:continue
                changes=remedy(packet,*affected[key],slug,stats,unresolved,adjustments)
                if any(changes):plan[key]=changes
        if plan:result[slug]=plan
        totals.update(stats)
        summary.append((slug,stats))
    print(totals,flush=True)
    out=OUT.parent if apply else folder
    (out/'indoor_fit.json').write_text(json.dumps(result,separators=(',',':'),ensure_ascii=False),encoding='utf8')
    out=REPORT if apply else folder
    out.mkdir(parents=True,exist_ok=True)
    for name,records in [('conflicts',[['区','房屋','类型','序','u','v','z','家具','38厘米试走侧移'],*unresolved]),
        ('comfort',[['区','房屋','类型','序','u','v','z','物品序','家具','水平调整','纵深调整','宽度倍率','深度倍率','碰撞'],*adjustments]),
        ('coverage',[['区',*totals],*[[slug,*[stats[k] for k in totals]] for slug,stats in summary]])]:
        with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as fp:
            csv.writer(fp,lineterminator='\n').writerows(records)


if __name__=='__main__':
    folder=Path(sys.argv[2])
    if '--resume' not in sys.argv:scan(Path(sys.argv[1]),folder)
    solve(folder,'--apply' in sys.argv)
