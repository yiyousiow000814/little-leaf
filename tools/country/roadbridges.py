"""Bake the common highway and all outside-town road bridges.

python tools/country/roadbridges.py path/to/map
Inputs: #740 e3ac664e, 城外/全图. Coordinates are east,south,elevation in metres.
"""
import json, sys, zlib, struct
from scipy.interpolate import CubicHermiteSpline
from pathlib import Path
from functools import lru_cache
import numpy as np
import motorgrade as mg

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'game/terrain/roadbridges'
DOC = ROOT/'docs/design/godot3d/homes/roadbridges'
UP = np.array([0.,0.,1.])
stone='cfcabd'
trim='eceae2'
steel='6b7e85'
road='747b83'
line='fff9d9'
log='845138'
deck='bc8657'
hedge='76944b'

def unit(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-8)

def grid(a,b,spacing):
    return np.linspace(a,b,max(1,int(np.ceil((b-a)/spacing)))+1)

def station(path):
    return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path[:,:2],axis=0),axis=1))]

@lru_cache(None)
def color(rgb):
    return [int(rgb[i:i+2],16)/255 for i in (0,2,4)]+[1.]

def offsets(n):
    return np.array([[np.cos(t),np.sin(t)] for t in np.arange(n)*np.pi*2/n])

class Mesh:
    def __init__(self):
        self.batch=[]

    def quad(self,a,b,c,d,col):
        v=np.stack(np.broadcast_arrays(a,b,c,d),axis=-2).reshape((-1,4,3))
        self.batch.append((v,col))

    def ring(self,vertices,col,closed=False):
        if closed:vertices=np.concatenate([vertices,vertices[:,:1]],axis=1)
        self.quad(vertices[:-1,:-1],vertices[:-1,1:],vertices[1:,1:],vertices[1:,:-1],col)

    def beam(self,start,end,w,h,col,sides=4,caps=True):
        a,b=np.broadcast_arrays(np.atleast_2d(start),np.atleast_2d(end))
        if not len(a):return
        direction=unit(b-a)
        side=np.cross(UP,direction)
        side[np.abs(direction[:,2])>.9999]=[1.,0.,0.]
        side=unit(side)
        vertical=unit(np.cross(direction,side))
        corners=np.array([[-1,-1],[1,-1],[1,1],[-1,1]]) if sides==4 else offsets(sides)
        delta=(side[:,None,:]*corners[None,:,0,None]*w+vertical[:,None,:]*corners[None,:,1,None]*h)*.5
        v=a[:,None,:]+delta
        u=b[:,None,:]+delta
        self.quad(v,np.roll(v,-1,axis=1),np.roll(u,-1,axis=1),u,col)
        if caps and sides==4:
            self.quad(*v[:,::-1].transpose(1,0,2),col)
            self.quad(*u.transpose(1,0,2),col)

    def bank(self,path,side,half,bottom,stations):
        for sign in [-1,1]:
            top=path+side*sign*half-UP*.12
            foot=top+side*sign*2.1-UP*bottom
            # Highway 57 cuts the ring road obliquely. Keep the surveyed
            # deck continuous, but return its banks behind the kerblines.
            s=(stations[:-1]+stations[1:])*.5
            keep=(s<38404.)|(s>38464.) if sign==1 else (s<38410.)|(s>38464.)
            self.quad(top[:-1][keep],top[1:][keep],foot[1:][keep],foot[:-1][keep],'988b6f')

    def pack(self):
        v=np.concatenate([x[0] for x in self.batch]).astype('<f')
        c=np.concatenate([np.broadcast_to(color(key),(len(pts),4)) for pts,key in self.batch]).astype('<f')
        # Float32 merges very close seam stations at the far end of the map.
        a1=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
        a2=np.cross(v[:,2]-v[:,0],v[:,3]-v[:,0])
        ok=np.minimum(np.linalg.norm(a1,axis=1),np.linalg.norm(a2,axis=1))>1.e-8
        v,c=v[ok],c[ok]
        xyz=v[:,:,[0,2,1]]
        n=unit(np.cross(xyz[:,2]-xyz[:,0],xyz[:,1]-xyz[:,0]))
        if not np.isfinite(xyz).all():raise ValueError('nonfinite vertex')
        limit=xyz.reshape(-1,3)
        data=struct.pack('<I',len(v))+xyz.tobytes()+np.repeat(n,4,0).tobytes()+np.repeat(c,4,0).tobytes()
        return data,limit.min(0),limit.max(0),len(v)*2

