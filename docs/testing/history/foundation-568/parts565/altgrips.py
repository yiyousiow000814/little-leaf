import json,math
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.optimize import minimize
b=Path(__file__).resolve().parent
# Only a fully opaque interior rectangle of the shipped glass. Leave extra bilinear support.
meta=json.loads((b/'export4/parts.json').read_bytes())['parts']['cup-filled']
assert meta['pivot']==[77,198] and meta['scale']==18
assert np.array(Image.open(b/'export4/cup-filled.png'))[62:183,30:124,3].min()==255
result=[]
for t,name in enumerate(['roles','valid1','valid2','valid3']):
 rows=json.loads((b/'saveguard'/name/'pickup.json').read_bytes())
 assert len(rows)==84 and max(r['grip_error'] for r in rows)<.00006
 for v in [0,42]:
  trial=rows[v:v+42];r=trial[0]
  shoulder=np.array(r['shoulder'])
  start=np.array(r['grip'])
  end=np.array(trial[-1]['hand_grip'])
  assert all(q['shoulder']==r['shoulder'] and q['grip']==r['grip'] for q in trial)
  for q in trial:
   u=max(0,(q['phase']-.65)/.35)
   if q['contact']:
    assert math.dist(q['hand_grip'],start+(end-start)*u*u*(3-2*u))<.0001
  def endpoint(a):return shoulder+10.5*np.stack([np.cos(a),np.sin(a)],axis=-1)
  u=np.linspace(0,1,33)
  grip=start+(end-start)*u[:,None]
  bottom=grip+[4,3]
  def miss(a):
   p=endpoint(a)-bottom
   return p-np.clip(p,[-2.45,-7.4],[2.45,-1])
  rad=2.2 if r['far'] else 2.4
  # A feasible angle path, not a joint-limit prescription. Minimize displacement
  # from original nominal grip plus travel. Keep the exact existing cup curve.
  base=np.unwrap(np.arctan2(*(grip-shoulder).T[::-1]))
  initial=np.linspace(*np.radians([[-20,30],[70,76],[20,105],[-100,30]][t]),33)
  goal=grip.copy()
  if t==1:goal[:,0]=bottom[:,0]+2.45
  def objective(a):return np.sum((endpoint(a)-goal)**2)+100*np.sum(np.diff(a)**2)+4000*np.sum(np.diff(a,n=2)**2)
  def limits(a):return (rad-.49)**2-np.sum(miss(a)**2,axis=1)
  sol=minimize(objective,initial,method='SLSQP',constraints={'type':'ineq','fun':limits},options={'maxiter':500,'ftol':1e-7})
  angles=sol.x
  # For linear angle interpolation, the vector second derivative has norm
  # L*delta_angle^2. The surface translates linearly in u. The interpolation
  # error is bounded by one eighth of this norm. Distance to a convex set is convex.
  err=np.linalg.norm(miss(angles),axis=1)
  worst=max(np.maximum(err[:-1],err[1:])+10.5*np.diff(angles)**2/8)
  margin=rad-worst-.0001
  # Also evaluate the same bound for the uncorrected rigid endpoint on each sampled step.
  print(t,v,r['target_length'],max(z['tip_length'] for z in trial),sol.success,margin,np.degrees(angles[[0,-1]]))
  assert sol.success and margin>0
  result.append(dict(turn=t,first=r['tick'],shoulder=shoulder.tolist(),far=r['far'],back=r['back'],mirror=r['mirror'],start=start.tolist(),end=end.tolist(),angle_radians=angles.tolist(),margin=float(margin),model_target=r['target_length'],max_solver_tip_length=max(q['tip_length'] for q in trial),min_solver_tip_length=min(q['tip_length'] for q in trial)))
(b/'limb1/candidate.json').write_text(json.dumps(dict(scope='Offline projected feasibility only. No approved angular limits, physical depth, full entry, hand switch or foreground. Do not install.',axis='Local x right y down, unmirrored. Radius 10.5. Linear angle interpolation over 32 equal intervals of u=smoothstep(.65,1,phase). Cup bottom lerp(start,end,u)+(4,3).',trials=result),indent=2))
