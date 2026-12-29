"""#740 model and floor data for the second group of 21 villages."""
import json
from pathlib import Path
import sys

PLACES=dict(zip(
    '落羽村 桥头村 东岔口 湖尾村 渡口村 南麦村 盐湾 石滩 茶坡 青榄村 海门村 西湾村 长滩村 盐田村 鹭湾村 半山驿 南灯村 风草村 风沙驿 苔径口 椰影岛'.split(),
    'luoyu qiaotou dongcha huwei dukou nanmai brine shingle tea olive seagate westbay strand pans heron ridge lantern windgrass sandpost moss coconut'.split()))


def models(d):
    d=Path(d)
    ref=d.parent/'共用'/'二十一个村的房子'
    sys.path.insert(0,str(ref/'参考程序'))
    import 造型 as gen
    assert Path(gen.__file__).parent==ref/'参考程序', 'Run each village in a fresh process'
    def load(folder):
        return json.loads((folder/(d.name+'.json')).read_bytes())
    faces={q['编号']:q for q in load(d/'房子')}
    rooms={q['编号']:q for q in load(d/'里面')}
    spec=load(ref/'造型输入')
    materials=json.loads((ref/'材料.json').read_bytes())[d.name]
    owners={p['id'] for p in spec['房子'] if p['main']}
    assert owners=={k for k,v in faces.items() if '另外给' not in v}
    assert rooms.keys()<=owners
    for k in gen.build(spec):
        yield k,faces[k],gen.wk.M,materials,rooms.get(k)




def trim_gable(model,info,frame):
    # Chimney stacks, wing cladding and patches of turf extend down through
    # the main A-frame in the exterior survey. Trim to the inner roof plane.
    roof=info['外观']['屋顶'][0]
    section=roof.get('截面',[])
    if len(section)!=3:
        return
    pitch=(section[1][1]-section[0][1])/-section[0][0]
    crest=section[1][1]
    along=roof['屋脊']=='前后'
    def clearance(p):
        s=p[0] if along else p[1]+info['深']/2
        return p[2]-crest+pitch*abs(s)-.045
    def clipped(face,clearance=clearance):
        if min(p[2] for p in face)<.001:
            return face
        out=[]
        a=face[-1]
        prev=clearance(a)
        for b in face:
            cur=clearance(b)
            if (prev>0)!=(cur>0):
                t=prev/(prev-cur)
                out.append(tuple(x+t*(y-x) for x,y in zip(a,b)))
            if cur>0:
                out.append(b)
            a,prev=b,cur
        return out
    for mat in ('ro0','ro1','ro2','st0'):
        if mat in model:
            model[mat]=[q for p in model[mat] if len(q:=clipped(p))>=3]
    # The second gable intersects the main roof over the passage.
    from villages14_inside import cut
    for wing in info['旁边的块']:
        for slope in wing['屋顶']:
            cross=slope.get('截面',[])
            if len(cross)!=3 or slope['屋脊']!='前后':
                continue
            x,y,X,Y=wing['范围']
            rate=(cross[1][1]-cross[0][1])/-cross[0][0]
            mid=(x+X)*.5
            # Cover the exposed moss edge where the opening truncates the slope.
            joint=(crest+slope['厚']-2.24)/pitch
            side=joint if mid>0 else -joint
            if along and x<side<X and Y-y>.84:
                frame.b(side,-(Y+y)/2,2.305,.26,Y-y-.60,.175,'815135')
            def over(p):
                return p[2]-cross[1][1]+rate*abs(p[0]-mid)-.045
            for mat in ('ro0','ro1','ro2'):
                if mat not in model:continue
                kept=[]
                for poly in model[mat]:
                    for axis,sign,limit in ((1,-1,-Y),(1,1,-y),(0,-1,x),(0,1,X)):
                        if len(poly)<3:break
                        outside,poly=cut(poly,axis,sign,limit)
                        if len(outside)>=3:kept.append(outside)
                    if len(poly)>=3:
                        poly=clipped(poly,over)
                        if len(poly)>=3:kept.append(poly)
                model[mat]=kept