def shift(p,side,r=0.,h=0.):
    return p+side*np.asarray(r)[...,None]+UP*np.asarray(h)[...,None]

def sweep(m,p,d,profile,col,closed=False):
    m.ring(np.stack([shift(p,d,r,h) for r,h in profile],axis=1),col,closed)

def bar(m,p,d,r,h,w,t,col):
    sweep(m,p,d,[(r-w/2,h-t),(r+w/2,h-t),(r+w/2,h),(r-w/2,h)],col,True)

def paint(m,p,d,r,w=.15):
    sweep(m,p,d,[(r-w*.5,.021),(r+w*.5,.021)],line)

def column(m,q,axis,bottom,top,width,col,along=None,sides=12):
    if top<=bottom:bottom=top-.3
    u=offsets(sides)
    side=np.cross(UP,axis)
    if along:
        radius=min(.48,width*.22,along*.22)
        ring=np.sign(u)*[width*.5-radius,along*.5-radius]+radius*u
    else:ring=u*width*.5
    delta=side*ring[:,0,None]+axis*ring[:,1,None]
    m.ring(np.array([q+UP*bottom+delta,q+UP*top+delta]),col,True)

def pier(m,record,depth,portal=False):
    x,z,bearing,h,ground,*water=record
    d=np.radians(bearing)
    axis=np.array([np.cos(d),np.sin(d),0])
    side=np.cross(UP,axis)
    q=np.array([x,z,h])
    cap=2.2 if portal else 1.35
    r=15 if portal else 6
    for k in [-1,1]:
        centre=q+side*k*r
        column(m,centre,axis,ground-h-2.,-depth-cap+.14,1.8,stone)
        if water:
            column(m,centre,axis,ground-h-2.,water[0]-h+.85,3.8,'aea997')
    m.beam(q-side*(r+1.19)-UP*(depth+cap/2),q+side*(r+1.19)-UP*(depth+cap/2),2.7,cap,stone)

def highway(m,s,depth,elevated,tunnel,detail):
    p=mg.profile(s)
    axis=unit(mg.profile(s+.3)-mg.profile(s-.3))
    d=unit(np.cross(UP,axis))
    half=13.2
    # Continuous shoulders around a variable-depth box girder.
    sweep(m,p,d,[(-half,0.),(half,0.)],road)
    sweep(m,p,d,[(half,0.),(half,-.39),(8.8,-.45),(7.9,-depth),(-7.9,-depth),(-8.8,-.45),(-half,-.39),(-half,0.)],stone)
    if not elevated and not tunnel:m.bank(p,d,half,28.,s)
    if not detail:return
    for sign in [-1,1]:
        for offset in [2.3,10.7]:paint(m,p,d,sign*offset)
        stripes=(s[:-1]%12)<3.999
        a=shift(p,d,sign*6.6-.09,.022)
        b=shift(p,d,sign*6.6+.09,.022)
        m.quad(a[:-1][stripes],a[1:][stripes],b[1:][stripes],b[:-1][stripes],line)
        if tunnel:continue
        bar(m,p,d,sign*12.88,.41,.53,.41,stone)
        bar(m,p,d,sign*12.9,1.05,.16,.22,trim)
        pick=np.isclose(s%4.,0.)
        foot=shift(p[pick],d[pick],sign*12.9,.36)
        m.beam(foot,foot+UP*.63,.15,.14,steel,caps=False)
        bar(m,p,d,sign*1.47,.24,.17,.24,'b3afa4')
    if not tunnel:
        h=.91+.06*np.sin(s*.82)+.044*np.sin(s*1.81)
        sweep(m,p,d,[(-1.45,.13),(-1.45,h-.13),(-1.22,h),(1.22,h),(1.45,h-.13),(1.45,.13)],hedge)


