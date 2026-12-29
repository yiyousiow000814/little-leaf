"""Interior junctions for the 29 December Xingchuan plan. Coordinates in metres."""
from math import ceil, pi, cos, sin, dist
from pathlib import Path
import sys

import shapely as sh

import interior_bake as ib
import large_plan

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'country'))
import entry_rooms
import indoor_stairs


def balconies(home,level,doors):
    for b in home.h['外观']['阳台']:
        if b['层'] != level:
            continue
        p=b['范围']
        # In a recess the first edge faces the street. On a cantilever
        # the same edge is anchored to the building.
        i=2 if b['式']=='凹进屋里' else 0
        left,right=p[i:i+2]
        axis='u' if b['面'] in 'NS' else 'v'
        k=int(axis=='v')
        x=(left[k]+right[k])/2
        at=(left[1-k]+right[1-k])/2
        door,=[q for q in doors if q['种']=='阳台的趟门' and q['向']==axis and
               abs(q['在']-at)<.16 and abs(q['中']-x)<dist(left,right)/2]
        # A hidden subfloor carries the collider below the visible balcony
        # finish. Never put faces on top of the rail, floor or soffit.
        us,vs=zip(*p)
        home.board((min(us),min(vs),max(us),max(vs)),
                   -b['地板比屋里低']-.088,.08,'b6b7b3',ib.STONE,solid=True)
        for j in range(4):
            if j!=i:
                home.collider.append([*p[j],*p[(j+1)%4],home.z-.05])
        u,v=door['中'],door['在']
        # Run from the indoor finish to the balcony slab through the
        # 25 cm outer wall. The sliding panel lives on the facade.
        home.box(u if not k else v,v if not k else u,-.069,door['宽'],.288,.116,
                 'd5c9ae',ib.STONE,ang=k*pi/2,solid=True)
        home.totals['balconies']+=1


def turn(home,q,j):
    a,b,c,d=q['范围']
    front=q['从哪边进'].startswith('前')
    if q['种']=='螺旋':
        home.stairs(dict(q,每层=[q['每段'][min(i,len(q['每段'])-1)] for i in range(q['通到']-1)]),j)
        return
    # Always ascend on the right as seen from the landing, irrespective
    # of which half of the building contains the stairwell.
    edge=b if front else d
    sign=1 if front else -1
    u=(a+c)/2
    if j==q['通到']-1:
        home.guard([(u,edge+sign*.03),(c if front else a,edge+sign*.03)])
        return
    leg=q['每段'][min(j,len(q['每段'])-1)]
    n=leg['级数']
    first=ceil(n/2)
    rise=leg['升']/n
    width=(c-a-.08)*.5
    reach=d-b-1
    for count,side,offset in [(first-1,1,0),(n-first,-1,first)]:
        run=reach/count
        cross=sign*side
        x=u+cross*(width+.08)/2
        post=u+cross*.036
        link=None
        for step in range(count):
            v=run*(step+.5)
            y=edge+sign*(v if side==1 else reach-v)
            z=(offset+step+1)*rise
            home.box(x,y,z-.102,width,run,.204,ib.OAK,solid=True)
            home.box(x,y-cross*run*.5,z-.023,width,.02,.034,'c59265')
            end=(post,y,z+.9)
            home.rod((post,y,z),end,.016)
            if link:home.rod(link,end,.029)
            link=end
    home.box(u,edge+sign*(reach+.5),first*rise-.11,c-a,1,.22,ib.OAK,solid=True)
    home.totals['steps']+=n


