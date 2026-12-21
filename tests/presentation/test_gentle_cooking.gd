extends SceneTree
const Pose=preload("res://scripts/rendering/cooking_tool_pose.gd")
const Art=preload("res://scripts/rendering/illustrated_cafe.gd")
const Furniture=preload("res://scripts/rendering/illustrated_furniture.gd")
const Stove=preload("res://scripts/rendering/asset_stove.gd")
class StoveProbe extends Stove:
 var ids=[]
 var points=[]
 var lids=[]
 func _paint(_artist,cell,p:Vector2)->void:
  ids.append(Stove.library.cells.find_key(cell))
  if ids.back().ends_with("-lid"):lids.append(p.y)
  if cell.anchors.has("reach"):points.append(p+cell.anchors.reach)
class PalmProbe:
 var patches=[]
 func art_draw_texture_rect_region(_texture,rect,_source):patches.append(rect)
class GeneratedMain extends "res://scripts/main.gd":
 func _load_startup():
  save_writes_suppressed=true;fresh_start=false;MinimalStart.apply(model)
  model.tutorial_state={"format":1,"status":"completed","step":7,"baseline_served":0}
 var save_requests=0
 func _save():save_requests+=1;return false
var checks=0
var failures=[]
func check(ok,label):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func check_wrist_release(stage):
 var cast=preload("res://scripts/rendering/live_cast.gd").new(false)
 # Test the actual arm solve as well as the Blender target. Near full
 # extension, the reach clamp can reverse the wrist even on a smooth path.
 var last_z=INF
 for tick in range(43*60,44*60+21):
  var elapsed=tick/60.0
  var joints=cast._sample("idle0",0)[1]
  cast.CastMotion.tend_pot(joints,"cooking",0,{"cooking_elapsed":elapsed},0.0)
  var palm=joints.Root*joints.Body*joints["Upper.R"]*joints["Fore.R"]*joints["Paw.R"]
  check(palm.origin.z<=last_z+.0001,"Solved wrist moves back continuously at %.3fs"%elapsed)
  last_z=palm.origin.z
 # Sample the actual head in character space through release, the lid
 # settling and the landing. The hand can relax without lifting the gaze.
 var pitch=0.0
 for tick in range(43*60,45*60+1):
  var joints=cast._sample("idle0",0)[1]
  cast.CastMotion.tend_pot(joints,"cooking",0,{"cooking_elapsed":tick/60.0},0.0)
  var view=(joints.Root*joints.Body*joints.Head).basis.z.y
  if tick==43*60:pitch=view
  check(absf(view-pitch)<.002,"Steady downward gaze during wrist release")
  check(Pose.advance("cooking",1.0)==1.0,"No retreat on recipe timeout")
 for tick in range(61):
  var joints=cast._sample("idle0",0)[1]
  cast.CastMotion.tend_pot(joints,"leaving_stove",tick/60.0,{},0.0)
  var view=(joints.Root*joints.Body*joints.Head).basis.z.y
  check(absf(view-pitch)<.0005 if tick==0 else view>=pitch-.0001,"Look up smoothly during retreat")
  pitch=view
 var rig=cast.acquire(stage,1,"chef")
 var probe=PalmProbe.new()
 rig.last_seen=Engine.get_frames_drawn()
 var wrist=rig.skeleton.get_bone_global_pose(rig.skeleton.find_bone("Paw.R")).origin
 var pixel=rig.view.get_camera_3d().unproject_position(rig.actor.global_transform*wrist)
 var hand=pixel*(cast.Rig.FRAME/rig.view.size.x)-cast.Rig.PIVOT
 var grip=Stove.grip_offset(1)
 for shift in [0,6,16]:
  cast.stove_hands[1]=[rig,grip-hand+Vector2(shift,0),"cooking"]
  probe.patches.clear()
  cast.grip(probe,1,Vector2.ZERO,"cooking",grip)
  if shift==16:
   check(probe.patches.is_empty(),"released wrist already uses the actor alone before the terminal clip")
  else:
   check(probe.patches.size()==1 and is_equal_approx(probe.patches[0].size.x,12.0-shift),"palm overlay follows handle overlap")
 rig.view.free()

