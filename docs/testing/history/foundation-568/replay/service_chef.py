exec((q/'chef_trial.py').read_text())
rel='scripts/rendering/illustrated_cafe.gd'
f=proj/rel
s=f.read_text()
s=s.replace('pose["gesture_site"]=(ground+site)*Vector2(face,1)','''pose["gesture_site"]=(ground+site)*Vector2(face,1)
						pose["plate_site"]=(ground+_stove_plate_point(rr))*Vector2(face,1)''')
s=s.replace('func _stove_vessel_motion(item_id:int)->Dictionary:', '''func _review_job(item_id:int,action:String)->bool:
	if not is_instance_valid(game) or game.editing or item_id<=0:return false
	for staff in game.staff_states:
		if staff.job_kind!="cook" or int(staff.station_id)!=item_id or str(staff.get("art_action",""))!=action:continue
		var rec=game.service_guests.get(int(staff.job_guest_id),{})
		if rec.get("token",-1)==staff.job_token and rec.get("plate_owner","")=="kitchen":return true
	return false

func _stove_vessel_motion(item_id:int)->Dictionary:
	if _review_job(item_id,"preparing_food"):
		return {"pot":Vector2.ZERO,"lid":Vector2.ZERO,"visible":true}''')
s=s.replace('if _has_stove_output(item_id):_covered_plate(_stove_plate_point(rotation))','''if _has_stove_output(item_id):_covered_plate(_stove_plate_point(rotation))
		elif _review_job(item_id,"plating"):_plate(_stove_plate_point(rotation),1.0,false)''')
assert 'func _review_job' in s
write(f,s)
p=proj/'scripts/rendering/directional_character_art.gd'
s=p.read_text()
s=s.replace('  articulated=trial_arm(near_shoulder,near_shoulder+Vector2.DOWN*10.5,target_site.move_toward(near_shoulder,2.05),w,false)','''  var wrist=target_site.move_toward(near_shoulder,2.05)
  if action=="plating" and payload=="plate":
   var lift=smoothstep(.65,1,t)
   var dock:Vector2=settings.plate_site-origin
   var travel:Vector2=carry+Vector2(4,-2)
   var plate=dock.lerp(travel,lift)
   var edge:Vector2=settings.gesture_site-settings.plate_site
   var rest=carry_anchor(back)
   var final_grip=near_shoulder+(rest-near_shoulder).normalized()*10.5
   var shifted:Vector2=settings.gesture_site-Vector2(3.4,0)
   var contact_offset=shifted.move_toward(near_shoulder,2.05)-shifted
   wrist=plate+(edge+contact_offset).lerp(final_grip-travel,lift)
   carry=plate-Vector2(4,-2)
   target_site=plate+edge.lerp(final_grip-travel,lift)
   w=1
   print("LIFT ",JSON.stringify([t,plate,wrist,target_site,origin]))
  articulated=trial_arm(near_shoulder,near_shoulder+Vector2.DOWN*10.5,wrist,w,false)''')
assert 'print("LIFT ' in s
write(p,s)
