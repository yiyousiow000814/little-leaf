"""B27: replace bridge 57 with siding tunnel 28, keeping the trunk line and river."""
import io
import json
import struct
import subprocess
import zlib
import numpy as np
from scipy.ndimage import map_coordinates
import maple38 as m
import tunnels as t

BASE = 'db34b0dfb'
DESIGN = 'fea605670'

def prior(path):
    return subprocess.check_output(['git','show',BASE+':game/terrain/'+path])

def source(path):
    return json.loads(subprocess.check_output(['git','show',DESIGN+':docs/design/world/codex/城外/全图/'+path+'.json']))

def block(fp):
    n,k=struct.unpack('<II',fp.read(8))
    b=zlib.decompress(fp.read(k))
    assert len(b)==n
    return b

def pack(b):
    p=zlib.compress(b,6)
    return struct.pack('<II',len(b),len(p))+p

def ramps():
    curves=[r['线形'] for r in source('铁路高度')['铁路分段'] if r['线']=='待避线'
            and 24900<=r['线形'][0][0]<25099 and 7200<r['线形'][0][1]<7250]
    assert len(curves)==5
    return curves

def rails(curves):
    index=json.loads(prior('rails/lines.json'))
    buffer=bytearray()
    # Use the same milling depth on all three sidings at the two turnouts.
    profile=np.array(curves[2]+curves[3][1:]+curves[4][1:])
    for i in [22,24,26,27]:
        row=index[i]
        a=m.load(row)
        sel,l,r=m.heads(a,row[:3])
        center=(l+r)*.5
        xx,yy=center[:,:,:2].reshape(-1,2).T
        def shift(x):
            return np.where(x<24905,0.,np.interp(x,profile[:,0],profile[:,2])-np.interp(x,xx,yy))
        q=a[0].reshape(-1,4,3)
        first=sel[0]-7*len(l)
        # Each cross section shares one lift even with banked track.
        section=q[first:first+21*len(l)].reshape(21,len(l),4,3)
        section[:,:,:,1]+=shift(center[:,:,0])[:,[0,1,1,0]]
        for extra in [q[:first],q[first+21*len(l):]]:
            extra[:,:,1]+=shift(extra[:,:,0]+row[0])
        n=np.cross(q[:,2]-q[:,0],q[:,1]-q[:,0])
        a[1][:]=np.repeat(n/np.maximum(1.e-12,np.linalg.norm(n,axis=1)[:,None]),4,axis=0)
        assert not len(a[5])
        ties=a[4]
        x=ties[:,3]+row[0]
        if i==27:
            # The removed bridge used concrete sleepers. Sample the adjacent
            # timber ties instead, keeping their original per-tie variation.
            sleeper=(np.abs(ties[:,0])>.22)&(np.abs(ties[:,0])<.26)
            timber=ties[sleeper&(ties[:,12]<.27),12:]
            concrete=sleeper&(ties[:,12]>.36)
            ties[concrete,12:]=timber[np.arange(concrete.sum())%len(timber)]
        ties[:,7]+=shift(x)
        slope=(shift(x+.25)-shift(x-.25))/.5
        ties[:,4]+=ties[:,0]*slope
        ties[:,1]-=ties[:,5]*slope
        raw=struct.pack('<6I',*[v.nbytes for v in a])+b''.join(v.tobytes() for v in a)
        data=zlib.compress(raw,6)
        row[3:]=[3,len(buffer),len(data),len(raw)]
        buffer.extend(data)
    (m.TER/'rails/line_03.bin').write_bytes(buffer)
    m.save('rails/lines.json',index)
    b=json.loads(prior('trainbridges/index.json'))
    b['pages']=[row for row in b['pages'] if row[0]!='铁57']
    b['bridges']=[row for row in b['bridges'] if row['id']!='铁57']
    b['shots']={k:v for k,v in b['shots'].items() if not k.startswith('铁57_')}
    m.save('trainbridges/index.json',b)

