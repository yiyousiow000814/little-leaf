"""Steps with surveyed landings. All elevations and chainages are map metres."""
import json
from math import atan2, ceil, pi

import numpy as np
import shapely as sh

from mesh import Frame


def _frame(a, b, key="Stone"):
    return Frame(*a, atan2(b[1]-a[1], b[0]-a[0]), key)


def _patch(t,f,extent):
    # Work in the same local axes as the treads. A single grid cell of
    # clearance also keeps the triangles on the uphill side below their lip.
    x0,y0=t.bounds[:2]
    i,j=round(f.x-x0),round(f.y-y0)
    sl=np.s_[j-extent:j+extent+1,i-extent:i+extent+1]
    gy,gx=np.mgrid[sl]
    x,y=gx+x0-f.x,gy+y0-f.y
    return sl,x*f.c+y*f.s,y*f.c-x*f.s


def _cut(t,f,length,rise,width):
    sl,x,y=_patch(t,f,ceil(length)+5)
    delta=np.maximum(-x,x-length)
    mask=t._fade(delta,.82,1.85)*t._fade(abs(y),width/2+.8,width/2+2.1)
    ceiling=f.h+np.clip(x/length,0,1)*rise-.26
    z=t._bed[sl]
    z+=mask*np.minimum(0,ceiling-z)
    t._surface[sl]+=mask*(ceiling+.23-t._surface[sl])


def adjust_house(t,records):
    from reg_homes import frontage
    p,g=next((p,g) for p,g in t._rows('房子') if p['id']==8132)
    datum=next(z for k,z,*_ in json.loads((t._dir/'房子高度.json').read_bytes())['房子'] if k==8132)
    t.snow_floors[8132]=datum
    t.sheepfold=frontage(p,g,{8132:[datum]})['f']
    for row in records:
        if row['id']==8132:
            row.update(corrected=datum,surface='sheepfold_straight')


def _prepare_porch(t):
    f=t.sheepfold
    sl,u,v=_patch(t,f,10)
    # The garden gate is 3.75 m from this door. The bottom step must
    # finish inside it. Tie the apron into the uphill walk, not the lane.
    apron=t._fade(abs(u),.97,3.7)*t._fade(abs(v-4.05),.52,1.76)
    for field,z in ((t._road,271.09),(t._surface,271.21),(t._bed,270.98)):
        field[sl]+=apron*(z-field[sl])
    clear=t._fade(abs(u),1.19,2.15)*t._fade(abs(v-2.1),2.1,2.85)
    limit=f.h-.19-np.clip((v-.44)/3.3,0,1)*1.79
    for field in (t._surface,t._bed):
        field[sl]+=clear*np.minimum(0,limit-field[sl])


def porch(door,t):
    # This component travels with the chalet, including both stringers.
    f=door.sub(0,0,-1.79,pi/2,'Timber')
    _boards(f,0,.50,-.80,.80,1.79)
    _flight(f.sub(3.75,0,0,pi),3.3,1.79,11,1.60,wood=True)
    f.sub(0,0,key='Stone').b(3.954,0,-.154,.435,1.60,.30,'adaeab',True)
    for side in (-.67,.67):
        for u in (.39,1.69,3.41):
            bottom=t.ground(*f.at(u,side)[:2])-f.h-.12
            top=(3.75-u)*1.79/3.3-.12
            f.b(u,side,(top+bottom)/2,.107,.107,top-bottom,'695043')


def _rows(D):
    return json.loads((D/'地图/道路高度.json').read_bytes())['道路']


