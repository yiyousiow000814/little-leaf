"""Fengchuan dye houses and coastal feeding grounds, in survey metres."""
from math import atan2,ceil,cos,dist,hypot,pi,sin,tau
from random import Random
import json

import shapely as sh
from shapely.geometry import LineString,Point,Polygon,shape

from mesh import Frame,shade
from things import oval

TIMBER='6b4636'
GRIP='886148'
BAMBOO='c99463'
WHITE='fff8df'
DYES=('bc674a','ad4850','daa453','4f6994','648578')
TILES=('66789a','5f7194','7383a2')
SIDES=(-1,1)


def _read(d,name):
    return json.loads((d/name).read_bytes())


def _drape(f,x,y,top,length,width,c,rng):
    """A selvedge on either side of the fabric follows the same flowing cut."""
    g=f.sub(x,y,top,key='RiverSilkDrop')
    a=rng.uniform(0,tau)
    across=(-.5,-.459,-.265,0,.265,.459,.5)
    m=ceil(length/.63)
    def pt(u,t):
        k=sin(pi*.5*t)
        h=-t*length
        dx=(.121*sin(h*.63+a)+.093*cos(h*.942-a))*k
        dy=(.127*cos(a+h*.78)+.095*sin(7*u+a-h*.29))*k
        return u*width+dx,dy,h+.046*k*sin(u*6+a)
    for i in range(m):
        p,q=i/m,(i+1)/m
        for j,(u,v) in enumerate(zip(across,across[1:])):
            color=shade(c,1.122 if j in (0,5) else 1-.048*(j%2))
            g.q(pt(u,p),pt(v,p),pt(v,q),pt(u,q),color)
    for sign in SIDES:
        f.rod((x+.407*width*sign,y,top-.096),(x+.407*width*sign,y,top+.143),.04,BAMBOO,n=6)


def _loft(row,level):
    k=row['旧编号']
    rng=Random(k)
    pts=row['边']
    a,b=pts[:2]
    cx,cy=Polygon(pts).centroid.coords[0]
    h=row['顶']
    base=level[1]
    roof=level[-1]-base
    f=Frame(cx,cy,base,atan2(b[1]-a[1],b[0]-a[0]),'Timber')
    eave=h-1.263
    r=dist(a,b)/2-.142
    for side in SIDES:
        x=side*r
        for sign in SIDES:
            y=sign*r
            f.b(x,y,eave/2,.227,.227,eave,TIMBER,True)
            f.b(x,y,eave-.217,.311,.312,.421,GRIP)
            for z in (roof+.873,eave-.558):
                f.b(x,y,z,.252,.252,.139,'413637')
        # Diagonal bracing is confined to the post corners. Leave the centre open.
        n=max(2,ceil((eave-roof)/5.8))
        for j in range(n+1):
            z=roof+.402+(eave-roof-.63)*j/n
            f.b(x,0,z,.148,2*r+.413,.187,GRIP)
            f.b(0,x,z,2*r+.413,.148,.187,TIMBER)
            if j:
                for sign in SIDES:
                    f.rod((x,r*sign,z-1.19),(x,(r-.942)*sign,z),.075,TIMBER,n=4)
                    f.rod((x,r*sign,z-1.19),((r-.942)*side,r*sign,z),.075,GRIP,n=4)
        f.b(0,x,eave,5.83,.199,.185,TIMBER)
        f.b(x,0,eave,.232,5.737,.171,TIMBER)
    f.rod((-r-.19,0,eave-.717),(r+.19,0,eave-.717),.068,GRIP,n=8)
    for side in SIDES:
        f.rod((side*r,0,eave-.717),(side*r,0,eave+.013),.068,TIMBER,n=6)
    palette=list(DYES)
    rng.shuffle(palette)
    for j,x in enumerate((-.871,.831)):
        _drape(f,x,0,eave-.738,eave-roof-rng.uniform(1.4,2.115),rng.uniform(.822,1.169),palette[j],rng)
    tile=f.sub(0,0,key='Roofs')
    c=rng.choice(TILES)
    for side in SIDES:
        y=side*2.864
        for j in range(20):
            x=(j-10)*.289
            tile.q((x,y,eave),(x+.29,y,eave),(x+.29,0,h-.15),(x,0,h-.15),shade(c,1-.055*(j%2)))
            tile.rod((x,y,eave),(x,0,h-.15),.053,shade(c,1.16),n=5)
        tile.b(0,y,eave-.059,5.85,.122,.114,'4c536c')
        tile.rod((side*2.876,y,eave),(side*2.876,0,h-.15),.075,c,n=6)
        tile.rod((-side*2.876,y,eave),(-side*2.876,0,h-.15),.075,c,n=6)
    tile.b(0,0,h-.092,5.89,.241,.184,'fffaf0')
    return [k,round(cx,3),round(cy,3),h]