def public_stair(home,q):
    if q['式'] not in ('扶梯','直跑'):
        if q['式']=='螺旋' and q['升高']>6:
            q=dict(q,一共转=2*pi*round(q['升高']/3.2)-.7)
        large_plan.stair(home,q)
        return
    a,b,c,d=q['范围']
    x,y,angle={'S':(a,b,0),'N':(c,d,pi),'W':(a,d,-pi/2),'E':(c,b,pi/2)}[q['口子']]
    w,l=(c-a,d-b) if q['口子'] in 'NS' else (d-b,c-a)
    n=q['级数']
    rise=q['升高']/n
    def pt(u,v,h):
        return x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle),h
    for j in range(n):
        home.box(*pt(w*.5,(j+.5)*l/n,(j+1)*rise-.092),w,l/n,.184,
                 '667680' if q['式']=='扶梯' else '916843',ang=angle,solid=True)
    for u in (.048,w-.048):
        home.rod(pt(u,0,.95),pt(u,l,q['升高']+.95),.046,'50443e')
        for j in range(0,n+1,3):
            home.rod(pt(u,l*j/n,j*rise),pt(u,l*j/n,j*rise+.95),.023,'988872')
    home.totals['steps']+=n


def public_openings(home,r,f,height):
    # Flats can contain stair openings across more than one mezzanine.
    wells=[s['范围'] for other in home.h['里面'] for s in other.get('楼梯',[])
           if s.get('往上') and '范围' in s and
           other['地板高']+.01<home.z<=other['地板高']+s['升高']+.01]
    above=home.h['里面'][f+1:f+2]
    stairs=[q for q in r.get('楼梯',[]) if q.get('往上') and '范围' in q]
    decks=r.get('地板开口',[])+wells
    lids=[s['范围'] for s in stairs]+[rect for level in above for rect in level.get('地板开口',[])]
    for q in stairs:
        public_stair(home,q)
        if not any(sh.box(*w).intersection(sh.box(*q['范围'])).area>.05 for w in wells):
            home.board(q['范围'],-.09,.08,'c6bfb8',solid=True)
    supplied=[x['东西'] for x in home.h.get('里面的东西',[]) if x['层'] in (f,f+1)]
    for opening in r.get('地板开口',[]):
        # Do not close off the drive lane or double up supplied guard rails.
        if '斜面' in supplied or '栏杆' in supplied:continue
        a,b,c,d=opening
        pts=[(a,b),(a,d),(c,d),(c,b),(a,b)]
        for p,q in zip(pts,pts[1:]):
            line=sh.LineString([p,q])
            for w in wells+[s['范围'] for s in stairs]:
                line=line.difference(sh.box(*w).buffer(.09))
            for seg in sh.get_parts(line):
                if seg.length>.08:home.guard(list(seg.coords))
    return decks+[s['范围'] for s in stairs],lids


def gallery(home,art):
    side=art['墙']
    x,y=art['中'],art['在']
    w,h=art['宽'],art['高']
    z=art['中高']
    angle={'后':0,'前':pi,'左':pi/2,'右':-pi/2}[side]
    if side in ('左','右'):x,y=y,x
    def shape(u,v,ww,hh,ink,depth=.044,kind=0,style=ib.PLASTER):
        # Positive local Z faces into the room. Stagger layers without
        # letting any paint or fastener intersect the wall behind it.
        home.box(x+depth*sin(angle)+u*w*cos(angle),y-depth*cos(angle)+u*w*sin(angle),
                 z+v*h,ww*w,.008,hh*h,ink,style,'7f9e93',ang=angle,kind=kind)
    shape(0,0,1,1,art['框'],.018,style=ib.WOOD)
    if art['图']=='山和太阳':
        shape(0,0,1-.06/w,1-.06/h,'aad3da',.026,style=ib.PICTURE)
        return
    shape(0,0,1-.06/w,1-.06/h,'f7e7c0',.026)
    if art['图']=='水果':
        shape(0,-.20,.57,.12,'71929a',.036)
        for i,(u,v,ink) in enumerate([(-.18,-.06,'9aaf5c'),(.17,-.055,'da8445'),(0,.075,'d55c43')]):
            shape(u,v,.24,.22,ink,.045+i*.006,3)
    elif art['图']=='海边和小船':
        shape(0,-.18,.78,.34,'5e9fac',.035)
        shape(.07,-.07,.4,.1,'8a5646',.045)
        shape(.07,.095,.022,.24,'755244',.045)
        shape(.14,.11,.12,.19,'dc654e',.053)
    else:
        shape(-.15,.07,.29,.42,'648e8a',.035)
        shape(.09,-.13,.38,.28,'d37a5b',.046)
        shape(.14,.14,.24,.23,'dfa448',.053,3)

