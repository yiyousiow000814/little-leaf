"""Lantern harbour. Coordinates are survey metres, outward +Y, elevation +Z."""
from collections import Counter,defaultdict
from math import pi,sin,cos,ceil,hypot,atan2
from random import Random
import json

import shapely as sh
from mesh import Frame,shade
from architecture import layer,quad,trim
import architecture as site
import _reg_streetcraft as craft

SLATE=('5f7f8c','6c8792','577283','587680')
CLAY=('d08a74','bb6e5e','e0a88e','a9786e','c7806d')
PLANK=('accecc','b7c3ca','ded7bd','e1c5ad','b8c7b3')
ASHLAR='bcb7b2'
PALE='ddd6c8'
IRON='33404b'
OAK='745445'
REPAIRED=7564
WORKSHOP=7556
BOATHOUSE=19732
palette={}
river=set()
selected=set()
stats=Counter()
lights={}
solar=defaultdict(list)


def configure(d,topo,houses,objects):
    palette.clear()
    river.clear()
    selected.clear()
    lights.clear()
    solar.clear()
    stats.clear()
    for prop,pt in objects:
        if prop['kind']!='solar':continue
        owner=next(p['id'] for p,g in houses if g.covers(pt))
        solar[owner].append((prop,pt))
    spec=json.loads((d.parent/'灯窗颜色.json').read_bytes())
    palette.update({int(k):spec['颜色'][v] for k,v in spec['房子'].items()})
    streets=defaultdict(list)
    global water
    canal=next(sh.geometry.shape(r['geometry']) for r in
               json.loads((d/'地块.geojson').read_bytes())['features'] if r['properties']['kind']=='canalw')
    water=canal
    for p,g in houses:
        k=p['id']
        if k not in palette:continue
        street=p.get('street','')
        if street=='灯河步道' or g.distance(canal)<26:
            river.add(k)
            selected.add(k)
        else:
            streets[street].append(k)
    for street,ids in streets.items():
        ids.sort()
        Random(street+' lanterns').shuffle(ids)
        ids.sort(key=lambda k:k!=REPAIRED)
        selected.update(ids[:round(len(ids)*2/3)])
    stats.update(assigned=len(palette),waterside=len(river))


def _stack(f,x,y,bottom,top):
    q=f.sub(x,y,0,key='BeaconBrick')
    q.b(0,0,(bottom+top)/2-.075,.543,.684,top-bottom-.15,'b56b59')
    q.b(0,0,top-.178,.674,.803,.153,'ad6052')
    layer(q,'Stone').b(0,0,top-.051,.702,.842,.102,'c7bdb1')
    quadtop=layer(q,'Iron')
    quadtop.q((-.165,-.201,top+.007),(.165,-.201,top+.007),(.165,.201,top+.007),(-.165,.201,top+.007),'3c383d')


def _shell(a,base,h,peak,wall,colour,tile,turn=False,hip=False,chimney=False):
    w,d=a['w'],a['d']
    if turn:w,d=d,w
    f=Frame(a['x'],a['y'],base,a['angle']+turn*pi/2,'Roofs')
    if a['roof']=='flat':
        f.b(0,0,peak-.16,w+.28,d+.28,.32,tile,True)
        for s in (-1,1):
            quad(f.sub(0,s*d/2,0,0 if s>0 else pi),0,0,(peak+h)*.5,w,peak-h,PALE,True)
            quad(f.sub(s*w/2,0,0,-s*pi/2),0,0,(peak+h)*.5,d,peak-h,PALE,True)
        return f,w,d
    over=min(.341,w*.044)
    R=w/2+over
    L=d/2+.233
    crown=peak-.071
    eave=h-.064
    run=max(.02,L-R) if hip else L
    stone=layer(f,'Stone')
    for s in (-1,1):
        f.q((s*R,-L,eave),(s*R,L,eave),(0,run,crown),(0,-run,crown),tile,True)
        f.q((s*R,-L,eave-.136),(s*R,L,eave-.136),(0,run,crown-.155),(0,-run,crown-.155),'4c5863')
        f.q((s*R,-L,eave),(s*R,L,eave),(s*R,L,eave-.136),(s*R,-L,eave-.136),IRON)
        if hip:
            f.tri((-R,s*L,eave),(R,s*L,eave),(0,s*run,crown),tile,True)
            f.b(0,s*L,eave-.042,2*R,.085,.119,IRON)
            for t in (-1,1):f.rod((t*R,s*L,eave),(0,s*run,crown),.062,'536974',n=5)
        else:
            end=layer(f,wall)
            y=s*(d/2+.008)
            end.tri((-w/2,y,h-.041),(w/2,y,h-.041),(0,y,crown),colour,True)
            for t in (-1,1):
                x=t*R
                u=s*L
                stone.q((x,u,eave+.041),(0,u,crown+.041),(0,u,crown-.184),(x,u,eave-.184),PALE)
                stone.q((x,u,eave+.041),(0,u,crown+.041),(0,u-s*.094,crown+.041),
                        (x,u-s*.094,eave+.041),'efe7da')
    f.rod((0,-run,crown),(0,run,crown),.071,shade(tile,.84),n=5)
    if chimney:
        x=w*(.12 if int(a['x'])%2 else -.156)
        z=crown-abs(x)/R*(crown-eave)
        _stack(f,x,-d*.21,z-.725,max(z+1.391,peak+.35))
    return f,w,d