def prepare(D,t):
    t.special_steps={}
    if D.name not in ('雪山村庄','小叶镇','竹里村'):return
    data=json.loads((D.parent/'共用/新加的台阶.json').read_bytes())
    item=next(r for r in data if r['地方']==D.name)
    rows=_rows(D)
    route=item['路']
    assert rows[route]['种类']=='path'
    t.special_steps[route]=item
    if D.name!='雪山村庄':
        f=_frame(item['下'],item['上'])
        # The early market entry starts within a curved street polygon.
        # Keep the first step behind all three metres of its frontage.
        offset=1.50 if D.name=='小叶镇' else .41
        item['start']=f.sub(offset,0)
        _cut(t,item['start'],item['级数']*item['级深'],item['上'][2]-f.h,item['宽'])
        return
    _prepare_porch(t)
    tower=Frame(*item['中心'],item['底高'],item['长边方向角'],'Timber')
    item['frame']=tower
    sl,u,v=_patch(t,tower,8)
    mask=t._fade(abs(u),3.51,4.67)*t._fade(abs(v),1.92,2.98)
    for field in (t._bed,t._surface):
        field[sl]+=mask*(tower.h-.105-field[sl])
    profiles=json.loads((D/'房子设计/街道台阶.json').read_bytes())
    plans={p['路']:p for p in profiles}
    # Longest zigzag on route 43 is the cliff above the eastern gorge.
    flights=max(plans[43]['之字石阶'],key=len)
    t.cliff=flights
    for r in flights:
        a,b=r['下'],r['上']
        _cut(t,_frame(a,b),r['级数']*.3,b[2]-a[2],1.7)
        _cut(t,_frame(b,r['平台到']),np.linalg.norm(np.subtract(r['平台到'],b[:2])),0,1.7)
    t.cable_path=sh.LineString(rows[route]['线形'])
    t.cable_runs=plans[route]['全宽'][0]
    for a,b,n in _approach(t):
        _cut(t,_frame(a,b),np.linalg.norm(b[:2]-a[:2]),b[2]-a[2],2.2)


def _approach(t):
    # Sample the centreline at the survey station of each landing.
    axis=t.cable_path
    runs=t.cable_runs
    z=378.80
    s=axis.length
    def point(d,h):
        p=axis.interpolate(d)
        return np.array([p.x,p.y,h])
    for i,row in enumerate(runs['台阶']):
        a,b=row['从'],row['到']
        h=(runs['台阶'][i+1]['下面平台海拔'] if i+1<len(runs['台阶'])
           else runs['最上面平台海拔'])
        if i:yield point(s,z),point(a,z),0
        yield point(a,z),point(b,h),row['级数']
        s,z=b,h
    yield point(s,z),point(runs['到'],z),0


def _boards(f,x0,x1,y0,y1,h):
    n=ceil((x1-x0)/.25)
    w=(x1-x0)/n
    for i in range(n):
        f.b(x0+(i+.5)*w,(y0+y1)/2,h-.047,w-.004,y1-y0,.094,
            ('ad805d','b88a62','b4855f')[i%3],True)
    f.b((x0+x1)/2,(y0+y1)/2,h-.115,x1-x0,y1-y0,.064,'704930')


def _rails(f,a,b,height=1.10,chain=False):
    # Plumb posts. Split a sloping handrail only at the posts.
    material='Iron' if chain else 'Timber'
    q=f.sub(0,0,key=material)
    shade='454f5b' if chain else '694531'
    n=max(1,ceil(np.linalg.norm(np.subtract(b,a))/1.88))
    posts=np.linspace(a,b,n+1)
    for i,(x,y,h) in enumerate(posts):
        q.b(x,y,h+height/2-.065,.082,.082,height+.13,shade,True)
        q.b(x,y,h+height-.042,.104,.104,.087,'ad8a55' if chain else 'bf9060')
        if not i:continue
        prev=posts[i-1]
        if not chain:
            for z,r in ((height-.046,.055),(height*.43,.033)):
                q.rod(prev+[0,0,z],posts[i]+[0,0,z],r,shade,n=6)
            continue
        line=np.linspace(prev,posts[i],11)
        line[:,2]+=height-.058-.129*np.sin(np.linspace(0,pi,len(line)))
        for j,(c,d) in enumerate(zip(line,line[1:])):
            # Alternate the plane of the forged links. Endpoints overlap.
            v=(d-c)*.56
            u=np.array((0.,.029,0.)) if j%2 else np.array((0.,0.,.029))
            mid=(c+d)/2
            pts=[mid-v,mid-.69*v+u,mid+.69*v+u,mid+v,mid+.69*v-u,mid-.69*v-u]
            # Bevelled silhouettes for these small links, rather than
            # six cylinders (and their internal caps) per link.
            rim=[mid+(p-mid)*.60 for p in pts]
            for k,w in enumerate(pts):
                q.q(pts[k-1],w,rim[k],rim[k-1],shade if k%3 else '737c80')


