"""Check the rendered map against the surveyed street polygons and their markings."""
from drive_test import chunk, newroad, newwalk, parts, np, sh, root, features
from frontage import turn_centre, branch, section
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
assert len(paint)>140
tree=sh.STRtree(paint)
i,j=tree.query(paint,predicate='intersects')
assert not (i!=j).any(), [(paint[a].centroid,paint[b].centroid) for a,b in zip(i,j) if a<b]
for b in paint:
    assert newroad.contains(b) and newroad.boundary.distance(b)>.18,b.centroid
print('Paint pieces, min kerb margin',len(paint),min(newroad.boundary.distance(b) for b in paint))
assert newroad.contains(turn_centre.buffer(6.3))
assert newroad.intersection(section(branch,13.,4.)).length>5.6
walls=sh.union_all([q for _,q in features('房子')])
assert newroad.disjoint(walls) and newwalk.disjoint(walls)
paths=[g for p,g in parts if p['material']=='步道红砖' and g.distance(turn_centre)<10]
assert any(g.distance(newwalk)<.05 and g.length>24 for g in paths)
