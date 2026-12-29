"""Cut the authored living spaces and footways out of the coarse V14 limbs."""
import manifold3d as md
import numpy as np
import shapely as sh


from bough_mesh import source


def prism(loop, height):
    section=md.CrossSection(np.asarray(loop))
    if section.area()==0:
        section=md.CrossSection(np.asarray(loop)[::-1].copy())
    assert section.area()>0
    return section.extrude(height)


def hollows(origin):
    for group in ['住家','公共屋子','店']:
        for h in source('屋子/房子/'+group+'.json'):
            loc=h['位置']
            u,v=loc['往右'],loc['往屋里']
            point=np.r_[loc['门面正中'],loc['一楼地板海拔']]-origin
            basis=np.array([[*u,0],[*v,0],[0,0,1]]).T
            def place(obj):
                return obj.transform(np.column_stack((basis,point)))
            # Follow the floor outline, not a bounding rectangle. Leave timber
            # below for the bearing legs and a small lip below each platform.
            depth=.19 if h['木洞'] else .36
            wall=sh.Polygon(h['外边']).buffer(.055,quad_segs=2)
            if h['凹处']=='枝背上':
                plaza=sh.Polygon(h['外观']['门前']['边']).buffer(.2)
                legs=[sh.LineString([r['上'][:2],r['下'][:2]]).buffer(.25) for r in h['外观']['托']['腿']]
                wall=sh.union_all([wall,plaza]+legs)
            top=max(layer['底']+layer['层高'] for layer in h['里面'])
            yield place(prism(wall.exterior.coords[:-1],top+depth+.14).translate([0,0,-depth]))
            if h['木洞']:
                portal=h['外观']['洞口']
                # The actual coarse trunk can extend several metres past the
                # designed mouth. Continue its clear profile out through the bark.
                platform=sh.Polygon(h['外观']['门前']['边']).buffer(.1,quad_segs=2)
                yield place(prism(platform.exterior.coords[:-1],2.83).translate([0,0,-.13]))
                arch=prism(portal['轮廓'],22.).rotate([90,0,0]).translate([0,.035,-.096])
                yield place(arch)
            else:
                yield place(md.Manifold.cube([h['宽']+.15,3.1,3.8]).translate([-h['宽']/2-.075,-3,-.18]))


def prepare(data,origin,sweep):
    voids=list(hollows(origin))
    walks=[]
    from bough_paths import local_paths
    for path in local_paths(data):
        line=np.array(path['中线'])[:,1:]
        if len(line)<2: continue
        # Split long bends so subtraction is local even where a path wraps
        # round a branch. Always take both endpoints of the shared seam.
        half=.5*path['宽']+.1
        ring=np.array([[half,-.41],[half,2.36],[.75*half,2.8],[-.75*half,2.8],[-half,2.36],[-half,-.41]])
        for start in range(0,len(line)-1,48):
            pts=line[start:start+49]
            pts=pts[np.r_[True,np.linalg.norm(np.diff(pts[:,:2],axis=0),axis=1)>.001]]
            if len(pts)<2:continue
            delta=pts[[1,-2]]-pts[[0,-1]]
            pts[[0,-1]]-=delta/np.maximum(np.linalg.norm(delta,axis=1,keepdims=True),.01)*.38
            # A swept profile folds over itself on a hairpin and can
            # leave sheets of bark across the way. Cut short convex spans
            # there instead. Shared ends overlap without closing the bend.
            d=np.diff(pts[:,:2],axis=0)
            tangent=d/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1.e-8)
            tight=np.linalg.norm(np.diff(tangent,axis=0),axis=1)*half > np.minimum(
                np.linalg.norm(d[1:],axis=1),np.linalg.norm(d[:-1],axis=1))*.55
            if not np.any(tight):
                walks.append(sweep(pts,ring,True))
                continue
            theta=np.arange(8)*np.pi/4
            rim=half*np.stack([np.cos(theta),np.sin(theta)],axis=1)
            cap=np.concatenate([np.column_stack([rim*scale,np.full(8,z)])
                                for scale,z in [(1.,-.41),(1.,2.36),(.75,2.8)]])
            for j in range(0,len(pts)-1,5):
                section=pts[j:j+6]-origin
                cross=section[:,None,:]+cap
                walks.append(md.Manifold.hull_points(cross.reshape(-1,3)))
    cuts=voids+walks
    lo,hi=np.array([obj.bounding_box() for obj in cuts]).reshape(-1,2,3).transpose(1,0,2)
    def cut(obj):
        a,b=np.array(obj.bounding_box()).reshape(2,3)
        matches=np.flatnonzero(np.all((hi>a)&(lo<b),axis=1))
        if not len(matches):return obj
        result=md.Manifold.batch_boolean([obj]+[cuts[i] for i in matches],md.OpType.Subtract)
        if result.status()!=md.Error.NoError:
            raise ValueError(result.status())
        return result
    return cut
