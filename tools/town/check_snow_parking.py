"""Check the packed 99704103 snow parking changes against the surveyed dimensions."""
from pathlib import Path
from math import dist
import sys

import numpy as np
import shapely as sh

from check_walks import Surface,data
import snow_parking
import topo


def swept(width):
    # Same 5.10 x 2.28 m body, 3 m wheelbase and 1.05 m rear overhang as
    # swept2.py. Sample every 10 cm of straight travel and the 6 m turn.
    centres=(np.arange(4)-1.5)*width
    body=np.array([[-1.05,-1.14],[4.05,-1.14],[4.05,1.14],[-1.05,1.14]])
    margin=[]
    for i,centre in enumerate(centres):
        obstacles=sh.union_all(
            [sh.box(x-.12,.35,x+.12,.6) for x in (-2*width,0.,2*width)]+
            [sh.box(-2*width,5.6,2*width,6.),sh.box(-60,-15,60,-13.4)]+
            [sh.box(x-1.14,.45,x+1.14,5.55) for x in centres if x!=centre])
        for turn in (-1,1):
            best=0.
            for straight in np.arange(2.,9.,.25):
                s=np.arange(.1,straight+3*np.pi+.1,.1)
                theta=turn*np.maximum(0.,s-straight)/6.
                h=theta-np.pi/2
                pos=np.column_stack([centre+turn*6*(1.-np.cos(theta)),
                                     4.5-np.minimum(s,straight)-turn*6*np.sin(theta)])
                c,s=np.cos(h),np.sin(h)
                xy=pos[:,None,:]+np.einsum('ij,jkt->tik',body,np.array([[c,s],[-s,c]]))
                best=max(best,float(sh.distance(sh.polygons(xy),obstacles).min()))
            margin.append(best)
    print('swept clearance m',np.round(margin,3))
    assert min(margin)>=.145


def verify(site,D,folder):
    snow_parking.patch(site,D)
    shelter=site['露台车库']['车棚'][0]
    moved={i:(k,x,y,heading[0] if heading else None) for i,k,_,_,x,y,*heading in site['挪动']}
    assert moved[1069]==('car',11540.7,2964.9,1.072)
    assert moved[1073]==('car',11482.,2904.5,.657)
    assert {473,474,501,502}<=set(site['拿掉地块'])
    assert {1276,1620,1621}<=set(i for i,k in site['拿掉'])
    assert all(point in site['不要的平台'] for point in [[11492.1,2902.1],[11543.1,2953.5]])
    centres=site['新平台'][1:]
    assert len(centres)==4 and np.allclose(np.diff(shelter['地面']),.35)
    for i,record in enumerate(centres):
        assert record['高']==shelter['地面'][i]
        assert sum(dist(m[1:3],record['中心'])<.2 for m in moved.values() if m[0].startswith('car'))==(i<3)
    swept(shelter['一格宽'])
    if folder is None:return
    earth=data(folder/'earth.json')
    surface=Surface(folder,earth,{},False)
    # Exclude the overhead gallery, more than 2 m above the highest tread.
    # Include the first chalet's own deck too, so the old wooden steps would
    # fail the probe if they were ever put back.
    from check_walks import meshes
    tri=surface.tri
    if (folder/'houses.json').exists():
        anchors=data(folder/'houses.json')['anchors']
        home=list(meshes(folder,'houses',earth,{'1':anchors['1']}))
        tri=np.concatenate([tri,*home])
    tri=tri[tri[:,:,1].min(axis=1)<site['楼梯'][-1]['到'][2]+2.]
    xy=tri[:,:,[0,2]]
    area=(xy[:,1]-xy[:,0])*(xy[:,2]-xy[:,0])[:,::-1]
    ok=abs(area[:,0]-area[:,1])>1.e-6
    surface.tri=tri[ok]
    surface.idx=sh.STRtree(sh.box(*xy[ok].min(axis=1).T,*xy[ok].max(axis=1).T))
    # The highest walking surface is sampled across a 58 cm band.
    topo._bed=surface.dem
    for row in site['楼梯'][1:]:
        a,b=np.array(row['从']),np.array(row['到'])
        run=dist(a[:2],b[:2])
        u=(b[:2]-a[:2])/run
        lateral=np.array([-u[1],u[0]])
        pts=a[:2]+np.arange(.05,run+.19,.05)[:,None]*u
        sample=pts[:,None,:]+np.array([-.29,0.,.29])[None,:,None]*lateral
        z,hit,_=surface.heights(sample)
        levels=np.unique(z.round(3))
        delta=z-topo.ground(*sample.transpose(2,0,1))
        print('flight',row['从'],'risers',len(levels),'underlay clearance',round(float(delta.min()),4))
        if len(levels)!=23 or abs(levels[-1]-b[2])>=.002:print(levels[-9:])
        assert hit.all() and delta.min()>.001
        assert len(levels)==23 and abs(levels[-1]-b[2])<.002
        assert np.allclose(np.diff(np.r_[a[2],levels]),(b[2]-a[2])/23,atol=.002)

    # Follow the actual elbow and the short apron below the gallery.
    first,second=site['楼梯'][1:]
    a,b=np.array(first['从'][:2]),np.array(first['到'][:2])
    elbow=b+.7*(b-a)/dist(a,b)
    corners=[a,elbow,np.array(second['从'][:2]),np.array(second['到'][:2]),np.array(second['门'])]
    highest=0.
    for a,b in zip(corners,corners[1:]):
        u=(b-a)/dist(a,b)
        direction=np.array([-u[1],u[0]])
        band=np.linspace(a,b,round(dist(a,b)/.05)+1)[:,None,:]
        points=band+np.array([-.29,0.,.29])[None,:,None]*direction
        h=surface.heights(points)[0]
        highest=max(highest,float(abs(np.diff(h,axis=0)).max()))
    print('route peak step m',round(highest,4))
    assert highest<=.24


if __name__=='__main__':
    verify(data(Path(__file__).with_name('snow_site.json')),Path(sys.argv[1]),
           Path(sys.argv[2]) if len(sys.argv)>2 else None)
