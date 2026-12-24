extends SceneTree
## Actual GUI input and ordinary service ticks, entirely generated profiles.
const Main=preload("res://scripts/main.gd")
const Dining=preload("res://scripts/gameplay/dining_placement.gd")
const State=preload("res://scripts/gameplay/cafe_tutorial_state.gd")
const Model=preload("res://scripts/core/cafe_model.gd")
class LoadedMain extends "res://scripts/main.gd":
 static var fixture="user://synthetic-tutorial.json"
 func _load_startup():
  save_writes_suppressed=true
  if not model.load_save(fixture):push_error(model.last_error)
var game
var checks=0
var failures=[]
var phases=[]
var times={}
var captures=[]
var layouts=[]
var web_layout={"viewport":[1360,880],"stages":{},"meal_payment":Model.MEAL_PAYMENT}
func check(ok:bool,label:String):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func _initialize():run.call_deferred()
func settle():
 if game.cafe_intro!=null and game.cafe_intro.active:game.cafe_intro.finish()
 game._update_ui();game.illustration.update_projection();game.illustration.queue_redraw();game.tutorial.sync()
 for frame in 6:await process_frame
 game.tutorial.sync()
 # Inspect a rendered layout, after containers apply the final guide size.
 await process_frame;await process_frame
func click(button:Control,touch=false):
 var center=button.get_global_rect().get_center()
 var motion=InputEventMouseMotion.new();motion.position=center;motion.global_position=center;root.push_input(motion,true)
 for pressed in [true,false]:
  if touch:
   var event=InputEventScreenTouch.new();event.position=center;event.index=0;event.pressed=pressed;Input.parse_input_event(event);Input.flush_buffered_events()
  else:
   var event=InputEventMouseButton.new();event.position=center;event.global_position=center;event.button_index=MOUSE_BUTTON_LEFT;event.pressed=pressed;root.push_input(event,true)
  await process_frame
 await settle()
func press_key(key:Key,reverse=false):
 for down in [true,false]:
  var event=InputEventKey.new();event.keycode=key;event.physical_keycode=key
  event.shift_pressed=reverse;event.pressed=down;root.push_input(event,true)
  await process_frame
 await settle()
func keyboard_guide():
 await close_game();root.size=Vector2i(390,844)
 game=Main.new();root.add_child(game)
 game.set_process(false);game.illustration.set_process(false);game.tutorial.set_process(false);await settle()
 var guide=game.tutorial;var ui=game.compact_ui
 var coins=game.model.coins;var items=game.model.items.duplicate(true)
 check(guide.active() and root.gui_get_focus_owner()==null,"guide does not take focus on startup")
 await press_key(KEY_TAB,true)
 check(root.gui_get_focus_owner()==game.business_button and not game.model.operating_open,"Shift+Tab reaches Open without activating it")
 var targets=[game.business_button,ui.staff_access,ui.staff_panel.done_button,game.edit_button,
  game.edit_button,guide.next_button,guide.next_button,guide.finish_button]
 for button in targets:
  for attempt in 10:
   if root.gui_get_focus_owner()==button:break
   await press_key(KEY_TAB)
  var reached=root.gui_get_focus_owner()==button and button.is_visible_in_tree()
  check(reached,"keyboard reaches "+guide.copy.text)
  if not reached:return
  await press_key(KEY_ENTER)
  if game.saving_reveal!=null:await press_key(KEY_ESCAPE)
 check(game.model.tutorial_state.status=="completed" and game.model.operating_open and not game.editing and not ui.has_open_popup(),"keyboard completes onboarding")
 check(game.model.coins==coins and game.model.items==items,"keyboard walkthrough leaves wallet and layout intact")
func mouse_button(point:Vector2,pressed:bool):
 var event=InputEventMouseButton.new();event.position=point;event.global_position=point;event.button_index=MOUSE_BUTTON_LEFT;event.pressed=pressed;root.push_input(event,true)
 await process_frame
