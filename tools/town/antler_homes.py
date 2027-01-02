"""Deer Plain survey 913c9118. Metres, u right, v inward, datum at finished floor."""
import bisect
from functools import lru_cache
from math import pi,tau,atan2,sin,cos,ceil
from random import Random
import json

from facades5 import Local, face
from mesh import Frame, shade
import topo
import shapely as sh
import numpy as np

WOOD='b98d63'
TRIM='d3ad80'
BEAM='926842'
PAPER='fdf3dc'
STONE='ddd3bf'
PALE='efe6d2'
LEAF=('93b85c','a3c272')
SIDES=(-1,1)


@lru_cache(None)
def survey(folder):
    rows={}
    for path in sorted((folder/'房子设计/房子').glob('*.json')):
        for h in json.loads(path.read_bytes()):
            k=h['编号']
            assert k not in rows and h['层数']==1,k
            rows[k]=h
    assert len(rows)==135,len(rows)
    return rows


def fit(folder,terrain):
    """Trim the hidden DEM vertices under floors. Do not change the road datum."""
    if not (folder/'房子设计/房子').is_dir():return
    x0,y0=terrain.bounds[:2]
    levels={k:h for k,h,*_ in json.loads((folder/'地图/房子高度.json').read_bytes())['房子']}
    for k,h in survey(folder).items():
        p=h['位置']
        x,y=p['门面正中']
        a,b=p['往右']
        j,i=round(y-y0),round(x-x0)
        r=ceil(h['宽']/2+h['深'])+3
        sl=np.s_[j-r:j+r+1,i-r:i+r+1]
        yj,xi=np.mgrid[sl]
        u,v=xi+x0-x,yj+y0-y
        field=terrain._bed[sl]
        footprint=(abs(u*a+v*b)<h['宽']/2+1.26)&(abs(b*u-a*v-h['深']/2)<h['深']/2+1.26)
        keep=footprint&(field>levels[k]-.066)
        field[keep]=levels[k]-.066
        terrain._surface[sl][keep]=np.minimum(levels[k]-.066,terrain._surface[sl][keep])


class Roof:
    def __init__(self,design):
        table=design['高度表']
        self.u,self.v,self.grid=table['u'],table['v'],table['高']
        self.thickness=design['厚']
        assert len(self.grid)==len(self.v) and all(len(row)==len(self.u) for row in self.grid)

    @staticmethod
    def cell(a,x):
        i=max(0,min(len(a)-2,bisect.bisect(a,x)-1))
        return i,max(0,min(1,(x-a[i])/(a[i+1]-a[i])))

    def __call__(self,x,y):
        i,u=self.cell(self.u,x)
        j,v=self.cell(self.v,y)
        a,b=self.grid[j],self.grid[j+1]
        return (a[i]*(1-u)+a[i+1]*u)*(1-v)+(b[i]*(1-u)+b[i+1]*u)*v

    def pt(self,x,y,dz=0):
        return x,y,self(x,y)+dz


def intervals(bounds,cuts=()):
    cuts=sorted(set(bounds)|{s for s in cuts if bounds[0]<s<bounds[-1]})
    return zip(cuts,cuts[1:])


def sprout(f,rng,x,y,z,height=.34):
    t=rng.uniform(0,tau)
    dx,dy=.038*cos(t),.038*sin(t)
    h=height*rng.uniform(.72,1.08)
    f.tri((x-dx,y-dy,z),(x+dx,y+dy,z),(x-3*dy+.04,y+3*dx,z+h),rng.choice(LEAF))


def blossom(f,rng,x,y,z):
    color=rng.choice(('fff6de','fff8e8','ffd55c','ffaca4'))
    h=z+rng.uniform(.27,.39)
    f.tri((x-.011,y,z),(x+.011,y,z),(x,y,h),'88ab4f')
    for i in range(5):
        t=i*tau/5
        u,v=.095*cos(t),.095*sin(t)
        f.q((x,y,h),(x+.53*u-.35*v,y+.53*v+.35*u,h+.018),(x+u,y+v,h+.023),
            (x+.53*u+.35*v,y+.53*v-.35*u,h+.018),color)
    f.tri((x-.026,y-.018,h+.019),(x+.026,y-.018,h+.019),(x,y+.024,h+.019),'ffb447')


