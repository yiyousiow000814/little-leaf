"""Movable, survey-aligned buildings. Local +Y faces the street, Z is up.

configure() associates separate map fixtures and suppresses windows on party
walls. build() emits directly into the caller's current mesh batch. The same
frontage() is used by the merchandising pass, including on oblique lots.
"""
from collections import defaultdict
from math import atan2, ceil, cos, dist, hypot, pi, sin, sqrt, tau
from random import Random

import shapely as sh
from shapely.geometry import LineString, Point, Polygon

from mesh import Frame, shade


CREAM='f7ebcf'
OAK='805337'
DARK='593d32'
IRON='404847'
STONE='c3ad90'
GLAZE=('89a6aa','8fa8a3','7899a2','9eb0a7')
FASCIAS=('39695a','9e5241','bd8c43','567a91','5d7958','99654b')
SPECIAL={17369:'305649',17441:'1f4038',17446:'5f9c86',17447:'b07d49'}
TRADE={'楼下店铺，楼上住家','店铺','花店','修理铺','餐厅','杂货店','服装店','面包店','旧书店',
       '小吃铺','茶馆','药铺','点心铺','水果铺','文具店','理发店','手工作坊','房屋行',
       '银行','出租车调度站','牙科诊所','钢琴教室','早餐店','邮局','甜点店','电台','点灯人的工作间'}
_owners=[]
_footprints=None
_fixtures=defaultdict(list)
_colours={}


def is_shop(p):
    return (p['kind'] in ('shop','market') or p['id'] in SPECIAL or
            p['id'] in (13296,13297) or p.get('use') in TRADE)


def configure(houses,objects):
    global _owners,_footprints
    _owners=[p['id'] for p,g in houses]
    _footprints=sh.STRtree([g for p,g in houses])
    _fixtures.clear()
    _colours.clear()
    _colours.update(SPECIAL)
    if not houses:return
    for p,g in objects:
        if p['kind'] in ('bstep','gdoor','roofsun','roofgear','roofgarden'):
            owner=_owners[_footprints.nearest(g)]
            _fixtures[owner].append((p,g))
    # Greedy colouring over neighbouring shop parcels, including outlets
    # classified on the survey as houses with a commercial ground floor.
    for p,g in sorted(houses,key=lambda row:row[0]['id']):
        k=p['id']
        if not is_shop(p) or k in SPECIAL:continue
        near=_footprints.query(g,predicate='dwithin',distance=3.)
        used={_colours.get(_owners[i]) for i in near}
        _colours[k]=Random(k*313).choice([c for c in FASCIAS if c not in used] or FASCIAS)


def layer(f,key):
    return f.sub(0,0,key=key)


def edges(g):
    rows=[]
    for part in sh.get_parts(g):
        if part.geom_type!='Polygon':continue
        pts=list(sh.orient_polygons(part.simplify(.057),exterior_cw=True).exterior.coords)
        rows.extend(LineString((a,b)) for a,b in zip(pts,pts[1:]) if dist(a,b)>.017)
    return rows


def along(edge,base,key='Walls'):
    (x,y),(u,v)=edge.coords
    return Frame(x,y,base,atan2(v-y,u-x),key)


def frontage(p,g,levels,_edges=None):
    """Return door datum, limits and clear display spans in local metres."""
    k=p['id']
    base=levels[k][0]
    a=p['parts'][0]
    rows=_edges if _edges is not None else edges(g)
    centre=Frame(a['x'],a['y'],base,a['angle'])
    target=Point(p.get('door',centre.at(0,a['d']/2)[:2]))
    wall=min((e for e in rows if e.length>1.65),key=target.distance,default=max(rows,key=lambda e:e.length))
    x=wall.project(target) if p.get('door') else wall.length*.5
    left,right=-x,wall.length-x
    f=along(wall,base,'Timber').sub(x,0)
    trade=is_shop(p)
    wide=p['kind'] in ('ware','barn') and k not in (13312,13335,13340,13341,13413)
    w=3.69 if wide else 1.36 if trade else 1.136
    if k in (2268,2271,13326,13498):w=2.86
    if k==17369:w=1.8
    w=p.get('design',{}).get('门宽',w)
    w=min(w,max(.72,2*min(-left,right)-.211))
    # A shop and a garage may share one frontage. Limit only the commercial
    # joinery and merchandise to the space beside the garage, not the storey.
    reserved=fixture_runs(p,rows,dict(left=left,width=w,shop=trade,edge=wall))
    if trade:
        for lo,hi,aux in reserved[wall]:
            if not aux:continue
            if hi<x:left=max(left,hi-x+.048)
            elif lo>x:right=min(right,lo-x-.048)
            elif aux[1]>x:right=w*.5+.173
            else:left=-w*.5-.173
    bays=[]
    for i,j in ((left+.23,-w*.5-.129),(w*.5+.129,right-.23)):
        if j-i<.52:continue
        n=ceil((j-i)/4.4)
        for m in range(n):
            bays.append((i+(j-i)*m/n+.04,i+(j-i)*(m+1)/n-.04))
    if k==17441:bays=[(-2.81,-.72),(.72,2.81)]
    opened=k==17447 or p.get('street')=='匠人巷' or p.get('use')=='手工作坊'
    return dict(f=f,left=left,right=right,width=w,base=base,reach=1.3,bays=bays,
                color=_colours.get(k,SPECIAL.get(k,FASCIAS[k%len(FASCIAS)])),
                open=opened,edge=wall,shop=trade,reserved=reserved)


