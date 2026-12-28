"""White Crane — bowed blue ridges, gable entrances and street-facing joinery."""
from collections import defaultdict
from math import pi,cos,sin,ceil
from random import Random

import shapely as sh

import architecture as site
import _reg_streetcraft as craft
from architecture import quad,layer,trim
from mesh import Frame,shade

INK='39405a'
DARK='2e354b'
PAPER='fffaf0'
RED='d8432f'
TILE=('5a678a','4f5c80','68759a','535f82','606e8d')
WHITE=('f3f0e8','ebe6da','fbfaf6')
CAKE=7747
CLOSED=7855
REPAIRED=7780
flights={}
stats={}
layout={}


def configure(d,topo,houses,objects):
    """Allocate by street, so alternating building IDs don't pick one bank only."""
    layout.clear()
    flights.clear()
    stats.clear()
    groups=defaultdict(list)
    for p,g in houses:
        if p['kind']!='machiya' or not p.get('door') or p.get('place')!='白鹤城':
            continue
        if p.get('name') or p.get('use') in ('茶室','院子里的小茶室','练功的道场','弓道场'):
            continue
        groups[p.get('street','')].append(p)
    for street,rows in groups.items():
        rng=Random('cranes/'+street)
        rows.sort(key=lambda p:p['id'])
        rng.shuffle(rows)
        salt=street.startswith('盐屋坊')
        count=round(len(rows)*(.75 if salt else .5))
        # Broad houses can also present a gable. The rest show the long,
        # unbroken side of the roof and never get a landing.
        def priority(p):
            a=p['parts'][0]
            # Dormers over intersecting wings can project into the flight path.
            return (p['id'] not in (CLOSED,REPAIRED),len(p['parts'])>1,a['w']<4.1,a['w']>1.25*a['d'])
        selected={p['id'] for p in sorted(rows,key=priority)[:count]}
        for p in rows:
            k=p['id']
            a=p['parts'][0]
            red=k in selected
            cross=not red and (a['w']>a['d'] or rng.random()<.34)
            roll=rng.random()
            n=3 if roll<(.13 if street in ('酒家坊','城前大街','白鹤站前') else .046) else 2
            if not red and roll>.58 and p.get('use')!='楼下店铺，楼上住家':
                n=1
            layout[k]=(red,cross,max(n,p['floors']))
        stats[street]=(len(rows),len(selected))


def _roof(a,base,h,rise,col,white,cross=False,repair=False,compact=False):
    """The profile steepens at the crown. Only the ridge rises at its ends."""
    w,d=a['w'],a['d']
    if cross:
        w,d=d,w
    f=Frame(a['x'],a['y'],base,a['angle']+cross*pi/2,'Roofs')
    fascia=layer(f,'Paint')
    fill=layer(f,'Walls')
    half=w*.5
    reach=min(.55,.072*w)
    e=half+reach
    l=d*.5+(.19 if compact else .32)
    bow=min(.263,rise*.087)
    top=rise-bow-.086
    def height(u,v):
        t=1-abs(u)/e
        return h+.055+top*(.42*t+.58*t*t)+bow*abs(v/l)**2*t*t
    n=3 if compact else 5
    us=[e*i/n for i in range(n+1)]
    if repair:us=sorted(set(us+[e-.22,e-.51]))
    ends=[-l,l] if compact else [-l,-l*.54,l*.54,l]
    if not compact:ends.insert(2,0.)
    for side in (-1,1):
        for a0,b0 in zip(us,us[1:]):
            u,v=sorted((side*a0,side*b0))
            tone=col
            if repair:
                if a0>=e-.22:tone='aeb3bc'
                elif a0>=e-.51:tone='364465'
            for y,Y in zip(ends,ends[1:]):
                f.q((u,y,height(u,y)),(v,y,height(v,y)),(v,Y,height(v,Y)),(u,Y,height(u,Y)),tone,True)
            # A dark underside at the ends and a thin porcelain-white verge.
            for sign in (-1,1):
                y=sign*l
                z,t=height(u,y),height(v,y)
                f.q((u,y,z),(v,y,t),(v,y,t-.185),(u,y,z-.185),DARK)
                fascia.q((u,y+sign*.009,z-.055),(v,y+sign*.009,t-.055),
                         (v,y+sign*.009,t-.232),(u,y+sign*.009,z-.232),'faf7ed')
                r=sign*(d/2-.04)
                f.q((u,y,z-.18),(v,y,t-.18),(v,r,height(v,r)-.18),(u,r,height(u,r)-.18),INK)
                X,M=sorted((max(-half,min(half,u)),max(-half,min(half,v))))
                if M>X:
                    r=sign*(d/2+.007)
                    fill.q((X,r,h-.13),(X,r,height(X,r)-.06),(M,r,height(M,r)-.06),(M,r,h-.13),white,True)
        x=side*e
        quad(f.sub(x,0,0,-side*pi/2),0,0,h-.025,l*2,.164,DARK)
        f.q((x,-l,h-.1),(x,l,h-.1),(side*(half-.1),l,h-.1),(side*(half-.1),-l,h-.1),INK)
        if not compact:
            for level in (.18,.40,.61):
                y=side*(d/2+.014)
                width=2*e*(1-(-.42+(.42**2+2.32*level)**.5)/1.16)-.17
                quad(fill,0,y,h+level*top,max(.2,width),.052,'cfced2')
    for y,Y in zip(ends,ends[1:]):
        z,t=height(0,y),height(0,Y)
        for s in (-1,1):
            f.q((s*.132,y,z-.073),(s*.132,Y,t-.073),(0,Y,t+.031),(0,y,z+.031),'424d69')
    for s in (-1,1):
        y=l*s
        z=height(0,y)
        f.tri((-.132,y,z-.073),(.132,y,z-.073),(0,y,z+.031),'394158')