def _flight(f,length,rise,n,width,wood=False,chain=False,sides=(-1,1),depth=.58,relief=0.):
    step=length/n
    dh=rise/n
    colour=('b88654','af815d','b48258') if wood else ('b6b4aa','c0beb1','b8b5ae')
    # At a tight dogleg shorten only the inside ends of the first
    # stones. Preserve the survey line, full run, and both landing levels.
    def inset(x):
        return relief*np.clip((1.94-x)/.68,0,1)
    for i in range(n):
        z=(i+1)*dh
        x=(i+.5)*step
        if wood:
            f.b(x,0,z-.046,step-.002,width,.092,colour[i%3],True)
            f.b(i*step+.028,0,z-dh/2-.053,.026,width-.031,dh,'845c41')
        else:
            cut=inset(i*step)
            w=width-abs(cut)
            f.b(x,-cut/2,z-.052,step,w,.104,colour[i%3],True)
            f.b(x,-cut/2,z-.095-depth/2,step,w-.021,depth,'888888',True)
            f.b(i*step+.033,-cut/2,z+.002,.063,w-.093,.006,'d6d4c9')
    if wood:
        for y in (-width*.41,width*.41):
            f.rod((0,y,-.087),(length,y,rise-.087),.092,'684930',n=4)
    for sign in sides:
        y=sign*(width/2-.042)
        if sign*relief>0:
            bend=(1.40,y-relief,1.40*rise/length)
            _rails(f,(.062,y-relief,dh),bend,chain=chain)
            _rails(f,bend,(length-.062,y,rise),chain=chain)
        else:
            _rails(f,(.062,y,dh),(length-.062,y,rise),chain=chain)


def _tower(t,c,counts):
    f=c['frame']
    n=c['几段']
    rise=(c['顶高']-c['底高'])/n
    frame='644131'
    # The two clear lanes are each 1.20 m. The downhill opening is in
    # the east landing and the path enters on the upper west landing.
    for i in range(n):
        s=1 if i%2 else -1
        flight=f.sub(-s*1.65,s*.65,i*rise,0 if s>0 else pi)
        _flight(flight,3.3,rise,11,1.296,wood=True)
        counts['treads']+=11
    for i in range(n+1):
        x=2.325 if i%2==0 else -2.325
        sign=1 if x>0 else -1
        h=rise*i
        _boards(f,x-.675,x+.675,-1.30,1.30,h)
        _rails(f,(sign*2.94,-1.24,h),(sign*2.94,1.24,h))
        for side in (-1,1):
            if (i==0 and side==1) or (i==n and side==-1):continue
            _rails(f,(sign*1.71,side*1.24,h),(sign*2.86,side*1.24,h))
        for u in (sign*1.72,sign*2.91):
            f.b(u,0,h-.206,.171,2.60,.14,frame)
        # Both outside landings have the last flight on the northern track.
        if i in (0,n):_rails(f,(sign*1.71,.08,h),(sign*1.71,1.17,h))
    for x in (-2.91,-1.72,1.72,2.91):
        h=(n if x<0 else n-1)*rise-.16
        for y in (-1.216,1.216):
            f.b(x,y,h/2-.15,.165,.165,h+.30,frame)
            f.sub(0,0,key='Stone').b(x,y,.06,.27,.27,.46,'84898b')
        # Only brace the outside faces. The two inner planes are the
        # entry and exit of each flight and must remain completely open.
        if abs(x)<2:continue
        for i in range(0,n-2,2):
            y=1.21 if i%4 else -1.21
            f.rod((x,y,i*rise),(x,-y,(i+1.75)*rise),.076,'936a48',n=4)
    # Dry stone back wall, held apart from the uphill flight and entrance.
    wall=f.sub(0,0,key='Stone')
    for j in range(30):
        for i in range(6):
            wall.b(-2.49+i,-1.495,j*.413+.053,.998,.29,.411,
                   ('8c8f8a','969994','979993','8e908d')[(i*3+j)%4],True)
    wall.b(0,-1.496,12.334,6.014,.34,.113,'c9cccb')
    # The upper trail doglegs sharply into the west landing. Give this
    # bend a stone foundation down to the street, with an open inner edge.
    h=c['顶高']-f.h
    wall.b(-1.56,-2.628,h/2-.155,2.94,2.026,h+.218,'91948f',True)
    wall.b(-1.56,-2.464,h-.048,2.94,2.338,.096,'b3b6af',True)
    _rails(f,(-2.98,-3.58,h),(-2.98,-1.37,h))
    _rails(f,(-1.67,-1.38,h),(-.15,-1.38,h))
    _rails(f,(-.15,-1.38,h),(-.15,-3.08,h))
    _boards(f,1.65,2.98,1.3,1.69,0)
    counts['switchback_flights']=n