def quad(f,x,y,z,w,h,c,solid=False):
    """A front-facing rectangle. Use for glazing and paint, not thick members."""
    l,r=x-w*.5,x+w*.5
    b,t=z-h*.5,z+h*.5
    f.q((l,y,b),(l,y,t),(r,y,t),(r,y,b),c,solid)


def trim(f,x,y,z,w,h,d,c):
    # Outside faces of a return. The unseen back and lower edge need no mesh.
    quad(f,x,y+d,z,w,h,c)
    a,b=x-w*.5,x+w*.5
    l,u=z-h*.5,z+h*.5
    f.q((a,y,u),(b,y,u),(b,y+d,u),(a,y+d,u),c)
    for X in (a,b):
        f.q((X,y,l),(X,y+d,l),(X,y+d,u),(X,y,u),shade(c,.81))


def cut(spans,lo,hi):
    return [(a,b) for l,r in spans for a,b in ((l,min(r,lo)),(max(l,hi),r)) if b-a>.015]


def free(f,x,y,k):
    if _footprints is None:return True
    return all(_owners[i]==k for i in _footprints.query(Point(f.at(x,y)[:2]),predicate='intersects'))


def porch(info,k,shade_colour,roof_colour):
    """Small bracket-supported door hood or a masonry reveal, with a wall light."""
    f=info['f']
    w=info['width']+.504
    if min(info['right'],-info['left'])<w/2:return
    timber=layer(f,'Timber')
    if k%5 in (0,1,4) and free(f,0,.786,k):
        roof=layer(f,'Roofs')
        reach=.594 if k%5==0 else .76
        for i in range(3):
            y=reach*i/3
            z=2.81-i*.081
            v=reach*(i+1)/3
            roof.q((w*.5,y,z),(-w*.5,y,z),(-w*.5,v,z-.064),(w*.5,v,z-.064),roof_colour)
            quad(timber,0,v,z-.095,w,.062,shade_colour)
        for side in (-1,1):
            x=side*(w/2-.181)
            timber.rod((x,.092,2.074),(x,reach-.082,2.532),.047,OAK,n=4)
            timber.rod((x,0,2.726),(x,reach,2.531),.059,DARK,n=4)
    else:
        masonry=layer(f,'Stone')
        trim(masonry,0,.034,2.446,w,.154,.183,'deceb0')
        for sign in (-1,1):
            trim(masonry,sign*(w*.5-.098),0,.214,.174,.428,.204,'c3b398')
    s=1 if info['right']>-info['left'] else -1
    light=f.sub(s*(w*.5+.076),.201,1.86,key='Iron')
    light.b(0,-.105,.125,.056,.238,.045,IRON)
    light.rod((0,0,.092),(0,0,.194),.131,IRON,.042,5)
    layer(light,'PorchLight').rod((0,0,-.117),(0,0,.092),.074,'ffce89',.092,5)


def fixture_runs(p,rows,front):
    """Reserve the entrance first, then back steps and folding garage doors."""
    if 'reserved' in front:return front['reserved']
    taken=defaultdict(list)
    k=p['id']
    entry=front['edge']
    at=-front['left']
    half=front['width']*.5+.194
    taken[entry].append((at-half,at+half,None))
    for prop,pt in sorted(_fixtures.get(k,()),key=lambda r:r[0]['kind']=='bstep'):
        if prop['kind'] not in ('gdoor','bstep'):continue
        garage=prop['kind']=='gdoor'
        wanted=3.05 if garage else 1.11
        vector=(cos(prop['angle']),sin(prop['angle']))
        options=[]
        for edge in rows:
            if edge.length<1.04 or (front['shop'] and not garage and edge==entry):continue
            f=along(edge,0)
            align=f.s*vector[0]-f.c*vector[1] if garage else abs(f.c*vector[0]+f.s*vector[1])
            spans=[(.085,edge.length-.085)]
            for l,r,_ in taken[edge]:spans=cut(spans,l,r)
            for l,r in spans:
                width=min(wanted,r-l-.16)
                if width<(.9 if garage else .66):continue
                x=max(l+width*.5+.08,min(r-width*.5-.08,edge.project(pt)))
                score=edge.interpolate(x).distance(pt)+1.36*(wanted-width)+(.56 if garage else .18)*(1-align)
                options.append((score,edge,x,width))
        if options:
            _,edge,x,w=min(options,key=lambda r:r[0])
            # Where a gate symbol coincides with the door mark on a short
            # frontage, use a pedestrian wicket within the folding doors.
            if (garage and entry.distance(pt)<.32 and (w<2.24 or edge!=entry)
                    and min(at,entry.length-at)>1.33):
                edge=entry
                w=min(wanted,entry.length-.208)
                side=-1 if edge.project(pt)<at else 1
                x=max(.104+w/2,min(entry.length-.104-w/2,at+side*(w/2-half)))
            taken[edge].append((x-w*.5-.077,x+w*.5+.077,(prop['kind'],x,w)))
    return taken


