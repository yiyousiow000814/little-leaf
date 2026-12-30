"""Re-seat the four signed road bores in #740. Supply 城外/全图 as argv[1]."""
from pathlib import Path
import io
import math
import csv
import json
import sys

import numpy as np
import tunnels as tt
from scipy.spatial import cKDTree
from westbay import block,chunk,prior,smooth,sample

BASE='a1e6ab6efdafc4c664b180e981d03ade57604edc'
DOC=Path('docs/design/godot3d/homes/round19/tunnel')
ATLAS=Path('game/terrain/atlas')
REGIONS={'D18':'cherry','D19':'onsen','D20':'snow','D21':'onsen'}


def region_meshes(key, low, high):
    # Look only at legacy road details inside the four named polygons.
    for filename in sorted(Path('game/town',key).glob('*.bin')):
        if filename.stem[:-2] not in ('fixtures','streets','earth','town_traffic','yards'):continue
        if filename.stem.startswith('yards') and key!='cherry':continue
        meta=json.loads(filename.with_name(filename.name[:-6]+'.json').read_bytes())
        with filename.open('rb') as f:
            for kind,_ in meta['streams'][int(filename.stem[-2:])]:
                pos=f.tell()
                v=np.frombuffer(block(f),'<f4').reshape(-1,3)
                for _ in range(3):
                    f.seek(int.from_bytes(f.read(8)[4:],'little'),1)
                if not len(v):continue
                if np.any(v[:,[0,2]].max(axis=0)<low) or np.any(v[:,[0,2]].min(axis=0)>high):continue
                yield filename,pos,kind,v


def filter_meshes(r, p, u, axis, records):
    for filename,pos,kind,v in region_meshes(REGIONS[r.key],p[:,:2].min(0)-22,p[:,:2].max(0)+22):
        layer=filename.stem[:-2]
        if layer=='yards' and not (r.key=='D18' and kind=='Stone'):continue
        original=REGIONS[r.key]=='onsen' and layer=='fixtures' and kind in ('Stone','UpperSlope')
        if not original and kind not in ('Timber','Foothills','traffic','lampglass','Props','PorchLight','Stone'):continue
        mid=v.reshape(-1,3,3).mean(axis=1)
        gap,index=axis.query(mid[:,[0,2]])
        rise=mid[:,1]-p[index,2]
        if original:
            # Authored in _reg_onsen.mountains, legacy aprons flare to 19 m.
            cut=(gap<19.15)&(rise>-2.5)&(rise<53)
        elif kind=='Foothills':
            cut=(gap<r.half+1.8)&(rise>-1.5)&(rise<7.)
        else:
            cut=(gap<r.half+1.2)&(rise>-1.65)&(rise<4.55)
            if layer=='yards':
                # A retired hillside terrace pokes up through the new walk.
                cut=(gap<r.half)&(rise>-.8)&(rise<.55)
            elif kind=='Stone' and not (layer=='streets' and r.key=='D19'):continue
        if r.key=='D21' and kind=='Timber':
            at,outward=r.mouth(1)
            offset=mid[:,[0,2]]-at[:2]
            across=offset@(outward[::-1]*[-1,1])
            # End each fence at the last intact post on the approach.
            cut&=offset@outward<np.where(across>0,1.41,.05)
        if r.key=='D18' and kind=='Timber':
            # Earlier outer railings cross the carriageway just before the arch.
            cut|=(gap<21)&(rise>-4.5)&(rise<5)
        if not np.any(cut):continue
        key=(filename.relative_to('game').as_posix(),pos)
        records.setdefault(key,np.zeros(len(cut),bool))[:] |= cut


