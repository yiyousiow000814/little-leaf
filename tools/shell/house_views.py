"""Matched shots for household fit-out and the six a5cb0c6c driveways."""
from drive_test import *
from collections import Counter
out=rev/'Streets/Audit'
out.mkdir(exist_ok=True,parents=True)
views=[];index=[];lots=list(features('房子'))
def view(a,b,fov):
 views.append([1,a,b,a,b,fov])
sites=json.loads((root/'shops.json').read_bytes())['sites']
assert set(sites)=={'Shop12108','Shop2488','Shop2324'}
homes={str(x['id']):x for x in m['homes'] if x['theme']=='home'}
assert len(homes)==65
with (root/'island.bin').open('rb') as f:
 for i in range(3):chunk(f)
 for k,n in m['groups']:
  pos=chunk(f);chunk(f);chunk(f)
  if k[0]!='I' or k[1:] not in homes:continue
  h=homes[k[1:]];x,y=h['door'];dx,dy=h['vector'];z=h['base']
  pts=np.frombuffer(pos,'<f4').reshape(-1,3)
  def pt(u,d,t):return [x+d*dx+u*dy,z+t,y+d*dy-u*dx]
  def plane(t):
   tri=pts.reshape(-1,3,3)
   valid=tri[(abs(tri[:,:,1]-z-t)<.00001).all(axis=1)][:,:,[0,2]]
   return np.unique(valid[sh.area(sh.polygons(valid))>.1].reshape(-1,2),axis=0)
  index.append([h['id'],len(views),len(plane(.842)),len(plane(2.24)),len(plane(.63))])
  view(pt(.14,4.22,2.3),pt(0,-.06,1.5),64)
  view(pt(0,-.45,1.84),pt(0,-3.9,.95),78)
  for t in [.842,2.24]:
   q=plane(t)
   if not len(q):continue
   a,b=q.min(0)*.5+q.max(0)*.5
   c=h['source']['parts'][0]
   e=q[0];axis=min(q[1:]-e,key=np.linalg.norm);axis=axis/np.linalg.norm(axis)
   for sg in [1,-1]:
    front=sg*axis
    if any(gg.contains(Point([a,b]+front*1.52)) for pp,gg in lots if pp['id']==h['id']):break
   v=front*1.64+np.array([front[1],-front[0]])*.2
   view([a+v[0],z+(1.77 if t<1 else 1.54),b+v[1]],[float(a),z+(.964 if t<1 else 1.21),float(b)],47 if t<1 else 76)
assert all(r[2]==4 and r[3] in [0,4] for r in index)
index.sort()
print(len(index),Counter((bool(t),bool(c),bool(b)) for k,j,t,c,b in index))
print([r[:2] for r in index if r[3]])
print('bays',len(views))
for i,x,y,a,end,edge,h in profiles:
 p=Point(x,y)
 assert drive[i].contains(p)
 view([x+3.7*math.cos(a),h+8.5,y+3.7*math.sin(a)],[x+1.1*math.cos(a),h,y+1.1*math.sin(a)],58)
(out/'index.json').write_text(json.dumps(index))
(out/'cameras.json').write_text(json.dumps(views,default=float))
