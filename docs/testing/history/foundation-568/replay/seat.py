from stage import *
from math import hypot,sqrt,acos,degrees
data=json.loads((b/'limb1/0.json').read_bytes())
v=json.loads((b/'limb1/volumes.json').read_bytes())
def reconstruct(species,side,part):
 pair=[]
 for back in (False,True):
  pose,= [p for cfg,p,*_ in data if cfg['species']==species and cfg['back']==back and cfg['seated']==1 and not cfg['profile']]
  x,y=pose[side+'_'+part]
  pair.append([x+4.68,y+(-2.34 if back else 2.34)])
 (x,y),(X,Y)=pair
 along=(x+X)/78; lateral=(X-x)/78; h=19.5*lateral-(y+Y)*.5
 for sign,(u,w) in zip([1,-1],pair):
  assert hypot(u-39*(along-sign*lateral),w-(19.5*(sign*along+lateral)-h))<.00001
 return [.63-along,lateral,h]
# Right-angle camera normalization. 39*sqrt(2) horizontally, half that
# for the receding diagonal, elevation cos= sqrt(3)/2. Express 3D in
# vertical art units. This is a sensitivity test, not an approved rig.
scale=39*sqrt(1.5)
def clearance(a,b,s):
 # Both points on same sagittal slice inside apron lateral span.
 assert abs(a[1])<s['apron_half'] and a[1]==b[1]
 def gap(t):
  z=(a[0]+(b[0]-a[0])*t)*scale
  y=a[2]+(b[2]-a[2])*t
  return hypot(max(0,z-s['apron_half']*scale),max(0,s['apron_height'][0]-y,y-s['apron_height'][1]))
 lo=0;hi=1
 for _ in range(100):
  u=(2*lo+hi)/3;w=(lo+2*hi)/3
  if gap(u)<gap(w):hi=w
  else:lo=u
 return min(gap(0),gap(1),gap(lo))
results=[]
for s in v['dining']:
 for species in range(3):
  for side in ['near','far']:
   hip,ankle,shoe=[reconstruct(species,side,k) for k in ['hip','foot','shoe']]
   assert all(abs(p[2]-18)<.00001 for p in [hip,ankle,shoe])
   assert abs(hip[0]-s['hip_center_from_table'])<1e-6 and abs(ankle[0]-s['foot_same_plane_from_table'])<1e-6
   reach=(hip[0]-ankle[0])*scale
   for p in [hip,ankle,shoe]:p[2]=18;p[1]=hip[1]
   along=(25-4.5**2+reach**2)/(2*reach)
   up=sqrt(25-along**2)
   knee=[hip[0]-along/scale,hip[1],hip[2]+up]
   flex=degrees(acos((reach**2-25-4.5**2)/45))
   deviation=hypot(39*(knee[0]-hip[0]),19.5*(knee[0]-hip[0])-up)
   # Shortest distance to the current projected straight leg in either view.
   normal=up/hypot(1,.5)
   results.append(dict(turn=s['turn'],species=species,side=side,hip=hip,ankle=ankle,shoe=shoe,straight_clearance=clearance(hip,ankle,s),knee_trial=knee,flexion=flex,trial_clearance=min(clearance(hip,knee,s),clearance(knee,ankle,s)),projected_deviation=normal,seat_margin=s['seat_half']-(.63-hip[0])))
(q/'seating.json').write_text(json.dumps(dict(note="Symmetric paired views, straight leg. Knee is an unapproved sensitivity bound. Clearances are centerline distances to the apron, before thickness.",rows=results),indent=2))
print(results[0])

