"""One ancient banyan, from the mapped crown, branch centre lines and roots.

Coordinates throughout are survey x, south, elevation.  The branch plan
has no vertical component, so daughter branches inherit the elevation of
their fork and then arch up into the underside of the crown.
"""
from math import atan2, cos, exp, hypot, pi, sin, tau
from random import Random

import numpy as np
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
import shapely as sh
from bake_town import geo, read, topo, mesh

BARK = 'ElderBark'
LIGHT = 'ElderGlow'
CROWN = 'ElderLeaves'


def _strip(grid, colors, material=BARK, closed=True):
    # Consecutive rows run along a branch. Keep circumferential fluting
    # continuous, including through steep or near-vertical portions.
    p = np.asarray(grid)
    q = np.roll(p, -1, axis=1)
    n = p.shape[1] - int(not closed)
    colors = np.broadcast_to(colors, (len(p)-1, p.shape[1], 3))
    faces = mesh.groups[material]
    for a,b,c,d,rgb in zip(*(v[:,:n].reshape(-1,3).tolist() for v in
                             (p[:-1],q[:-1],q[1:],p[1:],colors))):
        faces.append((a,b,c,rgb))
        faces.append((a,c,d,rgb))


def _tube(points, radii, n, phase=0., color='94805f', material=BARK):
    p = np.array(points, float)
    d = np.gradient(p, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1)[:,None], .001)
    axis = [1,0,0] if abs(d[0,2])>.85 else [0,0,1]
    a = np.cross(axis,d)
    a /= np.maximum(np.linalg.norm(a, axis=1)[:,None], .001)
    b = np.cross(d,a)
    t = np.arange(n)*(tau/n)
    groove = np.sin(t*3+phase)+.57*np.sin(t*5-phase)
    angle = t[None,:]+np.linspace(0,.96,len(p))[:,None]
    radius = np.asarray(radii)[:,None]*(1.+.058*groove[None,:])
    g = p[:,None,:]+radius[:,:,None]*(np.cos(angle)[:,:,None]*a[:,None,:]+
                                       np.sin(angle)[:,:,None]*b[:,None,:])
    _strip(g, np.array(mesh.rgb(color))*(.97+.077*groove[:,None]),material)


def _frame(cx,cy,floor,angle,h):
    # Interwoven living flutes, broader at the collar and tightening as
    # they rise. Vertical offsets start gradually so the survey centre holds.
    f = angle+.004*h+.11*sin(h*.026)
    r = 50.8+3.6*exp(-max(0,h)*.072)-.16*max(0,h-103)
    r += 2.8*sin(11*f)+1.6*sin(7*f+.63)+.67*sin(27*f+.2)
    r += .53*sin(34*f-1.4*sin(h*.038))+.25*sin(58*f+.83*cos(h*.063))
    return (cx+r*cos(angle)+.023*h,cy+r*sin(angle)-.018*h,floor+h)


def _flight(cx,cy,floor):
    # Start at the eastern surveyed footpath. Heights follow a constant
    # rise, not terrain samples, once we leave the landing.
    count=890
    start=.245
    x,y,_=_frame(cx,cy,floor,start,2.6)
    landing=topo.z(x+1.,y)-floor+.081
    for i in range(count):
        angle=start+tau*i/count
        yield angle,_frame(cx,cy,floor,angle,landing+i*.127)