def motorway_end(m,s):
    """Run out the median into the 9 m two-lane link at the last surveyed
    height. Keep the link's pre-existing end cap under the tapered asphalt."""
    p=mg.profile(s)
    axis=unit(np.cross(UP,mg.profile(s+.3)-mg.profile(s-.3)))
    t=np.clip((s-40200.)/72.,0.,1.)
    turn=t*t*(3.-2.*t)
    # Sink the final overlapping two metres under the rounded link cap.
    p[:,2]-=.16*np.clip((s-(s[-1]-3.))/3.,0.,1.)
    width=13.2-8.69*turn
    verge=1.46*np.maximum(0.,1.-2.*turn)
    # The existing town road follows the same centre at (24279.3,13843.9).
    sweep(m,p,axis,[(-width,.0),(width,.0)],road)
    sweep(m,p,axis,[(width,0.),(width,-.39),(-width,-.39),(-width,0.)],stone)
    for k in [-1.,1.]:
        v=shift(p,axis,k*width,-.12)
        foot=v+axis*(k*1.05)-UP*4.6
        m.quad(v[:-1],v[1:],foot[1:],foot[:-1],'988b6f')
        paint(m,p,axis,k*(width-.55-1.95*(1.-turn)))
        use=s<=40228.
        paint(m,p[use],axis[use],k*(2.3-1.9*turn[use]))
        use=s<=40224.
        bar(m,p[use],axis[use],k*(width[use]-.32),.41,.53,.41,stone)
        bar(m,p[use],axis[use],k*(width[use]-.30),1.05,.16,.22,trim)
        foot=shift(p[use],axis[use],k*(width[use]-.30),.36)
        m.beam(foot,foot+UP*.63,.15,.14,steel,caps=False)
    use=s<=40236.
    r=verge[use]
    h=.91*(r/1.46)+.014
    sweep(m,p[use],axis[use],[(-r,.013),(-r,h),(.83*r,h),(r,.013)],hedge)
    paint(m,p[~use],axis[~use],0.)

def local_frame(s,offset=0.,height=0.):
    p=mg.profile(s)
    side=unit(np.cross(UP,mg.profile(np.array(s)+.35)-mg.profile(np.array(s)-.35)))
    return shift(p,side,offset,height)