def _hip(a,base,h,rise):
    # The approved cake shop and its back kitchen use a grey four-slope roof.
    f=Frame(a['x'],a['y'],base,a['angle'],'Roofs')
    w,d=a['w']*.5+.36,a['d']*.5+.36
    z=h+rise-.07
    t=max(0,d-w)
    for s in (-1,1):
        f.q((s*w,-d,h),(s*w,d,h),(0,t,z),(0,-t,z),'5c6167',True)
        f.tri((-w,s*d,h),(w,s*d,h),(0,s*t,z),'626970',True)
        for j in (-1,1):
            f.rod((j*w,s*d,h),(0,s*t,z),.076,'454c54',n=5)
        f.b(0,s*d,h-.062,w*2,.104,.125,'494e59')
        f.b(s*w,0,h-.062,.104,d*2,.125,'494e59')
    f.rod((0,-t,z),(0,t,z),.09,'424851',n=6)


def _light(f,x,z):
    q=f.sub(x,.239,z,key='Timber')
    q.b(0,-.142,.184,.055,.309,.046,DARK)
    q.b(0,0,.161,.289,.277,.055,INK)
    q.b(0,0,-.158,.244,.233,.046,DARK)
    layer(q,'PorchLight').b(0,0,0,.225,.219,.292,'ffdda1')


def _window(f,x,z,w,h,seed,detail):
    """Thin painted bars over recessed paper, with projecting solid sills."""
    q=layer(f,'Timber')
    quad(q,x,.047,z,w+.132,h+.137,DARK)
    light='Windows' if seed%5!=2 else 'Paint'
    quad(layer(f,light),x,.063,z,w,h,PAPER if light=='Windows' else '858da0')
    n=max(3,ceil(w/(.176 if detail else .27)))
    for i in range(1,n):
        quad(q,x+w*(i/n-.5),.087,z,.052 if i%4 else .078,h+.022,INK)
    if detail:
        trim(q,x,.019,z-h*.5-.032,w+.21,.078,.139,DARK)
        quad(q,x,.092,z+h*.176,w+.047,.044,INK)
    else:
        quad(q,x,.091,z-h*.5-.04,w+.18,.067,INK)