def _lamp(f,k,h,rise,width):
    """A projecting, faceted light with copper cap, iron came and corbel."""
    r=min(.939,width*.158)
    reach=.634+r*.204
    top=min(1.773,rise*(1-(r+.124)/(width*.5))-.215)
    height=min(2.071,top+.274)
    q=f.sub(0,0,h+top-height,key='Iron')
    glass=layer(q,'BeaconGlass')
    roof=layer(q,'Roofs')
    contour=[(-r,.038),(-r*.614,reach),(.614*r,reach),(r,.038)]
    for i,(a,b) in enumerate(zip(contour,contour[1:])):
        length=hypot(b[0]-a[0],b[1]-a[1])
        e=q.sub(*a,0,atan2(b[1]-a[1],b[0]-a[0]))
        panes=2 if i==1 else 1
        # The outside of this polygon is local +Y on all three faces.
        for j in range(panes):
            x=length*(j+.5)/panes
            for row in (0,1):
                col='#7fd08a' if k==REPAIRED and (i,j,row)==(1,1,0) else palette[k]
                quad(layer(e,glass.key),x,0,height*(.25+.5*row),length/panes,height*.5,col)
        for z in (0,height*.5,height):
            quad(e,length/2,.009,z,length+.032,.076 if z!=height*.5 else .046,IRON)
        for j in range(panes+1):
            quad(e,length*j/panes,.015,height*.5,.048,height+.044,IRON)
        roof.tri((*a,height+.024),(*b,height+.024),(0,0,height+.492),'476669')
        q.tri((*a,-.019),(*b,-.019),(0,.009,-.497),'4c4641')
    lights[k]=[*[round(u,3)for u in q.at(0,reach,height*.5)],palette[k]]
    stats['lights']+=1
    stats[palette[k]]+=1
    if k in river:stats['river_lights']+=1


def _hoist(f,h):
    timber=layer(f,'Timber')
    metal=layer(f,'Iron')
    timber.b(0,.844,h,.157,1.809,.181,'69503f')
    timber.rod((0,0,h-.633),(0,.891,h-.04),.077,OAK,n=4)
    metal.rod((-.094,1.57,h-.106),(.094,1.57,h-.106),.103,'544744',n=7)
    metal.rod((0,1.57,h-.139),(0,1.57,h-.646),.017,IRON,n=5)
    points=[(0,1.57,h-.631),(0,1.54,h-.708),(0,1.62,h-.773),(0,1.703,h-.739),(0,1.697,h-.675)]
    for a,b in zip(points,points[1:]):metal.rod(a,b,.022,IRON,n=5)
    stats['hoists']+=1


def _sash(f,x,z,w,h,seed,near):
    iron=layer(f,'Iron')
    stone=layer(f,'Paint')
    quad(stone,x,.031,z,w+.194,h+.186,PALE)
    quad(iron,x,.045,z,w+.073,h+.066,'404952')
    light=seed%7 in (0,1,4)
    quad(layer(f,'Windows' if light else 'Paint'),x,.055,z,w,h,'f6e8cf' if light else '92a7b5')
    quad(iron,x,.067,z,.041,h,IRON)
    for offset in (-1,1):
        quad(iron,x,.076,z+offset*h*.157,w,.037,IRON)
    if near:
        if w>.78:
            craft.casement(f,x,z,w,h,seed)
        trim(stone,x,.032,z-h*.5-.088,w+.289,.119,.123,'ded9cf')
        quad(stone,x,.082,z+h*.5+.071,w+.249,.108,'e9ddcc')