def folding_gate(f,x,w,door_x,opening):
    q=layer(f,'Timber')
    trim(q,x,.008,2.652,w+.132,.157,.174,DARK)
    for lo,hi in ((x-w/2,door_x-opening/2-.148),(door_x+opening/2+.148,x+w/2)):
        if hi-lo<.064:continue
        n=ceil((hi-lo)/.207)
        for i in range(n):
            left=lo+(hi-lo)*i/n
            u=left+(hi-lo)*.5/n
            quad(q,u,.068,1.318,(hi-lo)/n-.005,2.576,shade(OAK,.932+.083*sin(i*2.3)))
            quad(layer(q,'Windows'),u,.08,1.896,(hi-lo)/n-.032,.329,'809797')
        for z in (.241,1.566,2.319):quad(q,(lo+hi)/2,.093,z,hi-lo,.104,'be9064')

def landing(f,w,z,shop=False,back=False):
    """Individual treads, over a continuous walkable collision plane."""
    width=1.2 if back else max(1.49,min(w+.58,3.4))
    start=.29 if shop else .172
    end=.74 if back else 1.29
    q=layer(f,'Stone')
    def drop(y):
        return f.h-z(*f.at(0,y)[:2])
    dh=drop(end)
    if not shop and not back and abs(dh)>.7:
        end=min(2.25,max(1.32,abs(dh)*1.48))
        dh=drop(end)
    if abs(dh)<.11:
        end=.73 if back else .64
        dh=drop(end)
    count=max(1,min(12,ceil(abs(dh)/.159)))
    depth=(end-start)/count
    l,r=-width/2,width/2
    q.b(0,start/2,-.134,width,start+.069,.266,STONE,True)
    if abs(dh)<.048:
        q.b(0,(end+start)*.5,-.09,width,end-start,.175,'d4c4a7',True)
        return
    for i in range(count):
        y=start+i*depth
        h=-dh*(i+.5)/count
        bot=min(0,-dh)-.237
        trim(q,0,y,(h+bot)*.5,width,h-bot,depth,shade(STONE,1+.054*(i%2)))
    # Only the slanted top is solid. It sits between adjacent treads.
    q.q((l,start,-.024),(r,start,-.024),(r,end,-dh-.024),(l,end,-dh-.024),'ada088',True)


def door(f,w,tone,wide=False,shop=False):
    h=2.78 if wide else 2.335 if shop else 2.222
    timber=layer(f,'Timber')
    q=layer(f,'Iron' if wide else 'Paint')
    quad(timber,0,.035,h*.5,w+.232,h+.193,DARK)
    quad(q,0,.054,h*.5,w,h,tone,True)
    for x in (-1,1):
        trim(timber,x*(w*.5+.043),0,h*.5,.119,h+.057,.14,DARK)
    trim(timber,0,0,h+.043,w+.362,.165,.182,shade(tone,1.1))
    glass=layer(q,'Windows')
    if wide:
        n=ceil(w/.225)
        for i in range(n):
            x=w*((i+.5)/n-.5)
            quad(q,x,.072,1.36,w/n-.013,2.712,shade(tone,.95+.079*sin(2.4*i)))
            quad(glass,x,.08,2.06,w/n-.04,.358,'869d9d')
        for u in (.28,1.66,2.521):quad(timber,0,.09,u,w,.126,OAK)
        quad(timber,0,.097,h*.5,.079,h,DARK)
        return
    n=2 if w>1.59 else 1
    for i in range(n):
        span=w/n
        x=span*(i+.5)-w*.5
        quad(q,x,.071,.517,span-.22,.581,shade(tone,.768))
        quad(q,x,.084,.517,span-.302,.51,shade(tone,.982))
        quad(timber,x,.074,1.536,span-.18,.982,CREAM)
        quad(glass,x,.085,1.536,span-.253,.899,'7f989a')
        quad(timber,x,.094,1.536,.043,.92,CREAM)
        quad(timber,x,.094,1.614,span-.221,.042,CREAM)
        layer(q,'Iron').b(x+(1 if not i else -1)*(span/2-.099),.128,.965,.069,.078,.095,'cba158')
    if n==2:quad(timber,0,.101,1.14,.076,2.28,DARK)


def window(f,x,z,w,h,colour,frame,glass,detail=0):
    q=layer(f,'Paint')
    quad(q,x,.037,z,w+.2,h+.201,'604838')
    quad(q,x,.056,z,w+.124,h+.133,frame)
    quad(layer(q,'Windows'),x,.071,z,w,h,glass)
    quad(q,x,.082,z,.052,h+.047,frame)
    quad(q,x,.088,z+h*.092,w+.022,.05,frame)
    if detail:
        # Sill and shutters are modelled only on exposed elevations.
        trim(layer(f,'Stone'),x,.018,z-h*.5-.117,w+.349,.115,.216,'e1cba4')
        if detail>=2:
            for s in (-1,1):
                u=x+s*(w/2+.275)
                leaf=q.sub(u,.098,0,.104*s)
                quad(leaf,0,0,z,.339,h+.083,colour)
                for r in (-1,1):
                    quad(leaf,0,.011,z+h*r*.339,.341,.073,shade(colour,1.134))
        if detail>=3:
            trim(layer(f,'Timber'),x,.064,z-h*.5-.153,w*.92,.232,.277,OAK)
            for i in range(6):
                u=x+w*(i-2.5)*.131
                b=z-h*.5-.042
                c=('779349','bd654a','d49779','748540','d8a651','799854')[i]
                leaf=layer(f,'Shrubs')
                leaf.tri((u-.098,.254,b),(u,.292,b+.179+.046*sin(i)),(u+.098,.263,b),c)
                leaf.tri((u-.105,.313,b),(u,.215,b+.132),(u+.119,.319,b),shade(c,1.09))


