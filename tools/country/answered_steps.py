"""Rebuild surveyed local public stairs from #740 f26bba94. No house or route movement."""
import json
import struct
import subprocess
from collections import defaultdict
from pathlib import Path

import numpy as np
import shapely as sh
from scipy.ndimage import map_coordinates
from places import ROOT, OUT, read, compress

version = 'f26bba94'
bank = defaultdict(list)
pack = bytearray()
walks = {}
grades = defaultdict(dict)
atlas = ROOT / 'terrain/atlas'
with (atlas / 'full.bin').open('rb') as f:
    dem = read(f).reshape(2934, 4668)


def survey(name, index):
    path = 'docs/design/world/codex/' + name + '/地图/道路高度.json'
    blob = subprocess.check_output(['git', '-c', 'gc.auto=0', 'show', version + ':' + path])
    return json.loads(blob)['道路'][index]


def source(slug, offset, layer='streets'):
    path = f'town/{slug}/{layer}00.bin'
    with (ROOT / path).open('rb') as f:
        f.seek(offset)
        xyz = read(f).reshape(-1, 3, 3)
        read(f, False)
        col = read(f).reshape(-1, 3, 4)
        assert not len(read(f))
    return xyz, col


class Faces:
    def __init__(self):
        self.xyz = []
        self.paint = []

    def quad(self, a, b, c, d, colour):
        for tri in ((a,b,c), (a,c,d)):
            self.xyz.append(np.asarray(tri)[:, [0,2,1]])
            self.paint.append(colour)

    def write(self, slug, offset, remove, layer='streets'):
        xyz = np.asarray(self.xyz, '<f4').reshape(-1,3,3)
        a,b,c = xyz.astype(float).transpose(1,0,2)
        n = np.cross(c-a,b-a)
        norm = np.linalg.norm(n,axis=1)
        assert np.all(norm>.000001)
        n = np.repeat((n / norm[:,None]).astype('<f4'),3,axis=0)
        rgba = np.repeat(np.array([[*bytes.fromhex(t),255] for t in self.paint],'<f4') / 255,3,axis=0)
        spans = np.flatnonzero(np.diff(np.r_[False,remove,False]))
        marker = np.r_[-1,len(xyz),-2,spans].astype('<i4')
        data = struct.pack('<I',len(marker))+marker.tobytes()+xyz.tobytes()+n.tobytes()+rgba.tobytes()
        bank[f'town/{slug}/{layer}00.bin'].extend([offset,len(pack)])
        pack.extend(compress(data))
        print(slug,offset,'cut',remove.sum(),'insert',len(xyz))

    def beam(self, a, b, radius, colour):
        d = b-a
        u = np.cross(d,[0,0,1])
        if np.linalg.norm(u)<.001:
            u = np.array([1.,0.,0.])
        u *= radius/np.linalg.norm(u)
        v = np.cross(d,u)/np.linalg.norm(d)
        ring = [u+v,v-u,-u-v,u-v]
        for i,p in enumerate(ring):
            q = ring[i-1]
            self.quad(a+p,a+q,b+q,b+p,colour)
        self.quad(*[a+r for r in reversed(ring)],colour)
        self.quad(*[b+r for r in ring],colour)


def xyz(p,h):
    return np.array([*p,h])


def flight(mesh, left, right, y, base, colors, side):
    # Share the riser between consecutive treads. No back-to-back internal faces.
    for j,h in enumerate(y):
        a,b,c,d = [xyz(p,h) for p in (left[j],right[j],right[j+1],left[j+1])]
        mesh.quad(d,c,b,a,colors[j%len(colors)])
        low = y[j-1] if j else base[0]
        if abs(low-h)>.001:
            mesh.quad(a,b,xyz(right[j],low),xyz(left[j],low),side)
        if j==len(y)-1:
            mesh.quad(c,d,xyz(left[j+1],base[-1]),xyz(right[j+1],base[-1]),side)
        for e,f,p,q in [(a,d,left[j],left[j+1]),(c,b,right[j+1],right[j])]:
            z0,z1 = base[j:j+2] if e is a else base[j:j+2][::-1]
            mesh.quad(f,e,xyz(p,z0),xyz(q,z1),side)


def handrail(rail,left,right,y):
    for edge in (left,right):
        last = None
        posts = np.unique(np.r_[np.arange(1,len(y),7),len(y)-1])
        for i in posts:
            p = edge[i]*.92+(left[i]+right[i])*.04
            head = xyz(p,y[i]+1.)
            rail.beam(xyz(p,y[i]-.09),head,.046,'674534')
            rail.beam(head,head+[0,0,.04],.053,'b49160')
            if last is not None:
                for z,r in ((-.05,.046),(-.48,.027)):
                    rail.beam(last+[0,0,z],head+[0,0,z],r,'845d41')
            last=head


def ribbon(axis,s,half):
    def at(u):
        return sh.get_coordinates(sh.line_interpolate_point(axis,u))
    p=at(s)
    d=at(np.minimum(axis.length,s+1.6))-at(np.maximum(0,s-1.6))
    side = d[:,::-1]*[-1,1]/np.linalg.norm(d,axis=1)[:,None]
    return p-side*half,p+side*half