def land(curves):
    with (m.TER/'atlas/full.bin').open('rb') as fp:
        dem=np.frombuffer(block(fp),'<f4').reshape(2934,4668)
    path='atlas/32_9.bin'
    fp=io.BytesIO(prior(path))
    delta=np.frombuffer(block(fp),'<f4').reshape(769,769).copy()
    tint=block(fp)
    cut=np.frombuffer(block(fp),'u1').reshape(769,769).copy()
    tail=fp.read()
    z,x=np.mgrid[7189:7251,24904:25100]
    tile=delta[7189-6915:7251-6915,24904-24579:25100-24579]
    ground=map_coordinates(dem,[(z-3)/6,(x-3)/6],order=1)
    top=ground+tile
    def ease(v):
        v=np.clip(v,0,1)
        return v*v*(3-2*v)
    for c in curves:
        a,b,h=np.array(c).T
        dist=np.abs(z-np.interp(x,a,b))
        level=np.interp(x,a,h)
        if a[0]==24990:
            # Keep the waterbed solid through the cut; transition inside
            # the end masonry, never in the train's clear opening.
            mask=ease((x-24990)/1.5)*ease((25046-x)/1.5)
            top+=mask*ease((5.2-dist)/2.1)*np.maximum(0.,level+6.98-top)
        else:
            reach=ease((x-a[0]+3.)/3)*ease((a[-1]+3.-x)/3)
            reach*=ease((x-24904)/3)*ease((25099-x)/4)
            if a[0]<24990:reach*=ease((24991-x)/1.)
            else:reach*=ease((x-25045)/1.)
            top-=reach*ease((8.-dist)/4.85)*np.maximum(0.,top-level+.61)
    patch=cut[7189-6915:7251-6915,24904-24579:25100-24579]
    lane=curves[3]
    a,b,h=np.array(lane).T
    across=z-np.interp(x,a,b)
    # Clear the pocket between the staggered portals.
    patch[(x>25040)&(x<=25046)&(z>=7209)&(z<7214)]=255
    patch[(x-.166*across>=24988.65)&(x-.126*across<=25047.35)&(abs(across)<3.12)]=255
    # Close the shoulders below the bridge-era break in the ballast skirt.
    for end in (24990,25046):
        strip=(abs(x-end)<7)&(abs(across)<4)&((x<24990)|(x>25046))
        level=np.interp(x,np.array(curves[2]+curves[3][1:]+curves[4][1:])[:,0],
                          np.array(curves[2]+curves[3][1:]+curves[4][1:])[:,2])
        top[strip]=level[strip]-.57
    for c in curves[:3]+curves[4:]:
        a,b,h=np.array(c).T
        strip=(x>=a[0])&(x<=a[-1])&(abs(z-np.interp(x,a,b))<2.8)
        top[strip]=np.minimum(top[strip],np.interp(x,a,h)[strip]-.76)
    # Leave the flank lamps and flared abutments outside the soil.
    for end,sign,slope in [(24990,-1.,.166),(25046,1.,.126)]:
        along=(x-end-slope*across)*sign
        extent=abs(across)
        weight=ease((along+1.)/.9)*ease((8.-along)/4)*ease((10.-extent)/4)
        if sign>0:weight*=ease((across+3.5)/1.5)
        top-=weight*np.maximum(0.,top-9.73)
    # Cover the former artificial shoulder with the actual walkable hill.
    height=np.interp(x,[24904,24925,24956,24985,24996],[19.6,19.,18.94,18.35,17.6])
    fill=height-.23*np.maximum(0,z-7209)-.14*np.maximum(0,z-7211)**2
    top+=ease((x-24904)/6)*ease((24999-x)/7)*ease((z-7206)/3)*ease((7217-z)/3)*np.maximum(0,fill-top)
    # Keep soil outside the lamps on the short west return.
    side=z-7220.27+.166*(x-24990)
    clear=ease((24991.65-x)/.9)*ease((x-24984)/3)*ease((6.-abs(side))/1.8)
    top-=clear*np.maximum(0.,top-9.66)
    tile[top!=ground+tile]=(top-ground)[top!=ground+tile]
    (m.TER/path).write_bytes(pack(delta.tobytes())+pack(tint)+pack(cut.tobytes())+tail)
    return dem