def storefront(info,k):
    f=info['f']
    timber=layer(f,'Timber')
    glass=layer(f,'Glass')
    panes=layer(f,'Windows')
    colour=info['color']
    l,r=info['left'],info['right']
    span,mid=r-l,(l+r)/2
    width=info['width']
    clock=k==17441
    flower=k==17446
    opened=info['open']
    depth=4.55 if k==17447 else 3.64 if opened else 2.36 if flower else 1.95 if clock else .97
    ceiling=3.57 if flower else 2.873
    # Shopfronts occupy real recesses. An opaque backing behind the display
    # catches the light indoors while glass remains clear of the merchandise.
    timber.b(mid,-depth*.5,-.064,span,depth,.125,'b47b5c' if flower else 'a97854',True)
    if not flower:timber.b(mid,-depth*.5,ceiling,span,depth,.136,'805533')
    quad(timber,mid,-depth,ceiling*.5,span,ceiling,'74513c' if opened else '967154',True)
    quad(panes,mid,-depth+.021,1.719,span*.877,1.314,'755943')
    for x in (l+.081,r-.081):
        trim(timber,x,-.072,1.442,.179,2.94,.237,colour)
        if flower:
            glass.q((x,0,0),(x,-depth,0),(x,-depth,ceiling),(x,0,2.89),'b7ded0',True)
            timber.rod((x,0,2.89),(x,-depth,ceiling),.066,colour,n=5)
            for i in range(1,4):
                timber.b(x,-depth*i/4,1.438+.085*i,.071,.069,2.88+.169*i,colour)
        else:
            timber.q((x,0,0),(x,-depth,0),(x,-depth,ceiling),(x,0,ceiling),shade(colour,.82),True)
    trim(timber,mid,-.024,2.863,span+.026,.193,.208,colour)
    if opened:
        for s,x in ((1,l+.26),(-1,r-.26)):
            for j in range(3):
                q=timber.sub(x+s*j*.123,-.115,0,s*(1 if j%2 else -1)*1.19)
                trim(q,0,0,1.379,.38,2.747,.051,'b07d49' if k==17447 else colour)
                for z in (.738,1.99):quad(q,0,.059,z,.288,1.036,'e6cf9e')
            timber.rod((x,0,2.109),(x+.668*s,0,2.769),.083,OAK,n=4)
            timber.b(x,.161,2.785,.184,.281,.179,OAK)
        return
    door(f.sub(0,-.95 if clock else 0),width,colour,shop=True)
    if clock:
        for i in range(8):
            for j in range(5):
                x,y=.2*i-.8,-.2*j
                f.q((x,y,.003),(x,y-.2,.003),(x+.2,y-.2,.003),(x+.2,y,.003),'e2ceb0' if (i+j)%2 else '71574b')
        for sign in (-1,1):
            A,B=(.72*sign,-.95),(1.52*sign,0)
            timber.q((*A,0),(*A,.49),(*B,.49),(*B,0),colour,True)
            glass.q((*A,.49),(*A,2.349),(*B,2.349),(*B,.49),'c0d1cd',True)
            timber.q((*A,2.349),(*A,2.746),(*B,2.746),(*B,2.349),colour)
            for z in (.467,2.354):timber.rod((*A,z),(*B,z),.045,colour,n=5)
    if flower:
        quad(glass,mid,.008,2.613,span,.532,'b7ded0',True)
        for i in range(11):
            a,b=l+i*span/11,l+(i+1)*span/11
            glass.q((a,0,2.89),(a,-2.3,3.6),(b,-2.3,3.6),(b,0,2.89),'b7ded0')
            timber.rod((a,0,2.89),(a,-2.3,3.6),.052,colour,n=5)
        for i in range(14):
            a,b=pi*i/14,pi*(i+1)/14
            timber.rod((1.263*cos(a),.182,2.29+.43*sin(a)),(1.263*cos(b),.182,2.29+.43*sin(b)),.063,colour,n=6)
    if not flower:
        trim(timber,mid,.012,2.564,span,.432,.123,colour)
    for l,r in info['bays']:
        if clock:
            if r<0:r=-1.52
            else:l=1.52
        x,w=(l+r)*.5,r-l
        sill=.49 if clock else .55
        trim(timber,x,0,sill*.5,w+.083,sill,.103,colour)
        trim(timber,x,0,sill-.047,w+.112,.088,.181,'cfbc9f')
        quad(glass,x,.026,(sill+2.366)/2,w,2.366-sill,'a9c7c6',True)
        for u in (l,r):trim(timber,u,0,1.403,.104,2.754,.137,colour)
        quad(timber,x,.055,2.084,w,.049,colour)
        n=max(1,round(w/(.68 if flower else 1.279)))
        for j in range(1,n):quad(timber,l+w*j/n,.078,1.416,.042,1.872,colour)
        for j in range(max(1,round(w/.156))):
            u=l+.156*(j+.5)
            if u<r:quad(timber,u,.107,.213,.011,.395,shade(colour,.684))