func mouse_move(point:Vector2,held:bool):
 var event=InputEventMouseMotion.new();event.position=point;event.global_position=point;event.button_mask=MOUSE_BUTTON_MASK_LEFT if held else 0;root.push_input(event,true)
 await process_frame
func touch_at(point:Vector2,pressed:bool):
 var event=InputEventScreenTouch.new();event.position=point;event.index=0;event.pressed=pressed;Input.parse_input_event(event);Input.flush_buffered_events();await process_frame
func check_card_releases():
 var pan=game.illustration.pan_offset
 var world=Vector2(root.size.x*.5,300);var card=game.tutorial.copy.get_global_rect().get_center()
 await mouse_move(world,false);await mouse_button(world,true);await mouse_move(world+Vector2(32,8),true)
 check(game.interaction._left_down,"world pan captures actual mouse press")
 await mouse_button(card,false)
 check(not game.interaction._left_down and not game.interaction._middle_down and not game.interaction.drag_active,"release over tutorial cancels world pan immediately")
 await touch_at(world,true)
 check(game.camera_gestures.touches.has(0),"ordinary touch is tracked before guide overlap")
 var drag=InputEventScreenDrag.new();drag.index=0;drag.position=card;drag.relative=card-world;Input.parse_input_event(drag);Input.flush_buffered_events();await process_frame
 await touch_at(card,false)
 check(game.camera_gestures.touches.is_empty() and game.camera_gestures.world_touches.is_empty() and not game.camera_gestures.pinching and not game.interaction._left_down,"release over tutorial clears touch ownership without another motion")
 game.illustration.pan_offset=pan;game.illustration.update_projection();game.interaction.pan_offset=game.illustration.pan_offset;await settle()
func check_drag_release():
 root.size=Vector2i(1360,880);await settle()
 var before=game.model.items.duplicate(true);var coins=game.model.coins
 var item=game.model.items.filter(func(value):return value.kind=="table")[0]
 # At the center the near leg of the square oak table covers the floor.
 # Probe between the legs in the same cell, below the front apron.
 var ground=game.illustration.iso(float(item.x)+.75,float(item.z)+.45)
 check(game._floor_cell(ground)==Vector2i(item.x,item.z),"drag fixture maps to the actual occupied grid cell")
 check(game.interaction.pick_furniture(ground)==-1,"exposed floor under the table is not a handle")
 var point=game.illustration.iso(float(item.x)+.5,float(item.z)+.5,Dining.TABLE_HEIGHT)
 check(game.interaction.pick_furniture(point)==item.id,"furniture drag begins on the visible table")
 await mouse_move(point,false);await mouse_button(point,true);await mouse_move(point+Vector2(24,0),true)
 check(game.interaction.drag_active,"actual furniture drag starts outside guide")
 await mouse_button(game.tutorial.copy.get_global_rect().get_center(),false)
 check(not game.interaction.drag_active and not game.interaction._left_down and game.model.items==before and game.model.coins==coins,"furniture released over guide cancels without move or charge")
 var key=InputEventKey.new();key.keycode=KEY_ESCAPE;key.pressed=true;root.push_input(key,true);await settle()
func check_tip_targets(button:Button,anchors:Dictionary):
 var original=root.size
 for view in anchors:
  root.size=view;await settle()
  var rect=button.get_global_rect()
  check(button.is_visible_in_tree() and rect.get_center().distance_to(anchors[view])<=1.0,"same primary location for "+button.text+" "+str(view))
  var skip=game.tutorial.skip_button
  if button==game.tutorial.finish_button:check(not skip.is_visible_in_tree(),"no active Skip on Done")
  else:check(skip.is_visible_in_tree() and not rect.intersects(skip.get_global_rect()),"separate Skip on checkout")
 root.size=original;await settle()