def roof(f,h,z,rng):
    e=h['外观']
    holes=[o['范围'] for o in e['天窗']]
    d=h['深']
    x0,x1=z.u[0],z.u[-1]
    y0,y1=z.v[0],z.v[-1]
    turf=f.sub(key='LivingRoof')
    grass=f.sub(key='Sedge')
    stone=f.sub(key='Stone')
    # Use an actual opening in both surfaces. Break strips only at the specified
    # glass edges; every input vertex is preserved, including the last grass row.
    for a,b in intervals(z.u,[n for l,_,r,_ in holes for n in (l,r)]):
        active=[(v,w) for l,v,r,w in holes if l<(a+b)/2<r]
        cuts=[0,d]+[s for pair in active for s in pair]
        for c,t in intervals(z.v,cuts):
            if any(v<(c+t)/2<w for v,w in active):continue
            q=[(a,c),(b,c),(b,t),(a,t)]
            turf.q(*(z.pt(*p) for p in q),LEAF[0],True)
            if c<d:
                f.q(*(z.pt(*p,-z.thickness) for p in reversed(q)),h['天花'][0])
        # Continuous brown earth lip, curved fascia, and closed soffit.
        for u,v,material in ((0,-.2,'795336'),(-.2,-.46,WOOD)):
            f.q(z.pt(a,y0,u),z.pt(b,y0,u),z.pt(b,y0,v),z.pt(a,y0,v),material)
        f.q(z.pt(a,y0-.008,-.41),z.pt(b,y0-.008,-.41),z.pt(b,y0-.008,-.447),z.pt(a,y0-.008,-.447),BEAM)
        # The survey gives the rear row relative to the floor. Blend only beyond
        # that row, into the installed game's independent one metre ground mesh.
        def toe(x):
            y=y1+.36
            return x,y,topo.ground(*f.at(x,y)[:2])-f.h-.041
        for i in range(3):
            u=a+(b-a)*i/3
            v=a+(b-a)*(i+1)/3
            turf.q(z.pt(u,y1),z.pt(v,y1),toe(v),toe(u),LEAF[0],True)
        # Solid earthen backfill behind the retaining wall.
        stone.q((a,d,-.45),(b,d,-.45),z.pt(b,d,-.27),z.pt(a,d,-.27),STONE,True)
    # Birch-backed rafters follow the actual curve, stopping at light wells.
    n=ceil(h['宽']/1.04)
    for i in range(n):
        x=x0+(i+.5)*h['宽']/n
        skip=[(v-.05,w+.05) for l,v,r,w in holes if l-.06<x<r+.06]
        for a,b in intervals([y0,*[y for y in z.v if y<d and y>y0],d],[y for s in skip for y in s]):
            if not any(v<(a+b)/2<w for v,w in skip):
                f.rod(z.pt(x,a,-.468),z.pt(x,b,-.468),.07,h['天花'][1],n=6)
    for x in (x0,x1):
        for a,b in intervals(z.v,[0,d]):
            for u,v,color in ((0,-.2,'896345'),(-.2,-.46,WOOD)):
                f.q(z.pt(x,a,u),z.pt(x,b,u),z.pt(x,b,v),z.pt(x,a,v),color)
            if a>=d:
                stone.q((x,a,-1.2),(x,b,-1.2),z.pt(x,b,-.42),z.pt(x,a,-.42),STONE)
        f.q(z.pt(x,y1),toe(x),(x,y1+.36,-1.2),(x,y1,-1.2),'987953')
    for i in range(round(h['宽']*30)):
        u=x0+(i+rng.uniform(.06,.94))/30
        v=y0-.012
        tip=z(u,v)
        s=rng.uniform(-.043,.043)
        grass.q((u-.023,v+.02,tip),(u+.023,v+.02,tip),(u+s+.014,v-.092,tip-.14),(u+s-.014,v-.092,tip-.14),rng.choice(LEAF))
        grass.tri((u+s-.015,v-.092,tip-.14),(u+s+.015,v-.092,tip-.14),(u+2*s,v-.13,tip-rng.uniform(.29,.42)),rng.choice(LEAF))
    clear=holes+[(o['u']-.43,o['v']-.43,o['u']+.43,o['v']+.43) for o in e['烟囱']]
    area=h['宽']*e['屋顶']['占地深']
    for i in range(round(area*18)):
        u=rng.uniform(x0+.01,x1-.01)
        v=rng.uniform(y0+.02,y1)
        if any(l-.06<u<r+.06 and a-.06<v<b+.06 for l,a,r,b in clear):continue
        sprout(grass,rng,u,v,z(u,v)-.018)
    m=round(.35*area)
    while m>0:
        u=rng.uniform(x0+.075,x1-.075)
        v=rng.uniform(y0+.1,y1-.11)
        if any(l-.15<u<r+.15 and a-.15<v<b+.15 for l,a,r,b in clear):continue
        blossom(f.sub(key='Linen'),rng,u,v,z(u,v)-.016)
        m-=1
    return [*f.at(x0,y1+.36)[:2],*f.at(x1,y1+.36)[:2]]