def _stem(cx,cy,floor,rng):
    bark=mesh.Frame(key=BARK)
    # An open, arched recess facing south: the interior is a continuation
    # of the trunk shell, without caps, floor slab or a fake dark decal.
    cols=224
    levels=[-7,0,3,6,8,10,12,13,14,15,16,17,18,19,20,21,22,23,24]+list(range(26,400,4))
    angles=np.arange(cols)*(tau/cols)+pi/2
    grid=np.array([[_frame(cx,cy,floor,a,h) for a in angles] for h in levels])
    for i,h in enumerate(levels):
        if h>=21:break
        inset=max(0,min(1,(21.-h)/12.))**.56
        for k in range(-7,8):
            p=grid[i,k]
            u=abs(k)/8.
            recess=inset*(1-u**2)**.63
            p[1]-=24.*recess
            p[0]=cx+(p[0]-cx)*(1.+.25*recess)
            if h>8:
                p[2]+=min(21.-h, .22*(h-8))*recess
    color=np.array(mesh.rgb('94805f'))[None,None,:]*(.975+.068*np.sin(angles[None,:,None]*19)+
            .045*np.cos(angles[None,:,None]*31))
    colors=np.broadcast_to(color,(len(grid)-1,cols,3)).copy()
    for k in range(-7,7):
        colors[:14,k]*=.65+.33*abs(k+.5)/7.
    _strip(grid,colors)
    # The lips of the hollow are intertwined roots.
    for side in (-1,1):
        for j in range(3):
            pts=[]
            radii=[]
            for i in range(32):
                t=i/31.
                a=side*(.195+.018*j)*cos(1.57*t)
                x,y,z=_frame(cx,cy,floor,a+pi/2,-1.6+23.2*sin(1.57*t))
                pts.append((x+sin(t*11+j*2)*.7, y+1.1*cos(t*11+j*2),z))
                radii.append((1.64-.34*j)*(1.15-.8*t))
            _tube(pts,radii,9,side+j,'806847')
    # Branch wreath lies on existing ground; no added trove or furniture.
    x0,y0=cx,cy+38
    # A carpet of moss follows the ground under the wreath. Its uneven
    # edge settles into the grade rather than tracing the path geometry.
    angle=np.linspace(0,tau,67)[:-1]
    radius=np.linspace(.0,1.,20)[:,None]
    x=x0+radius*(8.+.8*np.sin(5*angle))*np.cos(angle)
    y=y0+radius*(13.+1.2*np.sin(3*angle))*np.sin(angle)
    z=topo.z(x,y)+.047-.24*radius**11+.014*np.sin(7*x+5*y)
    z=np.maximum(z,topo.ground(x,y)+.04-.18*radius**11)
    cl=np.array(mesh.rgb('6e964f'))*(.94+.048*np.sin(.9*x+2.2*y))[:,:,None]
    _strip(np.stack([x,y,z],axis=-1),cl[:-1],'Vegetation')
    for j in range(4):
        pts=[]
        for i in range(113):
            a=tau*i/112
            r=2.8+.092*cos(a*11+j*pi*.5)+.12*sin(a*3)
            x,y=x0+r*cos(a),y0+r*sin(a)
            pts.append((x,y,topo.z(x,y)+.174+.083*sin(a*11+j*pi*.5)))
        _tube(pts,[.057]*len(pts),7,j,['bb8c54','bf905b','9c693d','b7885b'][j])
    for i in range(60):
        a=rng.random()*tau
        r=rng.uniform(3.2,5.)
        x,y=x0+cos(a)*r,y0+sin(a)*r
        w=rng.uniform(.18,.63)
        t=np.arange(13)*(tau/13)+a
        rr=w*(1+.16*np.sin(4*t+1.6*i)+.084*np.cos(3*t-i))
        rr=rr*np.array([1.,.8,.49,.12,0.])[:,None]
        u=x+rr*np.cos(t)
        v=y+.69*rr*np.sin(t)
        z=topo.z(u,v)+.025+w*np.array([-.1,.12,.21,.24,.25])[:,None]
        c=np.array(mesh.rgb('779f50'))*(.9+.06*np.sin(7*u+v)+.054*np.sin(16*v))[:,:,None]
        _strip(np.stack([u,v,z],axis=-1),c[:-1],'Vegetation')
    # One winding flight of short branches grown through the fluted stem.
    # Extend into the core so that the inner end of each tread is supported.
    for i,(a,(x,y,z)) in enumerate(_flight(cx,cy,floor)):
        w=1.72+.14*sin(i*.87)
        f=bark.sub(x,y,z,a)
        c=mesh.shade('b39062',rng.uniform(.91,1.04))
        f.rod((-1.,0,-.36),(w,0,-.15),.34,c,.19,7)
        f.b((w-1.)/2,0,0,w+1,.44,.108,c)