def mix(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def roofs(p,base,h,total,info,wall,stucco,rng):
    k=p['id']
    trade=info['shop']
    for i,a in enumerate(p['parts']):
        tone=a['color']
        f=Frame(a['x'],a['y'],base,a['angle'],'Roofs')
        w,d=a['w'],a['d']
        if k==17446:
            # The conservatory takes the first 2.3 metres at street level.
            f=f.sub(0,1.15)
            d-=2.3
        kind=a['roof']
        high=h+(total-h)*(1 if not i else .783)
        if kind=='flat':
            iron=layer(f,'Iron')
            iron.b(0,0,(h+high)*.5,w+.227,d+.216,high-h-.068,tone)
            iron.b(0,0,high-.038,w+.384,d+.364,.076,shade(tone,.814))
            continue
        if kind in ('round','dome','cone'):
            round_roof(f,w,d,h,high,tone,kind=='cone')
            continue
        hip=kind=='hip'
        # Street gables span the narrow frontage. On detached dwellings the
        # longer axis is the spine, including the secondary return.
        if (k==17441 or d>w) and k!=17447:
            f=f.sub(0,0,0,pi/2)
            w,d=d,w
        if kind=='rafters':
            for j in range(14):
                x=w*(j/13-.5)
                for s in (-1,1):
                    layer(f,'Timber').rod((x,s*d*.5,h-.04),(x,0,high-.083),.087,OAK,n=4)
            layer(f,'Timber').b(0,0,high-.078,w,.156,.156,OAK)
            continue
        ext=.157 if trade else .326
        W,D=w/2+ext,d/2+ext
        ridge=max(.037,W-D) if hip else W
        low=h-.017
        top=high-.078
        fascia=info['color'] if trade else shade(tone,.704)
        if kind=='glass':f=layer(f,'Glass')
        if kind=='grassroof':f=layer(f,'Shrubs')
        if kind=='thatch':f=layer(f,'Straw')
        def panel(a,b,c,d):
            # Overlapping rows form a real profile. The roofs shader supplies
            # joints across a course without a triangle for every tile.
            n=max(3,min(16,round(dist(a,d)/.392)))
            glazed=kind=='glass'
            if glazed:n=1
            for row in range(n):
                l,r=mix(a,d,row/n),mix(b,c,row/n)
                u,v=mix(a,d,(row+1)/n),mix(b,c,(row+1)/n)
                if row and not glazed:
                    L,R=(*l[:2],l[2]-.022),(*r[:2],r[2]-.022)
                    f.q(L,R,r,l,shade(tone,.816))
                if row+1<n:
                    u,v=(*u[:2],u[2]-.022),(*v[:2],v[2]-.022)
                f.q(l,r,v,u,shade(tone,rng.uniform(.963,1.034)))
            if glazed:
                bars=layer(f,'Iron')
                for j in range(ceil(2*W/1.95)+1):
                    t=j/ceil(2*W/1.95)
                    bars.rod(mix(a,b,t),mix(d,c,t),.041,'767968',n=4)
        for side in (-1,1):
            reach=1. if k==17447 and side<0 else ext
            extent=d/2+reach
            lip=low-(.223 if reach>.9 else 0.)
            a1=(side*W,side*extent,lip)
            b1=(-side*W,side*extent,lip)
            c1=(-side*ridge,0,top)
            d1=(side*ridge,0,top)
            panel(a1,b1,c1,d1)
            side_frame=f.sub(0,side*extent,0,0 if side==1 else pi,key='Timber')
            quad(side_frame,0,.009,lip-.077,2*W,.154,fascia)
            side_frame.q((-W,0,lip-.154),(W,0,lip-.154),(W,-reach-.064,lip-.154),
                         (-W,-reach-.064,lip-.154),shade(fascia,.845))
            if not i and not hip and kind=='gable' and not trade and p['kind']=='house':
                if w>7.5 and k%6==1 and top-low>2.4 and cos(side_frame.a-info['f'].a)>.94:
                    # A dormer sits on the long pitch, with two cheeks that
                    # terminate in the existing roof, inside the ridge line.
                    slope=(top-low)/extent
                    run=1.588/slope
                    q=side_frame.sub(w*.144,-.46,lip+slope*.46)
                    quad(layer(q,wall),0,0,.493,1.554,.988,stucco)
                    layer(q,wall).tri((-.777,0,.987),(0,0,1.54),(.777,0,.987),stucco)
                    window(q,0,.463,.827,.685,fascia,CREAM,GLAZE[k%4])
                    for s in (-1,1):
                        q.tri((s*.777,0,0),(s*.777,0,.99),(s*.777,-.992/slope,.99),CREAM)
                        layer(q,'Roofs').q((s*.891,.115,.966),(0,.115,1.564),(0,-run,1.564),(s*.891,-run,.966),tone)
                        q.rod((s*.89,.115,.944),(0,.115,1.522),.043,fascia,n=4)
            if hip:
                l,u=(side*W,-side*D,low),(side*W,side*D,low)
                panel(l,u,d1,d1)
                for point in (l,u):
                    f.rod(point,d1,.071,shade(tone,.904),n=4)
                end=f.sub(side*W,0,0,-side*pi/2,key='Timber')
                quad(end,0,.008,low-.077,2*D,.154,fascia)
            else:
                end=f.sub(side*w*.5,0,0,-side*pi/2,key=wall)
                end.tri((-D,0,low),(0,0,top),(D,0,low),stucco)
                for sign in (-1,1):
                    reach=1. if k==17447 and sign<0 else ext
                    edge=(side*W,sign*(d/2+reach),low-(.223 if reach>.9 else 0))
                    apex=(side*W,0,top)
                    layer(f,'Timber').q(edge,apex,(*apex[:2],top-.156),(*edge[:2],edge[2]-.156),fascia)
                if not i and top-low>1.73 and d>4 and kind not in ('glass','grassroof') and free(end,0,.436,k):
                    if p['kind'] in ('ware','barn'):
                        for j in range(6):quad(end,0,.031,h+.576+j*.123,1.136,.078,DARK)
                    else:
                        window(end,0,h+(top-h)*.388,.806,.877,fascia,CREAM,rng.choice(GLAZE),1)
        layer(f,'Iron' if kind=='glass' else 'Roofs').b(0,0,high-.074,2*ridge,.17,.148,shade(tone,.845))
        if i==0 and p['kind'] in ('house','shop','cabin','public') and k not in SPECIAL and k%5!=2:
            x=(1 if k%2 else -1)*w*.241
            y=-d*.212
            chimney=layer(f,'Stone')
            chimney.b(x,y,(h+high)*.5-.159,.578,.494,high-h+.132,'ae9478')
            chimney.b(x,y,high-.116,.672,.601,.139,'d7bf99')
            chimney.b(x,y,high-.036,.423,.326,.069,'754e3b')


def round_roof(f,w,d,h,high,tone,cone=False):
    n=24
    rows=1 if cone else 7
    def pt(i,j):
        t=j/rows
        radius=1-t if cone else cos(t*pi*.5)
        a=i*tau/n
        return (w*.506*radius*cos(a),d*.506*radius*sin(a),h+(high-h)*sin(t*pi*.5))
    for j in range(rows):
        for i in range(n):
            f.q(pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1),shade(tone,.964+.032*(i%3)))


