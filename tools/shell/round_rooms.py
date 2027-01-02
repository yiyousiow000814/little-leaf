"""Furnish the surveyed shell interiors. Local +y is the outward door normal."""
from math import atan2, cos, sin, pi, sqrt, ceil
from random import Random
import numpy as np
import shapely as sh
from shapely.geometry import Point, box
from shapely.affinity import scale
from mesh import Frame, shade
from craft import roundbox, skin, curve, plate, disk
from home_layouts import fronts, families, profiles
from household import mug, vessel
import life_a, life_b, life_c

WOOD, OAK, STRAW, LINEN, IVORY, BRASS, IRON = '8c5839','b58150','cfa675','f2dfba','ffedc8','ce9247','37424a'
DYES = ['486b76','b85942','70a495','e6ae54','c88475','748353','77577d']
PAINT = dict(孔雀蓝='327e83',砖红='b85942',橘='d98240',草绿='729450',原木=OAK,
             芥末黄='ce9f45',旧紫='805e7a',深海蓝='406080')


def _inside(poly,height,h):
    # Conservatively inset the scaled wall on the inside of the ribs.
    t=sqrt(1-(max(h-.4,0)/(height-.4))**2)
    return scale(poly,t,t,origin=(0,0)).buffer(-.395)


def _blocks(x,y,a,w,d):
    u,v=np.array([[-1,-1],[1,-1],[1,1],[-1,1]]).T
    c,s=np.cos(a)[:,None],np.sin(a)[:,None]
    return sh.polygons(np.stack([x[:,None]+c*u*w/2-s*v*d/2,
                                 y[:,None]+s*u*w/2+c*v*d/2],axis=-1))


def _candidates(poly,w,d,table):
    # Draw tangents along the actual inner wall, including lobes of joined shells.
    # Offset the longer pieces until both outer corners clear the sloping roof.
    if table:
        x0,y0,x1,y1=poly.bounds
        x,y,a=np.mgrid[x0:x1:.25,y0:y1:.25,0:pi/2+.01:pi/2].reshape(3,-1)
    else:
        edge=poly.boundary
        t=np.arange(.01,edge.length,.154)
        xy=sh.get_coordinates(sh.line_interpolate_point(edge,t))
        a,b=sh.get_coordinates(sh.line_interpolate_point(edge,np.minimum(t+.36,edge.length))).T
        c,d0=sh.get_coordinates(sh.line_interpolate_point(edge,np.maximum(t-.36,0))).T
        angle=np.arctan2(b-d0,a-c)+pi
        a=np.tile(angle,6)
        step=np.repeat(np.array([.024,.087,.159,.263,.429,.65])+d*.5,len(angle))
        x,y=np.tile(xy.T,6)
        x-=np.sin(a)*step
        y+=np.cos(a)*step
    blocks=_blocks(x,y,a,w,d)
    sh.prepare(poly)
    valid=sh.covers(poly,blocks)
    return x[valid],y[valid],a[valid],blocks[valid]