def _arch(f,l,r):
    """A full masonry opening with a deep wooden box for the shop inventory."""
    stone=layer(f,'Paint')
    wood=layer(f,'Timber')
    w=r-l-.22
    mid=(l+r)/2
    inner=.5*w
    bottom=.52
    spring=2.195
    rise=min(.564,w*.31)
    quad(layer(f,'Windows'),mid,-.736,1.356,w,1.681,'f9dfab')
    for side in (-1,1):
        x=mid+side*inner
        wood.q((x,-.74,bottom),(x,.061,bottom),(x,.061,spring),(x,-.74,spring),OAK)
        quad(stone,x+side*.055,.066,1.299,.11,1.799,PALE)
        trim(stone,x+side*.047,.06,spring-.031,.146,.111,.076,'c7beb2')
    wood.q((l,-.74,bottom),(r,-.74,bottom),(r,.112,bottom),(l,.112,bottom),'93694d')
    quad(wood,mid,.108,bottom-.066,r-l,.13,OAK)
    for i in range(1,max(2,ceil(w/.735))):
        x=mid+w*(i/max(2,ceil(w/.735))-.5)
        quad(wood,x,-.712,1.355,.054,1.68,IRON)
    for i in range(10):
        a,b=pi*i/10,pi*(i+1)/10
        x=mid+inner*cos(a)
        u=mid+inner*cos(b)
        y=spring+rise*sin(a)
        v=spring+rise*sin(b)
        stone.q((x,.064,y),(u,.064,v),(mid+(inner+.106)*cos(b),.064,v+.127*sin(b)),
                (mid+(inner+.106)*cos(a),.064,y+.127*sin(a)),'e9dfcc' if i%2 else 'd6cec0')
        wood.q((x,-.736,y),(u,-.736,v),(u,.062,v),(x,.062,y),'665245')
        layer(f,'Windows').tri((x,-.736,y),(u,-.736,v),(mid,-.736,spring),'f9dfab')
        layer(f,'Stone').q((x,0,y),(u,0,v),(u,0,2.93),(x,0,2.93),ASHLAR)
    stats['arches']+=1

def _wall(p,edge,i,z,h,n,cladding,tone,timber=False):
    k=p['id']
    f=site.along(edge,i['base'],cladding)
    l=edge.length
    mid=l/2
    primary=edge==i['edge']
    shop=i['shop'] and primary
    at=edge.project(sh.Point(i['f'].x,i['f'].y))
    foot=layer(f,'Stone')
    bottom=min(-.534,min(z(*f.at(x,0)[:2])-f.h for x in (0,mid,l))-.361)
    spring=.425 if timber and not shop else 2.93
    # Keep real recesses for the goods, independent of the masonry arch.
    bays=[(a+at,b+at)for a,b in i['bays']] if shop else []
    if bays:
        quad(foot,mid,0,(bottom+.52)/2,l,.52-bottom,ASHLAR,True)
        spans=[(0.,l)]
        for a,b in bays:
            _arch(f,a,b)
            spans=site.cut(spans,a+.11,b-.11)
        for a,b in spans:
            quad(foot,(a+b)/2,0,1.725,b-a,2.41,ASHLAR,True)
    else:
        quad(foot,mid,0,(spring+bottom)/2,l,spring-bottom,ASHLAR,True)
    quad(f,mid,0,(h+spring)/2,l,h-spring,tone,True)
    beam=layer(f,'Paint')
    quad(beam,mid,.034,spring,l,.131,PALE)
    slots=[(.125,l-.125)]
    for a,b,aux in i['reserved'].get(edge,()):
        slots=site.cut(slots,a-.084,b+.084)
        if not aux:continue
        kind,x,w=aux
        garage=kind=='gdoor'
        if garage and primary and a<=at<=b:
            site.folding_gate(f,x,w,at,i['width'])
        else:
            site.door(f.sub(x,0),w,'49686b' if garage else '755246',garage)
            if not garage:site.landing(f.sub(x,0),w,z,back=True)
        stats[kind]+=1
    if l<1.4 or (not primary and not site.free(f,mid,.41,k)):return
    if timber:
        for j in range(1,ceil((h-spring)/.239)):
            quad(f,mid,.014,spring+.239*j,l,.018,shade(tone,.831))
        for x in (.073,l-.073):quad(beam,x,.04,h*.5,.116,h,'f1e4cf')
    if p['kind']=='shed':return
    if not shop:
        for a,b in slots:
            if b-a<1.212:continue
            count=max(1,round((b-a)/(2.95 if primary else 5.031)))
            for j in range(count):
                x=a+(b-a)*(j+.5)/count
                if not primary and not site.free(f,x,.775,k):continue
                w=min(.991,(b-a)/count*.594)
                _sash(f,x,1.609,w,1.424,k+j,primary)
    for floor in range(1,n):
        count=max(1,round(l/(2.73 if primary else 4.51)))
        for j in range(count):
            x=l*(j+.5)/count
            if not primary and not site.free(f,x,.749,k):continue
            _sash(f,x,1.641+floor*3.,min(.927,l/count*.57),1.387,k+j+floor*3,primary)