def _stone_walk(a,b,n,width,depth,chains=False,prev=None):
    f=_frame(a,b)
    length=np.linalg.norm(np.subtract(b[:2],a[:2]))
    if n:
        relief=0.
        if prev is not None:
            dx,dy=np.subtract(prev[:2],a[:2])
            gap=dy*f.c-dx*f.s
            if dx*f.c+dy*f.s>0:
                relief=np.sign(gap)*np.clip(1.225-abs(gap),0,.39)
        _flight(f,length,b[2]-a[2],n,width,chain=chains,depth=depth,relief=relief)
    else:
        f.b(length/2,0,-depth/2,length+.024,width,depth,'aaaead',True)
        if width<2:
            # Fill the outer wedge of a dogleg. Centre-line lengths are
            # rounded to centimetres; also overlap both neighbouring runs.
            f.rod((length,0,-depth),(length,0,-.002),width*.49,'aaaead',n=12,solid=True)


def build(D,t,counts):
    if D.name not in ('小叶镇','竹里村','雪山村庄'):return
    for item in t.special_steps.values():
        if D.name=='雪山村庄':
            _tower(t,item,counts)
            for a,b,n in _approach(t):
                foot=min(t.ground(*xy[:2]) for xy in (a,b))
                depth=max(1.35,max(a[2],b[2])-foot+.70)
                _stone_walk(a,b,n,2.20,depth)
                counts['treads']+=n
            base=t.cliff[0]['下']
            foot=_frame(base,t.cliff[0]['上'])
            foot.rod((0,0,-1.0),(0,0,-.003),1.03,'a4a59e',n=12,solid=True)
            prev=None
            for row in t.cliff:
                a,b=row['下'],row['上']
                end=[*row['平台到'],b[2]]
                _stone_walk(a,b,row['级数'],1.70,2.75,True,prev)
                prev=b
                _stone_walk(b,end,0,1.70,2.75)
                counts['treads']+=row['级数']
            counts['chain_flights']=len(t.cliff)
        else:
            n=item['级数']
            # The survey has rounded path corners and a straight stair edge.
            # Close that centimetre-wide crack with a continuous sill stone.
            item['start'].b(-.259,0,-.151,.54,item['宽'],.306,'b4b2a8',True)
            _flight(item['start'],n*item['级深'],item['上'][2]-item['下'][2],n,item['宽'],
                    sides=(1,) if D.name=='竹里村' else (-1,1),depth=.92)
            cap=item['start'].sub(n*item['级深'],0,item['上'][2]-item['下'][2])
            # Upper landing tapers out gently at existing yard grade.
            cap.b(.47,0,-.411,.96,item['宽'],.817,'b4b2a8',True)
            h=item['宽']/2
            for y1,y2 in zip(np.linspace(-h,h,7),np.linspace(-h,h,7)[1:]):
                def edge(x,y):
                    u,v,_=cap.at(x,y)
                    return x,y,t.ground(u,v)-cap.h
                cap.q((.94,y1,-.004),edge(1.84,y1),edge(1.84,y2),(.94,y2,-.004),'b4b2a8',True)
            counts['treads']+=n
            counts['stair_runs']+=1