def skylights(f,e,z):
    for cut in e['天窗']:
        a,b,c,d=cut['范围']
        top=cut['顶']
        ring=[(a,b),(c,b),(c,d),(a,d)]
        cap=[(x,y,top+(.06 if y==b else 0)) for x,y in ring]
        f.sub(key='Windows').q(*cap,'b1d4db',True)
        for i,p in enumerate(ring):
            q=ring[i-1]
            f.q(z.pt(*q,-.464),z.pt(*p,-.464),cap[i],cap[i-1],'fff4de')
            f.rod(cap[i-1],cap[i],.046,BEAM,n=5)
        # Woven willow rim kept just off the glazing and open at the flue.
        def stake(j,h):
            t=tau*j/12
            x=(a+c)/2+cos(t)*(.72*(c-a)+.14)
            y=(b+d)/2+sin(t)*(.72*(d-b)+.14)
            return z.pt(x,y,h)
        for j in range(12):
            x,y,h=stake(j,.3)
            if any(abs(o['u']-x)<.28 and abs(o['v']-y)<.28 for o in e['烟囱']):continue
            f.rod(stake(j,-.034),(x,y,h),.02,BEAM,n=4)
            for t in (.13,.244):f.rod(stake(j-1,t),stake(j,t),.014,WOOD,n=4)
    stone=f.sub(key='Stone')
    for o in e['烟囱']:
        x,y,w,d,t=(o[key] for key in ('u','v','宽','深','顶'))
        low=z(x,y)-.43
        stone.b(x,y,(low+t-.22)/2,w,d,t-.22-low,STONE,True)
        for i in range(1,4):
            stone.b(x,y,low+(t-.22-low)*i/4,w+.014,d+.014,.02,'b79f80')
        for i in SIDES:
            for j in SIDES:stone.b(x+i*(w/2-.058),y+j*(d/2-.058),t-.15,.1,.1,.16,STONE)
        stone.b(x,y,t-.04,w+.16,d+.16,.08,PALE,True)
        stone.b(x,y,t-.215,w-.17,d-.17,.01,'544036')

def paper(f,x,b,w,h,tint=PAPER,patch=False):
    f.sub(key='RicePaper').panel(x,0,b,w,h,tint)
    nr=max(1,round(w/.3));nh=max(1,round(h/.3))
    for i in range(nr+1):
        f.b(x+w*(i/nr-.5),0,b+h/2,.07 if i in (0,nr) else .025,.095,h+.055,TRIM)
    for i in range(nh+1):
        f.b(x,0,b+h*i/nh,w,.087,.07 if i in (0,nh) else .025,TRIM)
    if patch:f.panel(x-w*.5+w*1.5/nr,-.004,b+h*2/nh,w/nr,h/nh,'ebb588')