def _fit(row,poly,door,height,clearance,variant):
    compact=variant>0
    k,n=row['Codex编号'],row['住几个人']
    family,side,*_=fronts[k]
    # Use the same nine household anchor maps and handedness as the old street.
    x0,y0,x1,y1=poly.bounds
    dx,dy=door
    landing=box(dx-.91,dy-2.04,dx+.91,dy+.1)
    start=Point(dx,dy-1.34)
    standing=_inside(poly,height,1.82)
    walking=_inside(poly,height,.8).buffer(-clearance).intersection(standing)
    # Off-axis doorways can enter through a narrow, slanted lobe.
    start=Point(sh.get_coordinates(sh.shortest_line(start,walking))[-1])
    items=[]
    cache={}
    def place(tag,w,d,h,slot=None,target=None):
        key=w,d,h,tag=='work'
        if key not in cache:
            cache[key]=_candidates(_inside(poly,height,h),*key[:2],key[-1])
        x,y,a,tiles=cache[key]
        if target is None:
            u,v=profiles[family].get(slot or tag,(.27,.59))
            target=((-1 if variant==2 else 1)*side*u*(x1-x0)+(x0+x1)*.5,y1-v*(y1-y0))
        if tag=='work':
            target=(.35*target[0]+.65*poly.centroid.x,.35*target[1]+.65*poly.centroid.y)
        ok=~sh.intersects(tiles,landing)
        for _,_,_,_,_,_,b in items:
            ok &= ~sh.intersects(tiles,b.buffer(.064,quad_segs=2))
        score=np.hypot(x-target[0],y-target[1])
        order=np.flatnonzero(ok)
        if walking.geom_type=='MultiPolygon':
            ok &= sh.dwithin(tiles,max(sh.get_parts(walking),key=lambda v:v.area),.97)
            order=np.flatnonzero(ok)
        for i in order[np.argsort(score[ok])[:95]]:
            block=(tag,float(x[i]),float(y[i]),float(a[i]),w,d,tiles[i])
            reach=walking.difference(sh.union_all([q[-1].buffer(clearance,quad_segs=5) for q in items+[block]]))
            reach=next((v for v in sh.get_parts(reach) if v.distance(start)<.27),None)
            if reach is None:continue
            def accessible(t,u,v,r,W,D,b):
                if t in ('bath','kitchen','wardrobe','bunk'):
                    pt=Point(u-sin(r)*(D/2+clearance+.06),v+cos(r)*(D/2+clearance+.06))
                    return reach.distance(pt)<.08
                return reach.distance(b)<clearance+.135
            if all(accessible(*q) for q in items+[block]):
                items.append(block)
                return True
        return False
    def choose(tag,options,slot=None,target=None):
        for dims in (options[::-1] if compact and tag!="work" else options):
            if place(tag,*dims,slot,target):return
        raise ValueError((k,tag,[q[0] for q in items]))
    choose('bath',[(1.99,1.76,2.12),(1.78,1.59,2.02),(1.6,1.51,1.94)])
    beds=[]
    left=n
    if k in (12118,12128,12131,12148):
        beds=['crib']*(2 if k==12128 else 1)
        left-=len(beds)
    if k==12104:
        beds.append('hammock')
        left-=1
    if left>=2 and family not in ('mates','weave') and k not in (12105,12129,12132,12150):
        beds.insert(0,'double')
        left-=2
    while left:
        bunk=left>=2 and (n>=5 or (n>=4 and family in ('mates','weave')))
        beds.append('bunk' if bunk else 'single')
        left-=2 if bunk else 1
    sizes={'double':[(1.63,2.14,1.01),(1.49,2.06,1.01)],
           'single':[(1.,2.09,1.01),(.91,2.,1.01)],
           'crib':[(.82,1.39,1.04)],'bunk':[(1.05,2.1,2.33),(.97,2.06,2.23)],
           'hammock':[(2.54,1.01,1.72)]}
    for j,tag in enumerate(beds):
        aim=None if j==0 else ((x0+x1)*.5+side*(j-1)*1.32,y0+.88)
        choose(tag,sizes[tag],'double' if tag=='double' else 'single',aim)
    choose('kitchen',[(2.36,.69,1.69),(2.04,.67,1.44),(1.73,.62,1.32)])
    choose('work',[(2.23,1.93,1.47),(1.8,1.77,1.38),(1.48,1.56,1.26),(1.18,1.36,1.23),(.98,.95,1.13)])
    choose('wardrobe',[(1.31,.59,1.78),(1.06,.54,1.51),(.84,.49,1.12),(.69,.46,.96)],target=(-side*3.,.34))
    place('bench',1.47,.49,.92,target=(-side*2.28,dy-1.4))
    return [q[:-1] for q in items],clearance


def plan(row,poly,door,height):
    for clearance,variant in ((.476,0),(.436,0),(.419,1),(.402,2),(.37,1),(.35,2)):
        try:
            return _fit(row,poly,door,height,clearance,variant)
        except ValueError as failure:
            reason=failure
    raise reason


def _layer(f,name):
    return f.sub(0,0,key=f.key.split('|')[0]+'|'+name)