def houses(r):
    """Send each house with its original movable origin, preserving unassigned sites."""
    from collections import defaultdict
    from math import atan2,dist
    import numpy as np
    import reg_homes,reg_trades
    from villages14 import slot
    from villages14_inside import interior
    d=r.D
    survey=list(r.geo('房子'))
    features={p['id']:p for p,g in survey}
    objects=list(r.geo('小物件'))
    reg_homes.configure(d,r.topo,survey,objects)
    reg_trades.configure(d,r.topo,survey,objects)
    stream=r.Archive(r.out,'houses')
    anchors={}
    for key,info,m,materials,rooms in models(d):
        face=info['位置']
        x,y=face['门面正中']
        u,v=face['往右']
        inward=face['往屋里']
        angle=atan2(v,u)
        assert dist([v,-u],inward)<.001
        z=getattr(r.topo,'snow_floors',{}).get(key,face['一楼地板海拔'])
        frame=r.mesh.Frame(x,y,z,angle,'Timber')
        if d.name=='苔径口' and info['外观']['屋顶']:
            trim_gable(m,info,frame)
        interior(m,frame,info,rooms,d.name)
        if d.name=='西湾村' and z>face['一楼地板海拔']+.5:
            # Continue footings to the natural slope below raised road tables.
            w,depth=info['宽'],info['深']
            for side in (-1,1):
                for j in range(1,int(depth)+1):
                    t=min(depth-.18,j-.5)
                    a=side*(w*.5-.21)
                    ground=r.topo.z(x+a*u+t*face['往屋里'][0],y+a*v+t*face['往屋里'][1])
                    if z-ground>2.75:
                        frame.b(a,-t,(ground-z-2.2)/2,.30,1.02,z-ground-1.8,'776355')
        stream.drain(key)
        axes=np.array([[u,0,v],[-inward[0],0,-inward[1]],[0,1,0]])
        assert np.allclose(axes@axes.T,np.eye(3),atol=.001)
        batch=defaultdict(list)
        for name,faces in m.items():
            points=np.array([(f[0],f[j],f[j+1]) for f in faces for j in range(1,len(f)-1)])
            if not points.size:
                continue
            vertices=points@axes+[x,z,y]
            rgb=list(bytes.fromhex(materials[name]['颜色'][1:]))
            batch[slot(name,materials)].append((vertices,np.broadcast_to(rgb,(len(vertices),3))))
        for material,parts in batch.items():
            vertices,colours=(np.concatenate(arr) for arr in zip(*parts))
            normal=np.cross(vertices[:,2]-vertices[:,0],vertices[:,1]-vertices[:,0])
            ok=np.linalg.norm(normal,axis=1)>1.e-9
            if ok.any():
                stream.send(material,vertices[ok],colours[ok],owner=key)
        assert batch
        anchors[str(key)]=[x,z,y,0,0,angle,info['种类'],features[key].get('door')]
    retained=[]
    levels={k:v for k,*v in r.read('房子高度.json')['房子']}
    for key,z in getattr(r.topo,'snow_floors',{}).items():levels[key][0]=z
    for p,g in sorted(survey,key=lambda row:row[0]['id']):
        key=p['id']
        if str(key) in anchors or p['kind']=='footbridge':
            continue
        reg_homes.build(p,g,levels,r.topo.z)
        reg_trades.build(p,g,levels,r.topo.z)
        stream.drain(key)
        z=reg_homes.platforms.get(key)
        if z is None:
            z=levels[key][0]
        anchors[str(key)]=[g.centroid.x,z,g.centroid.y,0,0,p['parts'][0]['angle'],p['kind'],p.get('door')]
        retained.append(key)
    market=reg_trades.street(d,r.topo)
    stream.drain()
    stream.close(dict(anchors=anchors,count=len(anchors),retained=retained,market=market,
                      shutters=reg_homes.shutters,changes=reg_homes.changes,
                      chimes=reg_homes.chimes,benches=reg_homes.benches,chimneys=reg_homes.chimneys))
    scene=r.out.parent/(r.slug+'.tscn')
    scene.write_bytes(scene.read_bytes().replace(b'/district.gd',b'/villages14.gd'))


def packets(base,slugs):
    """Bake room packets and furniture, leaving the global material index to the atlas bake."""
    import zlib
    import interior_bake as ib
    from furnish import TARGET,items,save
    inventory={}
    missing=set()
    catalog=json.loads((TARGET/'catalog.json').read_bytes())
    for slug in slugs:
        ib.build(base,slug)
        index={}
        refs=set()
        with (TARGET/(slug+'.bin')).open('wb') as out:
            for h in ib.designs(base,slug):
                key=str(h['编号'])
                if slug=='wheat':
                    # The round mill has no rectilinear window sill for curtain rods.
                    h['外观']['窗']=[w for w in h['外观']['窗'] if '中' in w]
                data=items(h)
                assert key not in index
                refs.update(o[0] for o in data[0])
                raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
                packed=zlib.compress(raw)
                index[key]=[out.tell(),len(packed),len(raw)]
                out.write(packed)
        save(slug+'.json',index)
        missing.update(refs-catalog.keys())
        inventory[slug]=sorted({face for key in refs if key in catalog for face in catalog[key][6]})
    (base.parent/'village_regions.json').write_text(json.dumps(inventory),'utf8')
    (base.parent/'village_missing.json').write_text(json.dumps(sorted(missing)),'utf8')
    print(len(missing),'furnishing models awaiting atlas export')


if __name__=='__main__':
    if sys.argv[1]=='--rooms':
        from villages14 import PLACES as LAST
        packets(Path(sys.argv[2]),sys.argv[3:] or ['wheat',*PLACES.values(),*LAST.values()])
    else:
        import regions as r
        r.D=Path(sys.argv[1])
        r.slug=r.PLACES[r.D.name]
        r.out=r.shared.ROOT/'game'/'town'/r.slug
        r.homes=lambda:houses(r)
        r.bake(['houses'])