def samples(page, r, p, u, axis, dem):
    x0,y0=page*768+3
    y,x=np.mgrid[y0:y0+769,x0:x0+769]
    possible=(x>=p[:,0].min()-24)&(x<=p[:,0].max()+24)&(y>=p[:,1].min()-24)&(y<=p[:,1].max()+24)
    raw=prior(ATLAS/f'{page[0]}_{page[1]}.bin',BASE)
    stream=io.BytesIO(raw)
    lift=np.frombuffer(block(stream),'<f4').copy().reshape(x.shape)
    paint=np.frombuffer(block(stream),'u1').copy().reshape(*x.shape,4)
    cut=np.frombuffer(block(stream),'u1').copy().reshape(x.shape)
    old=lift.copy()
    xy=np.column_stack([x[possible],y[possible]])
    gap,idx=axis.query(xy)
    q=xy-p[idx,:2]
    distance=np.sum(q*u[idx],axis=1)
    inner=np.minimum(idx*r.length/(len(p)-1)+distance,r.length-idx*r.length/(len(p)-1)-distance)
    z=p[idx,2]
    survey=sample(dem,(xy-3)/6)
    before=survey+lift[possible]
    # Full earth restored over the tunnel, including the spurious 10 m gap on
    # the ring. Over the lining, interpolate onto the survey across the banks.
    side=smooth((r.half+10.-gap)/8.5)
    blend=smooth((inner+.8)/3.6)*side
    height=np.maximum(survey,z+6.86-.29*(gap/(r.half+1.5))**2)
    # A longer viaduct-like deck must not turn into a narrow artificial
    # chimney. Keep the interior cap low and meet the survey at both toes.
    if r.key=='D21':
        height=np.minimum(height,z+9.+np.maximum(before-z,0.))
    for end in (0,1):
        at,d=r.mouth(end)
        ahead=(xy-at[:2])@d
        lateral=np.abs((xy-at[:2])@(d[::-1]*[-1,1]))
        blend*=1.-smooth((ahead+3.0)/2.)*smooth((r.half+6.-lateral)/3.)
    if r.key=='D19':
        # Blend across the former open V cut under the mountain.
        blend=np.maximum(blend,smooth((inner-13)/13.)*smooth((r.half+14.-gap)/8.5))
    ground=before+blend*(height-before)
    # Front apron remains open at street height. The lip is masked under
    # the terminal dressed stones until there is room for the full vault.
    central=(gap<r.half+1.1)&(inner>=-1.65)
    pixels=cut[possible]
    pixels[central]=np.where((inner[central]<3.6)|(ground[central]<z[central]+6.1),255,0)
    for end in (0,1):
        at,d=r.mouth(end)
        ahead=(xy-at[:2])@d
        lateral=np.abs((xy-at[:2])@(d[::-1]*[-1,1]))
        pixels[(lateral<r.half+.65)&(ahead>-4)&(ahead<1.0)]=255
    if r.key=='D19':
        at,d=r.mouth(0)
        ahead=(xy-at[:2])@d
        lateral=np.abs((xy-at[:2])@(d[::-1]*[-1,1]))
        pixels[(lateral<r.half+1.4)&(ahead>-6.2)&(ahead<.3)]=255
    cut[possible]=pixels
    if r.key=='D20':
        # No subterranean shoulder beside workshop 20057.
        cut[(x>11442)&(x<11480)&(y>3640)&(y<3728)]=0
    tint=paint[possible]
    tint[:,3]=np.rint(tint[:,3]*(1.-blend)).astype('u1')
    paint[possible]=tint
    lift[possible]=ground-survey
    lift[abs(lift-old)<.001]=old[abs(lift-old)<.001]
    return chunk(lift.tobytes())+chunk(paint.tobytes())+chunk(cut.tobytes()),lift,old


