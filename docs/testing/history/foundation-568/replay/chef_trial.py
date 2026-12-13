rel='scripts/rendering/illustrated_cafe.gd'
s=(source/rel).read_text()
s=s.replace('return "idle" if staff and role=="chef" and action in ["preparing_food","plating"] else action','return action')
s=s.replace('if action=="collecting_plate":\n\t\t\t\t\t\tvar rotation','''if action in ["preparing_food","plating"]:
						var rr=int(target_item.rot)
						var site=FurnitureArt.stove_handle_points(rr)[1] if action=="preparing_food" else FurnitureArt.KitchenGeometry.surface(Vector2(0,.27),34,rr)
						pose["gesture_site"]=(ground+site)*Vector2(face,1)
					if action=="collecting_plate":
						var rotation''')
s=s.replace('pose["drink_pickup"]=CafeModel.DRINK_PICKUP_PHASE','pose["drink_pickup"]=CafeModel.DRINK_PICKUP_PHASE;pose["trial_rot"]=int(target_item.rot)')
assert 'gesture_site' in s
write(proj/rel,s)
rel='scripts/rendering/directional_character_art.gd'
s=(source/rel).read_text()
s=s.replace(' var drink_far=false',' var drink_far=false\n var articulated={}')
p=s.index('  if drink_far:far_tip=')
s=s[:p]+'''  var rot=int(settings.trial_rot)
  var u=smoothstep(pickup_phase,1.0,t)
  var offset=Vector2(-4.5,-4.3)
  if rot==1:offset=Vector2(-4.45,-6).lerp(Vector2(-4.45,-4),u)
  if rot==2:offset=Vector2(-4.75,-7).lerp(Vector2(-4.45,-4),u)
  if rot==3:offset=Vector2(3.8,-2.2).lerp(Vector2(-4.5,-5),smoothstep(.46,1.0,u))
  var wrist=grip+Vector2(4,3)+offset
  var shoulder=far_shoulder if drink_far else near_shoulder
  var rest=far_tip if drink_far else near_tip
  articulated=trial_arm(shoulder,rest,wrist,reach_weight,drink_far)
  if drink_far:far_tip=articulated.hand
  else:near_tip=articulated.hand
  print("JOINT ",JSON.stringify([action,t,rot,shoulder,articulated.elbow,articulated.hand,grip+Vector2(4,3),wrist,overlay,hide,holding]))
 elif action=="carrying_drink" and payload=="drink" and staff:
  var bottom=carry+Vector2(4,3)
  var grasp=bottom+Vector2(-4.5,-4.5)
  drink_far=far_shoulder.distance_to(grasp)<near_shoulder.distance_to(grasp)
  var shoulder=far_shoulder if drink_far else near_shoulder
  if shoulder.distance_to(grasp)>10.25:
   grasp=bottom+Vector2(clampf(shoulder.x-bottom.x,-4.5,4.5),-5.5)
  articulated=trial_arm(shoulder,shoulder+Vector2.DOWN*10.5,grasp,1,drink_far)
  if drink_far:far_tip=articulated.hand
  else:near_tip=articulated.hand
  print("JOINT ",JSON.stringify([action,t,-2,shoulder,articulated.elbow,articulated.hand,bottom,grasp,overlay,hide,true]))
 elif settings.has("gesture_site"):
  var target_site=settings.gesture_site-origin
  var w=smoothstep(0,.4,t)*(1.0-smoothstep(.65,1,t)) if action=="plating" else smoothstep(0,.82,t)
  articulated=trial_arm(near_shoulder,near_shoulder+Vector2.DOWN*10.5,target_site,w,false)
  near_tip=articulated.hand
  print("JOINT ",JSON.stringify([action,t,-1,near_shoulder,articulated.elbow,near_tip,target_site,near_shoulder.distance_to(target_site)]))
'''+s[s.index(' var pickup_pose={}',p):]
s=s.replace('  else:paw(far_shoulder,far_tip,shadow,4.4)','''  elif drink_far:paint_trial(articulated,shadow,4.4,species,false)
  else:paw(far_shoulder,far_tip,shadow,4.4)''')
s=s.replace(':paw(near_shoulder,near_tip,fur,4.8)\n  var work_hand',''': 
   if not articulated.is_empty() and not drink_far:paint_trial(articulated,fur,4.8,species,false)
   else:paw(near_shoulder,near_tip,fur,4.8)
  var work_hand''')
s=s.replace('if overlay and drink_far:far_overlay_paw(far_shoulder,far_tip,shadow,4.4,species)','if overlay and drink_far:paint_trial(articulated,shadow,4.4,species,true)')
s+="""
func trial_arm(s:Vector2,r:Vector2,g:Vector2,w:float,far:bool):
 var axis=Vector2.from_angle(lerp_angle((r-s).angle(),(g-s).angle(),w))
 var angle=acos(clampf(s.distance_to(g)/10.5,0,1))*w
 var joint=s+axis.rotated(angle*(-1 if far else 1))*5.25
 return {"shoulder":s,"elbow":joint,"hand":joint+axis.rotated(angle*(1 if far else -1))*5.25}
func paint_trial(arm,color,width,species,clip):
 if clip:
  far_overlay_paw(arm.shoulder,arm.elbow,color,width,species)
  far_overlay_paw(arm.elbow,arm.hand,color,width,species)
 else:
  a._round_limb(origin+arm.shoulder,origin+arm.elbow,color,width)
  a._round_limb(origin+arm.elbow,origin+arm.hand,color,width)
"""
assert 'paint_trial(articulated,fur' in s
write(proj/rel,s)

s=s.replace(' origin+=legs.body',''' if action=="plating" and settings.has("gesture_site"):
  var review_shift=Vector2(3.4*smoothstep(0,.4,t)*(1.0-smoothstep(.65,1,t)),0)
  legs.body+=review_shift
  for leg_side in ["near","far"]:
   var foot:Vector2=legs[leg_side+"_foot"]-review_shift
   var hip:Vector2=legs[leg_side+"_hip"]
   hip.y=foot.y-sqrt(LEG_LENGTH*LEG_LENGTH-pow(foot.x-hip.x,2))
   legs[leg_side+"_foot"]=foot
   legs[leg_side+"_hip"]=hip
 origin+=legs.body''')
s=s.replace('10.5,target_site,w,false)','10.5,target_site.move_toward(near_shoulder,2.05),w,false)')
write(proj/rel,s)