def _boughs(data, cx,cy,floor,rng):
    forks=[]
    for i,line in enumerate(data['大枝']):
        x,y,r=np.array(line).T
        t=np.linspace(0,1,len(x))
        rise=85+78*((i*7)%17)/16
        h=rise+(293-rise)*(1-np.exp(-6*t)) - 65*t*t
        h+=np.sin(t*12+i)*12+11*np.cos(t*23+i*2)
        h+=floor
        p=np.stack((x,y,h),axis=1)
        forks.extend(p)
        # A long curved haunch gradually merges with the parent flutes.
        a=atan2(y[0]-cy,x[0]-cx)
        foot=h[0]-43.
        p=np.vstack(([[cx+32*cos(a),cy+32*sin(a),foot],
                      [cx+38*cos(a),cy+38*sin(a),foot+19]],p))
        p[2,0:2]=[cx+40*cos(a),cy+40*sin(a)]
        radius=np.r_[15,20,r*.5]
        radius[2:8]*=np.linspace(1.29,1.,6)
        _tube(p,radius,15,i)
        # Low arching seams flank the crotch. Trace the stem's live wood
        # upward onto the limb instead of an abrupt tube-to-trunk joint.
        for sign in (-1,1):
            levels=np.linspace(foot-33.,foot+14.,10)
            rib=[_frame(cx,cy,floor,a+sign*.22+.0025*(foot-z),z-floor)
                 for z in levels]
            for j in range(2,15):
                side=radius[j]*sign*(.87-.035*(j-2))
                rib.append(p[j]+[-side*sin(a),side*cos(a),-radius[j]*.59])
            widths=np.sin(np.linspace(.02,pi-.04,len(rib)))**.76*6.55
            _tube(rib,widths,8,i+.7,'887354')
    tree=cKDTree(np.array(forks)[:,:2])
    for i,line in enumerate(data['小枝']):
        x,y,r=np.array(line).T
        t=np.linspace(0,1,len(x))
        start=forks[tree.query([x[0],y[0]])[1]][2]
        h=start+t*(floor+303-start)+np.sin(7*t)*19+sin(i)*t*15
        _tube(np.stack((x,y,h),axis=1),r*.5,7,i,'886f53')
    # Hangers are tied to actual branches, not scattered in empty air.
    light=mesh.Frame(key=LIGHT)
    for x,y,z in forks[::4]:
        if hypot(x-cx,y-cy)>900 and rng.random()<.54:continue
        depth=rng.uniform(16,71)
        a=rng.random()*tau
        p=[]
        count=rng.randint(4,9)
        c=rng.choice(['a4ffe4','c6ffda','efffb8'])
        for j in range(count+1):
            t=(j+rng.uniform(-.23,.23) if 0<j<count else j)/count
            q=(x+2.8*t*cos(a)+sin(5*t),y+3.5*t*sin(a),z-depth*t)
            p.append(q)
            if depth*t>14:
                light.ball(*q,rng.uniform(.34,.97),c,1.,1.41,5)
        _tube(p,np.linspace(.35,.067,len(p)),4,a,'69634c')



def _roots(data,cx,cy,floor,rng):
    # Model only the exposed part of each root. In the crossing areas the
    # surveyed decks and paths take precedence over the tapered crest.
    guards=[g for _,g in topo.paves]
    guards.extend(g for _,g in geo('房子'))
    guards.extend(g for p,g in geo('地块') if p['kind'] in ('glowpool','water','deck'))
    protect=topo._mask((g.buffer(.52),1) for g in guards)
    free=distance_transform_edt(~protect.astype(bool))
    moss=mesh.Frame(key='Vegetation')
    from sylvan import outer
    x0,y0,x1,y1=topo.bounds
    access=np.array([(x+cos(a),y+sin(a),z)
                     for a,(x,y,z) in _flight(cx,cy,floor)])[:280]
    approach=cKDTree(access[:,:2])
    for i,line in enumerate(data['大树根']+data['小树根']):
        main=i<len(data['大树根'])
        l=np.array(line)
        count=len(l)*(5 if main else 3)
        s=np.linspace(0,len(l)-1,count)
        x,y,r=(np.interp(s,np.arange(len(l)),q) for q in l.T)
        dx,dy=np.gradient(x),np.gradient(y)
        length=np.maximum(np.hypot(dx,dy),.01)
        dist=np.hypot(x-cx,y-cy)
        a=np.linspace(0,pi,22 if main else 10)
        side=.5*r[:,None]*np.cos(a)
        u=x[:,None]-side*(dy/length)[:,None]
        v=y[:,None]+side*(dx/length)[:,None]
        height=r*(.187+.029*np.sin(s*.91+i))
        if main:height+=np.maximum(0.,1.-(dist-40)/55)**3*25.
        wave=1+.116*np.sin(8*a[None,:]+.53*s[:,None])+ .085*np.sin(4*a[None,:]-i)
        crest=height[:,None]*np.sin(a)**.77*wave
        usable=topo._sample(free,u,v)
        outside=(u<x0)|(u>x1)|(v<y0)|(v>y1)
        usable[outside]=6.
        crest*=1-topo._fade(usable,1.46,5.62)
        # Preserve an actual walkable space and clearance for the wreath
        # at the south face. This is inside the surveyed trunk footprint.
        hollow=np.hypot((u-cx),.51*(v-(cy+38.)))
        crest*=1-topo._fade(hollow,5.55,10.)
        z=topo.ground(u,v)
        if outside.any():
            z[outside]=outer(u[outside],v[outside])
        z=z-.24+crest
        if main:
            delta,step=approach.query(np.stack([u,v],axis=-1))
            z-=np.maximum(0.,z-access[step,2]+.94)*topo._fade(delta,2.3,7.3)
        z[:,[0,-1]]-=.84
        grid=np.stack((u,v,z),axis=-1)
        color=np.array(mesh.rgb('987755'))*np.clip(wave[:-1,:,None],.83,1.1)
        _strip(grid,color,closed=False)
        for j in range(2,len(s)-1,3):
            k=rng.randint(3,len(a)-4)
            if crest[j,k]<.34 or rng.random()>.37:continue
            # Localised, low moss cushions at creases in the bark.
            scale=min(1.36,r[j]*.082)
            for l in range(3):
                moss.ball(u[j,k]+l*.28*scale,v[j,k]+sin(l*3)*scale,z[j,k]-.07*scale,
                          scale*rng.uniform(.44,1.),rng.choice(['8fc25c','6aa658']),.83,.34,6)