def grand(m,b):
    a,z=b['a'],b['b']
    posts=b['塔或墩']
    mid=(a+z)/2
    name=b['名']
    for x,y,h,angle,g in posts:
        q=np.array([x,y,h])
        axis=np.array([np.cos(np.radians(angle)),np.sin(np.radians(angle)),0.])
        side=np.cross(UP,axis)
        if name=='低潮大桥':
            column(m,q,axis,g-h-2.,-2.15,6.,stone,2.4,16)
            column(m,q,axis,g-h-2.,max(1.18,g+.28)-h,7.44,'aea691',3.64,16)
            m.beam(q-side*8.-UP*2.67,q+side*8.-UP*2.67,2.5,1.,stone)
        if name=='渡口铁桥':
            column(m,q,axis,g-h-2.,-6.18,19.,'a58a72',4.6,16)
            for i in range(8,int(h-g),8):column(m,q,axis,-i-.28,-i,19.4,'c3ac91',5.,16)
            m.beam(q-side*10.8-UP*6.49,q+side*10.8-UP*6.49,5.,.9,'cdb79b')
        if name=='长绳大桥':
            for sign in [-1,1]:
                foot=q+side*sign*17.7
                column(m,foot,axis,g-h-3.,4.,8.5,'c8563c',8.,16)
                m.beam(foot+UP*2.,foot+UP*84.,4.15,5.,'d97052')
                m.beam(foot+UP*82.,foot+UP*84.3,4.6,5.4,'f1d4ad')
            for height in [-3.7,36.,73.]:
                m.beam(q-side*17.7+UP*height,q+side*17.7+UP*height,3.9,3.4,'d97052')
        if name=='白帆大桥':
            for sign in [-1,1]:
                foot=q+side*sign*17.4
                column(m,foot,axis,g-h-2.,1.2,7.8,'c2beb0',8.7,16)
                m.beam(foot,q+UP*76.+side*sign*3.,5.3,5.6,'f4f1e8')
                m.beam(q+UP*70.+side*sign*3.6,q+UP*120.+side*sign*2.,4.,4.2,'f4f1e8')
            m.beam(q-UP*2.,q+UP*72.,2.32,2.41,'f4f1e8')
            m.beam(q+UP*118.-side*4.,q+UP*118.+side*4.,4.,4.,'f4f1e8')
            m.beam(q+UP*119.,q+UP*121.,1.75,1.75,'fe362c')
    # Closed abutments tie off the deep spans where the terrain falls away.
    for item in b['两头']:
        x,y,h,bearing,g=item
        if name=='低潮大桥' or name=='长绳大桥':continue
        az=np.radians(bearing)
        q=np.array([x,y,h])
        axis=np.array([np.cos(az),np.sin(az),0])
        side=np.cross(UP,axis)
        finish='b3937d' if name=='渡口铁桥' else 'c5bca7'
        pad=12.5 if name=='月牙拱桥' else 9.8
        for sign in [-1,1]:
            pos=q+side*sign*pad
            column(m,pos,axis,g-h-6.,-1.5,5.1,finish,5.8,16)
            column(m,pos,axis,g-h-6.,g-h+2.,7.1,'968576',7.1,16)
            column(m,pos,axis,-4.8,-.52,6.04,stone,6.5,16)
            for y in np.arange(-12.,g-h,-11.):
                column(m,pos,axis,y-.38,y,5.35,stone,6.05,16)
        m.beam(q-side*(pad+2.9)-UP*2.8,q+side*(pad+2.9)-UP*2.8,6.2,2.4,stone)
        if name=='渡口铁桥':
            m.beam(q-side*11.8-UP*6.8,q+side*11.8-UP*6.8,6.1,1.62,finish)
    for sign in [-1,1]:
        if name=='渡口铁桥':
            s=np.linspace(a,z,21)
            top=local_frame(s,sign*9.,-1.)
            base=local_frame(s,sign*9.,-6.)
            for row in [top,base]:
                m.beam(row[:-1],row[1:],.72,.64,'7a4c36')
            m.beam(top,base,.66,.65,'b98062')
            m.beam(np.where((np.arange(20)%2)[:,None],top[:-1],base[:-1]),np.where((np.arange(20)%2)[:,None],base[1:],top[1:]),.47,.52,'b98062')
        if name=='月牙拱桥':
            def arch(t):
                f=4.*(t-a)*(z-t)/(z-a)**2
                return local_frame(t,sign*(13.2+2.5*f),58.*f)
            path=arch(grid(a,z,4.))
            m.beam(path[:-1],path[1:],1.9,2.65,'3f8f8a')
            s=np.arange(a+16.,z,16.)
            m.beam(arch(s),local_frame(s,sign*13.),.185,.185,'eef0ec',6)
            s=np.linspace(mid-48.,mid+48.,5)
            if sign==1:
                m.beam(arch(s),local_frame(s)*2.-arch(s)+UP*(arch(s)[:,2]-mg.profile(s)[:,2])[:,None]*2.,1.65,1.54,'3f8f8a')
        if name=='长绳大桥':
            for left,right in [(a,mid-418.),(mid-418.,mid+418.),(mid+418.,z)]:
                def height(s):
                    if left==a:return 4.+80.*((s-a)/(right-a))**1.7
                    if right==z:return 4.+80.*((z-s)/(z-left))**1.7
                    return 4.+80.*((s-mid)/418.)**2
                s=grid(left,right,6.)
                wire=local_frame(s,sign*17.7,height(s))
                m.beam(wire[:-1],wire[1:],.84,.84,'b5432f',8)
                s=np.arange(left+13.,right-3.,13.)
                m.beam(local_frame(s,sign*17.7,height(s)),local_frame(s,sign*13.1),.156,.156,'b5432f',5)
            for end in [a,z]:
                m.beam(local_frame(end-6.,sign*17.7,1.4),local_frame(end+6.,sign*17.7,1.4),7.,7.,'a28d80')
        if name=='白帆大桥':
            for orientation in [-1,1]:
                j=np.arange(1.,17.)
                peak=local_frame(mid+j*0.,sign*(3.8-j*.118),67.+j*3.16)
                m.beam(peak,local_frame(mid+orientation*j*29.,sign*13.03),.23,.23,'eef5ee',6)


def over_track(m,b):
    """Keep the abutment sections aligned with the holes in the paved surface.
    Through girders, rather than a deep beam below the deck, leave a continuous
    corridor for the contact wire below the inclined approach."""
    fjord=b['编号']=='路130'
    a,z=b['两头']
    x,y,_,h,ground=b['墩'][0]
    points=np.array([a,[x,y,h],z])
    length=station(points)
    # The local road survey contains a crest which is not a pier station.
    crest=np.array([12839.3,8688.2,27.46] if fjord else [9528.1,5815.7,99.06])
    offset=np.linalg.norm(crest[:2]-points[0,:2])
    stations=np.r_[0.,offset,length[1:]]
    heights=np.r_[a[2],crest[2],h,z[2]]
    d=unit(np.cross(UP,np.gradient(points,axis=0)))
    # The track crosses obliquely within 1.04 m of the nominal 130 support.
    # Retain its survey height knot, and seat the actual bent farther south.
    support=22.8 if fjord else length[1]
    s=np.unique(np.r_[grid(0.,length[-1],1.45),stations,support])
    p=np.column_stack([np.interp(s,length,points[:,i]) for i in (0,1)]+[np.interp(s,stations,heights)])
    n=unit(np.column_stack([np.interp(s,length,d[:,i]) for i in range(3)]))
    half=b['宽']*.5
    sweep(m,p,n,[(-half,0.),(-half,-.204),(half,-.204),(half,0.)],stone)
    sweep(m,p,n,[(-half,0.),(half,0.)],road)
    for sign in (-1,1):
        edge=sign*(half-.165)
        bar(m,p,n,edge,.59,.34,.60,steel)
        bar(m,p,n,edge,.63,.38,.086,trim)
        bar(m,p,n,edge,1.13,.102,.111,steel)
        q=shift(p,n,edge,.625)
        m.beam(q,q+UP*.485,.089,.086,steel,caps=False)
    lo=shift(p,n,-.076,.021)
    hi=shift(p,n,.076,.021)
    use=(s[:-1]%6.)<3.
    m.quad(lo[:-1][use],lo[1:][use],hi[1:][use],hi[:-1][use],line)
    i=np.searchsorted(s,support)
    v=p[i]
    column(m,v,np.cross(n[i],UP),ground-v[2]-1.1,-.817,2.,stone)
    m.beam(v-n[i]*3.85-UP*.519,v+n[i]*3.85-UP*.519,1.65,.67,stone)
    for j in [0,-1]:
        top=p[j]-UP*.194
        m.beam(top-n[j]*half,top+n[j]*half,1.24,.205,trim)