def _arrival(f,k,h,street):
    """Upper threshold, open seaward edge, knee braces and short side rails."""
    q=f.sub(0,0,h,key='Timber')
    width=1.23 if k%2 else 1.39
    trim(q,0,.01,1.054,width+.21,2.185,.13,DARK)
    leaf=layer(q,'Paint')
    quad(leaf,0,.154,1.033,width,2.066,RED,True)
    quad(leaf,0,.162,1.033,.029,2.066,'91342d')
    for s in (-1,1):
        quad(leaf,s*.078,.179,1.042,.026,.185,'662f32')
    craft.landing_hardware(q,width,'b8342c')
    if k==CLOSED:
        for s in (-1,1):
            u=-.89
            v=.89
            y=.186
            z=1.024+s*.422
            q.q((u,y,z-.123),(u,y,z+.069),(v,y,z+.153),(v,y,z-.039),'876e56')
            for a in (-.746,.746):quad(q,a,.199,z+.048*a,.033,.033,INK)
        flights[k]=(*q.at(0,0),0)
        return
    w=2.34+(k%3)*.112
    reach=1.444+(k%4)*.072
    trim(q,0,reach,-.072,w+.035,.102,.04,'735448')
    for side in (-1,1):
        trim(q,side*(w*.5-.205),reach+.041,-.097,.129,.145,.025,INK)
    q.b(0,reach/2,-.105,w,reach,.21,'554549',True)
    for i in range(7):
        y=reach*i/7
        q.q((-w/2,y,.007),(w/2,y,.007),(w/2,y+reach/7-.012,.007),(-w/2,y+reach/7-.012,.007),
            ('876856','795d4f','856451')[i%3])
    for s in (-1,1):
        u=s*(w*.5-.205)
        q.rod((u,0,-.955),(u,reach-.187,-.152),.081,'473b3c',n=4)
        if k%3 or street=='酒家坊':
            x=s*(w/2-.068)
            leaf.b(x,.592,.623,.098,1.178,.087,'bd4032')
            for y in (.148,1.108):leaf.b(x,y,.315,.075,.075,.628,'a1372e')
    _light(q,(width/2+.247)*(-1 if k%2 else 1),1.769)
    flights[k]=(*q.at(0,reach*.52),reach)

def _entry(f,w,wide=False,garage=False,seed=0):
    q=layer(f,'Timber')
    h=2.56 if garage else 2.287 if wide else 2.194
    trim(q,0,.006,h*.5,w+.194,h+.144,.129,DARK)
    leaves=max(1,round(w/.92))
    for i in range(leaves):
        x=w*((i+.5)/leaves-.5)
        sw=w/leaves-.026
        quad(q,x,.151,h*.5,sw,h,('514855','554b51','424255')[seed%3])
        if garage:
            quad(layer(q,'Windows'),x,.157,h*.753,sw-.108,.337,'acaebb')
            for j in (1,2,3):
                quad(q,x,.164,.392*j,sw,.027,DARK)
        else:
            quad(layer(q,'Windows'),x,.16,h*.691,sw-.119,h*.487,'e4dfd1')
            for j in range(-2,3):
                quad(q,x+j*sw/6,.179,h*.691,.048,h*.52,INK)
            quad(q,x,.187,h*.748,sw,.052,DARK)
            quad(q,x,.169,h*.398,sw,.096,INK)
            quad(q,x,.169,.181,sw,.103,INK)
            quad(q,x+sw*.341,.196,1.038,.034,.196,'b3a994')


def _hood(f,width,reach,col):
    q=layer(f,'Roofs')
    for s in (-1,1):
        q.q((s*width/2,0,2.831),(s*width/2,reach,2.594),
            (s*width/2,reach,2.511),(s*width/2,0,2.732),INK)
    q.q((-width/2,0,2.831),(width/2,0,2.831),
        (width/2,reach,2.594),(-width/2,reach,2.594),col)
    q.q((-width/2,0,2.732),(width/2,0,2.732),
        (width/2,reach,2.511),(-width/2,reach,2.511),DARK)
    quad(q,0,reach,2.552,width,.084,INK)


