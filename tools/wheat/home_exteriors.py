"""Consume authored exterior plans and keep each entrance on its owner's pivot."""
from math import atan2,pi,sin,cos,tau
from pathlib import Path
import json
import sys
import numpy as np
import shapely as sh
from mesh import Frame,groups,collision,rgb
sys.path.append(str(Path(__file__).resolve().parents[1]/'town'))
import facades5
import villages14_inside as liner
from villages14 import slot
from villages21 import models
import farmhouses


def rows(source,houses):
    pending={p['id']:(p,g) for p,g in houses if p['kind']!='footbridge'}
    if source.is_dir() and (source/'房子设计/房子/麦丘.json').exists():
        facades5.PLACES['麦丘村']=96
        designs=facades5.load(source)
        extra=designs.pop(230701)
        for k,h in designs.items():
            yield *pending.pop(k),(h,extra if k==2307 else None)
    elif source.is_dir() and (source/'房子'/(source.name+'.json')).exists():
        for key,face,model,materials,room in models(source):
            yield *pending.pop(key),(face,model,materials,room)
    for p,g in pending.values():
        yield p,g,None


def aperture(frame,w,h,inner=.52,outer=.29):
    """Clip only the door reveal. Do not throw away whole triangles at the lintel."""
    center=np.array([frame.x,frame.y,frame.h])
    basis=np.array([[frame.c,frame.s,0],[-frame.s,frame.c,0],[0,0,1.]])
    lower=(-w*.5,-inner,.007)
    upper=( w*.5,outer,h-.015)
    for key,batch in [*groups.items(),(None,collision)]:
        if not batch or (key and ('#' in key or key=='Rotor')):continue
        pts=np.asarray(batch,dtype=float)[:,:3,:]
        local=(pts-center)@basis.T
        indices=np.flatnonzero(((local.max(1)>lower)&(local.min(1)<upper)).all(1))
        for i in reversed(indices):
            faces={0:list([local[i]])}
            liner.subtract(faces,*lower,*upper)
            attrs=batch.pop(i)[3:]
            for part in faces[0]:
                q=np.asarray(part)@basis+center
                for j in range(1,len(q)-1):
                    batch.append((tuple(q[0]),tuple(q[j]),tuple(q[j+1]),*attrs))
    # Timber jambs and a continuous sill across the thickness of the wall.
    t=frame.sub(0,0,key='Timber')
    for s in (-1,1):t.b(s*w*.5,-.19,h*.5,.068,.49,h,'805c42',True)
    t.b(0,-.19,h,w+.09,.49,.095,'805c42',True)
    t.b(0,-.19,-.02,w,.54,.065,'b19a75',True)


def owner(h):
    pos=h['位置']
    return Frame(*pos['门面正中'],pos['一楼地板海拔'],atan2(*reversed(pos['往右'])),'Timber')