func capture(name:String):
 var path=OS.get_environment("LL_TUTORIAL_CAPTURE")
 if path=="" or DisplayServer.get_name()=="headless":return
 await process_frame;await RenderingServer.frame_post_draw
 var filename=path.path_join(name+".png");root.get_texture().get_image().save_png(filename);captures.append(filename)
func gameplay_snapshot():
 return JSON.stringify([game.paused,game.editing,game.model.operating_open,game.model._arrival_elapsed,game.model.coins,game.model.served,game.model.total_earned,game.model.payroll_elapsed,game.model.payroll_accrued,game.model.wages_due,game.model.total_wages_paid,game.model.customers,game._service_save_snapshot(),game.model.items])
func snapshot():
 game.model.service_snapshot=game._service_save_snapshot()
 check(game.model.save("user://synthetic-tutorial.json"),"tutorial state saves with full real service: "+game.model.last_error)
 return JSON.parse_string(FileAccess.get_file_as_string("user://synthetic-tutorial.json"))
func reload_state(expected_status:String,expected_step:int):
 var data=snapshot();var restored=Model.new()
 check(restored.load_save("user://synthetic-tutorial.json"),"generated tutorial save reloads")
 check(restored.tutorial_state==game.model.tutorial_state,"tutorial metadata roundtrip exact")
 check(restored.tutorial_state.status==expected_status and restored.tutorial_state.step==expected_step,"interrupted step/status preserved")
 check(restored.coins==game.model.coins and restored.served==game.model.served and restored.items==game.model.items,"reload preserves economy and layout")
 return data
func close_game():
 for player in game.audio_players.values():player.stop();player.stream=null
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 for tween in get_processed_tweens():tween.kill()
 game.queue_free();await process_frame;await process_frame
func load_game(path:String):
 await close_game();LoadedMain.fixture=path;game=LoadedMain.new();root.add_child(game)
 game.set_process(false);game.illustration.set_process(false);game.tutorial.set_process(false);await settle()
func check_decorate_skip_rollback():
 var original_size=root.size
 root.size=Vector2i(1360,880);await settle()
 var guide=game.tutorial;var ui=game.compact_ui
 var items=game.model.items.duplicate(true);var groups=game.model.dining_sets.duplicate(true)
 var storage=game.model.storage.duplicate(true);var wallet=game.model.coins
 await click(game.edit_button)
 check(game.editing and guide.step()==State.DONE,"entering Decorate advances guide only in the draft")
 await click(ui.hud.edit_cancel)
 check(not game.editing and guide.active() and guide.step()==State.DECORATE,"Cancel still rolls back automatic guide progress without Skip")
 await click(game.edit_button)
 await click(guide.skip_button)
 check(game.editing and not guide.panel.visible and game.model.tutorial_state.status=="skipped","explicit Skip dismisses the guide without leaving Decorate")
 var table=items.filter(func(item):return item.kind=="table")[0]
 var top=game.illustration.iso(float(table.x)+.5,float(table.z)+.5,Dining.TABLE_HEIGHT)
 await mouse_move(top,false);await mouse_button(top,true);await mouse_button(top,false);await settle()
 check(game.selected_id==int(table.id),"normal selection hits the starter table")
 await click(ui.rotate_button)
 check(game.model.dining_sets!=groups,"normal Rotate changes the draft group")
 await click(ui.store_button)
 check(game.model.get_item(int(table.id)).is_empty() and game.model.storage.dining_sets.size()==1,"normal Store moves the entire draft set")
 check(game.model.place("plant",3,6) and game.model.coins==wallet-game.model.price_of("plant"),"draft purchase charges the wallet before Cancel")
 # A background save during Decorate must reflect the same choices as Cancel.
 snapshot()
 var reopened=Model.new()
 check(reopened.load_save("user://synthetic-tutorial.json"),"interrupted decoration save reopens")
 check(reopened.tutorial_state.get("status")=="skipped" and reopened.tutorial_state.get("step")==State.DECORATE,"save keeps dismissal at the pre-edit step")
 check(reopened.items==items and reopened.dining_sets==groups and reopened.storage==storage and reopened.coins==wallet,"save excludes the draft layout and purchase")
 await click(ui.hud.edit_cancel)
 check(not game.editing and not guide.active() and not guide.panel.visible and guide.step()==State.DECORATE,"explicit Skip survives Cancel but draft guide progress does not")
 check(game.model.items==items and game.model.dining_sets==groups and game.model.storage==storage and game.model.coins==wallet,"Cancel restores layout, grouped storage and wallet despite Skip")
 reload_state("skipped",State.DECORATE)
 game.compact_ui.show_help();await settle()
 await click(guide.help_entry)
 check(guide.active() and guide.step()==State.DECORATE,"Help deliberately resumes at the pre-edit guide step")
 root.size=original_size;await settle()

