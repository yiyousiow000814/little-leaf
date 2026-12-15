extends SceneTree
const AudioDrain = preload("res://tests/fixtures/audio_mixer_drain.gd")
## Current UI permits physical work-side placement and keeps atomic cancellation.
const NoBottom=preload("res://tests/fixtures/no_bottom_notifications.gd")
const Guide=preload("res://scripts/rendering/cafe_workface_guidance.gd")
class FixtureMain extends "res://scripts/main.gd":
 var saves=0
 func _load_startup():save_writes_suppressed=true;fresh_start=true;MinimalStart.apply(model)
 func _save():saves+=1;return true
 func _interaction_over_ui(_screen:Vector2)->bool:return false
var game;var checks=0;var failures=[]
func check(ok,label):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func _initialize():run.call_deferred()
func state():return JSON.stringify([game.model.items,game.model.customers,game.model.coins,game.model.revision,game.model._next_item_id,game.saves])
func key(code):
 var event=InputEventKey.new();event.keycode=code;event.pressed=true;game.interaction.handle_input(event)
func entrance_warning():
 var m=game.model;var ui=game.compact_ui;var money=m.coins;var saves=game.saves
 game._toggle_edit();game._set_catalog_category("Decor");game._choose("plant");await process_frame
 var door=game.illustration.iso(.5,5.5);var side=game.illustration.iso(.5,3.5)
 var before=state()
 game.interaction.refresh(door);ui.update_pointer()
 check(game.interaction.drag_valid and game.interaction.drag_footprint_valid and state()==before,"last entry still fits; preview spends nothing")
 check(ui.hint.visible and ui.hint_text.text=="Blocks the last entrance","a valid Plant preview warns about guest access")
 game.interaction.refresh(side);ui.update_pointer()
 check(game.interaction.drag_valid and not ui.hint.visible,"nearby clear tile has no stale warning")
 game._choose("rug");game.interaction.refresh(door);ui.update_pointer()
 check(game.interaction.drag_valid and not ui.hint.visible,"walkable rug does not block the entrance")
 game._choose("plant");game.interaction.refresh(door);game.interaction._commit_preview()
 game.interaction.refresh(door);ui.update_pointer()
 check(m.coins==money-m.price_of("plant") and game.saves==saves and m.boundary_entries().is_empty(),"warning does not veto or double-charge a Plant")
 check(ui.hint.visible and ui.hint_text.text=="Entrance blocked" and ui.hint.mouse_filter==Control.MOUSE_FILTER_IGNORE and ui.hint_text.mouse_filter==Control.MOUSE_FILTER_IGNORE,"access stays visible after release and cannot trap a tap")
 game._cancel_edit();ui.update_pointer()
 check(not ui.hint.visible and m.coins==money and not m.boundary_entries().is_empty(),"cancel restores the entrance and balance without a stale warning")
 game._toggle_edit();game._set_catalog_category("Decor");game._choose("plant")
 check(m.move_wall_attachment(int(m.wall_attachments[0].id),"wall:16",.5),"move the real door to the neighboring wall")
 game._update_ui();game.interaction.refresh(door);ui.update_pointer()
 check(game.interaction.drag_valid and not ui.hint.visible,"old door cell is no longer special")
 game.interaction.refresh(side);ui.update_pointer()
 check(game.interaction.drag_valid and ui.hint.visible and ui.hint_text.text=="Blocks the last entrance","the warning follows the new door")
 check(m.place_wall_attachment("door","wall:18",.5),"a second open entrance exists")
 game._update_ui();game.interaction.refresh(side);ui.update_pointer()
 check(game.interaction.drag_valid and not ui.hint.visible,"blocking one of two entries does not claim there is no way in")
 game._cancel_edit();ui.update_pointer()