def _stumppile(row,topo,i):
    # Survey heights start at the riverbed, even for nearly submerged stumps.
    pts=row['边']
    x,y=Polygon(pts).centroid.coords[0]
    h=row['顶']
    t=Frame(x,y,topo.ground(x,y),.466*i,'Timber')
    stage=topo.water(x,y)-t.h
    rng=Random(i)
    t.rod((0,0,-.14),(0,0,h-.035),.243,row['颜色'],.226,10,True)
    t.rod((0,0,h-.039),(0,0,h-.016),.213,'a08368',.185,10)
    t.rod((0,0,h-.017),(0,0,h-.014),.116,'8a6951',n=10)
    for j in range(8):
        a=tau*j/8
        s=t.sub(.202*cos(a),.202*sin(a),0,a)
        s.rod((0,0,h-.145),(.014,0,h-rng.uniform(.001,.056)),.04,GRIP,.016,5)
        oval(s,.011,0,min(h-.036,stage+rng.uniform(-.017,.139)),.076,.111,.063,
             rng.choice(('627646','819846','53805a')))
    return [round(x,3),round(y,3),h]


def _path(river,y):
    line=LineString([(24450,y),(25110,y)]).intersection(river)
    return line.centroid.x


def _rinse(river,topo):
    # A pole pins each freshly dyed length to the current. Several houses share
    # each wash reach. Keep the bridge clearances and the abandoned piles free.
    batches=[(6232,3,28),(6321,3,24),(6371,4,33),(6521,4,29),(6565,5,36),
             (6655,4,26),(6719,3,21),(6817,3,29),(6948,3,23),(7086,2,22)]
    stats=[]
    flow=Frame(key='RiverSilk')
    post=Frame(key='Timber')
    for j,(y0,count,span) in enumerate(batches):
        rng=Random(y0)
        for i in range(count):
            phase=rng.uniform(0,tau)
            w=rng.uniform(.815,1.038)
            delta=(i-(count-1)/2)*1.825
            y1=y0+rng.uniform(-4.,3.3)
            length=rng.uniform(.761,1.08)*span
            c=DYES[(j+i*2)%5]
            def band(y):
                return _path(river,y)+delta+.241*sin((y-y1)*.38+phase)+.112*sin((y-y1)*.52)
            n=ceil(length/.41)
            curves=[]
            for m in range(n+1):
                y=y1+length*m/n
                x=band(y)
                slope=(band(y+.21)-band(y-.21))/.42
                def pt(u):
                    a=x+u*w
                    b=y-u*w*slope
                    return a,b,topo.water(a,b)+.066+.009*cos(m*.29+u*4+phase)
                curves.append([pt(u) for u in (-.5,-.453,0,.453,.5)])
            for a,b in zip(curves,curves[1:]):
                for t in range(4):
                    col=shade(c,(1.143,.982,1.021,1.143)[t])
                    flow.q(a[t],a[t+1],b[t+1],b[t],col)
            for p in (curves[0][0],curves[0][-1]):
                x,y,z=p
                post.rod((x,y,topo.ground(x,y)-.141),(x,y,z+.418),.05,TIMBER,.041,7)
                post.rod((x,y,z+.09),(x,y,z+.19),.056,BAMBOO,n=7)
            post.rod(curves[0][0],curves[0][-1],.039,GRIP,n=7)
            stats.append([*map(lambda v:round(v,3),curves[0][2]),round(length,2),c])
    return stats