def _counter(f,a,b):
    x=(a+b)/2
    w=b-a-.18
    q=layer(f,'Timber')
    quad(layer(f,'Walls'),x,-.737,1.456,w+.08,1.592,'68545a')
    for side in (-1,1):
        u=x+side*w*.5
        q.q((u,-.74,.68),(u,.079,.68),(u,.079,2.23),(u,-.74,2.23),'715b4d')
        quad(q,u+side*.04,.084,1.456,.08,1.598,INK)
    for v in (.68,2.23):
        q.q((a,-.74,v),(b,-.74,v),(b,.092,v),(a,.092,v),'735d54')
        quad(q,x,.095,v+(.032 if v>1 else -.032),b-a,.064,INK)


def _front(p,i,z,roof):
    f=i['f']
    w=i['width']
    k=p['id']
    shop=i['shop']
    _entry(f,w,shop,w>2.9,k)
    site.landing(f,w,z,shop)
    if k==CAKE:
        _hood(f.sub((i['right']+i['left'])/2,0),i['right']-i['left']+.26,1.06,'5c6167')
    elif not shop and w<2.9 and min(i['right'],-i['left'])>.99:
        _hood(f,min(2*min(i['right'],-i['left'])-.095,w+1.32),.69,roof)
    if not shop and p['kind']!='shed' and max(i['right'],-i['left'])>w/2+.43:
        _light(f,(w/2+.245)*(1 if i['right']>-i['left'] else -1),1.99)
    if k==2431:
        for s in (-1,1):
            u=s*1.073
            f.rod((u,.31,.012),(u,.11,2.197),.051,'745340',n=6)


def _wall(p,i,edge,z,n,h,white,red,cross,flight):
    k=p['id']
    f=site.along(edge,i['base'])
    length=edge.length
    mid=length/2
    main=edge==i['edge']
    shop=main and i['shop']
    tiny=p['kind']=='shed'
    q=layer(f,'Timber')
    s=layer(f,'Stone')
    at=edge.project(sh.Point(i['f'].x,i['f'].y)) if main else 0.
    foot=min(-.48,min(z(*f.at(x,0)[:2])-i['base'] for x in (0,mid,length))-.235)
    quad(s,mid,0,foot*.5,length,-foot,'b4b1b1',True)
    slots=[(.145,length-.145)]
    for a,b,aux in i['reserved'].get(edge,()):
        slots=site.cut(slots,a-.061,b+.061)
        if not aux:continue
        kind,x,w=aux
        if kind=='gdoor' and main and a<=at<=b:
            for l,r in ((x-w/2,at-i['width']/2-.165),(at+i['width']/2+.165,x+w/2)):
                if r-l>.224:_entry(f.sub((l+r)/2,0),r-l-.181,garage=True)
        else:
            _entry(f.sub(x,0),w,garage=kind=='gdoor',seed=k)
            if kind!='gdoor':site.landing(f.sub(x,0),w,z,back=True)
    # Projecting display cases have real reveals and a sill. The shop pass
    # places goods between the backing board and the street.
    bays=[(at+a,at+b) for a,b in i['bays']] if shop else []
    if bays:
        spaces=[(0,length)]
        for l,r in bays:
            spaces=site.cut(spaces,l+.09,r-.09)
            _counter(f,l,r)
        for l,r in spaces:quad(f,(l+r)/2,0,1.455,r-l,1.55,white,True)
        quad(f,mid,0,.34,length,.68,white,True)
        quad(f,mid,0,(h+2.23)/2,length,h-2.23,white,True)
    else:
        quad(f,mid,0,h/2,length,h,white,True)
    if length<.36:return
    if not main and not site.free(f,mid,.13,k):return
    quad(q,mid,.036,h-.108,length,.153,INK)
    for x in (.069,length-.069):
        quad(q,x,.053,h/2,.13,h,INK)
    for l,r in slots:
        if r-l<.08:continue
        x=(l+r)/2
        quad(s,x,.028,.224,r-l,.449,'c5c3be')
        quad(s,x,.046,.456,r-l,.066,'dfdbd2')
        if main or length>6:
            quad(s,x,.035,.183,r-l,.024,'a7a5a4')
            for j in range(1,ceil((r-l)/1.286)):
                u=l+j*1.286
                quad(s,u,.037,.305,.024,.247,'a6a7aa')
                if u+.6<r:quad(s,u+.6,.037,.09,.024,.177,'a6a7aa')
        if shop or r-l<1.06 or tiny:continue
        count=max(1,int((r-l)/(3.37 if main else 5.6)))
        for j in range(count):
            u=l+(r-l)*(j+.5)/count
            if not main and not site.free(f,u,.98,k):continue
            w=min((r-l)/count*.62,2.32 if main else 1.47)
            if main and w>1.12 and (k+j+round(l))%3==1 and site.free(f,u,.46,k):
                craft.sill(f,u,.792,w,k+j)
            _window(f,u,1.496,w,1.249 if main else .965,k+j,main)
    if tiny:return
    if n>1 and length>1.8:
        for j in range(1,n):
            quad(q,mid,.044,3.056+(j-1)*2.84,length,.128,INK)
            if main and j==n-1 and not cross:
                # Leave the entire centre bay for the incoming wings.
                if length>7.25:
                    for sign in (-1,1):
                        x=flight+sign*2.584
                        if .784<x<length-.784:
                            _window(f,x,h-1.645,1.04,.986,k+j,False)
                continue
            m=max(1,int(length/4.8))
            for u in range(m):
                x=length*(u+.5)/m
                if site.free(f,x,.758,k):
                    _window(f,x,4.51+(j-1)*2.84,min(1.58,length/m*.54),1.028,k+u+j,main)