def shelves(f,x,b,w,rng):
    for i,h in enumerate((.6,1.15)):
        length=min(1.16,w-.08)
        u=x+(-1 if i else 1)*(w-length)*.5
        f.b(u,-.24,h-.032,length,.52,.064,WOOD)
        for s in SIDES:f.rod((u+s*.35*length,-.052,h-.32),(u+s*.35*length,-.398,h-.062),.037,BEAM,n=5)
        for j in range(max(1,int(length/.364))):
            a=u+(j-(max(1,int(length/.364))-1)/2)*.355
            f.rod((a,-.291,h),(a,-.291,h+.063),.137,BEAM,.165,n=10)
            f.rod((a,-.291,h+.063),(a,-.291,h+.068),.146,TRIM,n=10)
            for k in range(3):
                angle=k*tau/3+j
                f.ball(a+.076*cos(angle),-.291+.076*sin(angle),h+.107,.065,
                       rng.choice(('e9b56d','dec294','f3d391','c98f56')),1.04,.72,n=5)


def door(f,o,e):
    x,w,h=o['中'],o['宽'],o['高']
    c=e['门颜色']
    for i in SIDES:f.b(x+i*(w+.075)/2,0,h/2,.075,.145,h,BEAM)
    f.b(x,0,h+.05,w+.22,.17,.10,BEAM)
    if e.get('门帘'):
        cloth=e['门帘']
        b=cloth['底']
        f.rod((x-.5*w-.15,-.14,h),(x+.5*w+.15,-.14,h),.028,BEAM,n=7)
        for j in range(cloth['片']):
            start=x-w/2+w*j/cloth['片']+.015
            def node(i,t):
                u=start+i*(w/cloth['片']-.03)/6
                return u,-.14-.021*sin(2.1*i+j)-.012*t,h*(1-t)+(b+.016*cos(i+j))*t
            for i in range(6):
                f.sub(key='Linen').q(node(i,0),node(i+1,0),node(i+1,1),node(i,1),cloth['颜色'])
    else:
        # The panels are parked on their separate tracks at the jambs.
        for s in SIDES:
            a=x+s*(.63*w+.063)
            g=f.sub(a,s*.026-.223)
            g.b(0,0,.313,w*.51,.056,.62,c)
            paper(g,0,.63,w*.51,h-.67,shade(c,1.23))
            g.b(-s*w*.201,-.052,.97,.041,.034,.225,'513a2b')


