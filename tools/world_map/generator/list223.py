# the last hedges and walls that stand on a pavement or a path are cut there
import shapely
_G=[u.buffer(-.3) for u in S['w']+S['f']]+[b['g'].buffer(-.2) for b in BL if b['k'] not in('canopy','deck','pdeck')];_T=STRtree(_G);n=0;ex=[]
for l in LN:
    if l['k'] not in('fence','lowwall','whitewall','mudwall','stonewall','hedge','adobewall','wall'): continue
    J=[_G[int(j)] for j in _T.query(l['l'],predicate='intersects')]
    if not J: continue
    C=unary_union(J)
    if l['l'].intersection(C).length<.6: continue
    z=[u for u in getattr(l['l'].difference(C.buffer(.35)),'geoms',[l['l'].difference(C.buffer(.35))]) if u.geom_type=='LineString' and u.length>.6];n+=1
    l['l']=z[0] if z else LineString([(1,1),(2,1)]);ex+=[dict(l,l=u) for u in z[1:]]
LN.extend(ex);print('cut',n,len(ex))