# e3ac664e bridge end controls. Keep plan coordinates even at the two
# oblique crossings where the wire passes under the very end of the walk.
WIRE_END = {'路145':32.28,'路101':107.06,'路126':42.14}


def clear_span(m,b,detail):
    # The old 70 pier head crossed the catenary, so keep the survey's
    # crest as an elevation knot but carry the span on two side girders.
    points=np.array([b['两头'][0]]+[[x,y,h] for x,y,_,h,*_ in b['墩']]+[b['两头'][1]])
    key=b['编号']
    points[-1,2]=WIRE_END.get(key,points[-1,2])
    chain=station(points)
    axis=unit(np.gradient(points,chain,axis=0))
    plan=CubicHermiteSpline(chain,points[:,:2],axis[:,:2])
    s=np.unique(np.r_[grid(0.,chain[-1],1.7),chain])
    p=np.column_stack([plan(s),np.interp(s,chain,points[:,2])])
    n=unit(np.cross(UP,np.column_stack([plan(s,1),np.zeros(len(s))])))
    w=b['人行道宽']
    half=b['宽']*.5+w
    bar(m,p,n,0.,0.,half*2,.217 if w else .345,stone)
    sweep(m,p,n,[(-half+.012,.006),(half-.012,.006)],road)
    if detail:
        for sign in (-1,1):
            if w:bar(m,p,n,sign*(half-.5*w),.12,w,.126,'ddcdb9')
            u=sign*(half-.145)
            top=.77 if w else 1.04
            bar(m,p,n,u,top,.264,top+.085,steel)
            bar(m,p,n,u,top+.025,.301,.081,trim)
            bar(m,p,n,u,1.234,.137,.109,steel)
            m.beam(shift(p,n,u,top),shift(p,n,u,1.165),.096,.099,steel,caps=False)
        lo,hi=[shift(p,n,r,.016) for r in (-.076,.076)]
        use=(s[:-1]%6.)<3.
        m.quad(lo[:-1][use],lo[1:][use],hi[1:][use],hi[:-1][use],line)


def rescue_walk(m,b):
    """The rescue line branches under the first half of the footbridge."""
    start,end=np.array(b['两头'])
    tangent=unit((end-start)*[1.,1.,0.])
    normal=np.cross(UP,tangent)
    span=np.linalg.norm((end-start)[:2])
    # Level over both tracks, then two flights with a timber landing.
    step=(start[2]-end[2])/34
    tread=(span-7.8-1.15)/34.
    ranges=[(0.,7.8,0)]
    for i in range(34):
        a=7.8+i*tread+(1.15 if i>=17 else 0.)
        if i==17:ranges.append((a-1.15,a,17))
        ranges.append((a,a+tread,i+1))
    def at(x,i):
        return start+tangent*x-UP*(step*i)
    for left,right,i in ranges:
        n=max(1,int(np.ceil((right-left)/.36)))
        xs=np.linspace(left,right,n+1)
        bar(m,np.array([at(x,i) for x in xs]),normal,0.,0.,1.99,.19,deck)
        for x in xs[1:-1]:
            m.beam(at(x,i)-normal*.995,at(x,i)+normal*.995,.009,.005,log)
    controls=[(0,0),(7.8,0),(7.8+17*tread,17),(span-17*tread,17),(span,34)]
    for sign in [-1,1]:
        side=sign*normal*.914
        line=np.array([at(x,i)+side for x,i in controls])
        for a,z in zip(line,line[1:]):
            m.beam(a-UP*.235,z-UP*.235,.15,.265,log)
            for h in [.49,1.12]:
                m.beam(a+UP*h,z+UP*h,.104,.092,log)
            for loc in np.linspace(a,z,max(2,int(np.ceil(np.linalg.norm(z-a)/1.34))+1))[:-1]:
                m.beam(loc-UP*.26,loc+UP*1.16,.094,.094,log)
        m.beam(line[-1]-UP*.26,line[-1]+UP*1.16,.094,.094,log)
        for pos in [line[1],(line[2]+line[3])*.5]:
            column(m,pos,tangent,12.55-pos[2],-.19,.34,log)