def fixtures(k,total,base):
    for p,pt in _fixtures.get(k,()):
        kind=p['kind']
        if kind in ('gdoor','bstep'):continue
        f=Frame(pt.x,pt.y,base+total,p['angle'],'Iron')
        if kind=='roofsun':
            for x in (-2,2):
                f.b(x,0,.151,.059,1.85,.29,'757f7b')
            for i in range(6):
                x=i*.73-2.19
                f.q((x,-.938,.19),(x+.702,-.938,.19),(x+.702,.938,.537),(x,.938,.537),'475c73')
                for j in range(1,5):
                    h=.19+.347*j/5
                    f.b(x+.351,-.938+1.876*j/5,h+.003,.69,.022,.017,'798896')
        elif kind=='roofgear':
            f.b(0,0,.347,6.4,2.4,.694,'a5aba6')
            for x in (-2,0,2):
                f.rod((x,0,.684),(x,0,.728),.846,'566162',n=12)
                for j in range(6):
                    f.b(x,0,.742,1.621,.033,.026,'879794',rot=j*pi/6)
        elif kind=='roofgarden':
            f.b(0,0,.092,7,4.4,.184,'7f644a')
            for j in range(-3,4):
                layer(f,'Shrubs').b(j,0,.306,.796,3.96,.28,'78964f')


def shelter(p,base,h,total,greenhouse):
    for a in p['parts']:
        w,d=a['w'],a['d']
        f=Frame(a['x'],a['y'],base,a['angle'],'Iron')
        tone='547375' if greenhouse else '85634a'
        if p['id']==2313:
            for i in range(10):
                x,y=w*.464*cos(i*tau/10),d*.464*sin(i*tau/10)
                f.b(x,y,h*.5,.186,.186,h,tone,True)
            return
        for side in (-1,1):
            for along in (True,False):
                s=f.sub(0,side*d/2,0,0 if side==1 else pi) if along else f.sub(side*w/2,0,0,-side*pi/2)
                L=w if along else d
                n=ceil(L/(2.539 if greenhouse else 4.963))
                s.b(0,0,h-.083,L,.14,.16,tone)
                for j in range(n):
                    x=L*(j/n-.5)
                    s.b(x,0,h*.5,.121,.137,h,tone,True)
                    if greenhouse:
                        if L==min(w,d) and j==n//2:continue
                        quad(layer(s,'Glass'),x+L/(2*n),0,h*.5,L/n,h,'c1dcd7',True)
                        for height in (.388,h*.5):quad(s,x+L/(2*n),.056,height,L/n,.097,tone)
                    elif along:
                        s.rod((x,0,h-.824),(x+.687,0,h-.112),.057,tone,n=4)