def _crown(data,cx,cy,floor,rng):
    # One continuous volume instead of a column of leaf balls per tree.
    # Pin both skins at the surveyed edge and three circular skylights.
    from scipy.spatial import Delaunay
    polygon=sh.Polygon(data['树冠的边'])
    for p in data['树冠的空隙']:
        polygon=polygon.difference(sh.Point(p['x'],p['y']).buffer(p['半径']))
    sh.prepare(polygon)
    boundary=sh.get_coordinates(sh.segmentize(polygon.boundary,11.))
    x,y=np.mgrid[-1500:1580:15.,-1410:1410:15.]
    gen=np.random.default_rng(2750)
    inner=np.stack([x.ravel()+cx,y.ravel()+cy],axis=1)
    inner+=gen.uniform(-5.8,5.8,size=inner.shape)
    inner=inner[sh.contains_xy(polygon.buffer(-6),*inner.T)]
    xy=np.vstack([inner,boundary])
    tri=Delaunay(xy).simplices
    tri=tri[sh.contains_xy(polygon,*xy[tri].mean(1).T)]
    x,y=xy.T
    r=np.hypot(x-cx,y-cy)
    d=r/1520.
    gap=cKDTree(boundary).query(xy)[0]
    edge=np.sqrt(np.clip(gap/195.,0.,1.))
    h=np.sin(x/134+y/87)*16+np.sin(x/71-y/83)*15+np.sin(x/46+.9)*9
    # Soft bunches at three scales. Dips in the crown are both darker
    # and cooler than the little clusters catching direct sunlight.
    def tuft(count, width):
        pts=inner[gen.choice(len(inner),count,replace=False)]
        dist=cKDTree(pts).query(xy,k=2)[0]/width
        return np.exp(-dist[:,0]**2)+.27*np.exp(-dist[:,1]**2)
    p=tuft(670,74.)
    q=tuft(3200,33.)
    v=tuft(7200,17.)
    bulge=p*41.+q*19.+v*9.-39.
    mid=385.-d*d*153.+h*.59
    spread=178.-d*d*113.+h*.25+bulge
    upper=floor+mid+spread*edge
    lower=floor+mid-(spread*.48+2)*edge
    # Prefer hanging fringes to a crisp geometric boundary.
    z=gen.normal(0.,2.55,size=len(x))
    top=np.column_stack([x,y,upper+z])
    under=np.column_stack([x,y,lower-z*edge+z*(1-edge)])
    clump=np.clip(.48*p+.33*q+.19*v,0.,1.)
    faces=mesh.groups[CROWN]
    for surface,ids,base,tint in (
            (top,tri,[74,149,94],[81,65,9]),
            (under,tri[:,::-1],[61,136,95],[55,53,16])):
        colors=(np.array(base)+np.array(tint)*clump[ids].mean(1)[:,None]).astype(int)
        faces.extend((a,b,c,col) for (a,b,c),col in zip(surface[ids].tolist(),colors.tolist()))
    # Protruding sprays break up the silhouette in long views. They stay
    # clear of the three shafts so the light reaches the terrain.
    for j in np.where((gap>15)&(gap<125)&(q>.45))[0][::5]:
        radius=min(gap[j]*.96,rng.uniform(11.,46.))
        angle=rng.random()*tau
        col=rng.choice(['79b85f','87bf61','63ad70','74aa61'])
        for k in range(3):
            a=angle+k*2.13
            w=radius*rng.uniform(.42,.71)
            u=x[j]+.29*radius*cos(a)
            v=y[j]+.29*radius*sin(a)
            t=np.arange(7)*(tau/7)+a
            heights=np.array([-.85,-.41,.21,.55,.77])[:,None]
            rr=w*np.array([.12,.76,1.,.75,.16])[:,None]*(1+.13*np.sin(t*4+a))
            zz=upper[j] if k else lower[j]
            puff=np.stack([u+rr*np.cos(t),v+rr*np.sin(t),
                           zz+w*heights+.12*rr*np.cos(t*3)],axis=2)
            _strip(puff,mesh.rgb(col),CROWN)
    return np.column_stack([x,y,.69*lower+.31*upper])[gap>45.]