func check_stove_frames(art,chef):
 check(art.furniture_art is Stove,"live stove pack loaded")
 if not art.furniture_art is Stove:return
 var saved=chef.job_elapsed
 var reader=StoveProbe.new()
 # Check the middle of the release, in plate coordinates. A pair of
 # side jets alone would leave the far and near samples empty.
 var frame=Stove.RIM_FRAMES>>1
 for prefix in ["pearl-","lip-"]:
  var mist=Stove.library.cells[prefix+str(frame)]
  var image=mist.texture.diffuse_texture.get_image()
  var far=prefix=="pearl-"
  var targets=[Vector2(0,-16)] if far else [Vector2(-21,-1),Vector2(21,-1),Vector2(0,8)]
  var scale=Vector2(image.get_size())/mist.bounds.size
  for target in targets:
   var area=Rect2i((target-Vector2(3,3)-mist.bounds.position)*scale,Vector2(6,6)*scale)
   check(image.get_region(area).get_used_rect().has_area(),"vapor reaches the rim at %s"%target)
  if not far:
   var center=Rect2i((Vector2(-4,-10)-mist.bounds.position)*scale,Vector2(8,8)*scale)
   check(not image.get_region(center).get_used_rect().has_area(),"near steam leaves the cloche face clear")
 for turn in 4:
  var key="t%d-"%turn
  var pan=Stove.library.cells[key+"pan"]
  check(absf(pan.bounds.size.x-32.875*1.1)<.01,"pan has ten percent more diameter")
  var grip=Stove.library.cells[key+"handle"]
  check(grip.bounds.has_point(grip.anchors.reach),"hand target inside the rotated grip")
  if turn==0:check(grip.anchors.reach.x>0 and grip.anchors.reach.y>-25,"front handle points down and right")
  for sample in [[0.0,"lid"],[.1,"ports-02"],[5.8,"vent-03"],[2675.0/60.0,"ports-11"],[44.6,"heat-00"],[2699.0/60.0,"heat-23"]]:
   chef.job_elapsed=sample[0]
   reader.ids.clear();reader.points.clear()
   reader.draw_item(art,"stove",Vector2.ZERO,turn,chef.station_id)
   check(key+sample[1] in reader.ids and reader.ids.count(key+"body")==1,"slot %s: %s"%[sample,reader.ids])
   check((key+"dial" in reader.ids)==(turn in [0,3]),"only front controls")
   check(reader.ids.size()==(1+int(turn in [0,3])+(1 if sample[0]>=44.6 else (3 if sample[0]==0 else 4))),"no overlay duplication")
   var reach=Stove.grip_offset(turn)+art._stove_vessel_motion(chef.station_id).pot
   check(reader.points.size()==1 and reader.points[0].distance_to(reach)<.001,"one aligned grip")
  reader.lids.clear()
  for tick in 28:
   chef.job_elapsed=45.0+tick/60.0
   reader.ids.clear()
   reader.draw_item(art,"stove",Vector2.ZERO,turn,chef.station_id)
   check(key+"pan" in reader.ids and key+"lid" in reader.ids and key+"ports" not in reader.ids,"Unlit pan retains its lid")
   check(reader.lids.back()<=0 and (tick==0 or reader.lids[-2]<=reader.lids.back()),"Lid closes without reopening")
  check(reader.lids[0]<-1 and absf(reader.lids.back())<.001,"Lid rests on the rim before reveal")
  # The pause fade must not restart a lid pop or rewind the terminal clip.
  var strength=art.cooking_motion_strength
  for probe in [[352.0/60.0,"vent-05"],[2678.0/60.0,"heat-02"],[44.95,"heat-21"]]:
   chef.job_elapsed=probe[0]
   for weight in [1.0,14.0/15.0,0.0,1.0/15.0]:
    art.cooking_motion_strength=weight
    reader.ids.clear();reader.points.clear()
    reader.draw_item(art,"stove",Vector2.ZERO,turn,chef.station_id)
    check(key+probe[1] in reader.ids,"paused frame must not rewind")
    var target=Stove.grip_offset(turn)+art._stove_vessel_motion(chef.station_id).pot
    check(reader.points.size()==1 and reader.points[0].distance_to(target)<.5,"paused hand stays within grip tolerance")
  art.game.set_meta("hud_reduce_motion",true)
  reader.ids.clear();reader.points.clear()
  reader.draw_item(art,"stove",Vector2.ZERO,turn,chef.station_id)
  check(key+"lid" in reader.ids and key+"ports" in reader.ids,"explicit reduced motion stays static")
  art.game.remove_meta("hud_reduce_motion")
  art.cooking_motion_strength=strength
 chef.job_elapsed=saved

