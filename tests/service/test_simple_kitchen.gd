extends SceneTree
const Artist=preload("res://scripts/rendering/illustrated_cafe.gd")
class PlateSpy:
 extends "res://scripts/rendering/illustrated_cafe.gd"
 var calls=[]
 var covered=[]
 func _covered_plate(at:Vector2):covered.append(at)
 func _plate(at:Vector2,remaining=1.0,dirty=false):calls.append({"at":at,"remaining":remaining,"dirty":dirty})
var checks=0
var failures=[]
func check(ok,label):
 checks+=1
 if not ok:failures.append(label);push_error(label)
func _initialize():run.call_deferred()
func tick(game,delta):
 game._tick_live_service(delta);game._update_people();game._animate_staff(delta)
func run():
 root.size=Vector2i(1360,880)
 for level in [1,3]:
  seed(123456)
  var game=load("res://main.tscn").instantiate();game.set_process(false);root.add_child(game)
  game.cafe_intro.active=false;game.editing=false;game.paused=false;game.model.operating_open=true;game._sync_staff_duty();game.model._spawn_customer()
  var stove=game.model.get_item(1);stove.level=level
  var chef
  for step in range(3000):
   tick(game,.1)
   for candidate in game.staff_states:
    if candidate.art_action=="cooking":chef=candidate;break
   if chef!=null:break
  check(chef!=null,"Real meal did not start")
  if chef==null:game.queue_free();await process_frame;continue
  # Legacy input normalization preserves the actual in-flight owner and work clock.
  game.model.service_snapshot=game._service_save_snapshot()
  var legacy_path="user://legacy-cooking-stove.json"
  check(game.model.save(legacy_path),"In-flight stove fixture saves")
  var base_restored=game.Model.new()
  check(base_restored.load_save(legacy_path),"Canonical in-flight comparison fixture loads")
  var raw=JSON.parse_string(FileAccess.get_file_as_string(legacy_path))
  for entry in raw.items:
   if entry.kind=="stove":entry.level=level
  FileAccess.open(legacy_path,FileAccess.WRITE).store_string(JSON.stringify(raw))
  var legacy_hash=FileAccess.get_sha256(legacy_path);var restored=game.Model.new()
  check(restored.load_save(legacy_path) and not restored.get_item(1).has("level"),"In-flight legacy stove loads at base")
  check(JSON.stringify(restored.service_snapshot)==JSON.stringify(base_restored.service_snapshot) and restored.coins==base_restored.coins,"Normalization preserves canonical staff jobs, dish owners and wallet")
  check(FileAccess.get_sha256(legacy_path)==legacy_hash,"In-flight legacy input remains untouched")
  check(is_equal_approx(game.Model.cooking_seconds(game.Model.stove_speed_multiplier(stove)),45.0),"Legacy live stove cannot accelerate cooking")
  var spy=PlateSpy.new();spy.game=game
  var record=game.service_guests[int(chef.job_guest_id)]
  for action in ["preparing_food","cooking","plating"]:
   chef.art_action=action
   for phase in [0.0,.2,.64,1.0]:
    chef.art_phase=phase
    spy.calls.clear();spy._station_payloads(1,"stove",0)
    check(spy.calls.is_empty() and spy.covered.is_empty(),"The stove draws no plate during cooking")
  chef.art_action="cooking"
  chef.job_elapsed=game.Model.cooking_seconds(game.Model.stove_speed_multiplier(stove))-.05
  check(spy._stove_vessel_motion(1).get("visible",true),"The active cook displays the pot")
  game._animate_staff(.1)
  check(chef.job_kind=="cook" and not record.meal_ready and record.plate_owner=="kitchen","Waiting for the lid retains stove custody")
  game._animate_staff(.4)
  check(not record.meal_ready and record.plate_owner=="kitchen","No early pickup while the lid is descending")
  game._animate_staff(.05)
  check(chef.job_kind=="" and chef.art_payload=="none" and chef.art_action=="leaving_stove" and chef.art_phase==0.0,"Chef stays at the stove as the dish appears")
  check(record.meal_ready and record.plate_owner=="station" and int(record.plate_target_id)==1 and int(record.meal_pass_id)==-1,"Cooking completion owns one output on its stove")
  check(game.illustration._stove_heat_state(1).is_empty() and not spy._stove_vessel_motion(1).visible,"Finished output turns off heat and hides the pot")
  check(is_zero_approx(spy._stove_food_remaining(1)),"Ready meal duplicates food in pan")
  for rotation in range(4):
   spy.covered.clear();spy._station_payloads(1,"stove",rotation)
   check(spy.calls.is_empty() and spy.covered==[Artist.FurnitureArt.KitchenGeometry.surface(Vector2.ZERO,34,rotation)],"A single covered plate replaces the pot at its base")
  var initial=game.illustration._staff_docking(chef,"staff_0")
  var place=chef.pos
  var picked=false
  var last=initial.length()
  for frame in range(1,78):
   tick(game,1.0/60)
   var inset=game.illustration._staff_docking(chef,"staff_0").length()
   if frame<=26:
    check(chef.pos==place and chef.art_phase==0 and is_equal_approx(inset,initial.length()),"No retreat before landing")
   if frame==50:check(inset>0.0 and inset<initial.length(),"Stepping back after landing")
   check(inset<=last+.00001,"No drift back toward the stove")
   last=inset
   if record.plate_owner=="staff":
    var holder=game.staff_states[int(record.plate_staff_index)]
    picked=holder.art_payload=="covered_plate" and holder.job_kind=="deliver_meal"
  check(not chef.has("stove_exit") and last<.001,"Chef returns to normal service after stepping back")
  for step in range(2000):
   if picked:break
   tick(game,.05)
   if record.plate_owner=="staff":
    var waiter=game.staff_states[int(record.plate_staff_index)]
    picked=waiter.art_payload=="covered_plate" and waiter.job_kind=="deliver_meal"
    break
  spy.covered.clear();spy._station_payloads(1,"stove",0)
  check(picked and spy.covered.is_empty() and not spy._stove_vessel_motion(1).visible,"Pickup removes the covered plate and leaves the stove free")
  spy.free();game.queue_free();chef=null;game=null
  await process_frame
 print("SIMPLE_KITCHEN_TESTS checks=",checks," failures=",failures.size())
 quit(0 if failures.is_empty() else 1)
