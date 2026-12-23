extends SceneTree
const Fixture=preload("res://tests/fixtures/role_fixture.gd")
const Codec=preload("res://scripts/persistence/cafe_runtime_codec.gd")
const Minimal=preload("res://scripts/minimal_start.gd")
var game
var checks=0
var failures=[]
var action_counts:Dictionary={}
func _initialize():run.call_deferred()
func check(ok,label):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func advance(seconds):
 for tick in roundi(seconds/.05):
  game.advance(.05)
  var action:=str(game.worker("cleaner").get("art_action","idle"))
  action_counts[action]=int(action_counts.get(action,0))+1
func run():
 game=Fixture.new();root.add_child(game);await process_frame
 game.set_process(false);game.illustration.set_process(false)
 var record=game.setup_dirty()
 check(game.model.count_kind("bin")==0,"fixture genuinely has no bin")
 var guest_id=int(record.guest.id);var identity=game.ground_mess_identity("guest",guest_id)
 var coins=game.model.coins
 advance(40)
 check(int(action_counts.get("sweeping",0))>0 and int(action_counts.get("mopping",0))>0,"guest spill still sweeps and mops")
 check(int(action_counts.get("disposing_trash",0))==0,"fresh guest waste skips the throw gesture")
 check(record.floor_cleaned and record.trash_owner=="disposed" and record.spill_cleaned,"guest sweep disposal mop finish without bin")
 check(record.dishes_collected and record.table_wiped,"waiter table work survives floor simplification")
 check(not game.complete_ground_mess_if_ready(identity),"repeated guest completion is idempotent")
 check(game.model.coins==coins,"cleanup has no direct wallet reward")
 var cleaner=game.worker("cleaner")
 var id=game.floor_tasks.spawn(Vector2i(4,6),"crumbs")
 check(id>0,"independent litter spawns")
 var floor_identity=game.ground_mess_identity("floor",id)
 action_counts.clear()
 advance(30)
 check(int(action_counts.get("sweeping",0))>0,"standalone litter still sweeps")
 check(int(action_counts.get("disposing_trash",0))==0,"fresh standalone litter skips the throw gesture")
 check(not game.floor_tasks.messes.has(id) and game.floor_tasks.completed==1,"independent sweep finishes without bin exactly once")
 check(not game.complete_ground_mess_if_ready(floor_identity),"repeated independent completion is inert")
 for staff in game.staff_states:check(staff.job_kind!="floor","no independent claim remains")
 # Manual and NPC callers share one settlement boundary.
 id=game.floor_tasks.spawn(Vector2i(4,6),"banana")
 floor_identity=game.ground_mess_identity("floor",id)
 cleaner=game.worker("cleaner");game.floor_tasks.assign(cleaner,game.staff_states.find(cleaner))
 check(game.complete_ground_mess(floor_identity),"manual visible-floor completion accepted")
 check(not game.complete_ground_mess(floor_identity) and game.floor_tasks.completed==2,"manual repeated click settles once")
 check(cleaner.job_kind!="floor","manual completion releases NPC floor claim")
 record=game.setup_dirty();identity=game.ground_mess_identity("guest",int(record.guest.id))
 var plate_owner=record.plate_owner;var table_wiped=record.table_wiped
 var stale_cleaner=game.legacy_job(record,3,.3).duplicate(true)
 check(game.complete_ground_mess(identity),"manual guest-ground completion accepted")
 check(record.plate_owner==plate_owner and record.table_wiped==table_wiped and not record.cleanup_done,"manual guest completion preserves unfinished waiter work")
 check(not game.complete_ground_mess(identity),"manual guest repeat has no second effect")
 game._service_contact(stale_cleaner,game.staff_states.find(game.worker("cleaner")),"sweeping",{},1.0)
 check(record.trash_owner=="disposed" and record.trash_staff_index==-1,"stale NPC sweep contact cannot reopen manually settled trash")
 id=game.floor_tasks.spawn(Vector2i(4,6),"crumbs");floor_identity=game.ground_mess_identity("floor",id)
 var saved_floor=game.floor_tasks.snapshot();game.floor_tasks.restore(saved_floor)
 check(not game.complete_ground_mess(floor_identity),"floor-only restore rejects old callback identity")
 Minimal.apply(game.model)
 check(game.model.count_kind("bin")==0,"fresh profile no longer auto-places mandatory bin")
 check_waiter_departure()
 print("DIRECT_JANITOR_RESULT ",JSON.stringify({"checks":checks,"failures":failures}))
 quit(0 if failures.is_empty() else 1)

func check_waiter_departure():
 game.setup_dirty(false)
 game.paused=false
 var waiter=game.worker("waiter")
 var key="staff_%s"%game.staff_states.find(waiter)
 var art=game.illustration
 var previous:Vector2=waiter.pos
 var departure_frames=0
 var has_dropped=false
 for frame in 360:
  game.advance(.05)
  art.update_motion(.05)
  var shown=art._render_position(key,waiter.pos)
  if waiter.art_action=="dropping_dishes":has_dropped=true
  if has_dropped and waiter.art_action=="walking":
   departure_frames+=1
   check(shown.distance_to(previous)<=game.Model.STAFF_WALK_SPEED*.05+.00001,"Rendered departure keeps the route speed during stance release")
  previous=shown
  if departure_frames>=12:break
 check(departure_frames==12,"Fixture observes the waiter leaving the sink")