def walls(f,h,z,rng):
    e=h['外观'];w,d=h['宽'],h['深']
    front=e['檐下纸窗'];bottom=front['底']
    for side in 'SWE':
        g,a,b,s=face(f,-w/2,w/2,0,d,side)
        stone=g.sub(key='Stone')
        # Side windows share the same coordinates on the inside and outside.
        windows=[o for o in e['窗'] if o['面']==side]
        cuts=[]
        for i,o in enumerate(windows):
            x,t,l,r=o['中']*s,o['底'],o['宽'],o['高']
            cuts.append((x-l/2,x+l/2,t,t+r))
            paper(g,x,t,l,r,patch=side=='S' and i==0 and h['编号']==10930)
            if side=='S' and o['式']=='两个高度的窗台' and e.get('门帘'):
                shelves(g,x,t,l,rng)
        if side=='S':
            for o in e['门']:
                door(g,o,e)
                cuts.append((o['中']-o['宽']/2,o['中']+o['宽']/2,0,o['高']))
            cuts.append((front['从'],front['到'],bottom,99))
            grid=z.u
            top=lambda x:z(x,0)-.44
        else:
            grid=[s*v for v in z.v]
            top=lambda x:z(w*.5*(-1 if side=='W' else 1),s*x)-.44
        for l,r in intervals([a,b],grid+[u for x,y,_,_ in cuts for u in (x,y)]):
            start=-1.24
            for low,high in sorted([(v,t) for x,y,v,t in cuts if x<(l+r)/2<y]+[(99,99)]):
                if low>start:
                    p,q=min(low,top(l)),min(low,top(r))
                    if min(p,q)>start:
                        for y in (-.02,.08):
                            stone.q((l,y,start),(r,y,start),(r,y,q),(l,y,p),PALE if side=='S' else STONE,True)
                start=max(start,high)
        for l,r,c,t in cuts:
            if t>=99:continue
            for x in (l,r):stone.q((x,-.02,c),(x,.08,c),(x,.08,t),(x,-.02,t),PALE)
            for height in (c,t):stone.q((l,-.02,height),(l,.08,height),(r,.08,height),(r,-.02,height),STONE)
    x0,x1=front['从'],front['到']
    count=ceil((x1-x0)/.36)
    def pos(x,t,y=0):return x,y,bottom+(z(x,0)-.52-bottom)*t
    for j in range(count):
        l=x0+(x1-x0)*j/count
        r=l+(x1-x0)/count
        f.sub(key='RicePaper').q(pos(l,0),pos(r,0),pos(r,1),pos(l,1),PAPER)
        f.rod(pos(l,0),pos(l,1),.021,TRIM,n=4)
        for t in (1/3,2/3,1):f.rod(pos(l,t),pos(r,t),.052 if t==1 else .018,TRIM,n=4)
    f.b(0,-.034,bottom-.056,w,.19,.119,WOOD)
    posts=[-w*.5+.12,w*.5-.12]
    for o in e['门']+e['窗']:
        if o['面']!='S':continue
        for s in SIDES:
            x=o['中']+s*(o['宽']/2+.12)
            if all(abs(x-u)>.45 for u in posts):posts.append(x)
    for x in posts:f.rod((x,-.065,-.36),z.pt(x,0,-.38),.105,WOOD,n=9)
    # The detailed rooms stream in at the doorway. The sill must still hide
    # the terrain when seen through an open entrance from across the street.
    deck=h['里面'][0]['地面']
    f.sub(key='Stone' if '砂岩' in deck else 'Timber').b(0,d/2,-.368,w-.04,d-.04,.68,deck.split('#')[1][:6])


def disc(f,o,z):
    g=f.sub(o['中'],-1,o['底']+.21)
    for s in SIDES:
        g.rod((s*.14,0,.135),(s*.14,0,z(o['中']+s*.14,-1)-g.h+f.h-.43),.009,BEAM,n=5)
    g.rod((0,.024,0),(0,-.024,0),.21,BEAM,n=20)
    for side in SIDES:g.rod((0,0,0),(0,side*.036,0),.188,o['颜色'],n=20)
    icon=o['样子']
    for s in SIDES:
        y=s*.039
        def draw(x,a,u,b,r=.016):g.rod((x,y,a),(u,y,b),r,PALE,n=5)
        def dot(u,v,r):g.rod((u,y,v),(u,y+s*.006,v),r,PALE,n=13)
        def shape(*pts):g.q(*[(u,y,v) for u,v in pts],PALE)
        if icon=='圆饼':dot(0,0,.117)
        elif icon=='蹄印点心':
            for j in SIDES:dot(.057*j,0,.049)
        elif icon=='茶壶':
            dot(0,-.02,.09);draw(.08,-.01,.15,.06);draw(-.1,.05,-.14,0);draw(-.05,.09,.05,.09)
        elif icon=='小布袋':
            shape((-.08,-.12),(.08,-.12),(.1,.06),(-.1,.06));draw(-.06,.1,.06,.1)
        elif icon=='毡帽':
            draw(-.14,-.04,.14,-.04);shape((-.09,-.03),(.09,-.03),(.05,.11),(-.05,.11))
        elif icon=='碗和筷':
            shape((-.13,.02),(.13,.02),(.07,-.1),(-.07,-.1));draw(-.02,.03,.1,.14,.01);draw(.02,.03,.14,.12,.01)
        elif icon=='鹿角':
            for j in SIDES:draw(j*.02,-.12,j*.08,.02);draw(j*.08,.02,j*.06,.13);draw(j*.08,.02,j*.14,.09)
        elif icon=='三缕烟':
            for a in (-.08,0,.08):draw(a,-.12,a+.03,-.02);draw(a+.03,-.02,a-.01,.06);draw(a-.01,.06,a+.02,.13)
        elif icon in ('矮灯','伞'):
            shape((-.13,.02),(.13,.02),(.05,.11),(-.05,.11));draw(0,.02,0,-.13)
        elif icon=='叶子':shape((0,-.12),(.08,.0),(0,.13),(-.08,.0))
        elif icon=='枕头和月亮':dot(.03,.05,.07);shape((-.13,-.11),(.13,-.11),(.13,-.05),(-.13,-.05))
        elif icon=='篮子':
            shape((-.11,.0),(.11,.0),(.08,-.12),(-.08,-.12))
            for k in range(6):
                a=pi*k/6;draw(.1*cos(a),.1*sin(a),.1*cos(a+pi/6),.1*sin(a+pi/6),.012)
        elif icon=='毛笔':draw(-.1,-.1,.1,.1,.021)
        else:shape((-.1,-.1),(.1,-.1),(.1,.1),(-.1,.1))