def _aerial(roots,rng,anchors):
    from sylvan import outer
    tree=cKDTree(anchors[:,:2])
    x0,y0,x1,y1=topo.bounds
    glow=mesh.Frame(key=LIGHT)
    for i,p in enumerate(roots):
        x,y=p['x'],p['y']
        r=p['新的半径']
        h=topo.ground(x,y) if x0<=x<=x1 and y0<=y<=y1 else float(outer(np.array([x]),np.array([y]))[0])
        t=np.linspace(0,1,21)
        phase=rng.uniform(0,tau)
        u=x+np.sin(t*8+phase)*np.sin(t*pi)*(r+.7)
        v=y+np.sin(t*4+phase*2)*np.sin(t*pi)*(r+.3)
        z=h+p['下端离地']+(p['上端离地']-p['下端离地'])*t
        if p['落地']:
            radius=r*(.69+.31*t+.57*np.exp(-t*23))
            z[0]-=1.1
        else:
            radius=r*(.026+.974*t**.68)
        points=np.stack((u,v,z),axis=1)
        _tube(points,radius,9,phase,'827150')
        # Secondary braid follows the parent and tapers back into the main root.
        for side in (-1,1):
            turns=phase+t*(12.5+2.5*cos(phase))+side*1.61
            around=np.column_stack([np.sin(turns),np.cos(turns),np.zeros_like(t)])
            vine=points+around*(radius*(.65+.36*np.sin(pi*t)))[:,None]
            _tube(vine,radius*(.08+.14*np.sin(t*pi)),5,phase,'9b885f' if side<0 else '716447')
        # Anchor the upper tip to wood within its nearest actual foliage cell.
        target=anchors[tree.query([x,y])[1]]
        t=np.linspace(0,1,10)[:,None]
        ctrl=.25*points[-1]+.75*target
        ctrl[2]=max(z[-1],target[2])+.18*np.linalg.norm(target-points[-1])
        curve=points[-1]*(1-t)**2+2*t*(1-t)*ctrl+t*t*target
        _tube(curve,r*(1+1.84*t.ravel()),7,phase,'827150')
        if not p['落地'] and i%3==0:
            for j in range(1,7):
                glow.ball(*points[j],radius[j]+.31,'a4ffe4',1,1.36,5)


def build():
    data=read('古树.json')
    air=read('气根.json')['气根']
    cx,cy=data['中心']
    floor=topo.z(cx,cy)
    rng=Random(9385)
    _stem(cx,cy,floor,rng)
    _roots(data,cx,cy,floor,rng)
    _boughs(data,cx,cy,floor,rng)
    anchors=_crown(data,cx,cy,floor,rng)
    _aerial(air,rng,anchors)
    return dict(trunk=data['树干宽'],roots=len(data['大树根']),limbs=len(data['大枝']),
                aerial=len(air),grounded=sum(p['落地'] for p in air))