def tower(p,base,h,total):
    a=p['parts'][0]
    w,d=a['w'],a['d']
    kiln=p['kind']=='kiln'
    tank=p['id']==422
    f=Frame(a['x'],a['y'],base,a['angle'],'Iron' if tank or p['kind']=='silo' else 'Stone')
    if tank:
        for j in range(8):
            x,y=w*.343*cos(j*pi/4),d*.343*sin(j*pi/4)
            f.b(x,y,h*.5,.372,.372,h,'747e76',True)
            f.rod((x,y,.7),(w*.343*cos((j+1)*pi/4),d*.343*sin((j+1)*pi/4),h-.271),.113,'4b585b')
        f.rod((0,0,h-.3),(0,0,total-3.5),w*.397,'95a2a4',w*.495,24,True)
        h=total-3.5
    else:
        f.rod((0,0,-.54),(0,0,h),w*.5,'a06248' if kiln else 'a2a59e',n=24,solid=True)
    for z in (h-.421,h-.122):
        f.rod((0,0,z-.094),(0,0,z),w*.505,'614c3b' if kiln else '636e72',n=24)
    round_roof(layer(f,'Roofs'),w,d,h,total,a['color'],tank)

def parking_deck(p,base,h,total):
    a=p['parts'][0]
    w,d=a['w'],a['d']
    f=Frame(a['x'],a['y'],base,a['angle'],'Walls')
    for x in (-w*.488,0,w*.488):
        for j in range(8):
            y=d*(j/7-.5)*.979
            if j==7 and x==0:continue
            f.b(x,y,h*.5,.336,.362,h,'c3b7a6',True)
    for z in (3.12,h):
        f.b(0,0,z-.144,w,d,.288,'b6b2a9',True)
        for s in (-1,1):
            f.b(s*w*.492,0,z+.221,.186,d,.442,'a7a9a2')
            f.b(0,s*d*.496,z+.221,w,.16,.442,'a7a9a2')
            for j in range(8):
                f.b(s*w*.488,d*(j/7-.5)*.979,z+.22,.193,.285,.494,'c99746')
        layer(f,'Iron').b(0,0,z+.506,w,.035,.059,IRON)
    f.b(0,0,total-.057,w+.07,d+.07,.114,a['color'])
    for j in range(6):
        for side in (-1,1):
            f.b(side*w*.323,(j-2.5)*6,.049,5.32,.071,.043,CREAM)