def roadside(f,e,terrain,rng):
    for o in e['门口的东西']:
        x,y,w=o['中'],-o['离墙'],o['宽']
        if '凳' in o['东西']:
            for j in SIDES:f.sub(key='Stone').b(x+j*w*.3,y,.03,.26,.36,.7,STONE)
            f.b(x,y,.42,w,.42,.08,WOOD)
        elif '水' in o['东西']:
            f.rod((x,y,-.38),(x,y,.37),.26,STONE,.35,14)
            f.sub(key='Windows').rod((x,y,.375),(x,y,.39),.304,'89b5b8',n=14)
            for j in range(14):
                p=lambda i:(x+.33*cos(tau*i/14),y+.33*sin(tau*i/14),.4)
                f.rod(p(j),p(j+1),.037,PALE,n=5)
        else:
            for j in SIDES:f.b(x+j*w*.34,y,-.08,.08,.25,.56,BEAM)
            f.b(x,y,.25,w,.34,.23,WOOD)
            for j in range(135):
                sprout(f.sub(key='Sedge'),rng,x+rng.uniform(-.43,.43)*w,y+rng.uniform(-.14,.14),.35,.23)
    for o in e['矮灯']:
        x,y,t=o['中'],-o['离墙'],o['高']
        f.rod((x,y,-.71),(x,y,t-.06),.057,BEAM,.046,n=7)
        f.rod((x,y,t-.11),(x,y,t),.215,'644a38',.074,11)
        f.sub(key='PorchLight').rod((x,y,t-.183),(x,y,t-.11),.12,'ffc96d',.146,10)
    # A continuous earthen apron. Preserve the specified maximum grade and
    # let the lower end run into the installed footway, never add a step.
    o=e['门'][0]
    x=o['中'];r=o['宽']/2+.038
    rise=e['门前坡']['高']
    length=max(.35,rise/.12)
    footprint=sh.LineString([f.at(x,0)[:2],f.at(x,-length-.32)[:2]])
    paved=any(g.intersects(footprint) for _,g in topo.paves)
    def lane(u,v):
        y=-length*v
        return x+u,y,-rise*v-.004
    def edge(s,v):
        u=x+s*(r+(.17 if paved else .32))
        y=-length*v
        return u,y,min(-rise*v-.028,terrain(*f.at(u,y)[:2])-f.h-.038)
    for i in range(5):
        v=i/5;t=v+.2
        f.sub(key='Path').q(lane(-r,v),lane(-r,t),lane(r,t),lane(r,v),'d9ceb8',True)
        for s in SIDES:
            f.sub(key='Path' if paved else 'Sedge').q(lane(r*s,v),lane(r*s,t),edge(s,t),edge(s,v),'d8c8ab' if paved else 'a8bc68')


