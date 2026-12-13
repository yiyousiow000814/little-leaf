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
s=s.replace("var carry_hand_offsets={}","var carry_hand_offsets={}\nvar review_glass={}")
s=s.replace("\t_presentation_item_rows=prior_items\n\nfunc _staff_docking", """		var held_bottom=target_hand+Vector2(4*mirror,3)
		if str(staff.get("art_action",""))=="carrying_drink":
			review_glass[key]=(review_glass.get(key,held_bottom) as Vector2).move_toward(held_bottom,delta*90)
			carry_hand_offsets[key]=review_glass[key]-Vector2(4*mirror,3)
		else:
			review_glass[key]=carry_hand_offsets[key]+Vector2(4*mirror,3)
	_presentation_item_rows=prior_items

func _staff_docking""")
assert 'review_glass[key]' in s and 'gesture_site' in s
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
  if rot==3:offset=Vector2(3.75,-.85).lerp(Vector2(-4.5,-4.5),smoothstep(.46,1.0,u))
  var wrist=grip+Vector2(4,3)+offset
  var shoulder=far_shoulder if drink_far else near_shoulder
  var rest=far_tip if drink_far else near_tip
  articulated=trial_arm(shoulder,rest,wrist,reach_weight,drink_far)
  if drink_far:far_tip=articulated.hand
  else:near_tip=articulated.hand
  print("JOINT ",JSON.stringify([action,t,rot,shoulder,articulated.elbow,articulated.hand,grip+Vector2(4,3),wrist,overlay,hide,holding]))
 elif action=="carrying_drink" and payload=="drink" and staff:
  var bottom=carry+Vector2(4,3)
  var grasp=bottom+Vector2(lerpf(4.5,-4.5,smoothstep(-4.0,8.0,bottom.x)),-4.5)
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
