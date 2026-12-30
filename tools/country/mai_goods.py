"""Rebuild the authored doorstep goods on Maiqiu 11091–11099.

Run from the repository root with NumPy and SciPy. The shell pivots and
ground come from the game itself. Keep the base stream intact so the
door, lintel and material processors retain their source triangle indices.
"""
import json
import struct
import subprocess
import zlib
from math import cos, sin, pi, tau
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

GAME=Path('game')
VILLAGE=GAME/'wheat'
ATLAS=GAME/'terrain/atlas'
OUT=GAME/'terrain/hand/mai_goods.bin'
REV='f26bba94'
REPLACE={
    11091: (961969, 326), 11092: (1196775, 84), 11093: (1455453, 84),
    11094: (1648774, 172), 11096: (804540, 318), 11097: (1115533, 144),
    11099: (1558647, 144)
}
PALETTE={'木长凳':'6f4a37 996244','接雨水的木桶':'a77248 60584b',
         '两双胶鞋和一把扫帚':'626f57 aa7954 c49c63'}
# U, distance out from wall. 94 stood on the threshold and 93 straddled
# the higher parking stones. Keep the other survey centres where possible.
PLACES={11091:(1.85,.385),11092:(1.77,.45),11093:(-.25,.535),
        11094:(-2.84,.45),11096:(1.04,.38),11097:(-4.6,.455),11099:(-6.6,.45)}

def rgb(s):
    return np.array(list(bytes.fromhex(s)),float) if isinstance(s,str) else np.asarray(s)

def chunk(f):
    n,m=struct.unpack('<II',f.read(8))
    b=zlib.decompress(f.read(m))
    assert len(b)==n
    return b

def emit(f,a):
    raw=np.asarray(a,'<f4').tobytes()
    packed=zlib.compress(raw,7)
    f.write(struct.pack('<II',len(raw),len(packed))+packed)

def unit(v):
    return v/np.maximum(1e-12,np.linalg.norm(v,axis=-1,keepdims=True))

def old_streams(village):
    records={}
    with (VILLAGE/'homes.bin').open('rb') as f:
        chunk(f)
        for name,n in village['homes']:
            pos=f.tell()
            xyz,normal,col=[np.frombuffer(chunk(f),'<f4') for _ in range(3)]
            part,key=name.split('#')
            if part=='Timber' and int(key) in REPLACE:
                records[int(key)]=(pos,xyz.reshape(-1,3,3),col.reshape(-1,3,4))
    return records