def house(source,plan,level,meta,ground):
    saved=collision[:]
    collision.clear()
    h=plan[0]
    key=h['编号']
    h['位置']['一楼地板海拔']=level[0]
    f=owner(h)
    e=h['外观']
    if len(plan)==2:
        room=h
        farmhouses.build(h,f,ground,meta)
        for kind in ('Walls','Stone','Windows'):
            for a,b,c,_ in groups.get(kind,[]):
                if max(a[2],b[2],c[2])-min(a[2],b[2],c[2])>.16:
                    collision.append((a,b,c))
    else:
        _,model,materials,room=plan
        # Break the stone band across a recessed entrance and clear projecting
        # roof ends from the room under an overlapping wing.
        if room:
            for q in e['门']:
                if q['底']<0:
                    x=q['中']
                    half=q['宽']*.5
                    liner.subtract(model,x-half,-3.2,q['底']+.004,x+half,-.04,.19)
            if h['旁边的块']:
                liner.subtract(model,-h['宽']/2+.34,-h['深']+.34,.014,
                               h['宽']/2-.34,-.34,room['里面'][0]['净高']+.035)
        liner.interior(model,f,h,room,source.name)
        # Two pitched roofs intersect above these single-storey floor plans.
        # Set a continuous timber ceiling on the inner wall plates, both
        # sides of the joint, so tiles and dormer backs stay in the loft.
        if room and h['旁边的块'] and len(room['里面'])==1:
            c=f.sub(0,0,key='Timber')
            top=room['里面'][0]['净高']
            c.b(0,-h['深']/2,top+.032,h['宽']-.64,h['深']-.64,.066,'d6b688')
            for block in h['旁边的块']:
                x,y,X,Y=block['范围']
                height=min(top-.012,block['层'][0]['高']-.025)
                if min(X-x,Y-y)>.7:
                    c.b((x+X)/2,-(y+Y)/2,height+.03,X-x-.65,Y-y-.65,.062,'cfaf82')
        for name,faces in model.items():
            material=slot(name,materials)
            tint=rgb(materials[name]['颜色'])
            group=groups[material]
            solid=name.startswith(('wa','st0','inn_','bk','bal','step','wood'))
            for poly in faces:
                q=[f.at(*pt) for pt in poly]
                for j in range(1,len(q)-1):
                    tri=(q[0],q[j],q[j+1])
                    group.append((*tri,tint))
                    if solid:collision.append(tri)
    if not room:
        collision[:0]=saved
        return
    doors=[]
    for q in e['门']+room.get('新加外门',[]):
        face=q['面']
        if '墙在' in q:x,y,a=liner.face(q)
        else:
            x,y,a=q['中'],0.,0.
            if face=='N':y,a=-h['深'],pi
        z=q['底'] if '底' in q else e['层'][q['层']-1]['底']
        w,t=q['宽'],q['高']
        g=f.sub(x,y,z,a)
        if key==2076: # Mill wall tapers inward from its foot.
            aperture(g,w,t,inner=1.04)
        elif key==13612: # Porch siding at 40 cm beyond the jamb.
            aperture(g,w,t,outer=.65)
        else:
            aperture(g,w,t)
        color=q.get('颜色',e.get('门颜色','#8b633e'))
        doors.append([g.x,g.h,g.y,g.a,w,t,color,'两截' in q.get('种',''),bool(e.get('麦环')) and face=='S'])
    collision[:0]=saved
    assert doors,key
    meta.setdefault('entries',{})[key]=doors
    if len(plan)==2 and plan[1]:
        house(source,(plan[1],None),level,meta,ground)


def lower_wells(source,bed,X,Y):
    # These entrances have the stairs *inside* the house. Preserve the street
    # plane. Cut the private bed under the steps instead of burying them.
    records=source/'房子'/(source.name+'.json')
    if not records.exists():return
    for row in json.loads(records.read_bytes()):
        if '外观' not in row:continue
        f=owner(row)
        for door in row['外观']['门']:
            z=door['底']
            if z>=0:continue
            x,y,_=f.at(door['中'],0)
            u,v=np.meshgrid(np.arange(round(x)-4,round(x)+5),np.arange(round(y)-4,round(y)+5))
            along=(u-x)*f.s-(v-y)*f.c
            across=(u-x)*f.c+(v-y)*f.s
            mask=(along>-.19)&(along<1.24-z*1.68)&(abs(across)<1.37)
            ij=v[mask]-Y,u[mask]-X
            bed[ij]=np.minimum(bed[ij],f.h+z-.11)


def open_walls(source,edges,z):
    gaps=source/'房子设计/矮墙开口.json'
    if not gaps.exists():return edges
    opening=sh.union_all([sh.Polygon(row['开口范围']) for row in json.loads(gaps.read_bytes())['矮墙要开的口']])
    for i,(p,g) in enumerate(edges):
        if p['kind']!='lowwall' or not g.intersects(opening):continue
        edges[i]=p,g.difference(opening)
        for pt in sh.get_parts(g.intersection(opening.boundary)):
            if pt.geom_type=='Point':
                Frame(pt.x,pt.y,z(pt.x,pt.y),0,'Stone').b(0,0,.33,.31,.31,.95,'b4aa92')
    return edges