def _floor(f,poly,material,rng):
    # Clip the joints to the real wall; no rectangular projection past the sill.
    c,w,d={'红陶砖':('bd7454',.42,.42),'旧船板':('997056',2.36,.245),
           '宽木板':('bf9062',3.12,.318),'窄木板':('bc885e',2.35,.186),
           '水泥地':('b0aaa0',1.58,1.58),'压平的石灰地':('d4bf9f',3.1,3.1)}[material]
    f=_layer(f,'wood' if '板' in material else 'stone')
    a,b,u,v=poly.bounds
    f.flat(poly,-.009,shade(c,.72))
    for j in range(ceil((v-b)/d)):
        y=b+j*d
        for i in range(-1,ceil((u-a)/w)):
            x=a+w*(i+(j%2)*.5)
            piece=poly.intersection(box(x+.003,y+.003,x+w-.003,y+d-.003))
            if piece.area>.0001:f.flat(piece,-.001,shade(c,rng.uniform(.92,1.052)))


def _curtain(p,w,h,c):
    # A woven stripe across the hem follows the same pleats as the cloth.
    p.rod((-w*.5,0,h),(w*.5,0,h),.019,BRASS)
    q=_layer(p,'cloth')
    def point(j,t):
        s=j/30
        return ((s-.5)*w*(1-.053*t),.027*cos(12*pi*s+.36*t),h-.019-t*(h-.11)+.009*t*sin(15*s))
    skin(q,[[point(i,t) for i in range(31)]for t in (0,.16,.41,.76,.89,.91,.95,.963,1)],
         lambda i,j:shade(LINEN if i in (4,6) else c,.941+.076*cos(1.257*j)),False)
    for i in range(6):
        p.rod(((i-2.5)*w/6,0,h),((i-2.5)*w/6,0,h-.05),.017,BRASS,n=6)