class Ground:
    """Shared 6m DEM, local 1m lift and exactly the original parking polygons."""
    def __init__(self,village):
        with (ATLAS/'full.bin').open('rb') as f:
            self.dem=np.frombuffer(chunk(f),'<f4').reshape(2934,4668)
        self.lifts={}
        with (VILLAGE/'village.bin').open('rb') as f:
            for _ in range(5):chunk(f)
            all_cobbles=[]
            for part,n in village['village']:
                p=chunk(f)
                chunk(f)
                chunk(f)
                if part=='Cobbles':
                    all_cobbles.append(np.frombuffer(p,'<f4').reshape(-1,3,3))
        self.stone=np.concatenate(all_cobbles)

    def at(self,x,z):
        x=np.atleast_1d(x)
        z=np.atleast_1d(z)
        ht=map_coordinates(self.dem,[(z-3)/6,(x-3)/6],order=1)
        for i,j in set(zip(((x-3)//768).astype(int),((z-3)//768).astype(int))):
            if (i,j) not in self.lifts:
                with (ATLAS/f'{i}_{j}.bin').open('rb') as f:
                    self.lifts[i,j]=np.frombuffer(chunk(f),'<f4').reshape(769,769)
            ht+=map_coordinates(self.lifts[i,j],[z-3-j*768,x-3-i*768],order=1)
        return ht

    def pavement(self,points):
        tr=self.stone
        for k in [0,2]:
            tr=tr[(tr[:,:,k].max(1)>=points[:,k].min())&(tr[:,:,k].min(1)<=points[:,k].max())]
        ht=self.at(points[:,0],points[:,2])
        if not len(tr):return ht
        a=tr[:,0]
        u,v=tr[:,1]-a,tr[:,2]-a
        cross=lambda p,q:p[...,0]*q[...,2]-p[...,2]*q[...,0]
        d=cross(u,v)
        ok=np.abs(d)>1e-7
        d[~ok]=1.
        r=points[:,None]-a
        su,sv=cross(r,v)/d,cross(u,r)/d
        valid=ok&(su>=0)&(sv>=0)&(su+sv<=1)
        floor=np.where(valid,a[:,1]+su*u[:,1]+sv*v[:,1],-999.).max(axis=1)
        return np.maximum(floor,ht)

class Goods:
    def __init__(self,home,entry,ground):
        self.id=home['编号']
        self.old=home['外观']['门边']
        a=home['位置']
        right,inside=a['往右'],a['往屋里']
        self.matrix=np.array([[right[0],0.,right[1]],[-inside[0],0.,-inside[1]],[0.,1.,0.]])
        self.door=home['外观']['门'][0]['中']
        self.origin=np.asarray(entry[:3])-self.door*self.matrix[0]
        assert np.linalg.norm(self.origin[[0,2]]-a['门面正中'])<.002
        self.x,self.y=PLACES[self.id]
        self.ground=ground
        self.anchor=self.origin+[self.x,self.y,0]@self.matrix
        self.anchor[1]=ground.pavement(self.anchor[None])[0]
        self.data=[]

    def strip(self,lines,colors,closed=True,round=False):
        """Cross sections run counterclockwise, ordered from base to rim."""
        p=np.asarray(lines,dtype=float)
        cols=np.asarray([rgb(c) for c in colors])
        n,m=p.shape[:2]
        assert len(cols)==n-1
        count=m if closed else m-1
        q=np.arange(n*m).reshape(n,m)
        a=q[:-1,:count]
        b=np.roll(q[:-1],-1,axis=1)[:,:count]
        idx=np.stack((a,b,b+m,b+m,a+m,a),axis=-1).reshape(-1,3)
        pts=p.reshape(-1,3)[idx]
        if round:
            dx=np.roll(p,-1,axis=1)-np.roll(p,1,axis=1)
            if not closed:
                dx[:,0]=p[:,1]-p[:,0]
                dx[:,-1]=p[:,-1]-p[:,-2]
            dz=np.gradient(p,axis=0)
            norm=unit(np.cross(dx,dz)).reshape(-1,3)[idx]
        else:
            norm=unit(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]))[:,None,:].repeat(3,axis=1)
        if cols.ndim==2:cols=cols[:,None,:]
        cols=np.broadcast_to(cols,(n-1,count,3)).reshape(-1,3).repeat(2,axis=0)
        self.data.append((pts,norm,cols))

    def loop(self,center,axis,radius,profile,colors,n=16,cap=True):
        axis=unit(np.array(axis,float))
        u=unit(np.cross([0.,1.,0.] if abs(axis[1])<.9 else [1.,0.,0.],axis))
        v=np.cross(axis,u)
        t=np.linspace(0,tau,n,endpoint=False)[:,None]
        ring=radius*(np.cos(t)*u+np.sin(t)*v)
        lines=[center+z*axis+r*ring for z,r in profile]
        self.strip(lines,colors,round=True)
        if cap:
            for i in (0,-1):
                mid=np.tile(np.mean(lines[i],axis=0),(n,1))
                self.strip([mid,lines[i]] if i==0 else [lines[i],mid],[rgb(colors[i])*(.84 if i==0 else 1.02)])

    def write(self,f,old):
        key,p,paint=old
        colors=[rgb(x) for x in PALETTE[self.old['东西']].split()]
        mask=np.any(np.all(np.rint(paint[:,0,:3]*255)[:,None,:]==colors,axis=2),axis=1)
        assert (key,mask.sum())==REPLACE[self.id]
        lower=p[mask].min((0,1))
        upper=p[mask].max((0,1))
        f.write(np.array([lower,upper-lower],'<f4').tobytes())
        pts,normal,col=[np.concatenate(items) for items in zip(*self.data)]
        # Seat the bottom ring of the soles, bench ends, staves and bristles
        # on the actual surface. Offset is only applied to contact vertices.
        bottom=pts[:,:,2]<.00001
        to_world=pts@self.matrix+self.anchor
        contact=to_world[bottom]
        terrain=self.ground.pavement(contact)
        to_world[:,:,1][bottom]=terrain
        pos=to_world.astype('<f4')
        norm=normal@self.matrix
        # Check every low vertex after world float32 conversion, including
        # the internal barrel head which cannot be judged from screenshots.
        points=np.unique(pos.reshape(-1,3),axis=0)
        near=points[points[:,1]<self.anchor[1]+.035].astype(float)
        height=near[:,1]-self.ground.pavement(near)
        assert height.min()>-.0001 and (np.abs(height)<.001).any(),self.id
        faces=np.cross(pos[:,2]-pos[:,0],pos[:,1]-pos[:,0])
        valid=np.linalg.norm(faces,axis=1)>1.e-7
        gap=np.min(np.abs(pts[:,:,0]+self.x-self.door))-.70
        assert gap>.015,(self.id,gap)
        print(self.id,self.old['东西'],'anchor',self.anchor.round(4),'porch clearance %.3fm'%gap,
              'contacts',len(contact),'fit %.4fm'%abs(terrain-self.anchor[1]).max(),
              'faces',mask.sum(),'->',valid.sum())
        assert np.isfinite(norm).all()
        # Even at fully open leaf rotation, furnishings stay entirely
        # beyond the porch's 1.40 m swept corridor.
        assert (pts[:,:,0]+self.x-self.door).min()>.715 or (pts[:,:,0]+self.x-self.door).max()<-.715
        assert abs(terrain-self.anchor[1]).max()<.022
        emit(f,pos[valid]);emit(f,norm[valid])
        emit(f,np.c_[col[valid].clip(1,255)/255,np.ones(valid.sum())].repeat(3,axis=0))

def rounded(w,d,r):
    rect=[]
    for (sx,sy),a in zip([(1,1),(-1,1),(-1,-1),(1,-1)],np.arange(4)*pi*.5):
        for t in [a,a+pi*.25,a+pi*.5]:
            rect.append([sx*(w*.5-r)+r*cos(t),sy*(d*.5-r)+r*sin(t),0])
    return np.array(rect)

def plank(g,x,y,z,w,d,h,shade,bevel=.007):
    c=rgb(shade)
    outer=rounded(w,d,bevel*1.45)
    inner=rounded(w-2*bevel,d-2*bevel,bevel*.45)
    lines=np.asarray([inner,outer,outer,inner])+np.array([[x,y,z+i] for i in
            [0,bevel,h-bevel,h]])[:,None,:]
    g.strip(lines,[c*.78,c*.94,c*1.04])
    for i in [0,-1]:
        mid=np.tile(lines[i].mean(axis=0),(12,1))
        g.strip([mid,lines[i]] if i==0 else [lines[i],mid],[c*(.72 if i==0 else 1.)])

def bench(g):
    """Low panel trestles, chamfered seat boards and exposed flush tenons."""
    long=g.id==11092
    widths=[.179,.177] if long else [.118,.112,.122]
    colors=['a9784e','ae7c51'] if long else ['9f6941','a97246','a36f47']
    y=-.18
    for w,col in zip(widths,colors):
        plank(g,0,y+w*.5,.425,1.5,w,.07,col,.009)
        for side in (-1,1):
            # A single, flush round hardwood peg over each tenon.
            g.loop((.60*side,y+w*.5,.494),(0,0,1),.009,
                   [(0,1),(.0024,1),(.003,.90)],['815935','95663f'],10)
        y+=w+.004
    for s in (-1,1):
        leg='855638' if long else '835637'
        plank(g,.6*s,0,.061,.08,.316,.366,leg)
        for side in (-1,1):
            plank(g,.6*s,.104*side,0,.08,.109,.064,leg)
        plank(g,.647*s,0,.188,.025,.058,.076,'765032',.004)
        if not long:
            plank(g,.6*s,0,.378,.132,.321,.046,'94613e',.006)
    plank(g,0,0,.184,1.141,.058,.085,'815639' if long else '865b37')
    if long:
        for s in (-1,1):plank(g,0,s*.113,.36,1.136,.044,.065,'986442')

def barrel(g):
    """Radially sawn staves, an open head with a meniscus and two rolled hoops."""
    n,tone,angle={
        11094:(18,'a07147',.12),11097:(20,'926440',.026),11099:(19,'996b43',.073)
    }[g.id]
    wood=rgb(tone)
    phase=np.arange(n)*tau/n+angle
    levels=[(0,.301),(.025,.304),(.206,.317),(.447,.331),(.65,.34),(.833,.341),
            (.845,.337),(.85,.333),(.85,.315),(.844,.309),(.834,.308),(.776,.306)]
    for i,t in enumerate(phase):
        # The narrow bevel on each side gives a true moving silhouette in
        # raking light. A continuous inner lining closes the lower joint.
        ang=np.array([t,t+.012,t+tau/n-.012,t+tau/n])
        uv=np.column_stack([np.cos(ang),np.sin(ang),np.zeros(4)])
        k=.99+.048*sin(8.17*i+angle)+.024*cos(3.87*i)
        lines=[]
        for z,r in levels:
            dr=np.array([-.003,0,0,-.003])*(1 if r>.31 or z<.77 else -1)
            lines.append(uv*(r+dr[:,None])+[0,0,z])
        colors=[wood*k*factor for factor in [.73,.91,.99,1.,.97,1.03,1.08,1.17,.99,.80,.63]]
        g.strip(lines,np.asarray(colors)[:,None,:]*np.array([.72,1.,.77])[None,:,None],closed=False)
    for j,(z,r) in enumerate([(.2,.319),(.65,.341)]):
        iron=rgb('55534b' if g.id==11097 else '545351')
        profile=[(-.025,-.011),(-.024,.004),(-.019,.009),(.018,.012),(.024,.008),(.025,-.01)]
        g.loop((0,0,z),(0,0,1),1,[(h,r+d) for h,d in profile],
               [iron*.7,iron*.93,iron,iron*1.25,iron*1.05],n*2,False)
        theta=angle+1.29
        normal=np.array([cos(theta),sin(theta),0])
        for dt in (-.025,.025):
            rivet=normal*(r+.008)+np.array([-sin(theta)*dt,cos(theta)*dt,z])
            g.loop(rivet,normal,.007,[(0,1),(.005,1),(.009,.62)],['504c43','746f63'],8)
    # Inner water surface inset into the wooden lip. A subtle, curved
    # increase in brightness towards the rim avoids a flat coloured lid.
    sea=rgb('7fb0bd')
    a=np.linspace(0,tau,2*n,endpoint=False)
    unit_xy=np.column_stack([np.cos(a),np.sin(a),np.zeros_like(a)])
    circles=[unit_xy*r+[0,0,z] for r,z in [(.309,.824),(.299,.82),(.284,.819),(.12,.818),(0,.818)]]
    values=np.array([.77,1.12,1.,.97])[:,None,None]*(.94+.09*np.sin(a)[None,:,None])
    g.strip(circles,values*sea)
    g.loop((0,0,.021),(0,0,1),.29,[(0,1),(.03,1)],['62452d'],n)

def boot(g,u,v,angle,size,foot,tone):
    color=rgb(tone)
    phase=np.linspace(0,tau,18,endpoint=False)
    side,along=np.cos(phase),np.sin(phase)
    turn=np.array([[cos(angle),sin(angle),0],[-sin(angle),cos(angle),0],[0,0,1]])
    def ring(z,w,length,center):
        xx=side*w*(.96+.13*along**2)+foot*.008*along
        yy=along*length+center
        return np.column_stack([xx,yy,z+0.*yy])*size@turn+[u,v,0]
    def stack(profile,colors):
        g.strip([ring(*r) for r in profile],colors,round=True)
    # Rounded sole with a heel, an instep and a raised toe. The last
    # loops roll inwards over the welt to form a genuine open boot top.
    sole=rgb('353835' if tone=='5f7f6a' else '4b3830')
    stack([(0,.056,.115,.056),(.005,.061,.118,.056),(.023,.061,.119,.056),
           (.029,.059,.118,.056),(.032,.056,.115,.056),(.034,.051,.110,.055)],
          [sole*.86,sole,sole*1.19,color*.86,color*.72])
    stack([(.029,.059,.116,.056),(.05,.059,.115,.056),(.071,.058,.110,.053),
           (.086,.056,.098,.046),(.102,.055,.078,.028),(.119,.053,.061,.01),
           (.144,.052,.056,.004),(.179,.052,.053,.002),(.24,.055,.057,.001),
           (.309,.059,.061,0),(.317,.059,.061,0)],
           [color*f for f in (.80,.94,1.,1.07,1.,.94,.96,.99,1.,.93)])
    stack([(.294,.058,.061,0),(.297,.061,.063,0),(.316,.061,.063,0),
           (.320,.059,.06,0),(.320,.051,.054,0),(.316,.049,.052,0),(.29,.049,.052,0),
           (.197,.044,.045,0)],
           [color*.86,color*1.11,color*1.23,color*1.13,color*.73,sole,sole*.59])
    inner=ring(.197,.044,.045,0)
    g.strip([inner,np.tile(inner.mean(0),(len(inner),1))],[sole*.48])
    cuff=color*.85
    path=np.array([[0,-.057,.281],[0,-.071,.302],[0,-.073,.331],
                   [0,-.063,.339],[0,-.054,.331],[0,-.056,.312]])*size@turn+[u,v,0]
    for start,end in zip(path,path[1:]):
        g.loop(start,end-start,.0033,[(0,1),(np.linalg.norm(end-start)+.001,1)],[cuff],6)

def broom(g):
    left=g.id==11091
    base=np.array([1.364,.42,0.]) if left else np.array([1.566,.48,0.])
    tip=np.array([1.35,.108,1.426]) if left else np.array([1.857,.0706,1.412])
    base[:2]-=[g.x,g.y]
    tip[:2]-=[g.x,g.y]
    tilt=tip-base
    length=np.linalg.norm(tilt)
    g.loop(base,tilt,.018,[(.205,1.15),(.324,1.),(length-.013,.99),(length-.004,.92),(length,.64)],
           ['8e663d','a77b4c','bc8953','c8945f'],12)
    straw=rgb('d6ad58' if left else 'cda061')
    # Split cane fans into visible sheaves. Tips are all grounded on the
    # same sampled surface as the soles instead of a floating cone.
    for i in range(-5,6):
        ratio=i/5
        h=.295-.016*ratio**2
        levels=[(0,.131,.016,.044),(.029,.127,.016,.043),(.175,.063,.0095,.034),
                (.228,.045,.007,.026),(.281,.039,.006,.024),(h,.031,.005,.017)]
        t=np.linspace(0,tau,8,endpoint=False)
        lines=[]
        for z,w,rx,ry in levels:
            axis=base+tilt*(z/tilt[2])
            lines.append(axis+np.stack([w*ratio+rx*np.cos(t),ry*np.sin(t)+.003*cos(i*1.1),np.zeros_like(t)],axis=1))
        k=.98+.083*cos(i*11.3)
        g.strip(lines,[straw*k*f for f in (.83,.99,.97,.96,1.02)],round=True)
    for z,w,r in [(.181,.078,.038),(.213,.064,.035),(.249,.055,.031)]:
        t=np.linspace(0,tau,18,endpoint=False)
        band=np.stack([w*np.cos(t),r*np.sin(t),np.zeros_like(t)],axis=1)
        lines=[base+tilt*((z+d)/tilt[2])+band*s for d,s in
               [(-.008,.93),(-.006,1.),(.005,.98),(.008,.90)]]
        g.strip(lines,['856040','a96b3d','b9824b'],round=True)

def boots(g):
    first=g.id==11091
    pose=([(-.213,.008,.044),(-.075,0,.012),(.074,-.008,-.02),(.216,.004,-.053)] if first else
          [(-.21,-.012,-.008),(-.073,.002,-.032),(.075,.017,.049),(.216,.01,.017)])
    for i,(u,v,a) in enumerate(pose):
        boot(g,u,v,a,1. if i<2 else (.92 if first else .95),(-1)**i,'5f7f6a' if i<2 else 'b8503c')
    broom(g)

def main():
    path='docs/design/world/codex/麦丘村/房子设计/房子/麦丘.json'
    homes=json.loads(subprocess.check_output(['git','-c','gc.auto=0','show',REV+':'+path]))
    village=json.loads((VILLAGE/'village.json').read_text('utf-8'))
    models=old_streams(village)
    source={h['编号']:h for h in homes if 11091<=h['编号']<=11099 and '门边' in h['外观']}
    assert set(source)==set(REPLACE)
    ground=Ground(village)
    OUT.parent.mkdir(parents=True,exist_ok=True)
    tmp=OUT.with_suffix('.tmp')
    with tmp.open('wb') as f:
        f.write(struct.pack('<I',len(REPLACE))+bytes(len(REPLACE)*8))
        for slot,(key,(offset,count)) in enumerate(REPLACE.items()):
            h=source[key]
            g=Goods(h,village['entries'][str(key)][0],ground)
            {'木长凳':bench,'接雨水的木桶':barrel,'两双胶鞋和一把扫帚':boots}[g.old['东西']](g)
            anchor=f.tell()
            f.seek(4+slot*8)
            f.write(struct.pack('<II',offset,anchor))
            f.seek(anchor)
            g.write(f,models[key])
    tmp.replace(OUT)

if __name__=='__main__':
    main()
