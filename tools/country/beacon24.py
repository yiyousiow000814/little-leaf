"""Apply #740's two seaside tower profiles, preserving its spiral drawings."""
import copy
import json
import math
import sys
from pathlib import Path
from math import pi, cos, sin, tau, atan2, sqrt
import numpy as np

sys.path[:0]=[str(Path(__file__).resolve().parents[1]/p) for p in ['town','shell']]
import mesh
import quay23 as b
import doorway_walk as dw
from entry_finish import encode

KEYS=('58','63')

def shell(h):
    shape,base,rail=h['外面的东西'][:3]
    crown=h['体量'][-1]
    p=h['位置']
    x,z=p['门面正中'];c,s=p['往右']
    pivot=shape['v']
    h1=shape['高'];h2=crown['顶']
    rad=shape['半径'];small=shape['上半径']
    glass=crown['范围'][2]
    tone=crown['屋顶']['料'].split('#')[-1]
    gate=h['里面'][0]['门'][0];leaf=h['外面的东西'][-1]
    mid=gate['在'];half=gate['宽']/2
    height=gate['高']
    mesh.groups.clear()
    f=mesh.Frame(key='Paint');w=mesh.Frame(key='Windows')
    centre=f.sub(0,pivot)
    def radius(y):
        return rad+(small-rad)*y/h1
    def chord(r,cut):
        return math.asin(cut/r)
    def radial(y,r,omit=0):
        left=chord(r,omit)
        return [(r*sin(a),pivot-r*cos(a),y) for a in np.linspace(left,tau-left,129)]
    def strip(bottom,top,color):
        for a,b,c,d in zip(bottom,bottom[1:],top,top[1:]):
            f.q(a,b,d,c,color)
    # Preserve the full taper down the two sides of the opening.
    low=radial(-.03,radius(-.03),half)
    top=radial(height,radius(height),half)
    rim=radial(h1,small,half)
    strip(low,top,'f6f0e2')
    strip(top,rim,'f6f0e2')
    f.q(top[-1],top[0],rim[0],rim[-1],'f6f0e2')
    # No closed fan caps across the stairs. The old buried support stays
    # below the sill and meets the specified stone plinth at -0.60 m.
    ra=base['半径'];rb=base['上半径']
    strip(radial(-4,ra),radial(-.6,ra),'a39b8e')
    strip(radial(-.6,ra),radial(-.008,rb+.03),'c9bda4')
    strip(radial(-.008,rb+.03),radial(-.008,rad-.28),'c9bda4')
    strip(radial(-.008,rb+.03,.69),radial(.15,rb,.69),'c9bda4')
    strip(radial(.15,rb,.69),radial(.15,rad-.025,.69),'c9bda4')
    for a in (-1,1):
        f.q((.69*a,pivot-rad+.06,-.008),(.69*a,pivot-sqrt((rb+.03)**2-.69**2),-.008),
            (.69*a,pivot-sqrt(rb**2-.69**2),.15),(.69*a,pivot-rad+.06,.15),'c9bda4')
    # Square shoulders around the true door opening.
    for sign in [-1,1]:
        f.b(sign*(half+.075),1.255,1.106,.15,.65,2.212,'e9dcc2')
    f.b(0,1.255,2.303,1.25,.65,.294,'e9dcc2')
    panel=mesh.Frame(key='Door')
    panel.b(0,mid,height*.5,.94,.06,height-.016,tone)
    for side in (-1,1):
        panel.b(.348,mid+side*.052,1.063,.052,.05,.167,'846638')
    for i in range(p['门前台阶']):
        f.b(0,.562-.372*i,-.14*(i+1)-.6,1.48,.372,1.2,'c9bda4')
    # Guard deck: annular throughout, no plates under the lamp room.
    outer=rail['半径']
    strip(radial(h1-.28,small-.04),radial(h1-.28,outer),'d2c5aa')
    strip(radial(h1-.28,outer),radial(h1-.02,outer),'e9dcc2')
    strip(radial(h1-.02,outer),radial(h1-.02,glass-.05),'e9dcc2')
    for row in h['外面的东西']:
        if row['东西']=='栏杆':
            a,b1=row['起点'],row['终点'];y=row['底']
            f.rod((*a,y-.01),(*a,y+row['高']),.035,'685b4f',n=8)
            for dh in (.44,1.1):
                f.rod((*a,y+dh),(*b1,y+dh),.027,'685b4f',n=8)
    # The 16 glass facets align with the polygon in the main design.
    for j in range(16):
        a=tau*(j-.5)/16;b1=tau*(j+.5)/16
        def point(t,y):
            return glass*cos(t),pivot+glass*sin(t),y
        w.q(point(a,h1-.025),point(b1,h1-.025),point(b1,h2),point(a,h2),'96c2ca')
        f.rod(point(a,h1-.04),point(a,h2),.048,'655043',n=8)
        for yy in (h1+.05,h2-.06):
            f.rod(point(a,yy),point(b1,yy),.056,tone,n=8)
    hood=h2+crown['屋顶']['升高']
    centre.rod((0,0,h2-.034),(0,0,hood),glass+.04,tone,.05,n=64)
    centre.rod((0,0,h2-.062),(0,0,h2),glass+.067,'806145',n=64)
    centre.ball(0,0,hood+.12,.20,'d8b04e',n=20)
    post,lamp=h['里面的东西']
    a,b1=post['u'],post['v']
    f.rod((a,b1,h1-.02),(a,b1,h1+post['高']),post['半径'],tone,n=24)
    f.rod((a,b1,h1+.99),(a,b1,h1+1.16),.12,'907344',n=12)
    w.ball(a,b1,h1+lamp['底'],lamp['半径'],lamp['颜色'],n=24)
    for row in h['外面的东西']:
        if row['东西']!='贴在墙上的假窗':continue
        phi={'S':0,'E':pi/2,'N':pi,'W':-pi/2}[row['面']]
        y=row['底'];r=row['宽']/2;hi=row['高']-r
        # Follow the tapered surface instead of burying the top frame.
        def pane(u,z,t=.032):
            return centre.sub(0,0,a=phi).at(u,-sqrt(radius(y+z)**2-u**2)-t,y+z)
        contour=[(-r,0),(r,0)]+[(r*cos(t),hi+r*sin(t)) for t in np.linspace(0,pi,17)]
        for a,b1 in zip(contour,contour[1:]+contour[:1]):
            w.tri(pane(*a),pane(*b1),pane(0,.52),'689aa8')
            f.rod(pane(*a,.06),pane(*b1,.06),.047,'9e886e',n=8)
        f.rod(pane(0,0,.05),pane(0,hi+r,.05),.025,'e9dcc2',n=8)
        f.rod(pane(-r,hi*.63,.05),pane(r,hi*.63,.05),.022,'e9dcc2',n=8)
    basis=np.array([[c,0,s],[s,0,-c],[0,1,0]])
    orig=np.array([x,p['一楼地板海拔'],z])
    result={}
    for name,group in mesh.groups.items():
        a=np.array(group)
        v=a[:,2::-1,:]@basis
        n=np.cross(v[:,2]-v[:,0],v[:,1]-v[:,0])
        size=np.linalg.norm(n,axis=1)
        assert np.min(size)>1e-8
        n/=size[:,None]
        normals=np.repeat(n[:,None,:],3,axis=1)
        if name=='Paint':
            # Radial plaster normals. Vertical seams should not read as facets.
            j=2*128*2
            normals[:j]=v[:j]-[pivot*s,0,-pivot*c]
            normals[:j,:,1]=0
            normals[:j]/=np.linalg.norm(normals[:j],axis=2,keepdims=True)
            normals[:j,:,1]=(rad-small)/h1
            normals[:j]/=np.linalg.norm(normals[:j],axis=2,keepdims=True)
        rgba=np.column_stack([a[:,3]/255,np.ones(len(a))])
        result[name]=np.concatenate([v+orig,normals,np.repeat(rgba[:,None,:],3,axis=1)],axis=2).astype('<f4')
    return result

