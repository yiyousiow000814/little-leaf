from inside_views import pair,views,dst,json
views.clear()
(dst/'Butt').mkdir(exist_ok=True)
for k,x,v,sgn in [(12102,1.70,5.67,1),(12102,1.,.172,1),(12157,-2.20,6.35,-1)]:
 hinge=x-sgn*.547
 for i,(dx,dv) in enumerate([(-.155,.437),(.33,-.32),(.315,-.62),(-.2,.8)]):
  pair(k,(hinge+sgn*dx,v+dv,1.135),(hinge,v+.089,1.064),[18,23,16,13][i],(.0,.4,.68,1.))
for r in views:r.append(r[8])
(dst/'Butt/detail.json').write_text(json.dumps(views))
for name,start in [('inward',16),('rooms',0)]:
 src=json.loads((dst/(name+'.json')).read_bytes())
 (dst/'Butt'/(name+'.json')).write_text(json.dumps(src+[views[start],views[start+4]]))
