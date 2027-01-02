"""Local, reversible 6 m survey edits on the original Red Rock grid."""
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from shapely import points, distance, union_all
from shapely.geometry import LineString, shape, box

def ease(v):
    t = np.clip(v,0,1)
    return t*t*(3-2*t)


def revise(land, water, roads, houses, csv_path=None):
    area = np.s_[1040:1150,2325:2587]
    y = land[area]
    # A synchronized draft already contains the edit. Never add it twice.
    raw=np.rint((y+200)*50).astype('<u2')
    digest=hashlib.sha256(raw.tobytes()).hexdigest()
    if digest == "79498659e50ac57b299961dc93e7153296db3106620c73709aa7d75a9d0ce034":
        delta = np.loadtxt(Path(__file__).with_name("outlets.csv"),delimiter=",",skiprows=1,dtype=int)
        i,j,x,z,old,new = delta.T
        assert np.all(i*6+3==x) and np.all(j*6+3==z)
        assert np.all(water[j,i]==-200) and np.array_equal(np.rint((land[j,i]+200)*50),old)
        land[j,i]=new.astype("<f4")/50-200
        if csv_path:
            np.savetxt(csv_path,delta,fmt="%d",delimiter=",",header="col0,row0,east_m,south_m,before_u16,after_u16",comments="")
        return
    if digest in ("3e3d09ba959a69f4f4f2b601d520e482cb6caa9299c535a0585ffc1b6cab498c",
                   "3eb8200adcb439db752181a86c08d17e60b05215eab2c3b9ac399869777f570c",
                   "75b143382d686d14a8dfe95036bfdf2d955beff4b26b85fe6bfb6fd70150945f"):
        if csv_path:
            raise ValueError("Already synchronized. Export deltas from the original #740 survey.")
        return
    if digest not in ("eac40be28b0e7a6e14032c1d8edff6e1baf100cf581dfa3890dc447b8eff6089",
                      "f45ba45dca5d6d0e99582470457cb4be36705196f0121beac7f127f6cedaf8b8"):
        raise ValueError("Red Rock grid changed. Reconcile the local survey before baking.")
    z,x = np.mgrid[6243:6900:6,13953:15522:6]
    pts = points(x,z)
    bounds = box(13900,6190,15580,6950)
    # Protect the original alignment, road shoulders, every trail and house.
    keep = []
    for r in roads+houses:
        g=shape(r['geometry'])
        if not bounds.intersects(g):
            continue
        keep.append(g.intersection(bounds).buffer(8+r['properties'].get('width',0)*.5))
    clear = distance(pts,union_all(keep))
    weight = ease(clear/20)*ease((np.minimum.reduce([x-13953,15519-x,z-6243,6897-z])-10)/36)
    design = json.loads(Path(__file__).with_name('canyon.json').read_text())
    for a,b,_,_,_,_ in design['B']:
        weight *= ease((np.hypot(x-a,z-b)-10)/10)
    for a,b in [(14986,6714),(15012,6649),(15168,6809),(15169,6742)]:
        weight *= ease((np.hypot(x-a,z-b)-20)/18)
    # Leave the stream's survey posts and the whole wet network in place.
    river = distance(pts,LineString(design['W1']))
    weight *= ease((river-12)/15)*(water[area]==-200)
    rng=np.random.default_rng(745)
    def stone(size):
        a=gaussian_filter(rng.normal(size=y.shape),size)
        return a/a.std()
    warp=2.2*stone(1.2)+3.5*stone(3.2)
    # Ridges grow out of the plateau. Each narrows down-valley in stages.
    # Points store east, south, half-width and height above the local floor.
    spurs=[
      [(14128,6540,32,18),(14168,6577,27,21),(14174,6606,9,10)],
      [(14268,6702,35,26),(14283,6659,27,24),(14321,6625,12,16)],
      [(14346,6456,61,46),(14349,6498,38,44),(14373,6530,19,33)],
      [(14448,6694,48,35),(14451,6645,40,34),(14477,6614,18,28)],
      [(14560,6357,52,88),(14590,6420,45,76),(14574,6462,24,58)],
      [(14619,6741,53,58),(14631,6680,37,52),(14606,6632,18,38)],
      [(14780,6360,52,81),(14755,6400,37,70),(14783,6435,21,44)],
      [(14745,6698,58,49),(14707,6656,34,42),(14728,6604,19,30)],
      [(14892,6474,50,67),(14842,6480,30,64),(14825,6503,12,46)],
      [(14945,6742,46,68),(14932,6696,24,49),(14902,6660,12,33)],
      [(14979,6572,31,52),(14960,6606,21,46),(14948,6619,9,33)]]
    axis=np.array(design['C'])[::-1]
    floor=np.interp(x,axis[:,0],axis[:,3])
    target=y.copy()
    for spur in spurs:
        for a,b in zip(spur,spur[1:]):
            dx,dz=b[0]-a[0],b[1]-a[1]
            t=np.clip(((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz),0,1)
            radius=a[2]+(b[2]-a[2])*t
            h=a[3]+(b[3]-a[3])*t
            margin=radius-np.hypot(x-a[0]-t*dx,z-a[1]-t*dz)+warp
            ramp=.21*ease((margin+28)/26)+.44*ease((margin+9)/14)+.35*ease((margin-1)/9)
            target=np.maximum(target,y+np.maximum(0,floor+(h+warp*.43)*ramp-y)*ease(ramp/.2))
    delta=np.maximum(0,target-y)*ease((target-y)/5)
    # A branching line of shallow gullies continues the rim onto the plateau.
    # Broader dry cuts at bends alternate with unmodified narrows.
    for path,spread,depth in [
        ([(14118,6460),(14145,6524),(14238,6593),(14256,6625)],18,10),
        ([(14492,6265),(14479,6370),(14494,6413),(14461,6488)],21,19),
        ([(14332,6342),(14402,6411),(14477,6427)],14,11),
        ([(14652,6270),(14682,6334),(14645,6410)],20,23),
        ([(14815,6282),(14779,6332),(14800,6412)],15,16),
        ([(14871,6370),(14930,6452),(14901,6510),(14911,6564),(14878,6606)],17,21),
        ([(15060,6729),(15078,6708),(15125,6694),(15164,6638)],16,23),
        ([(15234,6771),(15262,6804),(15340,6843)],19,19),
        ([(15310,6718),(15272,6691),(15255,6633)],18,27)]:
        dist=distance(pts,LineString(path))+.34*warp
        delta -= depth*np.exp(-np.square(dist/spread))*ease((y-floor-4)/36)
    # Two side coves widen the low channel, leaving the high skyline intact.
    for a,b,rx,rz,h in [(15085,6712,24,17,22),(15235,6790,20,16,19),(14914,6594,29,22,18)]:
        delta-=h*np.exp(-((x-a)/rx)**2-((z-b)/rz)**2)*ease((y-floor-3)/23)
    delta=np.maximum(delta,np.minimum(0,floor+2-y))
    delta=gaussian_filter(delta,.75)*weight
    old=np.rint((y+200)*50).astype(int)
    step=np.rint(delta*50).astype(int)
    step[np.abs(step)<4]=0
    j,i=np.nonzero(step)
    assert len(i)>0 and np.all(clear[j,i]>0) and np.all(river[j,i]>12)
    y[j,i]=(old[j,i]+step[j,i]).astype('<f4')/50-200
    print('Red Rock posts',len(i),'delta m',step.min()/50,step.max()/50,flush=True)
    if csv_path:
        with Path(csv_path).open('w',encoding='utf-8',newline='') as f:
            writer=csv.writer(f)
            writer.writerow(['col0','row0','east_m','south_m','before_m','after_m','delta_m','before_u16','after_u16'])
            for v,u in zip(j,i):
                a,b=old[v,u],step[v,u]
                writer.writerow([u+2325,v+1040,x[v,u],z[v,u],f'{a/50-200:.2f}',f'{(a+b)/50-200:.2f}',f'{b/50:.2f}',a,a+b])