func check_completed_replay_cancel():
 root.size=Vector2i(1360,880);await settle()
 var guide=game.tutorial
 var completed=game.model.tutorial_state.duplicate(true)
 check(completed.status=="completed" and guide.step()==State.COMPLETE,"complete a real tutorial before testing a replay")
 await click(game.edit_button)
 game.compact_ui.show_help();await settle();await click(guide.help_entry)
 check(game.editing and guide.active() and guide.step()==State.STAFF,"Help Replay starts a fresh guide inside Decorate")
 await click(guide.skip_button)
 check(game.editing and not guide.active(),"Skip dismisses that draft replay")
 await click(game.compact_ui.hud.edit_cancel)
 check(not game.editing and not guide.active() and game.model.tutorial_state==completed and guide.help_entry.text=="Replay tutorial","Cancel preserves earlier completion and the Help Replay action")
 game.compact_ui.show_help();await settle();await click(guide.help_entry)
 check(guide.active() and guide.step()==State.STAFF,"Replay after rollback starts the guide instead of its final card")

func check_skip_from_older_cafe():
 var guide=game.tutorial
 var initial_served=game.model.served
 check(game.model.tutorial_state.is_empty(),"old café starts without tutorial metadata")
 await click(game.edit_button)
 game.compact_ui.show_help();await settle();await click(guide.help_entry)
 check(game.editing and guide.active(),"old café can start the guide from Help in Decorate")
 await click(guide.skip_button)
 await click(game.compact_ui.hud.edit_cancel)
 check(not game.editing and not guide.active() and game.model.tutorial_state=={"format":State.FORMAT,"status":"skipped","step":State.OPEN,"baseline_served":initial_served},"explicit Skip retains valid metadata without draft progress for an old café")

func geometry(label:String):
 var guide=game.tutorial;var inset=game.compact_ui.hud._safe_insets();var bounds=Rect2(inset.x,inset.y,root.size.x-inset.x-inset.z,root.size.y-inset.y-inset.w);var panel=guide.panel.get_global_rect()
 check(bounds.encloses(panel),label+" tutorial fits viewport")
 var content=guide.content_rect()
 var visible_controls=[guide.copy,guide.progress]
 for button in [guide.skip_button,guide.next_button,guide.finish_button]:
  if button.visible:visible_controls.append(button)
 for control in visible_controls:
  check(content.encloses(control.get_global_rect()),label+" text/action inside actual opaque padded interior")
 check(guide.copy.get_theme_font_size("font_size")>=16,label+" cue remains readable16px")
 check(panel.size.y<=95,label+" compact hint height")
 check(not panel.intersects(game.compact_ui.hud.layout_host.get_global_rect()),label+" toolbar unobscured")
 if guide.target_control!=null:
  check(not panel.intersects(guide.target_control.get_global_rect()),label+" real action target unobscured")
  check(guide.target_rect.encloses(guide.target_control.get_global_rect()),label+" highlight tracks actual control")
 layouts.append({"label":label,"panel":str(panel),"target":str(guide.target_rect),"tray":str(game.compact_ui.shop_ui.browse_rect())})
 if game.editing:check(not panel.intersects(game.compact_ui.shop_ui.browse_rect()),label+" catalogue controls unobscured")
 for button in [guide.skip_button,guide.next_button,guide.finish_button]:
  if button.visible:check(button.size.x>=44 and button.size.y>=44,label+" visible action target at least44 by44")