def _bed(f,t,W,D,c,quilt):
    if t=='hammock':
        def pt(i,j):
            u=i/20
            return ((u-.5)*2.34,.406*j*sin(pi*u),1.49-(.81-.23*j*j)*sin(pi*u))
        skin(_layer(f,'cloth'),[[pt(i,t/4)for i in range(21)]for t in range(-4,5)],
             lambda i,j:LINEN if i%3==0 else c,False)
        for s in (-1,1):
            f.rod((s*1.18,0,0),(s*1.18,0,1.59),.049,WOOD)
            f.b(s*1.18,0,.05,.12,.88,.1,OAK,True)
        f.b(0,0,.06,2.36,.082,.09,WOOD,True)
        return
    w,d=W-.095,D-.105
    for level in ([0,1.17] if t=='bunk' else [0]):
        p=f.sub(0,0,level)
        p.b(0,0,.238,w,d,.156,WOOD,True)
        p.b(0,-d*.479,.439,w,.061,.735,OAK)
        for x in (-w*.46,w*.46):
            for y in (-d*.45,d*.45):p.b(x,y,.114,.063,.063,.228,WOOD)
        q=_layer(p,'cloth')
        roundbox(q,0,0,.393,w,d,.198,LINEN,.073,.05)
        for side in ((-.236,.236) if t=='double' else (0,)):
            q.ball(w*side,-d*.345,.522,min(w*.362,.335),IVORY,.625,.29,12)
        def pt(i,j):
            x=i/18-.5
            v=j/16
            fold=.023*sin(x*16+v*2.26+level)
            drop=max(.0,abs(x)*2-.82,(v-.85)*1.2)/.18
            return x*(w+.069),d*(v*.732-.225)+fold*(1-v),.576+fold*.427+.019*(j==1)-.174*drop*drop
        def dye(i,j):
            if quilt:return DYES[(j//3+i//4+int(level))%7]
            return LINEN if i in (0,12,14) else c
        skin(q,[[pt(i,j)for i in range(19)]for j in range(17)],dye,False)
    if t in ('bunk','crib'):
        h=1.954 if t=='bunk' else .885
        for s in (-1,1):
            for a in (-1,1):f.b(s*w/2,a*d/2,h/2,.057,.059,h,WOOD)
            f.b(s*w/2,0,h,.055,d,.063,OAK)
            for j in range(12):f.b(s*w/2,d*((j+.5)/12-.5),h-.216,.026,.031,.431,STRAW)
        if t=='bunk':
            for s in (-1,1):f.b(.219*s,d/2+.023,.96,.047,.046,1.92,WOOD)
            for j in range(6):f.b(0,d/2+.023,.212+.228*j,.432,.041,.035,STRAW)


def _cabinet(f,w,d,h,c):
    p=_layer(f,'paint')
    p.b(0,-.02,h/2,w-.059,d-.109,h,c,True)
    for s in [-1,1]:
        x=s*w*.235
        p.b(x,d/2-.071,h/2,w*.451,.038,h-.109,shade(c,.81))
        p.b(x,d/2-.054,h/2,w*.39,.034,h-.189,c)
        p.ball(s*.074,d/2-.027,h*.53,.025,BRASS)
    f.b(0,-.016,h,w-.02,d-.04,.04,OAK)


def _bath(f,w,d,c,n):
    h=1.916
    p=_layer(f,'stone')
    for i in range(6):
        for j in range(6):
            p.b(w*((i+.5)/6-.5),d*((j+.5)/6-.5),.009,w/6-.009,d/6-.009,.014,'99bcb5')
    p.b(0,-d/2+.035,h/2,w,.065,h,'ead9bf',True)
    for s in (-1,1):
        p.b(s*(w/2-.035),0,h/2,.067,d,h,'efdfc6',True)
        f.b(s*(w/2-.04),0,h,.076,d,.042,OAK)
        p.b(s*(w/2-.04),0,.235,.079,d,.47,c)
    # A sliding textile, parked at one side of a clear 1.05 m entrance.
    f.rod((-w*.475,d/2-.06,h),(w*.475,d/2-.06,h),.024,WOOD)
    _curtain(f.sub((w-1.11)/2-w/2+.056,d/2-.06),w-1.11,h,c)
    t=f.sub(.046,-d/2+.35)
    p=_layer(t,'ceramic')
    p.b(0,-.19,.546,.334,.165,.482,IVORY)
    p.rod((0,0,.018),(0,0,.392),.132,IVORY,.184,12,True)
    p.ball(0,.05,.396,.197,IVORY,1.25,.45)
    p.ball(0,.07,.468,.136,'9baca1',1.22,.095)
    x=w/2-.325
    q=f.sub(x,-d/2+.319)
    _cabinet(q,.445,.451,.774,c)
    vessel(_layer(q,'ceramic'),0,0,.791,.19,.113,IVORY)
    curve(q,(0,-.174,.801),(0,-.156,1.18),(0,0,1.003),.016,BRASS)
    plate(_layer(q,'mirror'),0,-.24,1.342,.191,'a0c7c7',.031)
    for i in range(n):q.rod((.155,-.101,.791),(.106+.014*i,-.098,.954),.007,DYES[i%7])
    q=f.sub(-w/2+.354,-d/2+.307)
    for i in range(6):q.b(0,.101*i,.043,.499,.091,.03,OAK)
    q.rod((0,-.203,.59),(0,-.203,1.811),.017,BRASS)
    q.rod((0,-.203,1.81),(0,.05,1.81),.017,BRASS)
    q.rod((0,.05,1.81),(0,.05,1.735),.042,BRASS,.099,10)


def _kitchen(f,w,d,c,n,recipe):
    for j in (-1,0,1):_cabinet(f.sub(j*w/3,0),w/3,d-.035,.796,c)
    roundbox(f,0,0,.849,w-.023,d-.019,.066,OAK)
    p=_layer(f,'metal')
    p.b(-w*.289,0,.891,.613,.479,.028,IRON)
    for j in (-1,1):
        x=-w*.289+j*.147
        disk(p,x,0,.909,.139,.012,'282d2b',10)
        if j<0 or '两口' in recipe or '蒸笼' in recipe:
            p.rod((x,0,.915),(x,0,1.104),.123,IRON if j<0 else STRAW,.14,12)
            p.rod((x,0,1.105),(x,0,1.14),.142,'686450',.044,12)
    p.b(w*.304,.027,.893,.464,.369,.023,IVORY)
    p.b(w*.304,.027,.911,.413,.327,.017,'659894')
    curve(f,(w*.304,-.187,.901),(w*.304,-.21,1.272),(w*.304,0,1.093),.016,BRASS)
    for i in range(n):
        x=(i-(n-1)*.5)*.146
        f.rod((x,-.204,.882),(x,-.204,1.026),.054,DYES[i%7],.062,10)
    if '空' not in recipe:
        f.b(0,.073,.891,.367,.24,.019,STRAW)
        for i in range(4):f.ball(-.134+i*.084,.091,.939,.047,['eea240','a9b851','bf5536'][i%3])
    if w>2.25:
        for s in (-1,1):f.b(s*.861,-.276,1.134,.043,.055,.54,WOOD)
        f.b(0,-.214,1.381,1.928,.227,.049,OAK)
        for j in range(10 if '罐' in recipe else 5):
            f.rod((-.82+j*.18,-.205,1.407),(-.82+j*.18,-.205,1.58),.078,DYES[(j+n)%7],.071,10)
        if '鱼干' in recipe:
            for i in range(5):f.ball(.16+i*.132,-.122,1.244,.039,'bb8659',.624,3.01)

class _Table(Frame):
    """Rebase detail-only legacy motifs without leaking global mesh groups."""
    def __init__(self,target,sx,sy,x=0,y=0,h=0,a=0,key='Table'):
        super().__init__(x,y,h,a,key)
        self.target=target
        self.sx,self.sy=sx,sy

    def sub(self,x,y,z=0,a=0,key=None):
        return _Table(self.target,self.sx,self.sy,*self.at(x,y,z),self.a+a,key or self.key)

    def tri(self,a,b,c,col,solid=False):
        f=_layer(self.target,self.key.split('_')[-1]) if '_' in self.key else self.target
        def pt(v):
            x,y,z=self.at(*v)
            return x*self.sx,y*self.sy,z
        f.tri(pt(a),pt(b),pt(c),col)


def _work(f,w,d,k,c,n):
    # The original tabletop scenes were built in a 2.2 x .88 m local frame.
    # Transform only those scenes, keeping chairs and working heights life-size.
    W,D=w-.056,min(.88,d-.72 if d>1.2 else .53)
    for s in (-1,1):
        for t in (-1,1):f.b(s*(W/2-.083),t*(D/2-.066),.366,.08,.075,.732,WOOD)
    roundbox(f,0,0,.72,W,D,.08,OAK,solid=True)
    for i in range(min(n,1 if d<1.2 else 4)):
        x=0 if i+2>=n and i<2 else (1 if i<2 else -1)*.27*W
        p=f.sub(x,(1 if i%2==0 else -1)*(d*.5-.217),0,(i%2)*pi)
        p.b(0,0,.427,.393,.379,.054,c,True)
        for s in (-1,1):
            for t in (-1,1):p.b(s*.147,t*.142,.208,.052,.051,.416,WOOD)
        if d>1.2:
            for s in (-1,1):p.b(s*.157,.159,.579,.036,.049,.434,WOOD)
            p.b(0,.158,.766,.393,.044,.123,c)
    if k in (12102,12109,12128,12157,12167):
        q=f.sub(0,0,.762)
        mug(_layer(q,'ceramic'),-.29*W,0,c)
        if k==12102:
            q.ball(.113,0,.062,.321,OAK,.38,.24,12)
            q.rod((.11,0,.072),(.11,0,.539),.01,BRASS)
            q.tri((.12,0,.147),(.39,0,.147),(.12,0,.493),LINEN)
        else:
            vessel(_layer(q,'ceramic'),.077,0,0,.174,.102,IVORY,c)
            for j in range(5):q.ball(.073+.114*cos(j*1.24),.087*sin(j*1.24),.126,.061,DYES[j])
        return
    source=_Table(f,W/2.22,D/.91)
    if k==12142:
        # Freestanding swing in the old table vignette hung from the ceiling.
        # Use a tabletop model instead, away from the chairs and low eaves.
        q=source.sub(-.69,0,.762)
        for s in (-1,1):
            for t in (-1,1):
                q.rod((s*.3,t*.164,0),(s*.3,0,.57),.021,OAK)
            q.rod((s*.19,0,.562),(s*.19,0,.159),.009,STRAW)
        q.rod((-.35,0,.57),(.35,0,.57),.021,WOOD)
        q.b(0,0,.155,.45,.166,.047,c)
        for i in range(6):source.b(.376+.417*cos(i),.219*sin(i),.829,.134,.134,.134,DYES[i],rot=.314*i)
        return
    maker=life_a if k<=12124 else life_b if k<=12146 else life_c
    maker.personalize(source,source,k,2.13,.87,.76,c)
    if k in (12130,12139):
        # A rack attached to the workbench carries the kite or umbrellas.
        for s in (-1,1):
            source.rod((s*1.019,0,.751),(s*1.019,0,3.14),.021,OAK)
            if k==12130:
                for x in (.525,.934):source.rod((s*x,-.597,3.14),(s*x,.597,3.14),.019,OAK)
        source.rod((-1.047,0,3.14),(1.047,0,3.14),.026,WOOD)


def _screen(f,items,poly,height,c):
    # Clip a partial privacy curtain to a bed end. No post in the aisle.
    for t,x,y,a,w,d in items:
        if t not in ('double','single','crib','bunk'):continue
        frame=Frame(x,y,0,a)
        for side in ([1,-1] if t=='bunk' else [0,1,-1]):
            p=frame.sub(side*(w/2-.039),d*.145 if side else d/2-.043,0,side*pi/2)
            span=.61*(d if side else w)
            for h in (1.81,1.56,1.27):
                block=_blocks(np.array([p.x]),np.array([p.y]),np.array([p.a]),span+.021,.085)[0]
                if _inside(poly,height,h+.06).covers(block):
                    q=f.sub(p.x,p.y,0,p.a)
                    for s in (-1,1):q.rod((s*span/2,0,.27),(s*span/2,0,h+.033),.019,WOOD)
                    _curtain(q,span,h,c)
                    return [p.x,p.y,p.a,span,h]
    raise ValueError('No room for sleeping screen')


def build(f,row,poly,door,height):
    k,n=row['Codex编号'],row['住几个人']
    family,_,_,paint,_=fronts[k]
    _,material,recipe=families[k]
    rng=Random(k)
    color=PAINT[paint]
    items,clearance=plan(row,poly,door,height)
    f=f.sub(0,0,.017)
    _floor(f,poly.buffer(-.243),material,rng)
    beds=0
    for tag,x,y,a,w,d in items:
        p=f.sub(x,y,0,a)
        if tag=='bath':_bath(p,w,d,color,n)
        elif tag=='kitchen':_kitchen(p,w,d,color,n,recipe)
        elif tag=='wardrobe':_cabinet(p,w,d,{1.31:1.72,1.06:1.45,.84:1.06,.69:.89}[w],color)
        elif tag=='work':_work(p,w,d,k,color,n)
        elif tag=='bench':
            p.b(0,0,.399,w,d-.05,.096,OAK,True)
            for s in [-1,1]:p.b(.39*w*s,0,.19,.065,.36,.38,WOOD)
            p.b(0,-.195,.648,w,.049,.438,WOOD)
            roundbox(_layer(p,'cloth'),-.29,.02,.488,.68,.354,.087,color)
        else:
            _bed(p,tag,w,d,rng.choice(DYES),k%5==1)
            beds+=2 if tag in ('double','bunk') else 1
    curtain=_screen(f,items,poly,height,color) if n>=3 else None
    assert beds==n
    return dict(beds=beds,layout=family,material=material,items=items,clearance=clearance,curtain=curtain)