def sheds(f,e,rng):
    for o in e['旁边的草坡']:
        a,b,c,d=o['范围'];w=c-a
        top=o['前高'];back=o['后高']
        m=(a+c)/2
        roof=f.sub(key='LivingRoof')
        roof.q((a,b,top),(c,b,top),(c,d,back),(a,d,back),LEAF[1],True)
        stone=f.sub(key='Stone')
        for x in (a,c):stone.q((x,b,-.86),(x,d,-.86),(x,d,back),(x,b,top),STONE)
        for y,t in ((b,top),(d,back)):
            stone.panel(m,y,-.86,w,t+.86,STONE)
            f.b(m,y,t-.09,w+.07,.08,.18,WOOD)
        f.b(m,b-.048,.867,1.062,.09,1.75,'8a573b')
        for j in range(6):f.b(m+.17*(j-2.5),b-.095,.869,.158,.054,1.742,WOOD)
        for t in (.26,1.44):f.b(m,b-.133,t,1.075,.07,.1,BEAM)
        for _ in range(round(w*(d-b)*22)):
            v=rng.random()
            sprout(f.sub(key='Sedge'),rng,rng.uniform(a,c),b+v*(d-b),top+v*(back-top)-.02)


def details(f,h,z,rng):
    from _reg_antler import HERD,BRACE,_deer,Model
    k=h['编号'];w=h['宽'];d=h['深']
    if k==BRACE:
        for x in (-w/2+.24,-w/2+1.17):
            f.rod((x,-.95,-.45),z.pt(x,-.95,-.43),.079,BEAM,n=7)
            f.rod((x,-.95,2.08),z.pt(x+.42,-.92,-.446),.055,WOOD,n=6)
        for i in range(7):
            a=pi*i/12
            x,y=-w/2+2.23*cos(a),-.98+2.23*sin(a)
            pt=z.pt(x,y,.447)
            if not i%2:f.rod(z.pt(x,y,-.02),pt,.036,BEAM,n=6)
            if i:f.rod(last,pt,.022,'e0bb6c',n=4)
            last=pt
    if k in HERD:
        def height(x,y):
            return f.h+z((x-f.x)*f.c+(y-f.y)*f.s,(x-f.x)*f.s-(y-f.y)*f.c)
        g=Frame(*f.at(.52,.72,z(.52,.72)),f.a+pi/2+.38*sin(k),'Timber')
        _deer(Model(g,.91,height),rng)
    for trace in h.get('痕迹',[]):
        if '防滑草垫' in trace:
            for i in range(33):
                y=d+1+i*.064
                f.q(z.pt(-.52,y,.026),z.pt(.52,y,.026),z.pt(.52,y+.063,.026),
                    z.pt(-.52,y+.063,.026),'c8aa62' if i%2 else 'd6bc76')
            for x in (-.45,0,.45):f.rod(z.pt(x,d+1,.041),z.pt(x,d+3.1,.041),.014,BEAM,n=4)
        if '屋顶上哪一片花' in trace:
            for _ in range(100):
                x=rng.uniform(-.27,.27)*w
                y=d+1.34+.47*sin(x*2)+rng.uniform(-.51,.51)
                blossom(f.sub(key='Linen'),rng,x,y,z(x,y))


def build(h,base,terrain):
    k=h['编号'];loc=h['位置'];e=h['外观']
    f=Local(*loc['门面正中'],base,atan2(*loc['往右'][::-1]),'Timber')
    z=Roof(e['屋顶'])
    rng=Random(k)
    end=roof(f,h,z,rng)
    skylights(f,e,z)
    walls(f,h,z,rng)
    if e.get('招牌'):disc(f,e['招牌'],z)
    roadside(f,e,terrain,rng)
    sheds(f,e,rng)
    details(f,h,z,rng)
    return [.041,h['总高'],end]