def snow_span(m,b):
    """A shallow through span keeps the diagonal mountain track clear."""
    a,z=np.array(b['两头'])
    x,y,_,h,_=b['墩'][0]
    path=np.array([a,[x,y,h],z])
    s=station(path)
    knots=np.unique(np.r_[grid(0.,s[-1],1.),s])
    p=CubicHermiteSpline(s,path,np.gradient(path,s,axis=0))(knots)
    p[:,2]+=.29*np.sin(np.pi*knots/s[-1])
    side=unit(np.cross(UP,np.gradient(p,axis=0)))
    bar(m,p,side,0.,-.025,12.,.212,stone)
    bar(m,p,side,0.,0.,12.,.025,road)
    for sign in [-1.,1.]:
        edge=sign*5.79
        bar(m,p,side,edge,.78,.33,.79,steel)
        bar(m,p,side,edge,.82,.39,.07,trim)
        bar(m,p,side,edge,1.14,.10,.105,steel)
        q=shift(p,side,edge,.8)
        m.beam(q,q+UP*.32,.10,.10,steel,caps=False)
    for x in np.arange(0.,s[-1],6.):
        use=(knots>=x)&(knots<=x+3.3)
        if np.sum(use)>1:paint(m,p[use],side[use],0.)


def local(m,b,detail):
    if b['编号']=='路14':return rescue_walk(m,b)
    if b['编号']=='路138':return snow_span(m,b)
    if b['编号'] in ('路145','路126','路70'):
        return clear_span(m,b,detail)
    if b['编号'] in ('路130','路137'):
        return over_track(m,b)
    # Preserve all surveyed controls. Average incoming and outgoing normals so
    # joins are shared on the inside and outside of every corner.
    wood=b['样子'].startswith('木')
    arch=b['样子']=='石拱桥'
    timber=b['样子']=='木桁架桥'
    half=b['宽']*.5+b['人行道宽']
    begin,end=b['两头']
    if b['编号']=='路101':
        # Preserve all the timber trusswork, including its underside.
        end=[*end[:2],WIRE_END[b['编号']]]
    points=np.array([begin]+[[x,y,h] for x,y,_,h,*_ in b['墩']]+[end])
    chain=station(points)
    axis=unit(np.gradient(points,chain,axis=0))
    axis[:,2]=0.
    d=unit(np.cross(UP,axis))
    curve=CubicHermiteSpline(chain,points[:,:2],axis[:,:2])
    def sample(s):
        path=np.column_stack([curve(s),np.interp(s,chain,points[:,2])])
        tangent=curve(s,1)
        direction=unit(np.column_stack([-tangent[:,1],tangent[:,0],np.zeros(len(s))]))
        return path,direction
    stonework='c3aa89' if arch else stone
    for i,(a,z) in enumerate(zip(chain,chain[1:])):
        dep=.27 if wood else .49 if arch else max(.29,(z-a)/20)
        p,side=sample(grid(a,z,2.25))
        if wood:
            bar(m,p,side,0.,0.,half*2,.15,deck)
            if detail:
                s=grid(a,z,.22)
                spans,t=sample(s)
                for j,col in enumerate(['b68256','daab71','cb925c']):
                    use=np.arange(j,len(s)-1,3)
                    aa=spans[use]+UP*.006+axis[i]*.009
                    bb=spans[use+1]+UP*.006-axis[i]*.009
                    m.quad(aa-t[use]*half,aa+t[use]*half,bb+t[use+1]*half,bb-t[use+1]*half,col)
                for off in [-.69,0.,.69]:
                    x=shift(p,side,off*half,-.26)
                    m.beam(x[:-1],x[1:],.33,.33,log,9)
        else:
            bar(m,p,side,0.,-.018,half*2.,dep-.018,stonework)
            bar(m,p,side,0.,0.,half*2.,.024,road if b['宽']>=5.4 else 'baac93')
            if arch:
                s=grid(a,z,.72)
                g,t=sample(s)
                rise=max((z-a)*.256,1.)
                y=-rise*(2*(s-a)/(z-a)-1.)**2-.94
                sweep(m,g,t,[(-half,-.46),(-half,y),(half,y),(half,-.46)],stonework)
                for sign in (-1,1):
                    q=shift(g,t,sign*half,y+.27)
                    m.beam(q[:-1],q[1:],.39,.58,'e8d3aa')
            if detail:
                if b['人行道宽']:
                    for sign in [-1,1]:
                        w=b['人行道宽']
                        bar(m,p,side,sign*(half-w*.5),.12,w,.13,'ddcdb9')
                if b['宽']>6 and b['种类']!='匝道':
                    s=grid(a,z,3.)
                    q,t=sample(s)
                    lo=shift(q,t,-.076,.018)
                    hi=shift(q,t,.076,.018)
                    m.quad(lo[:-1:2],lo[1::2],hi[1::2],hi[:-1:2],line)
        if i>0:
            base=b['墩'][i-1][4]-p[0,2]-.79
            if wood:
                for k in [-.69,.69]:
                    pos=p[0]+k*half*side[0]
                    column(m,pos,axis[i],base,-.21,.38,log)
            elif arch:
                column(m,p[0],axis[i],base,-.36,2*half+.12,stonework,1.9)
            else:
                low=max(dep,(chain[i]-chain[i-1])/20)
                column(m,p[0],axis[i],base,-low-.23,1.55,stone)
                m.beam(p[0]-side[0]*half*.87-UP*(low+.44),p[0]+side[0]*half*.87-UP*(low+.44),2.1,.99,stone)
    if not detail:return
    for k in [-1,1]:
        off=k*(half-.113)
        foot=.12 if b['人行道宽'] else 0.
        rail=1.6 if timber else 1.1
        s=np.unique(np.r_[grid(0,chain[-1],2.16),chain])
        g,t=sample(s)
        top=shift(g,t,off,foot+rail)
        base=shift(g,t,off,foot)
        col=log if wood else steel
        m.beam(base,top,.119,.119,col)
        bar(m,g,t,off,foot+rail,.16,.141,col)
        bar(m,g,t,off,foot+.45,.16,.104,col)
        if timber:
            v=base.copy();v[1::2]=top[1::2]
            m.beam(v[:-1],v[1:],.13,.157,'aa7146')
        if not wood:bar(m,g,t,off,foot+.26,.26,.26,stonework)
    for i in [0,-1]:
        y=points[i]
        direction=axis[i]*(1 if i else -1)
        for sign in [-1,1]:
            root=y+d[i]*sign*(half-.06)-UP*.69
            m.beam(root,root+direction*1.51+d[i]*sign*.72,.36,1.29,stonework)