def _studio(p,g,z,info):
    # Approved glass workshop. The furnace house shares a wall with the
    # main volume, but stops a full storey below the slate ridge.
    a,b=p['parts']
    base=info['base']
    main=Frame(a['x'],a['y'],base,a['angle'],'BeaconBrick')
    for e in site.edges(g):
        x,y=e.interpolate(.5,normalized=True).coords[0]
        if (y-main.y)*main.c-(x-main.x)*main.s< -6.48:
            joint=e.interpolate(a['w'])
            _wall(p,sh.LineString([e.coords[0],joint]),info,z,6.2,2,'BeaconBrick','c4826c')
            e=sh.LineString([joint,e.coords[-1]])
            x,y=e.interpolate(.5,normalized=True).coords[0]
        side=abs((x-main.x)*main.c+(y-main.y)*main.s)>a['w']/2+.08
        _wall(p,e,info,z,4. if side else 6.2,1 if side else 2,'BeaconBrick','c4826c')
    _shell(a,base,6.2,8.7,'BeaconBrick','c4826c','6f8a94',hip=True)
    # The survey merges these rectangles into one footprint. Close the
    # exposed upper wall across the furnace's low roof.
    for s in (-1,1):
        quad(main.sub(0,s*a['d']/2,0,0 if s==1 else pi),0,-.109,5.1,a['w'],2.2,'c4826c')
        quad(main.sub(s*a['w']/2,0,0,-s*pi/2),0,-.109,5.1,a['d'],2.2,'c4826c')
    furnace,_,_=_shell(b,base,4.,6.4,'BeaconBrick','b77665','6f8a94',turn=True,hip=True)
    _stack(furnace,.63,3.099,4.72,7.9)
    site.door(info['f'],1.3,'446668',shop=True)
    site.landing(info['f'],1.3,z,True)


def _boat(f):
    # Tapered lapstrake hull resting in two cradles. The cockpit is open.
    for u in (-1.11,1.11):f.b(u,0,.161,.194,1.761,.252,'57453d')
    for side in (-1,1):
        previous=None
        for x,w in ((-2.43,.139),(-1.816,.536),(-.921,.748),(.118,.796),(1.27,.709),(2.117,.412),(2.71,.053)):
            tip=(x/2.71)**4
            section=[(x,0,.221+.46*tip),(x,side*w*.755,.396+.38*tip),
                     (x,side*w,.801+.216*tip),(x,side*w,.94+.22*tip)]
            if previous:
                for j,col in enumerate(('4b5353','9f4c40','eddfc4')):
                    f.q(previous[j],section[j],section[j+1],previous[j+1],col)
                f.rod(section[-1],previous[-1],.054,'916c4d',n=6)
            previous=section
    for x,w in ((-2.43,.139),(2.71,.053)):
        f.q((x,-w,.65),(x,w,.65),(x,w,1.099),(x,-w,1.099),'974637')
    f.b(.116,0,.447,3.35,.864,.112,'71533e')
    for x in (-1.252,0,1.295):f.b(x,0,.801,.339,1.355,.095,'be9161')
    for s in (-1,1):
        f.rod((-1.829,.34*s,.912),(1.656,.35*s,.912),.028,'8e6541',n=6)
        f.b(-1.731,.344*s,.913,.679,.155,.043,'ad845c')
    q=f.sub(.021,.059,.853,key='Iron')
    q.b(0,0,.042,.293,.29,.084,IRON)
    layer(q,'PorchLight').rod((0,0,.084),(0,0,.459),.127,'ffd27a',n=8)
    q.rod((0,0,.456),(0,0,.564),.163,IRON,.073,8)
    for x in (-.125,.125):q.b(x,0,.276,.026,.029,.407,IRON)