def build(shard):
    b.w.REV=b.REV
    db=b.w.Source()
    designs={str(d['编号']):d for d in db.read('海边小镇/房子设计/大房子/大房子.json') if str(d['编号']) in KEYS}
    db.close()
    body=bytearray();layouts=[];gates=[];patches={}
    folder=b.entry.base/'coast'
    lookup={}
    for i,stream in enumerate(json.loads((folder/'houses.json').read_bytes())['streams']):
        file=f'houses{i:02}.bin'
        with (folder/file).open('rb') as f:
            for m,owner in stream:
                addr='town/coast/'+file,f.tell()
                size=int.from_bytes(f.read(4),'little')
                f.seek(-4,1)
                for _ in range(4):
                    f.seek(int.from_bytes(f.read(8)[4:],'little'),1)
                if str(owner) in KEYS:lookup[str(owner),m]=addr,size//36
    for i,k in enumerate(KEYS):
        h=copy.deepcopy(designs[k])
        geom=shell(h)
        for mat in ('Paint','Windows'):
            addr,count=lookup[k,mat]
            parts=[(-1,geom[mat])]
            if mat=='Paint':parts.append((i,geom['Door']))
            patches[addr]=([0,count],parts)
        # Glass facets already occupy the upper room perimeter.
        top=h['里面'][-1]
        top['没有墙的体量']=[len(h['体量'])]
        top['墙']=[]
        rec,g,blob=b.layout(h)
        rec[8:10]=len(body),len(blob)
        layouts.append(rec);body.extend(blob)
        assert len(g)==1
        gates.append([*g[0][:8],0])
    b.write(shard/b.ENTRY,encode(gates,patches))
    b.write(shard/b.LOC,b.pack(layouts,body))