func run():
 root.size=Vector2i(1360,880);game=FixtureMain.new();root.add_child(game);game.set_process(false);game.illustration.set_process(false);game.paused=true
 await entrance_warning()
 game.editing=true
 var m=game.model;m.items.clear();m.dining_sets.clear();m.customers.clear();m.coins=100000;m.checkout_staff_claims.clear();m.wall_actor_positions.clear();m._notify()
 for staff in game.staff_states:staff.pos=Vector2(1.5,7.5)
 check(m.place("stove",5,4),"isolated stove fixture places")
 m.begin_decoration_session()
 var stove=m.items[-1];game._rebuild_furniture();game._update_ui();await process_frame
 for rot in 4:
  game.interaction.cancel();check(m.move(int(stove.id),5,4,rot),"fixture rotates r"+str(rot));game._rebuild_furniture()
  var front=m.workface_cell(stove);game.interaction._select_item(stove)
  var facts=Guide.describe(game)
  check(facts.size()==1 and facts[0].cell==front and facts[0].clear,"selection retains actual operational side r"+str(rot))
  game.selected_id=-1;game.selected_kind="plant";game.rotation_step=0;var before=state()
  game.interaction.refresh(game.illustration.iso(front.x+.5,front.y+.5))
  check(game.interaction.preview_active and game.interaction.drag_valid and game.interaction.drag_footprint_valid,"empty working tile is a physically valid preview r"+str(rot))
  check(not game.interaction.drag_active and game.interaction.drag_item_id==-1,"shop preview does not need an active drag r"+str(rot))
  check(state()==before,"hover never commits r"+str(rot))
  key(KEY_ESCAPE);check(state()==before and not game.interaction.preview_active,"Escape revokes preview without saving r"+str(rot))
  game.selected_kind="plant";game.selected_id=-1;game.interaction.refresh(game.illustration.iso(front.x+.5,front.y+.5))
  var coins=m.coins;var saves=game.saves;var dirty_generation=game.platform_dirty_generation;game.interaction._commit_preview()
  check(m.coins==coins-m.price_of("plant") and game.saves==saves and game.platform_dirty_generation>dirty_generation,"real UI purchase charges once and marks progress dirty r"+str(rot))
  var blocker=m.items[-1];game.interaction.cancel();game.interaction._select_item(stove);facts=Guide.describe(game)
  check(facts.size()==1 and not facts[0].clear,"committed obstruction is still operationally diagnosable r"+str(rot))
  check(m.remove(int(blocker.id),false),"physical blocker can be removed r"+str(rot));game._rebuild_furniture()
  var next_front=m.workface_cell({"kind":"stove","x":5,"z":4,"rot":posmod(rot+1,4)})
  check(m.place("plant",next_front.x,next_front.y),"next work-side obstruction fixture r"+str(rot));blocker=m.items[-1]
  game._rebuild_furniture();game.interaction._select_item(stove);saves=game.saves;dirty_generation=game.platform_dirty_generation;key(KEY_R)
  check(int(stove.rot)==posmod(rot+1,4) and game.saves==saves and game.platform_dirty_generation>dirty_generation,"R rotation marks dirty and depends on the stove body, not empty work space r"+str(rot))
  before=state();key(KEY_ESCAPE);check(state()==before,"post-rotation cancel adds no second save r"+str(rot))
  check(m.remove(int(blocker.id),false),"rotation work-side fixture removed r"+str(rot));game._rebuild_furniture()
 for size in [Vector2i(390,844),Vector2i(1360,880)]:
  root.size=size;await process_frame;game.illustration.update_projection();var before=state()
  NoBottom.verify(game,check,"physical stove UI "+str(size));check(state()==before,"resize preserves transaction state "+str(size))
 # Furniture placement reasons remain internal; neither pointer nor Help retains them.
 game.selected_kind="plant";game.selected_id=-1
 var point=game.illustration.iso(stove.x+.5,stove.z+.5)
 game.interaction.refresh(point)
 var ui=game.compact_ui;ui.update_pointer();ui._sync_help_content()
 check(not game.interaction.drag_valid and game.interaction.drag_reason!="","real overlapping furniture retains validator details")
 check(not ui.hint.visible and not ui.help_text.text.contains(game.interaction.drag_reason),"overlap has no furniture tooltip or stale Help detail")
 check(game.tool_text.text!=game.interaction.drag_reason,"legacy tool label does not consume furniture validator errors")
 for warning in ["Counter back blocked","Counter front blocked","Front blocked"]:
  game.interaction.drag_valid=true;game.interaction.drag_warning=warning
  ui.update_pointer();ui._sync_help_content()
  check(not ui.hint.visible and not ui.help_text.text.contains(warning),"furniture warning is not presented: "+warning)
 # Build transaction details are read from the current tool, not a cached furniture error.
 game._set_catalog_category("Build")
 game.build_tools.mode="full";game.build_tools.preview_valid=false;game.build_tools.preview_reason="Not enough coins · need 100"
 ui.update_pointer();ui._sync_help_content()
 check(ui.hint.visible and ui.hint_text.text=="Not enough coins" and ui.help_text.text.contains(game.build_tools.preview_reason),"current Build transaction detail is preserved")
 game.build_tools.cancel();ui.update_pointer();ui._sync_help_content()
 check(not ui.hint.visible and not ui.help_text.text.contains("need 100"),"cancelled Build detail does not linger in Help")
 game.editing=false;check(Guide.describe(game).is_empty(),"play has no decorate-only diagnostic draft")
 var report={"checks":checks,"failures":failures,"save_calls":game.saves}
 for player in game.audio_players.values():player.stop();player.stream=null
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 for tween in get_processed_tweens():tween.kill()
 game.queue_free();await process_frame;await process_frame
 var audio_drain = await AudioDrain.wait_for_mixer_cycles(self)
 check(audio_drain.ok, "audio teardown observes two mixer cycles within 1s")
 print("AUDIO_TEARDOWN_RESULT ", JSON.stringify(audio_drain))
 report.checks=checks;report.failures=failures
 print("STOVE_RESERVATION_UI_RESULT ",JSON.stringify(report))
 quit(0 if failures.is_empty() else 1)