def shell(curves,dem):
    r=t.Run('隧28','待避线',curves[3],2.6,'rail')
    r.register=next(v for v in source('隧道')['铁路隧道'] if v['编号']=='隧28')['洞口']
    r.wings[1][0]=False
    r.shoulders[1][0]=.95
    mesh=t.Mesh()
    t.build(mesh,r,dem,np.random.default_rng(28))
    # The atlas carries the shoulder outside the cap. Fold the generator's
    # two outer skirts into the earth instead of leaving a flying lip.
    for i,face in enumerate(mesh.faces):
        if mesh.colors[i][0] in range(126,138) and max(p[2] for p in face)>16.5 and any(
                abs(p[1]-np.interp(p[0],r.points[:,0],r.points[:,1]))>6.7 for p in face):
            mesh.faces[i]=[(x,z,min(y,12.) if abs(z-np.interp(x,r.points[:,0],r.points[:,1]))>6.7 else y) for x,z,y in face]
    # Lay actual staggered stone courses against the three exposed
    # splays. Clip each course under the coping in local (run, rise).
    for end in (0,1):
        frame=t.local(*r.mouth(end))
        for sign in ([-1,1] if not end else [1]):
            for j in range(18):
                lo=-.60+.47*j
                hi=lo+.453
                foot=4.59
                def stop(h):
                    return min(4.15,(7.42-h)*4.15/6.47)
                def pos(s,h,d):
                    return frame(sign*(foot+s-d),s+d,h)
                for k in range(-1,8):
                    l=max(0.,(k+.5*(j%2))*.717)
                    u=min((k+1+.5*(j%2))*.717-.016,stop(lo))
                    if u<=l+.01:continue
                    h1=min(hi,7.42-l*6.47/4.15)
                    h2=min(hi,7.42-u*6.47/4.15)
                    corners=[(l,lo),(u,lo),(u,h2)]
                    if l<stop(hi)<u:corners.append((stop(hi),hi))
                    corners.append((l,h1))
                    front=[pos(s,h,.014) for s,h in corners]
                    tone=t.color('cfc8ba',.96+.014*((k+j*3)%5))
                    for i in range(2,len(front)):
                        mesh.q(front[0],front[i-1],front[i],front[0],tone)
                    for i,(s,h) in enumerate(corners):
                        mesh.q(front[i-1],front[i],pos(s,h,-.01),pos(*corners[i-1],-.01),t.color('cfc8ba',.84))
    # The main line's old south splay used to enter the new arch.
    # Tie both arches to a common stepped abutment, clear of the wire.
    wall=t.local((25041.4,7206.,10.29),np.array([1.,0.]))
    t.box(mesh,wall,2.48,4.66,-.25,5.15,-1.28,-.56,t.color("a79b7d"))
    t.box(mesh,wall,3.22,4.15,-.30,4.25,-1.3,7.34,t.color('a9a294'))
    t.box(mesh,wall,3.15,4.22,-.30,4.25,7.34,7.42,t.color('ccc5b4'))
    for end in (0,1):
        p,axis=r.mouth(end)
        frame=t.local(p,axis)
        # Extend the formation to meet the existing rails and the buried apron.
        t.box(mesh,frame,-2.94,2.94,-.5,2.05,-1.42,-.636,t.color('a79b7d'))
        # Guard both high banks over the portal.
        low=-3.48 if end else -4.83
        top=7.60
        for pos in np.linspace(low,4.83,45):
            t.box(mesh,frame,pos-.018,pos+.018,-.45,-.41,top-.08,top+.97,t.color('575355'))
        for y in (.14,.93):
            t.box(mesh,frame,low-.05,4.88,-.47,-.39,top+y,top+y+.055,t.color('575355'))
    tri=np.asarray(mesh.faces,'<f4')[:,[0,1,2,0,2,3]][:,:,[0,2,1]].reshape(-1,3,3)
    rgb=np.repeat(np.asarray(mesh.colors,'<f4'),2,axis=0)/255
    n=np.cross(tri[:,2]-tri[:,0],tri[:,1]-tri[:,0])
    mag=np.linalg.norm(n,axis=1)
    good=mag>1.e-7
    tri=tri[good]
    raw=tri.tobytes()+np.repeat(n[good]/mag[good,None],3,axis=0).tobytes()+np.repeat(rgb[good],3,axis=0).tobytes()
    packed=zlib.compress(raw,6)
    stone=prior('tunnels/stone.bin')
    blocks=json.loads(prior('tunnels/blocks.json'))
    # Retire only the 70 triangles of the old flared wing (block 29).
    offset,size,count=blocks[29][:3]
    old=np.frombuffer(zlib.decompress(stone[offset:offset+size]),'<f')
    v=old[:3*count].reshape(-1,3,3)
    wing=(v.min(axis=1)[:,0]>25041.37)&(v.min(axis=1)[:,2]>7210.55)&(v.max(axis=1)[:,0]<25042.5)
    wing&=v.mean(axis=1)[:,1]<17.72
    assert wing[1548:1618].all()
    keep=np.ones(len(v),bool)
    keep[1548:1618]=False
    # The old brow projected down through the new vault. Only the
    # south soil skirt above the two bores is redundant, never the lining.
    skirt=(v[:,:,2].max(1)>7213.4)&(v[:,:,2].min(1)>7210.65)&(v[:,:,0].max(1)>25010.)
    assert np.all(v[skirt,:,1]>14.)
    # Bury the last exposed corners of both soil aprons where they meet
    # the sloping DEM. The north wing wall and the vault remain intact.
    skirt|=((v[:,:,2].min(1)<7198.6)&(v[:,:,0].max(1)>25029))
    skirt|=((v[:,:,2].max(1)>7213.4)&(v[:,:,2].min(1)>7210.65))
    keep[skirt]=False
    dst=zlib.compress(b''.join(a[keep].tobytes() for a in [v,old[3*count:6*count].reshape(-1,3,3),
                         old[6*count:].reshape(-1,3,4)]),6)
    stone=stone[:offset]+dst+stone[offset+size:]
    blocks[29][1:3]=[len(dst),int(keep.sum())*3]
    for item in blocks[30:]:
        item[0]+=len(dst)-size
    blocks.append([len(stone),len(packed),len(tri)*3,*tri.min((0,1)).tolist(),*tri.max((0,1)).tolist()])
    (m.TER/'tunnels/stone.bin').write_bytes(stone+packed)
    m.save('tunnels/blocks.json',blocks)
    cuts=json.loads(prior('tunnels/cuts.json'))
    for i in (0,1):
        p,u=r.mouth(i)
        cuts.append([*p,*u,r.half])
    m.save('tunnels/cuts.json',cuts)
    bore=json.loads(prior('tunnels/bore.json'))
    pts,_=r.frame(np.linspace(0,r.length,21))
    bore.append([[*p,r.half] for p in pts])
    m.save('tunnels/bore.json',bore)

if __name__=='__main__':
    c=ramps()
    shell(c,land(c))
    rails(c)