def approach(src, run):
    """Continue the 1987 sidewalks through the restored portal cuts."""
    row=json.loads((src/'道路高度.json').read_bytes())['道路'][1987]
    route=tt.Run('approach','',row['线形'],run.half,'road')
    mesh=tt.Mesh()
    footprints=[]
    groups=[]
    for end in (0,1):
        origin,d=run.mouth(end)
        coord=tt.lengths(route.points)
        start=2657 if not end else 2717+np.linalg.norm(origin[:2]-tt.sample(route.points,coord,2717)[:2])
        s=np.arange(0,24.1,.8)
        p,u=route.frame(start+s*(1 if end else -1))
        p[0]=origin
        u*=1 if end else -1
        u+=(d-u)*np.clip(1-s[:,None]/5.,0.,1.)
        u/=np.linalg.norm(u,axis=1)[:,None]
        helpers=[tt.local(sample,axis) for sample,axis in zip(p,u)]
        half=row['宽']/2
        base=half-.08
        wing=half+row['人行道宽']
        footprint=[f(side*(wing+.22),0.,0.)[:2] for side in (-1,1)
                   for f in (helpers if side==-1 else helpers[::-1])]
        footprints.append(['D18',end,np.round(footprint,3).tolist()])
        for side in (1,-1):
            edge=wing+(run.half-wing)*np.clip(1-s/4.,0.,1.)
            # Low ramp blends back to turf beyond the existing bridge.
            h=.174-.169*smooth((s-20.)/4.)
            for i,(f,g) in enumerate(zip(helpers,helpers[1:])):
                a,b=side*base,side*edge[i]
                c=side*edge[i+1]
                top=tt.color('b5b1a7',.94+.018*math.sin(i*.84))
                trim=tt.color('928d81')
                mesh.q(f(a,0,h[i]),g(a,0,h[i+1]),g(c,0,h[i+1]),f(b,0,h[i]),top)
                for x,y in [(a,a),(b,c)]:
                    mesh.q(f(x,0,h[i]),g(y,0,h[i+1]),g(y,0,-.85),f(x,0,-.85),trim)
                if i%2==1 and i<len(s)-3:
                    mesh.q(g(a,0,h[i+1]+.004),g(c,0,h[i+1]+.004),
                           g(c,.013,h[i+1]+.006),g(a,.013,h[i+1]+.006),trim)
    # At the district seam each half of the deck was shaded by a different
    # road system. Cast a continuous wearing course across that join, flush
    # paint rather than raised, overlapping line decals.
    stations=np.arange(2633.,2747.01,.5)
    pt,vec=route.frame(stations)
    spans=[tt.local(x,d) for x,d in zip(pt,vec)]
    kerbs=len(mesh.faces)*2
    layer=.042*smooth(np.minimum(stations-2633.,2747.-stations)/4.)
    for j,(a,b) in enumerate(zip(spans,spans[1:])):
        edges=[-3.60,-.045,.045,3.60]
        for i,(x,y) in enumerate(zip(edges,edges[1:])):
            paint=i==1 and (j+1)%10<4
            tint=tt.color('efe6cb' if paint else 'b6b0a5')
            mesh.q(a(x,0,layer[j]),b(x,0,layer[j+1]),b(y,0,layer[j+1]),a(y,0,layer[j]),tint)
    tri=np.asarray(mesh.faces)[:,[0,1,2,0,2,3]].reshape(-1,3,3)[:,:,[0,2,1]]
    normals=np.cross(tri[:,2]-tri[:,0],tri[:,1]-tri[:,0])
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    colors=np.asarray(mesh.colors)/255
    tt.save_json(tt.OUT,'pavements.json',footprints)
    uv=np.zeros((len(tri)-kerbs,3,2))
    uv[:,:,0]=np.where(np.repeat(colors,2,axis=0)[kerbs:,0]>.85,10.,5.)[:,None]
    tt.save_json(tt.OUT,'apron.json',[np.round(a,4).ravel().tolist() for a in (
        tri[:kerbs],np.repeat(normals[:kerbs],3,axis=0),np.repeat(colors[:kerbs//2],6,axis=0),
        tri[kerbs:],uv)])
    floors=tri[abs(normals[:,1])>.65]
    for section in np.array_split(floors,22):
        center=section.mean(axis=(0,1))
        groups.append([*np.round(center,3),np.round(section-center,3).ravel().tolist()])
    return groups


def walk_segments(runs,src):
    # Small walking collision groups, independent of lights, roofs and masonry.
    groups=approach(src,next(r for r in runs if r.key=='D18'))
    for r in runs:
        if r.key not in REGIONS:continue
        s=np.unique(np.r_[r.s,np.arange(2.,r.length,2.)])
        p,d=r.frame(s)
        for end in (0,1):
            outward=r.mouth(end)[1]*(1 if end else -1)
            d+=(outward-d)*np.clip(1.-abs(s-r.length*end)/5,0.,1.)[:,None]
        d/=np.linalg.norm(d,axis=1)[:,None]
        lateral=np.column_stack((-d[:,1],d[:,0],np.zeros(len(d))))
        profile=[(-r.half,3.8),(-r.half,0.),(r.half,0.),(r.half,3.8)]
        if r.key=='D18':
            profile=[(-7.2,3.8),(-7.2,.174),(-3.52,.174),(-3.52,0.),
                     (3.52,0.),(3.52,.174),(7.2,.174),(7.2,3.8)]
        grid=np.stack([p+lateral*x+[0,0,z] for x,z in profile],axis=1)
        for a in range(0,len(s)-1,12):
            piece=grid[a:a+13]
            corners=[piece[:-1,:-1],piece[:-1,1:],piece[1:,1:],piece[1:,:-1]]
            vertices=np.stack([corners[j] for j in (0,1,2,0,2,3)],axis=2).reshape(-1,3)[:,[0,2,1]]
            center=(vertices.min(axis=0)+vertices.max(axis=0))*.5
            groups.append([*np.round(center,3),np.round(vertices-center,3).ravel().tolist()])
    tt.save_json(tt.OUT,'walk.json',groups)


def run(src):
    runs=tt.read_runs(src)
    walk_segments(runs,src)
    records={}
    pages={}
    rows=[]
    with (ATLAS/'full.bin').open('rb') as f:
        dem=np.frombuffer(block(f),'<f4').reshape(2934,4668)
    seams=set()
    for r in runs:
        if r.key not in REGIONS:continue
        p,u=r.frame(np.linspace(0,r.length,int(r.length/.25)+1))
        axis=cKDTree(p[:,:2])
        filter_meshes(r,p,u,axis,records)
        for east,south in p[::4,:2]:
            for k in (0,1):
                a,b=(east,south) if k else (south,east)
                edge=3+int(round((a-3)/96))*96
                if abs(edge-a)>r.half+4:continue
                for j in range(int(b)-12,int(b)+14):seams.add((edge,j) if k else (j,edge))
        for page in np.unique(np.vstack([p[:,:2]+[x,y] for x in (-29,25) for y in (-29,25)]).astype(int)//768,axis=0):
            payload,lift,old=samples(page,r,p,u,axis,dem)
            name=f'{page[0]}_{page[1]}.bin'
            if np.all(lift==old):continue
            assert name not in pages
            pages[name]=payload
            print(name,np.sum(lift!=old),np.min(lift-old),np.max(lift-old))
            q=p[:,:2]-3-page*768
            idx=np.all((q>=0)&(q<768),axis=1)
            ref=sample(dem,(p[idx,:2]-3)/6)
            a=ref+sample(old,q[idx])
            b=ref+sample(lift,q[idx])
            for j,(v,x,y) in enumerate(zip(p[idx],a,b)):
                rows.append([r.key,*v,x,y,y-v[2]-r.clear])
    tt.save_json(tt.OUT,'seams.json',sorted(seams))
    spans={}
    for (path,offset),mask in sorted(records.items()):
        ids=np.flatnonzero(np.diff(np.r_[False,~mask,False])).reshape(-1,2)
        spans.setdefault(path,{})[offset]=[len(mask),ids.tolist()]
    tt.save_json(tt.OUT,'district.json',spans)
    print(len(records),sum(map(np.sum,records.values())))
    rows.sort(key=lambda r:(r[0],r[1],r[2]))
    with (DOC/'soil.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('id x y road_m before_m after_m cover_m'.split())
        for r in rows:w.writerow([r[0],*np.round(r[1:],3)])
    for name,raw in pages.items():
        path=ATLAS/name
        assert path.read_bytes() in (prior(path,BASE),raw),path
    for name,raw in pages.items():(ATLAS/name).write_bytes(raw)


if __name__=='__main__':
    src=Path(sys.argv[1])
    tt.DOC=DOC
    tt.main(src)
    run(src)