# Coordinate-only receipt for the fresh exported-Web gate. The browser uses
# its own empty origin, ordinary clock, and real controls, never this save.
func web_geometry(name:String,action:Control=null):
 var previous_size=root.size
 root.size=Vector2i(1360,880);await settle()
 var bounds=game.tutorial.panel.get_global_rect()
 var stage={"guide":[bounds.position.x,bounds.position.y,bounds.size.x,bounds.size.y],"text":game.tutorial.copy.text,"step":game.tutorial.step()}
 if action!=null:
  var center=action.get_global_rect().get_center()
  stage["point"]=[center.x,center.y]
  if name=="return":
   var cancel=game.compact_ui.hud.edit_cancel
   var cancel_center=cancel.get_global_rect().get_center()
   check(cancel.is_visible_in_tree() and not action.get_global_rect().has_point(cancel_center),"Web Cancel is separate from Apply")
   stage["cancel"]=[cancel_center.x,cancel_center.y]
  if name in ["payment","complete"]:
   check(stage.point==web_layout.stages.order.point,"Web "+name+" keeps the same primary center across open and closed saves")
  check(action.is_visible_in_tree() and Rect2(Vector2.ZERO,Vector2(root.size)).has_point(center),"Web "+name+" action is a visible real control")
 check(game.tutorial.panel.is_visible_in_tree(),"Web "+name+" guide is visible")
 web_layout.stages[name]=stage
 root.size=previous_size;await settle()