def _boathouse(p,z,i,h,peak):
    a=p['parts'][0]
    f=Frame(a['x'],a['y'],i['base'],a['angle'],'Timber')
    _shell(a,i['base'],h,peak,'Timber','71827e','576c78',turn=True)
    w,d=a['w'],a['d']
    low=min(z(*f.at(x,y)[:2])-f.h for x in (-w/2,0,w/2)for y in (-d/2,d/2))-.286
    f.b(0,0,-.156,w,d,.31,'99785e',True)
    for i0 in range(1,ceil(d/.241)):
        f.b(0,-d/2+i0*.241,0,w,.014,.012,'615346')
    for s in (-1,1):
        f.b(s*w/2,0,h*.5,.131,d,h,'6f8583',True)
        f.b(0,d*s/2,h-.137,w,.229,.26,'5c4840')
        for j in range(5):
            x=w*(j-2)*.243
            if s==1 and j==2:continue
            f.b(x,s*d/2,(h+low)*.5,.237,.22,h-low,'644c40',True)
            f.rod((x,d*s/2,h-.743),(x,d*s/2-.845*s,h-.156),.093,'795947',n=4)
        # Keep the original central doorway clear on the quay side.
        x=s*w*.248
        f.b(x,-d/2,h*.5,w*.503,.144,h,'708780',True)
        for j in (-1,1):_sash(f,x+j*1.069,h*.529,1.222,1.345,2,True)
        f.b(x,2.67,.467,3.466,.491,.096,'ab7b56',True)
        for j in (-1,1):f.b(x+j*1.416,2.67,.213,.131,.436,.432,OAK)
    _boat(f.sub(0,-.726))
    front=i['f']
    # The quay is an independent flat survey surface, 5.88 m below the
    # threshold. Fold the stair twice to clear the two gas lamps and bollard.
    cast=layer(front,'Timber')
    width=1.56
    pitch=.253
    drop=front.h-1.52
    dz=drop/35
    def landing(x,y,h,open_side):
        cast.b(x,y,h-.093,width,width,.186,'8e6852',True)
        for s in (-1,1):
            for t in (-1,1):
                u,v=x+s*.756,y+t*.756
                bottom=min(h-.32,1.39,z(*front.at(u,v)[:2])-.19)
                cast.b(u,v,(h+bottom+.955)/2,.102,.102,h+.955-bottom,'61493b')
        for a,b in open_side:
            cast.b(x+a*.756,y+b*.756,h+.916,.086 if a else width,width if a else .086,.087,'765340')
    def flight(x,y,h,angle,count):
        q=cast.sub(x,y,h,angle)
        length=pitch*count
        for j in range(count):
            q.b(0,(j+.5)*pitch,-dz*(j+.5)-.061,width,pitch+.006,.121,
                'a17b5f' if j%2 else '9b7258',True)
        for s in (-1,1):
            u=s*.756
            q.rod((u,0,-.12),(u,length,-count*dz-.12),.136,'624734',n=4)
            for v in (.477,.923):
                q.rod((u,0,v),(u,length,v-count*dz),.046,'765845',n=6)
            for j in range(0,count,4):
                q.b(u,j*pitch,-dz*j+.393,.096,.096,1.084,'674d3d')
    y=.28+10*pitch
    x=.78+17*pitch
    cast.b(0,.14,-.098,width,.28,.196,'856248',True)
    flight(0,.28,0,0,10)
    landing(0,y+.78,-10*dz,((-1,0),(0,1)))
    flight(.78,y+.78,-10*dz,-pi/2,17)
    landing(x+.78,y+.78,-27*dz,((1,0),(0,-1)))
    flight(x+.78,y+1.56,-27*dz,0,8)