def ground(axis,s,h,half):
    x0,z0,x1,z1 = axis.bounds
    x,z = np.mgrid[int(x0)-3:int(x1)+4,int(z0)-3:int(z1)+4].reshape(2,-1)
    p=sh.points(x,z)
    d=sh.distance(axis,p)
    st=sh.line_locate_point(axis,p)
    target=np.interp(st,s,h)-.48
    base=map_coordinates(dem,((z-3)/6,(x-3)/6),order=1)
    for i,j in set(zip((x-3)//768,(z-3)//768)):
        key=f'{i}_{j}.bin'
        with (atlas/key).open('rb') as f:
            terrain=read(f)
        mask=(d<half+1.15)&(st>s[0]-.35)&(st<s[-1]+.3)
        u,v=x-3-i*768,z-3-j*768
        for k in np.flatnonzero(mask&(u>=0)&(u<=768)&(v>=0)&(v<=768)):
            idx=u[k]+v[k]*769
            if base[k]+terrain[idx]>target[k]:
                grades[key][idx]=target[k]-base[k]


def cloud():
    route=survey('云端城市',13)['线形'][:6]
    axis=sh.LineString(route)
    walks['cloud']=[[14480.34,3070.13,572.66],[14479.54,3070.04,572.66],[14477.,3069.6,570.9],*route[1:-1],[14449.4,3072.7,553.35]]
    mesh,rail=Faces(),Faces()
    start=2.16
    end=axis.project(sh.Point(route[4]))+.61
    s=np.linspace(start,end,110)
    lip=s.copy()
    lip[-1]+=.37  # seat the last flag on the existing cross-street curb
    left,right=ribbon(axis,lip,1.01)
    left[0]=[14479.54,3070.65]
    right[0]=[14479.54,3068.35]
    h=np.linspace(572.66,553.594,len(s))
    # The upper landing abuts the side-return of the observatory entrance.
    west=np.array([[14480.70,3070.65],*left])
    east=np.array([[14480.70,3068.35],*right])
    flight(mesh,west,east,h,np.r_[570.95,h-3.65],['bfb19b','c5b49e','c3b29c'],'998670')
    handrail(rail,left,right,h[1:])
    # The deeper south skirt reaches through the low interpolated bank.
    ground(axis,s,h,1.01)
    for offset,count,out in ((8418389,1140,mesh),(10355481,2214,rail),(3962455,849,Faces())):
        t,_=source('cloud',offset)
        x,y,z=t.transpose(2,0,1)
        mask=((x>14446)&(x<14485)&(z>3059)&(z<3075)).any(1)
        assert mask.sum()==count
        if offset==3962455:
            mask &= x.max(1)>14452.4
        out.write('cloud',offset,mask)


    # The original two guard courses also live in the earth and fixtures layers.
    for layer,offset,count in (('earth',1735069,378),('earth',1905305,1128),('fixtures',1821653,384),('fixtures',3198514,4641)):
        t,_=source('cloud',offset,layer)
        x,y,z=t.transpose(2,0,1)
        mask=((x>14446)&(x<14485)&(z>3059)&(z<3075)).any(1)
        assert mask.sum()==count
        Faces().write('cloud',offset,mask,layer)


def kiln():
    row=survey('红岩村',20)
    a,b=row['台阶'][0]
    axis=sh.LineString(row['线形'])
    walks['kiln']=[*row['线形'][2:],[15168.45,6808.1,189.61]]
    s=np.linspace(a,b,24)
    left,right=ribbon(axis,s,1.12)
    h=np.linspace(193.78,190.04,len(s))
    # Keep the timber abutment itself intact. A short apron takes the last
    # drop into its northern joint, with no high ridge left across the route.
    le,ri=ribbon(axis,np.array([42.82,43.2]),1.12)
    mesh=Faces()
    h=np.r_[h,189.87]
    flight(mesh,np.vstack([left,le]),np.vstack([right,ri]),h,np.r_[h-.81,189.18],
           ['ca9e78','ce9e73','c7956e'],'955f45')
    t,c=source('kiln',758782)
    x,y,z=t.transpose(2,0,1)
    trail=(abs(c[:,0,0]-.78)<.003)&(x.mean(1)>15161)&(x.mean(1)<15173)&(z.mean(1)<6826)&(z.mean(1)>6808)
    ids=np.flatnonzero(trail)
    vs=t[ids].astype(float)
    p=sh.points(vs[:,:,[0,2]])
    dist=sh.line_locate_point(axis,p)
    vs[:,:,1]=np.minimum(vs[:,:,1],np.interp(dist,[32.7,a,b,43.05],[194.15,193.86,189.76,189.58]))
    mesh.xyz.extend(vs)
    mesh.paint.extend(['c7ac83']*len(vs))
    mesh.write('kiln',758782,trail)
    ground(axis,s,h[:-1],1.12)


def snow():
    route=survey('雪山村庄',19)['线形'][:4]
    walks['snow']=route[:3]
    axis=sh.LineString(route)
    mesh=Faces()
    # Preserve both surveyed carriageways through their common footprint.
    # Refine just the steep starts of the two side stairways after the fork.
    for side,key,start,stop,steps,lo,hi in (
        (-1,'north',4.39,11.111,14,264.55,266.996),
        (1,'south',14.48,18.437,10,266.58,268.297)):
        s=np.linspace(start,stop,steps+1)
        if side<0:
            # The steep end of the sidewalk is next to the intersection.
            s=np.array([4.04,4.37,4.72,5.05,5.41,5.79,6.25,6.89,7.53,8.10,8.67,9.30,9.9,10.48,11.111])
        def coords(d):
            p=sh.get_coordinates(sh.line_interpolate_point(axis,d))
            t=sh.get_coordinates(sh.line_interpolate_point(axis,d+.42))-sh.get_coordinates(
                sh.line_interpolate_point(axis,np.maximum(d-.42,0)))
            u=t[:,::-1]*[-1,1]/np.linalg.norm(t,axis=1)[:,None]
            # Bend the north treads around the unchanged streetlight.
            shift=2.78+(.35*np.clip((2.2-abs(d-8.87))/1.2,0,1) if side<0 else np.zeros(len(d)))
            return p+side*shift[:,None]*u,u
        p,u=coords(s)
        h=np.linspace(lo,hi,steps+2)
        flight(mesh,p-.525*u,p+.525*u,h[1:-1],h[:-1]-.7,['c8bdab','d7cdb8','cbbfa9'],'928b80')
        points,_=coords(np.arange(0,19.1,.25))
        walks[key]=[[round(x,4),round(z,4),round(y,4)] for (x,z),y in zip(
            points,np.linspace(264.75 if side<0 else 263.95,268.90 if side<0 else 268.45,len(points)))]
    for pos,out in ((4057365,mesh),(2011178,Faces())):
        t,c=source('snow',pos)
        v=t.mean(1)
        nearby=(v[:,0]>11449)&(v[:,0]<11463)&(v[:,2]>3361)&(v[:,2]<3378)
        ix=np.where(nearby)[0]
        xy=sh.points(v[ix][:,[0,2]])
        s=sh.line_locate_point(axis,xy)
        d=sh.distance(xy,axis)
        band=(d>2.18)&(d<3.39)
        section=(s>5.1)&(s<11.10)&(v[ix,2]<3368.5)|(s>16.38)&(s<18.43)&(v[ix,2]>3373)
        code=np.round(c[ix,0,0]*255)
        old=np.isin(code,[200,215,203] if pos==4057365 else [146,238])
        cut=np.zeros(len(t),bool)
        cut[ix]=band&section&old
        assert cut.sum()==(24 if pos==4057365 else 116)
        out.write('snow',pos,cut)


def deltas():
    """Write local one-metre foundation edits for review, not DEM overrides."""
    import re
    report=ROOT.parent/'docs/design/godot3d/homes/close48/steps'
    report.mkdir(exist_ok=True,parents=True)
    rows=['region,x,z,game_before_m,game_after_m,difference_m']
    hooks=(ROOT/'terrain/world.gd').read_text(encoding='utf8')
    sources=re.search(r'for path in \[(.*)"places/steps_grade"',hooks)
    for key,edits in sorted(grades.items()):
        i,j=map(int,key.split('.')[0].split('_'))
        with (atlas/key).open('rb') as f:
            lift=read(f).copy()
        if sources:
            for name in re.findall(r'"([^"]+)"',sources[1]):
                path=ROOT/('terrain/'+name+'.bin')
                if not path.exists():continue
                with path.open('rb') as f:
                    while k:=f.read(16):
                        size,=struct.unpack('<I',f.read(4))
                        if k.rstrip(b'\0').decode()!=key:
                            f.seek(size*8,1)
                            continue
                        v=np.frombuffer(f.read(size*8),'<u4,<f4')
                        lift[v['f0']]=v['f1']
        for index,y in sorted(edits.items()):
            x=3+i*768+index%769
            z=3+j*768+index//769
            h=map_coordinates(dem,([ (z-3)/6 ],[ (x-3)/6 ]),order=1)[0]
            old=h+lift[index]
            new=h+y
            region='cloud' if x<15000 else 'kiln'
            rows.append(f'{region},{x},{z},{old:.4f},{new:.4f},{new-old:.4f}')
    (report/'supports.csv').write_bytes(('\n'.join(rows)+'\n').encode())


if __name__=='__main__':
    cloud()
    kiln()
    snow()
    deltas()
    head=json.dumps([{},bank]).encode()
    (OUT/'answered_steps.bin').write_bytes(struct.pack('<I',len(head))+head+pack)
    with (OUT/'steps_grade.bin').open('wb') as f:
        for key,rows in sorted(grades.items()):
            f.write(struct.pack('<16sI',key.encode(),len(rows)))
            for k,v in sorted(rows.items()):
                f.write(struct.pack('<If',k,v))
            print(key,len(rows))
    Path(__file__).with_suffix('.json').write_bytes((json.dumps(walks,ensure_ascii=False)+'\n').encode())
