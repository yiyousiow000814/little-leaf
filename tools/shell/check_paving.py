"""Check the rendered map against the surveyed street polygons and their markings."""
from drive_test import chunk, newroad, newwalk, parts, np, sh, root, features, m
from frontage import turn_centre, routes, section, planter
from markings import marks

with (root/'streets.bin').open('rb') as f:
    raster=np.frombuffer(chunk(f),'uint8').reshape(2688,4080,4)
for j,g in enumerate([newroad,newwalk,parts[0][1]]):
    q=g.buffer(-.24)
    sh.prepare(q)
    z,x=np.mgrid[0:2688:3,0:4080:3]
    inside=sh.contains_xy(q,5680+(x+.5)/12,15780+(z+.5)/12)
    bad=inside&(raster[::3,::3,j]<128)
    print(j,int(inside.sum()),int(bad.sum()))
    assert not bad.any(), (j,'missing paving')
paint=[b for _,bars in marks() for b in bars]
# Two former quay dashes conflicted with opposite-lane departures.
assert len(paint)==147
from drive_test import veh, zc
from shapely.affinity import rotate,translate
from collections import Counter
fixtures=Counter()
clearances=[]
for kind,x,z,h,yaw in m['positions']:
    if kind not in ('tactile','grate'):continue
    fixtures[kind]+=1
    a,b=(1.04,.29) if kind=='tactile' else (.42,.197)
    foot=translate(rotate(sh.box(-a,-b,a,b),yaw,(0,0),use_radians=True),x,z)
    if kind=='tactile':
        assert newwalk.covers(foot) and zc.covers(foot),(x,z)
    else:
        gap=newroad.boundary.distance(foot)
        assert newroad.covers(foot) and .019<gap<.06 and foot.distance(veh.union(zc))>.52,(x,z,gap)
        clearances.append(gap)
assert fixtures=={'tactile':14,'grate':8}
assert len([g for g,n in m['groups'] if g.startswith('Verge_') and n>0])==22
print('Fixtures',fixtures,'grate offsets',min(clearances),max(clearances))
tree=sh.STRtree(paint)
i,j=tree.query(paint,predicate='intersects')
assert not (i!=j).any(), [(paint[a].centroid,paint[b].centroid) for a,b in zip(i,j) if a<b]
for b in paint:
    assert newroad.contains(b) and newroad.boundary.distance(b)>.18,b.centroid
print('Paint pieces, min kerb margin',len(paint),min(newroad.boundary.distance(b) for b in paint))
assert newroad.contains(turn_centre.buffer(6.3))
assert newroad.intersection(section(sh.reverse(dict(routes(features))[11]),13.,4.)).length>5.6
walls=sh.union_all([q for _,q in features('房子')])
assert newroad.disjoint(walls) and newwalk.disjoint(walls)
paths=[g for p,g in parts if p['material']=='步道红砖' and g.distance(turn_centre)<10]
assert any(g.distance(newwalk)<.05 and g.length>24 for g in paths)
assert planter.distance(newwalk.union(newroad))>2.05

# Require continuous walking strips round both junctions with the fences
# and posts included. The inner and outer edges must not pinch into islands.
blocks=sh.union_all([g.buffer(.08) for p,g in features('线状物') if p['kind']=='fence']+
    [sh.Point(x,z).buffer(.12) for k,x,z,*_ in m['positions'] if k in ('lamp','lantern','yield','psign')])
from frontage import grocery_landing
storefront=grocery_landing()
front_walk=newwalk.union(storefront.difference(newroad)).difference(blocks)
# The old apron could be disconnected from the walk by a sliver of turf.
clear=translate(rotate(sh.box(-4.65,1.31,4.65,3.31),2.73530902493,(0,0),use_radians=True),5869.51,15894.96)
assert front_walk.covers(clear),clear.difference(front_walk).area
strip=front_walk.buffer(-.5)
for x,y,parts_required in [(5716,15910,3),(5847,15896,5)]:
    bounds=sh.box(x-23,y-15,x+23,y+15)
    strips=[q for q in sh.get_parts(strip.intersection(bounds)) if q.area>1.2]
    print('Continuous one metre footways',x,len(strips))
    assert len(strips)==parts_required
    for q in strips:
        ends=sh.get_parts(q.intersection(bounds.boundary))
        assert sum(s.length>.06 for s in ends)>=2