func _initialize():run.call_deferred()
func run():
 root.size=Vector2i(1360,880)
 for seconds in [.25,4.0,5.616,5.65,6.466,7.0,12.0,44.0]:
  check(Stove.StoveLid.ready_at(seconds)==seconds,"Closed lid has no extra wait at %s"%seconds)
 for cycle in [0,1,5]:
  var offset=cycle*7.8
  for duration in [5.666,5.9,6.0,6.45]:
   check(absf(Stove.StoveLid.ready_at(offset+duration)-(offset+6.466))<.000001,"Finish the active vent only")
 var height=Stove.landing_height(0)
 check(height>0.0 and Stove.STEAM_TIME>Stove.LAND_TIME,"Meal appears above the burner and lands before steam ends")
 for tick in range(1,61):
  var next=Stove.landing_height(tick/60.0)
  check(next>=0 and next<=height and height-next<.5,"Continuous downward landing")
  height=next
 check(is_zero_approx(height),"Meal settles exactly on the stove")
 for i in 1000:
  var seconds=i*.02
  var p=Pose.stroke(seconds)
  var v=Pose.vessel(seconds)
  check(p.body.length()<.20,"small shoulder displacement")
  check(absf(v.pot.x)<=.221 and absf(v.pot.y)<=.351,"small pot bob")
  check(absf(v.lid.x)<=.161 and absf(v.lid.y)<=7.001,"bounded occasional lid hop")
  check(v.pot.x*v.lid.x<=.000001,"opposed horizontal lid motion")
  for remaining in [-1.0,0.0]:
   var rest=Pose.vessel(seconds,remaining,0.0)
   check(rest.pot==Vector2.ZERO and rest.lid==Vector2.ZERO,"reduced-motion rests")
  var finish=Pose.vessel(seconds,0.0)
  check(finish.pot==Vector2.ZERO and finish.lid==Vector2.ZERO,"completion settles")
 # Check the exported 24 Hz targets through approach, simmer and release.
 for frame in range(-36,1081):
  var key=Pose.service_pose(frame/24.0)
  check(absf(key[6])<deg_to_rad(6),"Chef stays upright")
  check(key[0]<-14 and key[3]>14,"Wrists stay outside the apron")
  if frame>1037:
   var previous=Pose.service_pose((frame-1)/24.0)
   check(key[2]<=previous[2]+.0001,"Wrist must not reach forward again during release at tick %d"%frame)
  if frame>=0 and frame<=1037:
   var offset=Vector2(-key[0],39*sqrt(2.0)*(1-Pose.LIVE_WORK_INSET)-key[2])
   var grip=Vector2(offset.x-offset.y,.5*(offset.x+offset.y))*sqrt(.5)-Vector2(0,key[1]*sqrt(.75))
   check(grip.distance_to(Stove.grip_offset(0))<1.0,"Baked wrist follows the lowered grip")
 # Live workcell stays fixed. The tiny inset stays inside its cardinal tile.
 for rotation in range(4):
  var toward=-Vector2(0,1).rotated(rotation*PI/2.0)
  var mirror=-1.0 if toward.x-toward.y<0 else 1.0
  var back=toward.x+toward.y<0
  var near=Vector2(7,-24) if back else Vector2(-7,-24)
  var far=Vector2(-6,-26.5) if back else Vector2(6,-26.5)
  var ground=Vector2((toward.x-toward.y)*39,(toward.x+toward.y)*19.5)*(1.0-Pose.WORK_INSET)
  check(Pose.WORK_INSET<.5,"Render inset remains in its logical work tile")
  for sample in 200:
   var seconds=sample*.04
   var target=(ground+Furniture.stove_handle_points(rotation)[1]+Pose.vessel(seconds).pot)*Vector2(mirror,1)-Pose.body_weight(seconds)
   var grip=Pose.grip_pose(near,far,target,seconds)
   var gap=grip.hand.distance_to(target)
   check(gap<.5,"Cooking grip turn %d t=%.2fs expected <0.5 art px, measured %.6f from hand %s to handle %s"%[rotation,seconds,gap,grip.hand,target])
   check(absf(grip.shoulder.distance_to(grip.elbow)-Pose.UPPER_ARM)<.0001,"Grip upper arm length fixed")
   check(absf(grip.elbow.distance_to(grip.hand)-Pose.FOREARM)<.0001,"Grip forearm length fixed")
   check(grip.use_near==back,"Correct near/far arm chosen in every rotation")
 var game=GeneratedMain.new();root.add_child(game);game.set_process(false);game.illustration.set_process(false)
 game.cafe_intro.active=false;game.paused=false;game.editing=false;game.model.operating_open=true;game._sync_staff_duty();game.model._spawn_customer()
 var chef={}
 for tick in 1200:
  game.model._arrival_elapsed=0.0;game._tick_live_service(.1);game._update_people();game._animate_staff(.1)
  for staff in game.staff_states:
   if staff.job_kind=="cook" and int(staff.job_step)==1 and staff.job_elapsed>.5:chef=staff;break
  if not chef.is_empty():break
 check(not chef.is_empty(),"real generated cooking job reached")
 if not chef.is_empty():
  var art=game.illustration
  var id=int(chef.station_id)
  check(not art._stove_heat_state(id).is_empty(),"owned active cooking")
  check_stove_frames(art,chef)
  var logical:Vector2=chef.pos
  var key="staff_%s"%game.staff_states.find(chef)
  for settle in 10:art.update_motion(.1)
  var rendered=art._render_position(key,logical)
  check(chef.pos==logical,"Presentation inset never moves route position")
  check(Vector2i(rendered.floor())==Vector2i(logical.floor()),"Presentation remains on workcell side of furniture/walls")
  check(not game.model.segment_blocked(logical,rendered),"Presentation does not cross blocked wall segment")
  var inset=Pose.LIVE_WORK_INSET if art.cast_3d!=null else Pose.WORK_INSET
  check(inset<.5 and absf(rendered.distance_to(logical)-inset)<.001,"Live cooking inset settles to full-tile clearance")
  var elapsed=float(chef.job_elapsed)
  game.paused=true
  for i in 10:art._update_cooking_motion(.05)
  check(art.cooking_motion_strength==0.0,"paused motion settles")
  check(chef.job_elapsed==elapsed,"visual pause never changes timer")
  game.paused=false;art._update_cooking_motion(.5)
  game.set_meta("hud_reduce_motion",true)
  check(art._stove_vessel_motion(id).pot==Vector2.ZERO,"runtime accessibility rests pot")
  check(art._stove_vessel_motion(id).lid==Vector2.ZERO,"runtime accessibility rests lid")
  game.set_meta("hud_reduce_motion",false)
  var step=chef.job_step;chef.job_step=2
  check(art._stove_heat_state(id).is_empty(),"stale art action cannot animate plating")
  chef.job_step=step
  var record=game.service_guests[chef.job_guest_id];var owner=record.plate_owner;record.plate_owner="station"
  check(art._stove_heat_state(id).is_empty(),"ready plate ownership stops vessel")
  var clock=game.animation_time
  var target=record.plate_target_id
  var ready=record.meal_ready
  record.plate_target_id=id
  record.meal_ready=true
  art.furniture_art.on_ready(record,game.model.get_item(id),clock)
  check(art.furniture_art._release_age(art,id)==0.0,"Release starts with the completed order")
  game.animation_time+=Stove.LAND_TIME
  check(is_equal_approx(art.furniture_art._release_age(art,id),Stove.LAND_TIME),"Steam still follows the seated dish")
  record.plate_owner="staff"
  check(art.furniture_art._release_age(art,id)<0,"Pickup stops residual steam")
  record.plate_owner="station"
  check(art.furniture_art._release_age(art,id)<0,"No replay on redraw")
  record.plate_owner=owner
  record.plate_target_id=target
  record.meal_ready=ready
  game.animation_time=clock
 check_wrist_release(game.illustration)
 check(game.save_requests==0,"generated fixture made zero save requests")
 game.free()
 print("GENTLE_COOKING_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"player_save_used":false}))
 quit(0 if failures.is_empty() else 1)
