"""Build the underground station in metre coordinates relative to 24820,7196."""
from maple38 import source, TER, struct, np, json, zlib
import math
from pathlib import Path

floors=next(v for v in source("枫林城/房子设计/大房子/大房子.json") if v["编号"]==13306)['里面']
out=TER/'tunnels'
pieces=[]
solid=[]
ash='e0d2b5'
metal='41524f'
brass='cf9954'
oak='874f39'
trim='a66846'

def prism(center, axes, col, block=True, light=0):
    axis=np.array(axes)
    if np.linalg.det(axis)<0:axis[1]*=-1
    coords=np.array(center)+np.array([[a,b,c] for a in [-.5,.5] for b in [-.5,.5] for c in [-.5,.5]])@axis
    for ids in [[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]:
        ps=coords[ids]
        norm=np.cross(ps[1]-ps[0],ps[2]-ps[0])
        norm/=np.linalg.norm(norm)
        q=ps[[0,2,1,0,3,2]]
        pieces.append((q,norm,col,light))
        if block:solid.append(q)

def box(l,r,b,t,f,k,col,block=True,light=0):
    prism([(l+r)/2,(b+t)/2,(f+k)/2],np.diag([r-l,t-b,k-f]),col,block,light)

def pole(x,z,y,top,r=.032,col=metal):
    box(x-r,x+r,y,top,z-r,z+r,col,False)

def beam(x,z,x2,z2,y,top,col=oak,r=.04,block=False):
    a=np.array([x,y,z])
    b=np.array([x2,top,z2])
    n=b-a
    n=n/np.linalg.norm(n)
    m=np.cross(n,[0,1,0])
    m=m/np.linalg.norm(m)
    prism((a+b)/2,[b-a,m*2*r,np.cross(n,m)*2*r],col,block)

def railing(x,z,x2,z2,y,top):
    length=math.hypot(x2-x,z2-z)
    for t in np.linspace(0,1,math.ceil(length/1.17)+1):
        h=y+(top-y)*t
        pole(x+(x2-x)*t,z+(z2-z)*t,h-.04,h+.99)
    for h in [.35,.65,1.02]:
        beam(x,z,x2,z2,y+h,top+h,oak if h==1.02 else metal,.046 if h==1.02 else .021,True)

def slab(l,r,b,t,f,k,col,holes,glow=0):
    xs=sorted({l,r,*[v for h in holes for v in h[::2]]})
    zs=sorted({f,k,*[v for h in holes for v in h[1::2]]})
    for x,w in zip(xs,xs[1:]):
        for z,j in zip(zs,zs[1:]):
            if any(a<=(x+w)/2<=c and d<=(z+j)/2<=e for a,d,c,e in holes):continue
            box(x,w,b,t,z,j,col,True,glow)

def stair(st,bottom,top):
    a,z,c,_=st['范围']
    s=-1 if a>0 else 1
    m=max(abs(a),abs(c))
    back=min(abs(a),abs(c))
    first=st['级数']//2
    second=st['级数']-first
    rise=st['升高']/st['级数']
    tread=st['每级深']
    mid=m-second*tread
    h=bottom+first*rise
    box(s*back,s*mid,h-.22,h,z+.125,z+2.875,ash)
    if second!=first:
        box(s*mid,s*(m-first*tread),h-.22,h,z+.125,z+1.375,ash)
    for j,n in enumerate([first,second]):
        a,b=(m,m-first*tread) if not j else (mid,m)
        z1=z+.125+1.5*j
        for i in range(n):
            x=s*(a+(b-a)*i/n)
            xx=s*(a+(b-a)*(i+1)/n)
            y=bottom+(j*first+i+1)*rise
            box(x,xx,y-.21,y,z1,z1+1.25,ash)
            box(x,x+(xx-x)*.13,y,y+.006,z1,z1+1.25,brass,False)
        for edge in [z1,z1+1.25]:
            railing(s*a,edge,s*b,edge,bottom+j*first*rise+.08,bottom+(j*first+n)*rise)
    for edge,n in [(z+.125,first),(z+2.875,second)]:railing(s*back,edge,s*(m-n*tread),edge,h,h)
    railing(s*back,z+.125,s*back,z+2.875,h,h)
    for edge in [z,z+3]:railing(s*back,edge,s*m,edge,top,top)
    railing(s*back,z,s*back,z+3,top,top)
    railing(s*m,z,s*m,z+1.5,top,top)

def hall():
    # Lower tracks pass right through the walls; no overhead wiring.
    box(-60,60,10.34,10.56,5.8,42.2,'605550')
    for z,t in [(5.8,6.3),(41.75,42.2)]:
        box(-60,60,10.56,17,z,t,ash)
        box(-60,60,11.4,12.65,z-.04,t+.04,metal,False)
        box(-60,60,12.65,12.72,z-.05,t+.05,brass,False)
    for sign in [-1,1]:
        # Collar projects 16 cm into the old lining. The western lip
        # needs extra headroom because the track is still descending.
        for a,b in [(6.3,7.74),(12.26,20.07),(29.33,37.14),(41.66,41.75)]:
            box(sign*59.65,sign*60.16,10.56,17,a,b,'847262')
        for a,b in [(7.74,12.26),(20.07,29.33),(37.14,41.66)]:
            box(sign*59.65,sign*60.16,16.91 if sign<0 else 16.55,17,a,b,'847262')
            box(sign*59.65,sign*60.16,10.33,11.68 if sign<0 else 10.90,a,b,'615950')
    for z in [11.9,28.9]:
        box(-37,55,10.56,12.19,z,z+8.6,'76685f')
        box(-37,55,12.19,12.35,z,z+8.6,'e3d5bf')
        for zz in [z+.6,z+7.65]:
            box(-37,55,12.35,12.36,zz,zz+.35,'ddaa54',False)
        for x in [-36.88,54.88]:railing(x,z+.13,x,z+8.47,12.35,12.35)
    for i,(y,top) in enumerate([(12.35,16.4),(16.4,19.25)]):
        stairs=[st for st in floors[i]['楼梯'] if st['往上']]
        holes=[[-st['范围'][2],st['范围'][1],-st['范围'][0],st['范围'][3]] for st in stairs]
        if i==0:
            slab(-40,40,16.17,16.4,5.8,42.2,'deccb2',holes,.32)
            for l,r in [(-60,-40),(40,60)]:
                box(l,r,17,17.25,5.8,42.2,'aa947e')
                x=l if l>0 else r
                box(x-.11,x+.11,16.15,17.03,5.8,42.2,oak)
            for z in [8.5,40.]:
                box(-39.5,39.5,16.4,19.06,z-.09,z+.09,ash)
            for x in [-39.5,39.5]:
                box(x-.09,x+.09,16.4,19.06,8.5,40.,ash)
        else:
            slab(-63.94,63.94,19.04,19.25,0,45.95,'b08765',holes+[[-12,16,12,30]],.27)
            box(-22.9,22.9,19.05,19.25,-10.98,0,'b08765',True,.27)
            for s in [-1,1]:
                box(s*46.1,s*63.9,19.04,19.25,45.95,47.94,'b08765',True,.27)
                box(s*46.1,s*63.9,19.04,19.25,-1.94,0,'b08765',True,.27)
            # Preserve the open atrium up through both overhanging galleries.
            for deck in [19.25,22.45,25.45]:
                if deck>19.25:
                    slab(-63.9,63.9,deck-.2,deck,0,45.95,'c89872',[[-12,16,12,30]])
                    box(-22.9,22.9,deck-.2,deck,-10.94,0,'c89872')
                for a,b,c,d in [(-12,16,12,16),(-12,30,12,30),(-12,16,-12,30),(12,16,12,30)]:
                    railing(a,b,c,d,deck,deck)
                    beam(a,b,c,d,deck-.12,deck-.12,oak,.09)
            for l,r in [(-22.9,-9.5),(-6.5,6.5),(9.5,22.9)]:
                box(l,r,19.25,21.85,-.45,.45,ash)
                box(l,r,19.25,20.16,-.5,.5,oak)
            box(-22.9,22.9,21.85,22.25,-.45,.45,ash)
            for s in [-1,1]:
                for x in [6.5,9.5]:pole(s*x,-.46,19.25,21.95,.087,trim)
                for z in [-7.,-3.,4.,9.,14.,33.,39.]:
                    for x in [4.,10.]:
                        pole(s*x,z,21.94,22.25,.025)
                        pole(s*x,z,21.88,21.94,.23,oak)
                        box(s*x-.19,s*x+.19,21.58,21.88,z-.19,z+.19,'ffdf9a',False,1)
        for st in stairs:stair(st,y,top)
        for p in floors[i]['柱']:
            x,z,r=-p['u'],p['v'],p['半径']
            t=(17 if not i and abs(x)>40 else top-.21)
            box(x-r,x+r,y,t,z-r,z+r,oak)
            for h in [y+.21,t-.23]:
                pole(x,z,h-.12,h+.09,r+.045,metal)
                pole(x,z,h+.09,h+.125,r+.058,brass)
        for z in ([13.9,19.4,30.4,36.] if not i else [9.4,14.4,31.,37.5]):
            for x in (range(-33,55,5) if not i else range(-37,38,5)):
                t=(17 if not i and x>40 else top-.21)
                box(x-.95,x+.95,t-.08,t,z-.17,z+.17,metal,False)
                box(x-.88,x+.88,t-.12,t-.08,z-.12,z+.12,'ffe1a1',False,1)
    for i,y in enumerate([12.35,16.4,19.25]):
        for p in floors[i]['家具']:
            a,f,b,k=p['范围']
            l,r=-b,-a
            z=.5*(f+k)
            if p['型号'].startswith('候车长椅'):
                for x in [l+.24,r-.24]:
                    box(x-.045,x+.045,y,y+.42,z-.28,z+.28,metal)
                    box(x-.045,x+.045,y+.42,y+.9,z+.23,z+.28,metal,False)
                for j in range(4):
                    box(l,r,y+.42,y+.49,z-.31+.14*j,z-.18+.14*j,trim)
                for j in range(2):
                    box(l,r,y+.61+j*.18,y+.76+j*.18,z+.16,z+.23,trim)
            elif p['型号'].startswith(('售票窗','办事窗口')):
                box(l,r,y,y+.98,f,k,oak)
                box(l-.06,r+.06,y+.98,y+1.06,f-.1,k+.1,ash)
                box(l,r,y+2.02,y+2.18,f,k,metal)
                box(l+.09,r-.09,y+1.97,y+2.02,f+.05,k-.05,'ffd89b',False,1)
                for x in [l+.05,r-.05]:pole(x,z,y+1.06,y+2.02,.04,brass)
    for s in [-1,1]:
        box(s*1.65,s*1.78,19.25,22.22,-11.15,-10.69,oak)
        box(s*1.58,s*1.65,19.25,22.1,-10.93,-9.35,metal)
        box(s*1.56,s*1.67,19.29,19.98,-10.89,-9.38,trim,False)
    box(-1.78,1.78,22.1,22.25,-11.15,-10.69,oak)
    box(-1.7,1.7,19.19,19.3,-11.31,-10.72,ash)

def pack(handle,arr):
    raw=arr.astype('<f').tobytes()
    compressed=zlib.compress(raw,6)
    handle.write(struct.pack('<II',len(raw),len(compressed))+compressed)

def write():
    with (out/'maple.bin').open('wb') as f:
        p,n,c,g=zip(*pieces)
        pack(f,np.vstack(p))
        pack(f,np.repeat(n,6,axis=0))
        pack(f,np.repeat([[*(v/255 for v in bytes.fromhex(h)),a] for h,a in zip(c,g)],6,axis=0))
        pack(f,np.vstack(solid))
    print('faces',len(p)*2,len(solid)*2)

def packet(f):
 size,n=struct.unpack('<II',f.read(8))
 b=f.read(n)
 return zlib.decompress(b) if n else b
town=Path("game/town/maple")
def shell():
 for n,layers in enumerate(json.loads((town/'houses.json').read_bytes())['streams']):
  with (town/f'houses{n:02}.bin').open('rb') as f:
   for key,owner in layers:
    pos=f.tell()
    if owner!=13306:
     for _ in range(4):f.seek(struct.unpack('<II',f.read(8))[1],1)
     continue
    a=np.concatenate([np.frombuffer(packet(f),'<f').reshape(-1,3,i) for i in [3,3,4]],2)
    assert not packet(f)
    yield n,key,pos,a

def remove(a,planes):
    # Keep triangles outside a convex cut. Split only straddlers.
    active=np.ones(len(a),dtype=bool)
    for dim,value,sign in planes:active&=((a[:,:,dim]-value)*sign).max(1)>0
    kept=[a[~active]]
    a=a[active]
    for dim,value,sign in planes:
        d=(a[:,:,dim]-value)*sign
        kept.append(a[d.max(1)<=0])
        crossing=a[(d.min(1)<0)&(d.max(1)>0)]
        a=a[(d.min(1)>=0)&(d.max(1)>0)]
        for t in crossing:
            for side in [-sign,sign]:
                q=[]
                for v,w in zip(t,np.roll(t,-1,axis=0)):
                    if (v[dim]-value)*side>=0:q.append(v)
                    if (v[dim]-value)*(w[dim]-value)<0:
                        q.append(v+(w-v)*((value-v[dim])/(w[dim]-v[dim])))
                r=np.array([[q[0],q[j-1],q[j]] for j in range(2,len(q))])
                if side==sign:a=np.concatenate((a,r))
                else:kept.append(r)
    return np.concatenate(kept)


def apron():
    # The low DEM under both bores was already cut in the atlas. The path
    # and both railings must follow the surviving crown, not the missing soil.
    def deck(z):
        return np.interp(z,[7207.5,7211.,7215.,7220.,7228.,7235.,7241.],
                           [18.77,18.62,18.72,18.87,18.79,18.90,18.99])
    for filename,pos in [('fixtures',7287851),('fixtures',7881526),('streets',20873551)]:
        with (town/(filename+'00.bin')).open('rb') as f:
            f.seek(pos)
            q=np.concatenate([np.frombuffer(packet(f),'<f').reshape(-1,3,i) for i in [3,3,4]],2)
        a=q.reshape(-1,10)
        active=(a[:,0]>24889)&(a[:,0]<24894)&(a[:,2]>7207.5)&(a[:,2]<7241.)
        if filename=='streets':
            a[active,1]=np.maximum(a[active,1],deck(a[active,2]))
        else:
            for east in [False,True]:
                ix=np.flatnonzero(((a[:,0]>24892)==east)&active)
                ix=ix[a[ix,2].argsort()]
                if not len(ix):continue
                for group in np.split(ix,np.flatnonzero(np.diff(a[ix,2])>.25)+1):
                    x,h,z=a[group,:3].astype(float).mean(0)
                    cap=deck(z)
                    y=a[group,1]
                    if pos==7287851:
                        # Shorten the former buried skirt and land the masonry
                        # edge on the roof of each tunnel, clear of all rails.
                        top=y.max()
                        a[group,1]=np.where(y>top-.01,max(top,cap+.1),np.maximum(y,cap-.57))
                    else:
                        a[group,1]+=max(0.,cap-.065-y.min())
        p=q[:,:,:3]
        norm=np.cross(p[:,2]-p[:,0],p[:,1]-p[:,0])
        norm/=np.maximum(1.e-10,np.linalg.norm(norm,axis=1)[:,None])
        norm*=np.sign((norm*q[:,0,3:6]).sum(1))[:,None]
        changed=active.reshape(-1,3).any(1)&(np.linalg.norm(norm,axis=1)>.9)
        q[changed,:,3:6]=norm[changed,None]
        for z in [7218.4,7223.,7235.36]:
            near=active.reshape(-1,3).any(1)&(p[:,:,2].min(1)<z+1.83)&(p[:,:,2].max(1)>z-1.83)
            assert p[near,:,1].min()>17.9
        yield 0,'East apron',pos,q

def portal():
    with (out/'maple_front.bin').open('wb') as f:
        for n,key,pos,a in [*shell(),*apron()]:
            if key in ('Iron','Roofs'):continue
            q=remove(a,[(2,7184.25,1),(2,7185.25,-1),(1,19.305,1),(1,22.1,-1),(0,24818.3,1),(0,24821.7,-1)])
            if key=='Stone':
                q=remove(q,[(1,29.08,1),(1,29.12,-1),(0,24808.,1),(0,24832.,-1),(2,7212.,1),(2,7226.,-1)])
            start=f.tell()
            f.write(struct.pack('<III',pos,a.shape[0]*36,0))
            for v in (q[:,:,:3],q[:,:,3:6],q[:,:,6:]):pack(f,v)
            end=f.tell()
            f.seek(start+8)
            f.write(struct.pack('<I',end))
            f.seek(end)
            print('facade',key,pos,len(a),len(q))

if __name__=='__main__':
    hall()
    write()
    portal()
