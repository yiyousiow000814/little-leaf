"""Ancient forest. Source XY coordinates are east/south in metres."""
from functools import lru_cache
from random import Random
from math import sin, cos, atan2, pi, tau
import numpy as np
import shapely as sh
import bake_town as shared
from bake_town import geo, read, topo, mesh, Archive
import streets

@lru_cache(1)
def atlas():
    import reg_land
    return reg_land._atlas()

def outer(x,y):
    from scipy.ndimage import map_coordinates
    x,y=np.broadcast_arrays(x,y)
    a,b,c,d=topo.bounds
    u,v=x.clip(a,c),y.clip(b,d)
    dist=np.hypot(x-u,y-v)
    far=map_coordinates(atlas(),[(y.ravel()-3)/6,(x.ravel()-3)/6],order=1,mode='nearest').reshape(x.shape)
    return far+(topo.ground(u,v)-far)*topo._fade(dist,0.,39.)

def prepare():
    import elf_pool
    elf_pool.prepare()
    # A coarse height chord cuts inside the sixth trail's switchback.
    # Continue the grassy shoulder under that chord, leaving its mud edge intact.
    x0,y0,*_=topo.bounds
    y,x=np.mgrid[4056:4068,3209:3223]
    w=topo._fade(np.hypot(x-3216.,y-4061.4),3.6,6.)
    i=y-y0,x-x0
    grade=topo._road[i]-.058
    for field in (topo._bed,topo._surface):
        field[i]+=w*(grade-field[i])

def views(shot,V):
    V.clear()
    V['Crown']=[[3470,800,6600],[2970,380,3870]]
    V['SeaDusk']=[[4800,184,5500],[2970,300,3870]]
    V['High']=[[3100,223,4200],[2970,124,3870]]
    V['Vast']=[[3120,127,4135],[2960,240,3870]]
    V['Cavern']=[[2970,topo.z(2970,3938)+2,3938],[2970,topo.z(2970,3914)+4,3914]]
    V['Hollow']=[[2970,97,3915],[2970,94,3908]]
    V['Morning']=[[2970,118,4126],[2970,123,3894]]
    V['Wood']=[[2971,137,4104],[2970,178,3870]]
    V['WaterDawn']=[[2983,99,4093],[3064,96,4048]]
    V['MossNight']=[[2980,97,4108],[3037,96,4034]]
    V['StarsNight']=[[3044,103,4098],[2970,114,3898]]
    V['TreeDusk']=[[3276,148,4250],[2970,201,3870]]
    V['Lace']=[[2860,102,3911],[2970,152,3870]]
    V['Spiral']=[[3035,104,3890],[3020,101,3885]]
    V['Grotto']=[[2970,98,3932],[2970,94,3909]]
    V['Canopy']=[[3990,346,6260],[2970,341,3870]]
    V['Rays']=[[2867,topo.z(2867,4023)+1.62,4023],[2831,topo.z(2831,4017)+3.,4017]]
    V['LanternNight']=[[3056,topo.z(3056,4096)+1.55,4096],[3050,topo.z(3054,4092)+1.8,4092]]
    V['Duck']=[[3042,98.8,4077],[3044,97.71,4074]]
    V['Source']=[[3130,109,4068],[3122,104,4055]]
    V['Stream']=[[2773,85,3949],[2770,84,3946]]
    V['Halo']=[[3385,212,3878],[3368,238,3870]]
    V['HoverNight']=[[3393,213,3891],[3368,218,3870]]
    V['Veil']=[[3281,248,4048],[2940,316,3896]]
    V['VeilNight']=V['Veil']
    V['Twist']=[[2644,165,3440],[2711,213,3400]]
    V['Roots']=[[3031,136,3972],[2970,95,3942]]
    V['Wall']=[[3170,110,4167],[3004,120,3905]]
    V['PoolDusk']=[[3050,105,4092],[3019,97,4043]]
    V['Step']=[[3038,99.35,3876],[3032,98.47,3892]]
    V['Walk']=[[2669,93,3605],[2662,91.5,3598]]
    shot('Circle',2971,3963,2970,3880,1.64,24.)
    shot('Bough',3012,3950,2953,3870,2.3,93.)
    shot('Grove',2980,4016,2970,3910,3.,12.)
    for label,eye,aim in [
        ('Pools',[3047,105,4094],[3027,102,4030]),
        ('Rim',[2980,92.9,4087],[2988,92,4085]),
        ('Blue',[2978,117,4135],[3047,97,4042]),
        ('Layers',[3070,134,4080],[3040,94,4055]),
        ('Heart',[2993,103,4099],[3047,97,4042]),
        ('Embers',[2952,115,4015],[3070,92,4028])]:
        V[label]=[eye,aim]
        V[label+'Night']=[eye,aim]
    for k in ['Grove','Vast','Cavern','Circle','Bough','High','Crown']:
        V[k+'Night']=V[k]
    for n,(p,g) in enumerate(geo('道路')):
        g=g.intersection(sh.box(*topo.bounds).buffer(-2))
        if p['kind']=='trail' and g.geom_type=='LineString':
            if g.interpolate(.01,normalized=True).distance(sh.box(*topo.bounds).boundary)<6:g=sh.reverse(g)
            g=sh.LineString(list(g.coords)[:4])
        if g.geom_type=='LineString' and g.length>20:
            shot('Path%d'%n,*g.interpolate(.37,normalized=True).coords[0],*g.interpolate(.37*g.length+10).coords[0],1.67,1.57)

def layer(key,out):
    if key=='houses':return
    a=Archive(out,key)
    data={}
    if key=='streets':
        for p,g in topo.paves:
            g=g.difference(sh.Point(2970,3870).buffer(54.))
            tri=streets._surfaced(g,.83,lambda x,y:topo.road(x,y)+.013,topo)
            # Auxiliary distance channel rides on the mesh, no road-edge decal.
            from scipy.spatial import cKDTree
            tree=cKDTree(sh.get_coordinates(g.boundary.segmentize(.06)))
            distance=tree.query(tri[:,:,:2])[0]
            # Archive stores per-face colour. Interpolate a distance mask separately.
            a.start()
            from stream import block
            vertices=tri[:,:,[0,2,1]].reshape(-1,3).astype('<f4')
            a.files[-1].append(['ElfTrail',0])
            colors=np.ones((len(vertices),4),dtype='<f4')
            colors[:,0]=np.minimum(1.,distance.ravel())
            block(a.fp,vertices)
            block(a.fp,np.tile(np.array([0,1,0],'<f4'),(len(vertices),1)))
            block(a.fp,colors)
            block(a.fp,np.array([],dtype='<i4'))
            a.count+=len(tri)
    if key=='leaves':
        import reg_grove
        data=reg_grove.build(shared.D,topo)
        data['grass']=__import__('elf_floor').undergrowth()
        for r in data['trees'][:data['surveyed']]:
            r[3]='canopy'
            r[4]*=22./7.65
            r[5]*=1.86
    if key=='town_traffic':
        import elf_floor
        data=elf_floor.build()
    if key=='yards':
        import elf_bridges
        data=elf_bridges.build()
    if key=='fixtures':
        import elder_tree,elf_pool
        data['elder']=elder_tree.build()
        a.drain()
        elf_pool.build()
        a.drain()
    a.drain()
    a.close(data)