def threshold(key,payload):
    # Find the original return by position instead of the old gallery
    # box index. Maintain all surveyed approach widths and landings.
    if key not in entry_rooms.FRONTS:
        return entry_rooms.refit(key,payload)
    old=entry_rooms.FRONTS[key]
    _,x,w,t=old
    config,data=entry_rooms.header(payload)
    import numpy as np
    rows=np.frombuffer(data,'<f4').reshape(-1,20)[:config[0][0]]
    slot,=[i for i,r in enumerate(rows) if r[5]>2.2 and abs(r[10]-.12)<.001 and
           abs(r[7]-.5*r[5])<.001 and abs(r[3]-x)<(w+r[0])*.5 and -r[11]<2]
    entry_rooms.FRONTS[key]=(slot,x,w,t)
    try:
        return entry_rooms.refit(key,payload)
    finally:
        entry_rooms.FRONTS[key]=old


def public_objects(home,r,f):
    """Independent layers for water tanks, parking ramps, stands and displays."""
    props=[x for x in home.h.get('里面的东西',[]) if x['层']==f+1]
    for col in r.get('柱',[]):
        if col['料']=='gl':continue  # surveyed clearance for a tank below
        d=2*col['半径']
        home.box(col['u'],col['v'],col['高']/2,d,d,col['高'],col['料'],
                 ib.PLASTER,solid=True,kind=0 if col.get('方') else 1)
    for obj in props:
        home.totals['public_details']+=1
        kind=obj['东西']
        raw=obj.get('料',obj.get('颜色','#cbc7c4'))
        col=raw.split('#')[-1] if '#' in raw else '7cabb4'
        z=obj.get('底',0)
        h=obj.get('高',0)
        if kind=='方块':
            home.board(obj['范围'],z,h,col,ib.PLASTER)
        elif kind=='球':
            d=2*obj['半径']
            home.box(obj['u'],obj['v'],z,d*obj.get('大小',1),d,d,col,ib.PLASTER,kind=3)
        elif kind=='圆柱':
            d=2*obj['半径']
            if raw=='gl':
                # Glass surround represented by its retaining hoops;
                # leave the water visible through the drum.
                for ht in [z+.045,z+h-.045]:
                    home.box(obj['u'],obj['v'],ht,d,d,.09,'6e8791',ib.COPPER,kind=1)
            else:
                home.box(obj['u'],obj['v'],z+h*.5,d,d,h,col,ib.PLASTER,
                         kind=4 if obj.get('上半径') else 1,solid=z<1.82)
        elif kind=='杆':
            home.rod(obj['起点'],obj['终点'],obj['半径'],col,ib.COPPER)
        elif kind=='斜面':
            # A sheared box, exact top corners and a vertical 14 cm skirt.
            a,b,c,d=obj['点']
            home.add(0,(b[0]-a[0],0,d[0]-a[0],(a[0]+c[0])/2,
                        b[2]-a[2],.14,d[2]-a[2],home.z+(a[2]+c[2])/2-.07,
                        a[1]-b[1],0,a[1]-d[1],-(a[1]+c[1])/2),col,ib.PLASTER,None,True)
        elif kind=='栏杆':
            p,q=obj['起点'],obj['终点']
            home.collider.append([*p,*q,home.z+z])
            for ht in (.54,h):
                home.rod((*p,z+ht),(*q,z+ht),.032,col,ib.COPPER)
            n=max(1,ceil(dist(p,q)/obj['间距']))
            for i in range(n+1):
                x,y=[s+(t-s)*i/n for s,t in zip(p,q)]
                home.rod((x,y,z),(x,y,z+h),.031,col,ib.COPPER)
        else:
            raise ValueError(kind)