def build(p,g,levels,z):
    k=p['id']
    kind=p['kind']
    base,storeys,h,total,_=levels[k]
    if kind=='footbridge':return
    if kind in ('kiln','silo') or k==422:
        tower(p,base,h,total)
        return
    if kind=='pdeck':
        parking_deck(p,base,h,total)
        return
    rng=Random(97*k)
    rows=edges(g)
    front=frontage(p,g,levels,rows)
    trade=front['shop']
    primary=front['f']
    timbered=(k in (426,17685,17693,17447) or p.get('street')=='旧楼巷' or
              (trade and p.get('street') in ('匠人巷','站前街') and k%4==0))
    school=kind=='school'
    industrial=kind in ('ware','barn')
    hut=kind in ('shed','cabin')
    brick=k%6==2
    w=front['width']
    wall='Stone' if brick else 'Walls'
    stucco='8a5444' if brick else rng.choice(('eee6d0','eee6d0','eae1cc','f0e4ca','ece2ce'))
    if hut:wall,stucco='Timber',rng.choice(('aa8664','8e7154','9b7659'))
    if industrial:wall,stucco='Stone' if k%3 else 'Walls',rng.choice(('ad957a','c4ae8d','b9b2a0'))
    if k in SPECIAL:
        wall='Stone' if k==17441 else 'Walls'
        stucco={17441:'6f4238',17446:'dfe3c9',17447:'f1e8d6',17369:'f2dfb6'}[k]
    if kind in ('canopy','greenhouse') or k in (2217,2313,13295,16743,16744,16747):
        shelter(p,base,h,total,kind=='greenhouse')
        roofs(p,base,h,total,front,'Glass' if kind=='greenhouse' else 'Timber','b3c9bf' if kind=='greenhouse' else OAK,rng)
        return
    tone=front['color'] if trade else rng.choice(('556e58','734936','904738','557780','697968','936237'))
    paint=CREAM if not timbered else 'efd9b5'
    glazing=rng.choice(GLAZE)
    reservations=fixture_runs(p,rows,front)
    if trade:
        storefront(front,k)
        landing(primary,w,z,True)
    else:
        door(primary,w,tone,w>2.55)
        if kind in ('house','cabin','flats'):porch(front,k,tone,p['parts'][0]['color'])
        landing(primary,w,z)
    if k==17446:
        # End the upper storey at the back of the glasshouse.
        clip=Polygon([primary.at(x,y)[:2] for x,y in ((-8,-2.3),(8,-2.3),(8,5),(-8,5))])
        rows=edges(g.difference(clip))
        front['edge']=min(rows,key=lambda e:e.distance(Point(primary.at(0,-2.3)[:2])))
    for edge in rows:
        f=along(edge,base,wall)
        L=edge.length
        mid=L*.5
        main=edge==front['edge']
        # Vertical walls and foundations share the footprint, including the
        # short returns on houses whose side wing is only a few metres wide.
        bottom=2.867 if trade and main else 0.
        if main and k==17446:bottom=3.46
        if main and trade:
            x=edge.project(Point(primary.x,primary.y))
            for l,r in ((0,x+front['left']),(x+front['right'],L)):
                if r-l>.02:quad(f,(l+r)*.5,0,bottom*.5,r-l,bottom,stucco,True)
        footing=layer(f,'Stone')
        actual=min(z(*f.at(x,0)[:2])-base for x in (0,mid,L))
        low=min(-.49,actual-.137)
        top=.008 if main or k==13326 else .326
        quad(footing,mid,0,(top+low)*.5,L,top-low,STONE,True)
        if k==13337:
            # Partly built infill and unfinished masonry at the new estate.
            for i in range(ceil(L/1.7)):
                width=L/ceil(L/1.7)
                z1=h*(.44+.53*rng.random())
                f.b((i+.5)*width,0,z1*.5,width,.245,z1,'bf7850',True)
            continue
        if k in (13326,13311) and not main and L>6.5:
            f=layer(f,'Windows')
            quad(f,mid,0,h*.5,L,h,glazing,True)
            for j in range(ceil(L/2)):
                quad(layer(f,'Iron'),L*j/ceil(L/2),.032,h*.5,.096,h,IRON)
            continue
        bottom=max(bottom,top)
        quad(f,mid,0,(h+bottom)*.5,L,h-bottom,stucco,True)
        if not main:quad(footing,mid,.009,.363,L,.073,'decba7')
        slots=[(0.,L)]
        for l,r,aux in reservations.get(edge,()):
            slots=cut(slots,l-.133,r+.133)
            if aux:
                fixture,x,span=aux
                garage=fixture=='gdoor'
                if garage and main:
                    door_x=edge.project(Point(primary.x,primary.y))
                    if l<=door_x<=r:
                        folding_gate(f,x,span,door_x,w)
                        continue
                q=f.sub(x,0)
                door(q,span,'8e6847' if garage else tone,garage)
                if not garage:landing(q,span,z,back=True)
        if L<1.36 or k==13346:continue
        if not main and not free(f,mid,.407,k):continue
        rich=main or trade
        framing=layer(f,'Timber')
        if timbered or school:
            for i in range(storeys):
                y=h-3*i-.148
                trim(framing,mid,.003,y,L,.152,.095,OAK)
            for x in (.083,L-.083):
                trim(framing,x,0,(bottom+h)*.5,.156,h-bottom,.137,OAK)
        if k==2259 and main:
            for l,r in slots:
                n=max(0,int((r-l)/4.66))
                for i in range(n):
                    door(f.sub(l+(r-l)*(i+.5)/n,0),3.83,'a54436',True)
            slots=[]
        if industrial and L>18 and not main:
            # Alternating loading doors under a continuous clerestory.
            if L>26 and k%2==0:
                for i in range(1,int(L//9)+1):
                    x=i*L/(int(L//9)+1)
                    door(f.sub(x,0),4.21,'677875',True)
                    slots=cut(slots,x-2.35,x+2.35)
            for j in range(1,ceil(L/5)):
                trim(framing,j*L/ceil(L/5),0,h*.5,.169,h,.12,'917862')
        for j in range(storeys):
            if main and ((trade and j==0) or (k==17441 and j==1)):continue
            spans=[(0,L)] if j else slots
            for lo,hi in spans:
                length=hi-lo
                if length<(1.636 if rich else 2.08):continue
                n=max(1,round(length/(5.1 if industrial or hut else 3.05 if rich else 3.92)))
                step=length/n
                W=min(step-.643,1.03 if hut else 2.25 if industrial or school else 1.325 if trade else 1.287)
                H=.851 if hut or industrial else 1.628 if school else 1.393
                for i in range(n):
                    x=lo+step*(i+.5)
                    if not main and not free(f,x,.4,k):continue
                    level=1.687+3*j+(.38 if industrial else 0)
                    if k==17446:level+=.346
                    detailing=0
                    if main and not industrial:
                        detailing=2 if step>W+1.077 and k%6 else 1
                        if j and rng.random()<(.281 if trade else .163):detailing=3
                    elif not hut and rng.random()<.207:detailing=1
                    window(f,x,level,W,H,tone,paint,glazing,detailing)
                    if timbered and i:
                        trim(framing,x-step*.5,.009,j*3+1.645,.116,2.922,.09,OAK)
    if k==13337:
        for a in p['parts']:
            f=Frame(a['x'],a['y'],base,a['angle'],'Iron')
            for sx in (-1,1):
                for sy in (-1,1):
                    f.b(sx*a['w']*.49,sy*a['d']*.49,total*.5,.112,.112,total,IRON)
        return
    roofs(p,base,h,total,front,wall,stucco,rng)
    fixtures(k,total,base)