def _tram(p,z,info):
    """Keep the three independent tracks open, including their collision mesh."""
    import reg_homes
    a=p['parts'][0]
    h=4.78
    k=p['id']
    reg_homes.changes[k]=dict(x=a['x'],y=a['y'],survey_eave=3.2,eave=h,height=10.9,
                              tracks=[24426.,24433.5,24441.])
    base=info['base']
    f,w,d=_shell(a,base,h,10.9,'BeaconBrick','bc7663','587485')
    layer(f,'Stone').b(0,0,-.154,w,d,.248,'6c7173',True)
    front=f.sub(0,-d/2,0,pi,'BeaconBrick')
    quad(front,0,0,4.521,w,.642,'b97661',True)
    spans=[(-w/2,w/2)]
    for x in (24426.,24433.5,24441.):
        u=a['x']-x
        spans=site.cut(spans,u-1.725,u+1.725)
        q=front.sub(u,0,key='Iron')
        trim(q,0,0,4.319,3.929,.227,.249,'465359')
        for s in (-1,1):
            trim(q,s*1.816,0,2.1,.182,4.2,.196,'44525e')
            # The outer leaves are folded back flat against the brick.
            for j in range(3):
                v=s*(2.139+j*.472)
                quad(q,v,.11,2.055,.461,4.11,'476863')
                quad(layer(q,'Paint'),v,.126,2.986,.374,1.126,'9bafb0')
                quad(q,v,.132,3.101,.441,.071,'395452')
        _sash(q,0,5.448,1.01,1.235,int(x),False)
    for a0,b0 in spans:quad(front,(a0+b0)/2,0,1.691,b0-a0,5.018,'b6745c',True)
    for e in site.edges(sh.Polygon([f.at(x,y)[:2] for x,y in
                       ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))])):
        if abs(e.centroid.y-13412)<.01:continue
        wall=site.along(e,base,'BeaconBrick')
        quad(wall,e.length*.5,0,h*.5-.45,e.length,h+.9,'b97460',True)
        for j in range(6):
            _sash(wall,e.length*(j+.5)/6,3.245,1.673,1.385,3,True)
    site.door(info['f'],1.21,'44585d')
    site.landing(info['f'],1.21,z)


def _gable(p,i):
    """Pick an exposed end of a surveyed part, not the bounding rectangle."""
    k=p['id']
    f=i['f']
    angle=f.a
    if k in river:
        pt=sh.Point(p['parts'][0]['x'],p['parts'][0]['y'])
        target=sh.shortest_line(pt,water).coords[-1]
        angle=atan2(pt.x-target[0],target[1]-pt.y)
    options=[]
    for j,a in enumerate(p['parts']):
        turn=abs(cos(a['angle']-angle))<.7071
        w,d=(a['d'],a['w']) if turn else (a['w'],a['d'])
        yaw=a['angle']+turn*pi/2
        if cos(yaw-angle)<0:yaw+=pi
        g=Frame(a['x'],a['y'],f.h,yaw).sub(0,d/2)
        projection=(g.y-f.y)*cos(angle)-(g.x-f.x)*sin(angle)
        # Bias narrowly towards the main wing when gables are flush.
        options.append((projection-.077*j,j,turn,g,w))
    choice=max(options,key=lambda row:row[0])
    if k in river and not site.free(choice[3],0,.9,k):
        # In a built-up terrace, a party wall can be nearer to the water
        # than the exposed gable. Keep the lantern in the open in that case.
        return _gable({**p,'id':-1},i)
    return choice[1:]