func run():
 check(OS.get_user_data_dir().begins_with(OS.get_environment("XDG_DATA_HOME")),"isolated generated profile")
 root.size=Vector2i(390,844)
 game=Main.new();root.add_child(game);game.set_process(false);game.illustration.set_process(false);game.tutorial.set_process(false)
 await settle()
 var guide=game.tutorial
 check(game.fresh_start and guide.active() and guide.step()==State.OPEN,"genuine fresh startup enrolls")
 check(not game.model.operating_open and not game.paused,"first guide explicitly waits for Open")
 check(game.model.served==0 and game.model.total_earned==0,"tutorial grants no starter payment")
 var original_items=game.model.items.duplicate(true);var initial_coins=game.model.coins
 web_layout["initial_coins"]=initial_coins
 await web_geometry("open",game.business_button)
 for view in [Vector2i(344,680),Vector2i(390,844),Vector2i(566,360),Vector2i(640,480),Vector2i(844,390),Vector2i(1360,880)]:
  root.size=view;await settle();geometry("open "+str(view));await capture("open-%dx%d"%[view.x,view.y])
 root.size=Vector2i(390,844);await settle()
 await check_card_releases()
 reload_state("active",State.OPEN)
 for frame in 20:game._process(.1);guide.sync()
 check(guide.step()==State.OPEN and game.model.customers.is_empty(),"time alone cannot advance Open")
 # Unrelated controls work; no modal input trap.
 await click(game.pause_button);check(game.paused and guide.step()==State.OPEN,"pause remains usable without advancing")
 await click(game.pause_button)
 await click(game.business_button,true)
 check(game.model.operating_open and guide.step()==State.STAFF,"real touch on Open advances")
 await click(game.edit_button,true)
 await click(guide.skip_button,true)
 check(game.editing and not guide.active(),"touch Skip leaves the decoration draft open")
 await click(game.compact_ui.hud.edit_cancel,true)
 check(not game.editing and not guide.panel.visible and not guide.active(),"touch Cancel keeps the guide dismissed")
 game.compact_ui.show_help();await settle();await click(guide.help_entry,true)
 check(guide.active() and guide.step()==State.STAFF,"Help resumes at Meet your team after touch Cancel")
 await web_geometry("staff",game.compact_ui.staff_access)
 await capture("02-meet-team-mobile")
 await click(game.compact_ui.staff_access,true)
 check(game.compact_ui.staff_panel.panel.visible and guide.step()==State.STAFF_DONE,"real Staff tap advances")
 await web_geometry("staff_done",game.compact_ui.staff_panel.done_button)
 for view in [Vector2i(344,680),Vector2i(390,844),Vector2i(566,360),Vector2i(844,390),Vector2i(1360,880)]:
  root.size=view;await settle();geometry("staff "+str(view));await capture("staff-%dx%d"%[view.x,view.y])
 root.size=Vector2i(390,844);await settle()
 await click(game.compact_ui.staff_panel.done_button,true)
 check(not game.compact_ui.staff_panel.panel.visible and guide.step()==State.DECORATE,"Staff Done introduces Decorate before any waiting")
 await check_decorate_skip_rollback()
 await web_geometry("decorate",game.edit_button)
 await capture("03-try-decorate-mobile")
 await click(game.edit_button,true)
 check(game.editing and guide.step()==State.DONE,"real Decorate tap advances")
 await web_geometry("return",game.edit_button)
 await check_drag_release()
 for view in [Vector2i(344,680),Vector2i(390,844),Vector2i(566,360),Vector2i(844,390),Vector2i(1360,880)]:
  root.size=view;await settle();geometry("decorate "+str(view));await capture("decorate-%dx%d"%[view.x,view.y])
 root.size=Vector2i(390,844);await settle()
 await click(game.edit_button,true)
 check(not game.editing and guide.step()==State.ORDER,"real Done exits Decorate and starts the service explanation")
 await click(game.edit_button,true)
 check(game.saving_reveal==null and not game.editing,"touch skips the reveal without reopening Decorate")
 await web_geometry("order",guide.next_button)
 reload_state("active",State.ORDER)
 await load_game("user://synthetic-tutorial.json");guide=game.tutorial
 check(not game.fresh_start and guide.active() and guide.step()==State.ORDER and game.model.operating_open,"actual scene reload resumes interrupted order step")
 # Paused/closed service cannot block reading or mutate gameplay through Next.
 await click(game.pause_button);await click(game.business_button)
 check(game.paused and not game.model.operating_open and guide.next_button.visible,"service explanation remains available paused and closed")
 var before_next=gameplay_snapshot();var primary_points={}
 for view in [Vector2i(344,680),Vector2i(390,844),Vector2i(566,360),Vector2i(844,390),Vector2i(1360,880)]:
  root.size=view;await settle();geometry("service explanation "+str(view));await capture("service-%dx%d"%[view.x,view.y])
  primary_points[view]=guide.next_button.get_global_rect().get_center()
 await click(guide.next_button,true)
 check(guide.step()==State.PAYMENT and guide.next_button.visible,"real Next advances explanation without receiving an order")
 reload_state("active",State.PAYMENT)
 await load_game("user://synthetic-tutorial.json");guide=game.tutorial
 check(guide.step()==State.PAYMENT and guide.next_button.visible,"old format-1 payment step resumes as an explanation")
 # Pause is intentionally a session control, not saved tutorial metadata.
 if not game.paused:await click(game.pause_button)
 await check_tip_targets(guide.next_button,primary_points)
 root.size=Vector2i(390,844);await settle();geometry("checkout explanation");await capture("checkout-explanation-mobile")
 await click(guide.next_button,true)
 check(guide.step()==State.COMPLETE and guide.finish_button.visible and game.model.served==0,"Next makes Done available before any meal or payment")
 check(game.paused and not game.model.operating_open,"Next preserves pause and admissions state")
 check(gameplay_snapshot()==before_next,"Next and reload preserve all economy, service, staff and layout state")
 await check_tip_targets(guide.finish_button,primary_points)
 geometry("explanation completion");await capture("tutorial-ready-mobile")
 await web_geometry("complete",guide.finish_button)
 var balance=game.model.coins
 await click(guide.finish_button,true)
 check(not guide.active() and not guide.panel.visible and not guide.pointer.visible,"Done dismisses the guide without waiting for gameplay")
 check(game.model.coins==balance and game.model.served==0 and game.model.total_earned==0,"tutorial completion grants no reward or fake meal")
 guide.next();guide.finish();check(game.model.coins==balance and game.model.served==0,"repeated Next/Done is harmless after completion")
 reload_state("completed",State.COMPLETE)
 # Genuine natural-service regression is independent of tutorial completion.
 await click(game.pause_button);await click(game.business_button)
 check(not game.paused and game.model.operating_open,"ordinary service resumes only through real controls")
 # No spawn calls, guest phase writes, service timer rewinds or payment seeds.
 var seconds=0.0
 for frame in range(3000):
  game._process(.1);guide.sync();seconds+=.1
  if not game.model.customers.is_empty():
   if not times.has("first_guest_created"):times.first_guest_created=seconds
   var phase=str(game.model.customers[0].phase)
   if phase not in phases:
    phases.append(phase);times[phase]=seconds
    if phase in ["ordering","eating","checkout_walk","paying"]:await settle();await capture("real-"+phase+"-mobile")
  if game.model.served>0:break
  if frame%100==0:await process_frame
 await settle()
 check(game.model.served>0 and not guide.active(),"ordinary guest journey and actual checkout work after the tutorial is dismissed")
 check("ordering" in phases and "eating" in phases and "paying" in phases,"real order, meal and checkout phases witnessed")
 check(game.model.total_earned==game.model.MEAL_PAYMENT*game.model.served,"only real meal payments credited")
 check(game.model.items==original_items,"onboarding never edits or purchases furniture")
 times.first_payment=seconds;await capture("natural-payment-after-tutorial")
 balance=game.model.coins
 reload_state("completed",State.COMPLETE)
 # Legacy format-1 waiting steps become explanations without auto-skipping
 # even if the old baseline has already been passed by genuine gameplay.
 var completed_state=game.model.tutorial_state.duplicate(true)
 for legacy_step in [State.ORDER,State.PAYMENT]:
  game.model.tutorial_state=State.read({"format":1,"status":"active","step":legacy_step,"baseline_served":0});guide.sync()
  check(guide.step()==legacy_step and guide.next_button.visible,"legacy waiting step remains reviewable with Next")
  snapshot();guide.sync()
  check(guide.step()==legacy_step and game.model.served>0,"natural payment never auto-skips explanatory cards")
  game.save_recovery_blocked=true;guide.next()
  check(guide.step()==legacy_step,"recovery guard blocks tutorial metadata writes")
  game.save_recovery_blocked=false;guide.sync()
  if legacy_step==State.PAYMENT:await web_geometry("payment",guide.next_button)
  var live_before=gameplay_snapshot();guide.next()
  check(gameplay_snapshot()==live_before,"Next does not advance genuine in-flight service or payroll")
 game.model.tutorial_state=completed_state;guide.sync()
 reload_state("completed",State.COMPLETE)
 # Replay is ordinary Help UI; completed/old saves never enroll automatically.
 game.compact_ui.show_help();await settle()
 check(not guide.panel.visible and guide.help_entry.text=="Replay tutorial","Help offers replay without overlay collision")
 await click(guide.help_entry,true)
 check(guide.active() and guide.step()==State.STAFF,"replay honors already-open café")
 check(int(game.model.tutorial_state.baseline_served)==game.model.served,"replay preserves compatible baseline metadata without requiring payment")
 await click(guide.skip_button,true)
 check(not guide.active() and game.model.operating_open,"skip leaves normal open play")
 reload_state("skipped",State.STAFF)
 game.compact_ui.show_help();await settle();await click(guide.help_entry,true)
 check(guide.active() and guide.step()==State.STAFF,"Help resumes skipped progress")
 await click(guide.skip_button)
 # Missing or malformed optional metadata cannot damage an existing cafe.
 var saved=snapshot();saved.erase("tutorial")
 var f=FileAccess.open("user://synthetic-old-cafe.json",FileAccess.WRITE);f.store_string(JSON.stringify(saved));f.close()
 var old=Model.new();check(old.load_save("user://synthetic-old-cafe.json") and old.tutorial_state.is_empty(),"old save loads with no forced tutorial")
 saved.tutorial={"format":1,"status":"active","step":999,"baseline_served":0}
 f=FileAccess.open("user://synthetic-old-cafe.json",FileAccess.WRITE);f.store_string(JSON.stringify(saved));f.close()
 check(old.load_save("user://synthetic-old-cafe.json") and old.tutorial_state.is_empty(),"invalid optional tutorial fails open without corrupting valid café")
 check(State.read({"format":1,"status":"active","step":0.5,"baseline_served":0}).is_empty(),"fractional metadata rejected")
 for format_tag in ["1",{},true]:
  check(State.read({"format":format_tag,"status":"active","step":State.OPEN,"baseline_served":0}).is_empty(),"non-numeric tutorial format is ignored without a script error")
 # Repeated skip cannot turn an open cafe closed or pay a second reward.
 guide.skip();guide.skip();check(game.model.operating_open and game.model.coins==balance,"repeated dismissal is idempotent")
 var final_coins=game.model.coins
 await load_game("user://synthetic-tutorial.json");guide=game.tutorial
 check(not guide.active() and not guide.panel.visible and guide.help_entry.text=="Resume tutorial","actual reload keeps skipped guide dismissed")
 await load_game("user://synthetic-old-cafe.json");guide=game.tutorial
 check(not game.fresh_start and not guide.active() and game.model.operating_open,"existing player scene is not auto-enrolled or closed")
 await check_skip_from_older_cafe()
 await close_game();game=Main.new();root.add_child(game);game.set_process(false);game.illustration.set_process(false);game.tutorial.set_process(false);await settle();guide=game.tutorial
 check(guide.skip_button.text=="Skip & open","first-step skip discloses Open action")
 await click(guide.skip_button,true)
 check(not guide.active() and game.model.operating_open and not game.paused,"first-step Skip opens normal play explicitly")
 check(game.model.coins==initial_coins and game.model.served==0,"first-step Skip creates no customer or reward")
 var skip_seconds=0.0
 for frame in range(1000):
  game._process(.1);skip_seconds+=.1
  if not game.model.customers.is_empty() and str(game.model.customers[0].phase)=="ordering":break
  if frame%100==0:await process_frame
 check(not game.model.customers.is_empty() and str(game.model.customers[0].phase)=="ordering","Skip reaches a naturally arriving seated guest without tutorial intervention")
 times.skip_first_seated_guest=skip_seconds
 await keyboard_guide()
 await check_completed_replay_cancel()
 var result={"checks":checks,"failures":failures,"phases":phases,"times":times,"initial_coins":initial_coins,"final_coins":final_coins,"captures":captures,"layouts":layouts,"web_layout":web_layout,"player_save_used":false}
 var output=OS.get_environment("LL_UI_RESULT")
 if output!="":
  var result_file=FileAccess.open(output,FileAccess.WRITE);result_file.store_string(JSON.stringify(result,"\t"));result_file.close()
 print("INTERACTIVE_TUTORIAL_RESULT ",JSON.stringify(result))
 await close_game();quit(0 if failures.is_empty() else 1)