def build(p,g,levels,z,info):
    import _reg_towers
    if _reg_towers.special(p,g,levels,z,info):return
    import reg_homes
    kind=p['kind']
    k=p['id']
    base,n,h,total,_=levels[k]
    if kind=='footbridge':return
    if kind=='pdeck':
        site.parking_deck(p,base,h,total)
        return
    if kind=='silo':
        site.tower(p,base,h,total)
        return
    a=p['parts'][0]
    rng=Random(k*733)
    white=rng.choice(WHITE)
    tile=rng.choice(TILE)
    red,cross,storeys=layout.get(k,(False,a['w']>a['d'],n))
    if kind=='canopy':
        site.shelter(p,base,h,total,False)
    if k in layout:
        height=3.2+(storeys-1)*2.84+rng.uniform(-.077,.106)
        span=a['d'] if cross else a['w']
        rise=min(5.15,max(3.06 if red else 1.92,span*rng.uniform(.351,.437)))
        if height!=h or total!=height+rise:
            reg_homes.changes[k]=dict(x=a['x'],y=a['y'],survey_floors=n,floors=storeys,
                                      survey_height=total,height=round(height+rise,3))
        h,n=height,storeys
    else:
        rise=max(.492,total-h)
    # Some corner plots are surveyed with the short axis rotated by 90°.
    # In those cases "cross" is still relative to the street, not map X.
    turn=abs(cos(a['angle']-info['f'].a))<.71
    rotate=(cross != turn) if k in layout else cross
    for j,part in enumerate(p['parts']):
        span=min(part['w'],part['d'])
        extra=min(rise*.765,span*.401) if j else rise
        if k==CAKE:
            _hip(part,base,h,extra)
        else:
            _roof(part,base,h,extra,tile,white,part['w']>part['d'] if j else rotate,
                  k==REPAIRED and j==0,kind in ('shed','canopy') or j>0)
    if kind=='canopy':return
    _front(p,info,z,tile)
    edge=info['edge']
    f=info['f']
    # Land at the centre of the actual gable, independently of the ground
    # entrance, which may be offset to leave a carriage bay on one side.
    centre=edge.project(sh.Point(a['x'],a['y']))
    gap=min(max(0.,edge.length*.5-.324),1.363)
    centre=max(gap,min(edge.length-gap,centre))
    for wall in site.edges(g):
        _wall(p,info,wall,z,n,h,white,red,cross,centre)
    if kind=='shed' or cross or k==CAKE or edge.length<2.05:return
    front=site.along(edge,base,'Timber').sub(centre,0)
    if red:
        sill=h-(1.43 if a['w']<5.2 else 1.108)
        _arrival(front,k,sill,p.get('street'))
    elif k in layout:
        _window(front,0,h+min(.574,rise*.28),min(.927,edge.length*.31),.779,k,False)