def build(p,g,levels,z,info):
    import _reg_docklands
    if _reg_docklands.special(p,g,levels,z,info):return
    k=p['id']
    kind=p['kind']
    if kind=='footbridge':return
    base,n,h,peak,_=levels[k]
    stats['buildings']+=1
    if k==WORKSHOP:return _studio(p,g,z,info)
    if k==BOATHOUSE:return _boathouse(p,z,info,h,peak)
    if k==17336:return _tram(p,z,info)
    if kind=='pdeck':return site.parking_deck(p,base,h,peak)
    if kind=='tower':return site.tower(p,base,h,peak)
    rng=Random(k*547)
    timber=(p.get('street','').startswith(('坡上街','见港路')) or kind=='shed' or k==2353)
    cladding='Timber' if timber else 'BeaconBrick'
    tone=rng.choice(PLANK if timber else CLAY)
    if k==2353:tone='8ebac7'
    if not timber and kind in ('house','stone') and rng.random()<.278:
        tone=rng.choice(('ece1ca','f2e7d5','c2d8df','e7d8c2'))
        cladding='Walls'
    tile=rng.choice(SLATE)
    front=info['f']
    main,turned,face,width=_gable(p,info)
    if kind=='canopy':site.shelter(p,base,h,peak,False)
    for j,a in enumerate(p['parts']):
        turn=a['w']>a['d']
        if j==main and k in palette:
            turn=turned if k in selected or width<13.72 else turn
        top=peak if j==main else h+min((peak-h)*.742,min(a['w'],a['d'])*.429)
        if a['roof']=='glass':
            q=Frame(a['x'],a['y'],base,a['angle'],'Glass')
            q.b(0,0,peak+.167,a['w'],a['d'],.318,'a2c8cf')
            for m in range(16):layer(q,'Iron').b(a['w']*(m/15-.5),0,peak+.335,.116,a['d'],.12,IRON)
            continue
        chimney=(j==main and k in palette and rng.random()<.65 and a['roof']!='flat')
        roof,w,d=_shell(a,base,h,top,cladding,tone,tile,turn,chimney=chimney)
        if k==2414 and j==0:
            # A small level equipment stand where the map marks solar panels.
            for prop,pt in site._fixtures[k]:
                if prop['kind']!='roofsun':continue
                q=Frame(pt.x,pt.y,base+peak,prop['angle'],'Iron')
                q.b(0,0,-.119,4.628,2.087,.231,'677987')
                for v in (-.88,.88):q.b(0,v,-1.398,4.278,.096,2.72,'5d696e')
    if kind=='canopy':return
    site.fixtures(k,peak,base)
    for prop,pt in site._fixtures.get(k,()):
        if prop['kind'] in ('roofsun','roofgear'):stats[prop['kind']]+=1
    for prop,pt in solar.get(k,()):
        # Full 5.5 m racks sit beside, rather than on, the glass roof strip.
        rack=Frame(pt.x,pt.y,base+peak,prop['angle'],'Iron')
        for x in (-2.21,0.,2.21):
            rack.b(x,-1.14,.131,.084,.09,.271,'7c898d')
            rack.b(x,1.14,.354,.084,.09,.716,'7c898d')
            rack.rod((x,-1.3,.203),(x,1.3,.719),.048,'9ba9ab',n=4)
        for j in range(8):
            u=5.5*(j/8-.5)
            for y in (-1.292,.013):
                v=y+1.278
                b=.511+y*.199
                t=.511+v*.199
                rack.q((u,y,b),(u+.673,y,b),(u+.673,v,t),(u,v,t),'415f79')
        stats['solar']+=1
    if kind=='temple':
        # Tiny neighbourhood roadside shrines are open on the street side.
        site.shelter(p,base,h,peak,False)
        a=p['parts'][0]
        q=Frame(a['x'],a['y'],base,a['angle'],'Stone')
        q.b(0,0,.312,1.137,.91,.624,ASHLAR,True)
        q.ball(0,0,1.018,.308,'abaaa3',.82,1.46)
        q.ball(0,.069,1.471,.286,'b8b7ac',.82,.84)
        q.ball(0,.303,1.423,.121,'a19f99')
        for s in (-1,1):
            q.rod((s*.15,.069,1.546),(s*.207,.057,1.899),.123,'aaa89e',.014,5)
            q.ball(s*.124,.284,1.502,.028,'635f58')
        return
    for edge in site.edges(g):
        _wall(p,edge,info,z,h,n,cladding,tone,timber)
    wide=info['width']>2.75
    site.door(front,info['width'],rng.choice(('54716a','8b5247','476574','785c4c')),wide,info['shop'])
    site.landing(front,info['width'],z,info['shop'])
    if k in selected:
        _lamp(face,k,h,peak-h,width)
    elif k in palette and width<13.72:
        if (k%5==0 or p.get('street')=='玻璃街') and n>1:
            _hoist(face,h+(peak-h)*.472)
        else:
            _sash(face,0,h+(peak-h)*.268,.671,min(.938,(peak-h)*.453),k,False)