class Bake:
    def __init__(self):
        self.index=[]
        self.blob=bytearray()
        self.shard=0
        self.triangles=0

    def add(self,name,m):
        raw,lo,hi,n=m.pack()
        payload=zlib.compress(raw,3)
        if len(self.blob)+len(payload)>20_000_000:self.flush()
        self.index.append([name,self.shard,len(self.blob),len(payload),len(raw),*lo.tolist(),*hi.tolist(),n])
        self.blob.extend(payload)
        self.triangles+=n

    def flush(self):
        if self.blob:
            (OUT/f'spans{self.shard:02}.bin').write_bytes(self.blob)
            self.shard+=1
            self.blob.clear()

def main(root):
    mg.configure(root)
    data=root/'城外'/'全图'
    def read(file):return json.loads((data/(file+'.json')).read_bytes())
    bridges=read('高速桥')
    ordinary=read('城外公路桥')['桥']
    special=bridges['大桥']
    # A narrow stream in the 97-cell detail is absent from the global water raster.
    spans=[(1208.,1252.,1.48)]
    warnings=[]
    for b in bridges['高架']:
        a=b['从']
        for i,j in enumerate(b['跨']):
            z=a+j['长'] if i<len(b['跨'])-1 else b['到']
            spans.append((a,z,j['路面到底面']))
            a=z
    for i,b in enumerate(special):
        spans.append((b['a'],b['b'],[1.,1.98,2.1,2.1,2.2][i]))
    spans.sort()
    bake=Bake()
    for b in ordinary:
        for j,rec in enumerate(b['墩']):
            if rec[4]>rec[3]:warnings.append([b['编号'],j+1,*rec[:2],round(rec[4]-rec[3],3)])
        mesh=Mesh()
        local(mesh,b,True)
        bake.add(b['编号'],mesh)
    for b in bridges['高架']:
        if not b['墩']:continue
        mesh=Mesh()
        for j,post in enumerate(b['墩']):
            depth=max(t['路面到底面'] for t in b['跨'][j:j+2])
            pier(mesh,post,depth,b['墩的样子']=='门形架')
        bake.add(b['编号'],mesh)
    for b in special:
        mesh=Mesh()
        grand(mesh,b)
        bake.add(b['名'],mesh)
    print('Built supports and bridges',bake.triangles,flush=True)
    seams=np.unique(np.r_[[y for x in mg.tunnel for y in x],[y for x in spans for y in x[:2]],mg.distance,np.arange(0,mg.distance[-1],4.)])
    # Exact end of centreline takes priority over the last rounded metre in 分段.
    for l in np.arange(0.,mg.distance[-1],480.):
        h=min(mg.distance[-1],l+480.)
        cuts=np.unique(np.r_[l,h,([40200.] if l<40200.<h else []),[z for x in spans for z in x[:2] if l<z<h],[z for x in mg.tunnel for z in x if l<z<h]])
        mesh=Mesh()
        for a,z in zip(cuts,cuts[1:]):
            if z-a<.0001:continue
            s=seams[(seams>=a)&(seams<=z)]
            mid=(a+z)/2.
            elevated=next((x[2] for x in spans if x[0]<=mid<x[1]),0.)
            tunnel=any(x<=mid<y for x,y in mg.tunnel)
            if a==40200.:
                motorway_end(mesh,s)
            else:
                highway(mesh,s,elevated or .5,bool(elevated),tunnel,True)
        if l<=38410.<h:
            # Close the exposed web ends where the box girder meets the
            # shallower embankment section above the angled approach.
            for knot in (38410.,38450.):
                a,b,c,d=(local_frame(knot,x,h)[0] for x,h in
                         [(-8.72,-.45),(8.72,-.45),(7.9,-1.30),(-7.9,-1.30)])
                mesh.quad(a,b,c,d,stone)
            # Skewed wing walls preserve at least 1.5 m of clear shoulder.
            for start,finish in [(38410.,38404.),(38464.,38452.)]:
                a=local_frame(start,-13.2)[0]
                b=local_frame(finish,13.2)[0]
                mesh.beam(a-UP*5.,b-UP*5.,.92,9.2,'b3a994')
                mesh.beam(a-UP*1.61,b-UP*1.61,1.19,.29,stone)
                if start==38464.:
                    mesh.beam(b-UP*5.,local_frame(start,13.2)[0]-UP*5.,.92,9.2,'988b6f')
        if l<=1208.<h:
            for s,direction in [(1208.,-1.),(1252.,1.)]:
                left=local_frame(s,12.84)[0]
                right=local_frame(s,-12.84)[0]
                m=mesh
                m.beam(left-UP*6.,right-UP*6.,2.3,11.,'afaa96')
                m.beam(left-UP*1.5,right-UP*1.5,2.77,.46,stone)
                for side in [-1.,1.]:
                    foot=local_frame(s,side*12.4)[0]
                    m.beam(foot-UP*5.4,local_frame(s+direction*5.,side*16.)[0]-UP*5.4,.82,9.26,'b9b39d')
        bake.add('S'+str(int(l)),mesh)
    bake.flush()
    (OUT/'index.json').write_text(json.dumps(bake.index,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    report={'base':'e3ac664e','highway_m':round(float(mg.distance[-1]),3),'structures':len(ordinary),'viaducts':len(bridges['高架']),'ordinary_supports':2+sum(len(q['墩']) for q in ordinary if q['编号'] not in ('路70','路14','路138')),'major_supports':sum(len(q['塔或墩']) for q in special),'highway_supports':sum(len(q['墩']) for q in bridges['高架']),'triangles':bake.triangles,'shards':bake.shard,'files':len(bake.index),'major':special,'local_deck_below_ground_x_y_m':warnings,'low_clearance':[q for q in read('桥下太矮_等地图改')['处'] if q['桥'].startswith(('高','路'))]}
    (DOC/'audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    print(json.dumps({k:v for k,v in report.items() if isinstance(v,(int,float))}))

if __name__=='__main__':
    main(Path(sys.argv[1]))