def _landings(d,topo,levels,river):
    from architecture import along
    import _reg_maple as town
    houses=[(r['properties'],shape(r['geometry'])) for r in _read(d,'房子.geojson')['features']]
    if not hasattr(town,'water'):
        town.configure(d,houses,sh.STRtree([g for p,g in topo.paves]))
    obstacles=sh.STRtree([g for p,g in houses]+[g for p,g in topo.paves])
    taken=[]
    ids=[]
    for p,g in houses:
        k=p['id']
        edge=town.river_edge(p,g)
        if edge is None or edge.length<3.3 or edge.distance(river)>4.8:
            continue
        rng=Random(k)
        f=along(edge,levels[k][1],'Timber').sub(edge.length/2,0)
        shift=edge.interpolate(.5,normalized=True).distance(river)
        y=max(1.18,shift+.12)
        # A short stair descends through the central break in the house gallery.
        a,b=f.at(0,y+1.35)[:2]
        if not river.covers(Point(a,b)):
            continue
        fall=f.h-topo.water(a,b)
        if not .31<fall<3.05:
            continue
        n=max(1,min(8,round((fall-.411)/.188)))
        length=max(y,1.124+n*.267)
        start=1.124
        w=min(edge.length-.718,rng.uniform(2.187,3.527))
        outside=length+1.269
        def rectangle(x0,x1,y0,y1):
            return Polygon([f.at(x,y)[:2] for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
        foot=rectangle(-w/2,w/2,length,outside).union(rectangle(-.658,.658,start,length))
        if len(obstacles.query(foot,predicate='intersects')) or any(s.intersects(foot) for s in taken):
            continue
        # Do not extend a landing into the washing lanes.
        if _path(river,b)-4.39<foot.bounds[2] and foot.bounds[0]<_path(river,b)+4.39:
            continue
        taken.append(foot)
        ids.append(k)
        step=min(.193,(fall-.269)/n)
        h=-step*n
        m=max(n,ceil((length-start)/.32))
        for j in range(m):
            pitch=(length-start)/m
            t=start+pitch*(j+.5)
            f.b(0,t,-step*min(j+1,n)-.062,1.32,pitch+.003,.126,shade(GRIP,1+j%2*.088),True)
        for side in SIDES:
            f.rod((side*.58,start,-.216),(side*.58,length,h-.197),.079,TIMBER,n=4)
            for j in range(2):
                x=side*(w/2-.144)
                y=length+.131 if j==0 else outside-.16
                bot=topo.ground(*f.at(x,y)[:2])-f.h-.236
                f.b(x,y,(h+bot)/2,.129,.129,max(.213,h-bot),TIMBER)
            f.b(side*(w/2-.144),(length+outside)/2,h-.213,.151,1.351,.213,TIMBER)
        for j in range(6):
            f.b(0,length+(j+.5)*.2115,h-.068,w,.203,.136,shade('a16f50',rng.uniform(.88,1.088)),True)
        if rng.random()<.467:
            # Fresh lengths kept out of the water, with the pinning pole overhead.
            x=rng.choice(SIDES)
            x*=min(edge.length*.27,1.578)
            f.rod((x,0,3.16),(x,1.512,3.16),.052,TIMBER,n=6)
            f.rod((x,0,2.611),(x,1.09,3.16),.04,TIMBER,n=5)
            f.rod((x-.571,1.372,3.16),(x+.571,1.372,3.16),.042,BAMBOO,n=7)
            _drape(f,x,1.372,3.096,rng.uniform(1.66,2.349),.831,rng.choice(DYES),rng)
    return ids


def maple(d,topo):
    levels={v[0]:v for v in _read(d,'房子高度.json')['房子']}
    river=max((shape(r['geometry']) for r in _read(d,'水面.geojson')['features']),key=lambda g:g.area)
    towers=[]
    old=[]
    for row in _read(d,'街上的造型.json')['东西']:
        if row['名字']=='晾布的高架':
            towers.append(_loft(row,levels[row['旧编号']]))
        elif row['名字']=='旧桥桩':
            old.append(_stumppile(row,topo,len(old)))
    assert len(towers)==14 and len(old)==8
    return dict(drying_towers=towers,old_piles=old,dye_platforms=_landings(d,topo,levels,river),
                river_silk=_rinse(river,topo))


def _shorebed(topo):
    # A thin tidal shelf below chart datum. Feather its outer rim back into the
    # existing bottom, without moving the coastline or raising the water plane.
    t=Frame(key='TidalSand')
    def point(i,j):
        x=25255.5+i*.493
        y=11798+j*.574
        v=((i/19)**2+(j/24)**2)**.5
        weight=max(0,min(1,(1-v)/.398))
        weight=weight*weight*(3-2*weight)
        z=topo.ground(x,y)
        sand=-.129+.023*sin(.581*i+.367*j)+.014*cos(.384*j-.186*i)
        return x,y,z+weight*max(0.,sand-z)-.031*(1-weight)
    prev=[point(i,-24) for i in range(-19,20)]
    for j in range(-23,25):
        row=[point(i,j) for i in range(-19,20)]
        for i in range(38):
            tone='baad94' if (prev[i][2]+row[i][2])/2>-.31 else 'a49f89'
            t.q(prev[i],prev[i+1],row[i+1],row[i],shade(tone,1+.039*sin(j*.526+i*.227)),True)
        prev=row


def _crane(x,y,a,pose):
    from desert_props import contour
    rng=Random(pose+51)
    f=Frame(x,y,0,a,'Props')
    feather,wing,shadow='fff9e7','eeeef3','2c364a'
    eye='222e40'
    for s in SIDES:
        ankle=.024+s*(.11 if pose%2 else .041)
        foot=(ankle,s*.093,-.163)
        joint=(-.106,s*.091,.292)
        f.rod(foot,joint,.019,shadow,.016,6)
        f.rod(joint,(s*.021,s*.083,.619),.017,shadow,.021,6)
        oval(f,*joint,.024,.021,.034,shadow)
    contour(f,[(-.424,.684,.034,.059),(-.193,.692,.14,.152),(.033,.671,.161,.184),
               (.207,.676,.132,.156),(.293,.733,.081,.082)],feather,12)
    # Short folded primaries and a soft overhanging bustle of black secondaries.
    for s in SIDES:
        t=f.sub(0,s*.109)
        contour(t,[(-.412,.688,.036,.07),(-.297,.694,.081,.125),
                   (-.163,.698,.093,.141),(.036,.695,.076,.146),(.179,.695,.061,.093)],wing)
        for j in range(4):
            u=t.sub(-.258,s*.015*j,.689+.023*j,.214*s)
            contour(u,[(.051,.03,.033,.041),(-.115,.041,.049,.078),
                       (-.177,.031,.041,.06),(-.272,-.031*j,.014,.018)],shadow,7)
    necks=[
        [(.184,.741),(.253,.907),(.237,1.135),(.261,1.353),(.336,1.431)],
        [(.193,.769),(.351,.879),(.483,.786),(.531,.562),(.652,.36)],
        [(.178,.737),(.26,.963),(.201,1.112),(.165,1.293),(.241,1.383)],
        [(.186,.744),(.302,.924),(.336,1.132),(.297,1.317),(.361,1.493)],
        [(.191,.737),(.315,.832),(.477,.927),(.559,1.079),(.626,1.192)]]
    neck=necks[pose]
    radii=(.114,.067,.047,.043,.049)
    for i in range(4):
        (u,h),(v,k)=neck[i:i+2]
        f.rod((u,0,h),(v,0,k),radii[i],feather if i==0 else shadow,radii[i+1],9)
        oval(f,v,0,k,radii[i+1],radii[i+1],radii[i+1],shadow,8)
        if i>0:
            f.rod((u-.034,0,h),(v-.035,0,k),.025,wing,.023,7)
    u,h=neck[-1]
    face=f.sub(u,0,h,rng.uniform(-.216,.34))
    oval(face,.043,0,.014,.104,.073,.088,feather,9)
    oval(face,.046,0,.086,.047,.044,.023,'be3933',8)
    for s in SIDES:
        oval(face,.067,s*.062,.015,.04,.016,.037,shadow,7)
        oval(face,.087,s*.076,.017,.011,.006,.012,'d6a250')
        oval(face,.089,s*.082,.017,.006,.004,.007,eye)
    dip=.257 if pose==1 else .041
    face.rod((.115,0,-.006),(.387,0,-dip),.037,'6b6356',.004,7)
    face.rod((.116,0,.011),(.375,0,-dip+.009),.017,'c5a971',.003,6)
    for j in range(3):
        # Thin broken rings at the ankles, not circular pedestals.
        r=.259+.193*j
        for i in range(21):
            if sin(1.22*i+pose+j)<-.431:
                continue
            def pt(m,v):
                a=tau*m/21
                return v*cos(a),v*.896*sin(a),.024+.002*sin(2*a)
            f.q(pt(i,r),pt(i+1,r),pt(i+1,r+.024),pt(i,r+.024),'cae4de')


def white_cranes(topo):
    _shorebed(topo)
    birds=[(25254.7,11794.1,1.373),(25256.21,11795.68,-1.246),(25259.04,11798.96,2.096),
           (25257.15,11802.78,-1.848),(25257.97,11803.36,1.056)]
    for i,(x,y,a) in enumerate(birds):
        _crane(x,y,a,i)
    return dict(tidal_cranes=birds)