def merge(game,shard):
    previous=b.KEYS
    try:
        b.KEYS=KEYS
        patch=b.region(game,shard)
    finally:
        b.KEYS=previous
    ledger=json.loads(patch[b.LEDGER])
    item,=[r for r in ledger if r[0]=='coast']
    item[2]+=1
    patch[b.LEDGER]=(json.dumps(ledger,indent=1)+'\n').encode()
    for rel,data in patch.items():b.write(game/rel,data)

GRADE=Path('terrain/places/beacon_grade.bin')

def grade(shard):
    # The 2.09 m mole used to run through the 1.60 m floor.
    # Alter only this end of the two original Stone streams.
    patches={}
    name='town/coast/streets00.bin'
    with (b.entry.ROOT/'game'/name).open('rb') as f:
        for offset in [12856102,13056410]:
            f.seek(offset)
            geom=np.concatenate([np.frombuffer(dw.packet(f),'<f4').reshape(-1,3,j)
                                 for j in (3,3,4)],axis=2)
            assert not dw.packet(f)
            d=np.linalg.norm(geom[:,:,[0,2]]-[6600,11675],axis=2)
            t=np.clip((d-5.7)/10,0,1)
            dz=.514*(1-t*t*(3-2*t))*np.clip(geom[:,:,1]+.6,0,1)
            mask=dz.max(1)>0
            assert mask.any()
            piece=geom[mask].copy()
            piece[:,:,1]-=dz[mask]
            v=piece[:,:,:3]
            n=np.cross(v[:,2]-v[:,0],v[:,1]-v[:,0])
            mag=np.linalg.norm(n,axis=1)
            ok=mag>1e-6
            piece[ok,:,3:6]=(n[ok]/mag[ok,None])[:,None,:]
            spans=np.flatnonzero(np.diff(np.r_[0,mask,0])).tolist()
            patches[name,offset]=spans,[(-1,piece)]
    b.write(shard/GRADE,encode([],patches))

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('shard',type=Path,help='Empty output directory')
    ap.add_argument('--merge',type=Path,help='Optional game copy after round 23, before round 24')
    args=ap.parse_args()
    build(args.shard)
    grade(args.shard)
    if args.merge:
        assert not (args.merge/GRADE).exists()
        merge(args.merge,args.shard)
        b.write(args.merge/GRADE,(args.shard/GRADE).read_bytes())
