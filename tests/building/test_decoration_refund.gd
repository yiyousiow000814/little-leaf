extends SceneTree
const Model=preload("res://scripts/core/cafe_model.gd")
const Start=preload("res://scripts/minimal_start.gd")
const Plan=preload("res://scripts/gameplay/cafe_edit_plan.gd")
class TestMain extends "res://scripts/main.gd":
 var saves=0
 var save_success=true
 func _load_startup():save_writes_suppressed=true;fresh_start=true;MinimalStart.apply(model)
 func _save():saves+=1;return save_success
var checks=0
var failures=[]
var observations=[]
func check(ok:bool,label:String):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func fresh():
 var m=Model.new();Start.apply(m);m.coins=10000;return m
func _initialize():run.call_deferred()
func run():
 if not "saveguard" in OS.get_user_data_dir():printerr("Use isolated generated profile");quit(2);return
 var baseline="--refund-baseline" in OS.get_cmdline_user_args()
 for spec in [["table_set",280,140],["table_set_cottage",420,210],["table_set_retro",1200,600],["table_set_refined",3600,1800],["plant",45,22]]:
  for seat in [false,true] if str(spec[0]).begins_with("table_set") else [false]:
   var m=fresh();var wallet=m.coins;var id=m._next_item_id
   if not baseline:m.begin_decoration_session()
   check(m.place(spec[0],3,6),"purchase "+str(spec)+": "+m.last_error)
   var selected=id+1 if seat else id;var paid=wallet-m.coins
   var expected=int(spec[2]) if baseline else paid
   check(m.logical_refund(selected)==expected,"current-session quote for "+str(spec[0]))
   check(m.move(selected,5,6,1),"move and rotate: "+m.last_error)
   for i in 3:m.rebuild_dining_sets()
   check(m.logical_refund(selected)==expected and m.coins==wallet-paid,"move/rotate/rebuild preserve receipt")
   check(m.remove(selected),"sell succeeds")
   observations.append({"kind":spec[0],"purchase":paid,"refund_before_done":m.coins-wallet+paid,"wallet_loss":wallet-m.coins})
   check(m.coins==wallet-paid+expected,"exact refund once")
   var after=m.coins;check(not m.remove(selected) and m.coins==after,"second sale cannot credit")
 if baseline:
  print("DECORATION_REFUND_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"observations":observations,"baseline":true}));quit(0 if failures.is_empty() else 1);return
 for mode in ["open","divider","individual"]:loose_dining_edits(mode)
 var m=fresh();m.begin_decoration_session();var wallet=m.coins
 check(m.logical_refund(6)==70,"old starter retains140 basis and70 quote")
 var id=m._next_item_id;check(m.place("table_set",3,6),"new set")
 m.begin_decoration_session();check(m.logical_refund(id)==280,"idempotent entry keeps receipts")
 var planner=Plan.new();var receipt=planner.prepare(m,"plant",-1,0,Vector2i(8,6));var pending_id=m._next_item_id
 check(receipt.ok,"plant preview")
 check(m.get_item(pending_id).is_empty() and not m.decoration_purchases.has(pending_id),"preview does not purchase")
 planner.invalidate();check(m.coins==wallet-280 and m.logical_refund(id)==280,"cancel preview preserves receipt")
 receipt=planner.prepare(m,"plant",-1,0,Vector2i(8,6));check(planner.commit(m,receipt),"planner commits once")
 check(m.logical_refund(pending_id)==m.price_of("plant"),"planner publishes receipt")
 check(not planner.commit(m,receipt),"duplicate receipt rejected")
 wallet=m.coins;check(not m.place("plant",8,6) and m.coins==wallet,"overlap does not charge")
 check(not m.remove(int(m.items.filter(func(i):return i.kind=="stove")[0].id)) and m.coins==wallet and m.logical_refund(id)==280,"essential sale failure preserves eligibility")
 check(m.save("user://interrupted-decoration.json"),"autosave")
 check(m.logical_refund(id)==280,"saving retains live session")
 var loaded=Model.new();check(loaded.load_save("user://interrupted-decoration.json"),"interrupted save loads")
 check(not loaded.decoration_session_active and loaded.decoration_purchases.is_empty(),"reload finalizes session")
 check(loaded.coins==10000 and loaded.get_item(id).is_empty() and loaded.logical_refund(6)==70,"reload restores session baseline wallet and furniture")
 check(not m.load_save("user://missing-decoration.json") and m.logical_refund(id)==280,"failed load keeps receipt")
 check(m.load_save("user://interrupted-decoration.json") and m.get_item(id).is_empty(),"same-object load clears draft and receipt")
 loaded.begin_decoration_session();check(loaded.logical_refund(id)==0,"reentry cannot resurrect interrupted purchase")
 var stale=Plan.new();receipt=stale.prepare(loaded,"plant",-1,0,Vector2i(9,6));loaded.finish_decoration_session();wallet=loaded.coins
 check(not stale.commit(loaded,receipt) and loaded.coins==wallet,"Done rejects stale preview")
 m=fresh();m.begin_decoration_session();id=m._next_item_id;wallet=m.coins
 check(m.place("table_set",3,6),"Done purchase");m.finish_decoration_session();m.finish_decoration_session()
 check(m.logical_refund(id)==140 and m.dining_set_for(id).paid_cost==280,"Done keeps paid basis")
 m.begin_decoration_session();check(m.remove(id+1) and m.coins==wallet-140,"later sale refunds50 percent")
 m=fresh();m.begin_decoration_session();id=m._next_item_id;wallet=m.coins
 check(m.place("plant",3,6) and m.remove(id,false) and m.coins==wallet-m.price_of("plant"),"no-refund removal consumes receipt")
 check(not m.decoration_purchases.has(id) and m.logical_refund(id)==0,"removed item no entitlement")
 m=fresh();id=m._next_item_id;check(m.place("table",2,1),"old loose table")
 m.begin_decoration_session();check(m.place("chair",2,2),"new chair joins old table")
 check(m.logical_refund(id)==90,"mixed group old table50 plus new chair40")
 wallet=m.coins;check(m.remove(id+1) and m.coins==wallet+90 and m.decoration_purchases.is_empty(),"mixed group credits once")
 m=fresh();m.begin_decoration_session();m.included_bin_pending=true;id=m._next_item_id;wallet=m.coins
 check(m.place("bin",3,6) and m.logical_refund(id)==0,"free included bin has zero session refund")
 check(m.remove(id) and m.coins==wallet,"free item cannot produce current-session money")
 m.reset_new();check(not m.decoration_session_active and m.decoration_purchases.is_empty(),"new profile clears session")
 # Reset a nonempty receipt ledger, then reuse the exact physical ID.
 m=fresh();m.begin_decoration_session();id=m._next_item_id;check(m.place("plant",3,6),"reset case eligible odd-priced plant")
 check(m.logical_refund(id)==45 and not m.decoration_purchases.is_empty(),"reset starts with nonempty receipt")
 Start.apply(m);check(not m.decoration_session_active and m.decoration_purchases.is_empty() and m._next_item_id==id,"fresh profile clears nonempty receipt and reuses counter")
 check(m.place("plant",3,6) and m.logical_refund(id)==22,"reused ID outside session cannot inherit45 refund")
 # Included free bin retains explicitly approved existing resale after Done.
 m=fresh();m.begin_decoration_session();m.included_bin_pending=true;id=m._next_item_id;check(m.place("bin",3,6),"free bin Done fixture")
 check(m.logical_refund(id)==0,"included bin0 before Done");m.finish_decoration_session();check(m.logical_refund(id)==32,"included bin existing32 after Done")
 # New stove purchases have no upgrade level; base furnishing receipts are unchanged.
 m=fresh();m.begin_decoration_session();id=m._next_item_id;wallet=m.coins
 check(m.place("stove",3,6) and not m.get_item(id).has("level") and m.coins==wallet-220,"stove220 purchase has no upgrade level")
 check(m.logical_refund(id)==220 and m.remove(id) and m.coins==wallet,"sale refunds new stove base220 once")
 # Failed removal of the eligible NEW item retains its receipt until unblocked.
 m=fresh();m.begin_decoration_session();id=m._next_item_id;wallet=m.coins;check(m.place("stove",3,6),"eligible new stove")
 var old_stove=int(m.items.filter(func(i):return i.kind=="stove" and int(i.id)!=id)[0].id)
 check(m.remove(old_stove),"remove old stove with new usable replacement")
 wallet=m.coins;check(not m.remove(id) and m.coins==wallet and m.logical_refund(id)==220,"essential guard rejects eligible new item atomically")
 check(m.place("stove",8,6),"unblock essential guard")
 wallet=m.coins;check(m.remove(id) and m.coins==wallet+220,"unblocked eligible sale credits once")
 m=fresh();m.begin_decoration_session();id=m._next_item_id;check(m.place("table_set",3,6),"eligible in-use group")
 m.customers.append({"table_id":id,"chair_id":id+1});wallet=m.coins
 check(not m.remove(id+1) and m.coins==wallet and m.logical_refund(id)==280,"in-use guard retains eligible receipt")
 m.customers.clear();check(m.remove(id+1) and m.coins==wallet+280,"unblocked group sale credits once")
 m=fresh();m.begin_decoration_session();id=m._next_item_id;check(m.place("plant",3,6),"malformed load receipt")
 var malformed=FileAccess.open("user://malformed-decoration.json",FileAccess.WRITE);malformed.store_string("not json");malformed.close();wallet=m.coins
 check(not m.load_save("user://malformed-decoration.json") and m.coins==wallet and m.logical_refund(id)==45,"malformed load retains current receipt")
 m.coins=44;var next_id=m._next_item_id;var ledger=m.decoration_purchases.duplicate(true)
 check(not m.place("plant",8,6) and m.coins==44 and m._next_item_id==next_id and m.decoration_purchases==ledger,"insufficient funds no receipt charge or ID")
 m.coins=10000;var stale_sale=Plan.new();var stale_receipt=stale_sale.prepare(m,"plant",-1,0,Vector2i(8,6))
 check(stale_receipt.ok and m.remove(id),"sale between preview and commit")
 wallet=m.coins;check(not stale_sale.commit(m,stale_receipt) and m.coins==wallet and m.decoration_purchases.is_empty(),"stale planner after sale cannot republish spent receipt")
 session_transactions()
 var game=TestMain.new();root.add_child(game);game.set_process(false);game.paused=true;await process_frame
 game._toggle_edit();check(game.editing and game.model.decoration_session_active,"controller Decorate enters session")
 id=game.model._next_item_id;game.model.coins=10000;check(game.model.place("table_set",3,6),"controller purchase")
 game._cancel_selection();check(game.model.logical_refund(id)==280,"selection cancel keeps receipt")
 var before=game.saves;game.save_success=false;game._toggle_edit()
 check(not game.editing and not game.model.decoration_session_active and game.model.logical_refund(id)==140 and game.saves==before+1,"Done finalizes even when requested save fails")
 game._toggle_edit();check(game.model.logical_refund(id)==140,"controller reentry normal resale")
 var original=game.model.items.duplicate(true);wallet=game.model.coins
 game.selected_id=id;game._sell()
 check(game.model.get_item(id).is_empty() and game.selected_id<0 and game.compact_ui.hud.has_edit_action(),"top X remains enabled after sale clears selection")
 game.compact_ui.hud.cancel_edit_action()
 check(not game.editing and game.model.items==original and game.model.coins==wallet,"top X restores sold furniture and funds and exits")
 game.compact_ui.hud.cancel_edit_action()
 check(game.model.items==original and game.model.coins==wallet,"repeated X cannot restore or refund twice")
 # The existing generated profile keeps the real controller; its save override counts writes.
 game.save_success=true
 root.size=Vector2i(1360,880)
 # Close through normal controller logic; the test's input target is the Decorate toolbar.
 if game.model.operating_open:game._toggle_business()
 check(not game.model.operating_open,"sell-all fixture closes the café before pointer tests")
 await mixed_edits_and_finish(game,Vector2i(844,390),false)
 await mixed_edits_and_finish(game,Vector2i(844,390),true)
 await sell_all_and_finish(game,Vector2i(1360,880),false)
 await sell_all_and_finish(game,Vector2i(390,844),false)
 await sell_all_and_finish(game,Vector2i(390,844),true)
 for player in game.audio_players.values():player.stop();player.stream=null
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 game.queue_free();await process_frame
 print("DECORATION_REFUND_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"observations":observations,"player_save_used":false,"interrupted_session":"baseline restored on successful reload"}))
 quit(0 if failures.is_empty() else 1)

func loose_dining_edits(mode:String):
 var m=Model.new()
 var chair=m.get_item(9)
 chair.x=8;m.rebuild_dining_sets()
 if mode=="individual":chair.paid_cost=0
 m.begin_decoration_session()
 if mode=="divider":check(preload("res://tests/fixtures/legacy_partition.gd").install(m,"x",6,6),"isolate the two loose pieces")
 check(m.move(9,6,6,1),"move the loose chair beside the table")
 var ids=[8,9] if mode=="open" else [9]
 var amount=70 if mode=="open" else (20 if mode=="divider" else 0)
 check(m.logical_members(9)==ids and m.logical_refund(9)==amount,mode+" movement respects the edge and individual basis")
 m.finish_decoration_session()
 var loaded=Model.new();var path="user://edited-chair-"+mode+".json"
 check(m.save(path) and loaded.load_save(path) and loaded.logical_members(9)==ids,mode+" association survives reload")
 for action in ["buy","set","move","turn","remove"]:
  loaded.begin_decoration_session()
  var label=mode+" after "+action
  match action:
   "buy":check(loaded.place("plant",3,6),label+" a plant")
   "set":check(loaded.place("table_set",4,6),label+" a complete set")
   "move":check(loaded.move(10,3,6,0),label+" a plant")
   "turn":check(loaded.move(10,1,1,1),label+" a plant")
   "remove":check(loaded.remove(10),label+" a plant")
  check(loaded.logical_members(9)==ids and loaded.dining_set_for(6)==m.dining_set_for(6),label+" keeps the same owners")
  var wallet=loaded.coins;var plan=Plan.new()
  var sale=plan.prepare_sell(loaded,9,Plan.Context.DECORATE)
  check(sale.ok and sale.refund==amount and plan.commit(loaded,sale) and not plan.commit(loaded,sale) and loaded.coins==wallet+amount,label+" pays the quote once")
  check(loaded.get_item(9).is_empty() and loaded.get_item(8).is_empty()==(mode=="open"),label+" removes only the selected ownership")
  check(loaded.cancel_decoration_session() and loaded.coins==m.coins and loaded.dining_sets==m.dining_sets,label+" Cancel restores the original groups and wallet")

func click_toolbar(game:TestMain,button:Control):
 game._update_ui()
 for _frame in range(4):await process_frame
 var center=button.get_global_rect().get_center()
 var motion=InputEventMouseMotion.new();motion.position=center;motion.global_position=center;root.push_input(motion,true)
 for pressed in [true,false]:
  var event=InputEventMouseButton.new();event.position=center;event.global_position=center;event.button_index=MOUSE_BUTTON_LEFT;event.pressed=pressed;root.push_input(event,true)
 for _frame in range(4):await process_frame
func mixed_edits_and_finish(game:TestMain,view:Vector2i,apply:bool):
 root.size=view
 var model=game.model
 var tiles:Array[Vector2i]=[]
 for z in model.depth:
  for x in model.width:
   if model.can_place("plant",x,z):tiles.append(Vector2i(x,z))
 check(tiles.size()>=3,"mixed session has three legal furniture tiles")
 if tiles.size()<3:return
 var sell_id:int=model._next_item_id
 check(model.place("plant",tiles[0].x,tiles[0].y),"mixed session starts with a sellable plant")
 var baseline=model.items.duplicate(true)
 var wallet:int=model.coins
 var saves:int=game.saves
 var buy_id:int=model._next_item_id
 await click_toolbar(game,game.edit_button)
 check(model.place("plant",tiles[1].x,tiles[1].y),"mixed session contains a purchase")
 check(model.move(buy_id,tiles[2].x,tiles[2].y,2),"mixed session contains a move and rotation")
 game.selected_id=sell_id;game._sell()
 check(model.get_item(sell_id).is_empty(),"mixed session contains a controller sale")
 var draft=model.items.duplicate(true)
 var draft_wallet:int=model.coins
 await click_toolbar(game,game.edit_button if apply else game.compact_ui.hud.edit_cancel)
 check(not game.editing and not model.decoration_session_active,"toolbar finishes the mixed session")
 check(model.items==(draft if apply else baseline) and model.coins==(draft_wallet if apply else wallet) and game.saves==saves+int(apply),"toolbar applies or restores the full mixed session exactly once")
 if not apply:model.remove(sell_id)

func sell_all_and_finish(game:TestMain,view:Vector2i,apply:bool):
 root.size=view
 game.settings.hide()
 var ui=game.compact_ui
 ui._hide_popups()
 ui.cancel_modal_pointer()
 var label=str(view)+(" sell all / Apply" if apply else " sell all / Cancel")
 var model=game.model
 var baseline=model.items.duplicate(true)
 var groups=model.dining_sets.duplicate(true)
 var wallet:int=model.coins
 var next_id:int=model._next_item_id
 var saves:int=game.saves
 var had_register_unplaced:bool=model.register_unplaced
 await click_toolbar(game,game.edit_button)
 var ready:bool=game.editing and model.decoration_session_active and model.closed_build_ready() and not baseline.is_empty()
 check(ready,label+" starts a real closed, idle Decorate session (editing=%s, session=%s, open=%s, idle=%s, items=%d)"%
  [game.editing,model.decoration_session_active,model.operating_open,model.closed_build_ready(),baseline.size()])
 if not ready:return
 var expected_wallet=wallet
 # Seed only the selected ID; the normal controller sells the item or linked set.
 for _sale in baseline.size():
  if model.items.is_empty():break
  var id:int=model.items[0].id
  var count:int=model.items.size()
  game.selected_id=id
  expected_wallet+=model.logical_refund(id)
  game._sell()
  var sold:bool=model.get_item(id).is_empty() and model.items.size()<count and model.coins==expected_wallet and game.selected_id<0
  check(sold,label+" controller sells %d once and clears selection"%id)
  if not sold:break
 var empty_draft:bool=model.items.is_empty() and model.dining_sets.is_empty() and game.editing and model.decoration_session_active
 check(empty_draft,label+" sale of the last item leaves the transaction open")
 if not empty_draft:return
 var cancel:Button=ui.hud.edit_cancel
 check(not ui.context.visible and cancel.is_visible_in_tree() and not cancel.disabled,label+" toolbar X remains available without an item context")
 await click_toolbar(game,game.edit_button if apply else cancel)
 check(not game.editing and not model.decoration_session_active and not cancel.visible,label+" toolbar pointer finishes Decorate")
 if apply:
  check(model.items.is_empty() and model.dining_sets.is_empty() and model.coins==expected_wallet and model._next_item_id==next_id and game.saves==saves+1,label+" Apply commits all sales and keeps the refund exactly once")
 else:
  check(model.items==baseline and model.dining_sets==groups and model.coins==wallet and model._next_item_id==next_id and model.register_unplaced==had_register_unplaced and game.saves==saves,label+" X restores exact furnishings, linked sets, wallet and IDs")

func session_transactions():
 var m=fresh();check(m.place("table_set",8,6),"baseline second dining group for legal old sale");var original=m.items.duplicate(true);var wallet=m.coins;var next_id=m._next_item_id
 m.begin_decoration_session();m.begin_decoration_session()
 check(m.place("plant",3,6),"session place")
 check(m.move(next_id,5,6,2),"session move and rotate")
 check(m.remove(next_id),"session sale of new plant")
 check(m.remove(6),"session sale of old dining group")
 check(m.cancel_decoration_session() and m.items==original and m.coins==wallet and m._next_item_id==next_id,"cancel restores complete layout wallet and ID baseline")
 check(not m.cancel_decoration_session() and m.items==original and m.coins==wallet,"duplicate cancel no money or state change")
 m.begin_decoration_session();check(m.place("plant",3,6),"apply plant")
 check(m.remove(6),"apply old group sale");var draft=m.items.duplicate(true);wallet=m.coins
 m.finish_decoration_session();m.finish_decoration_session()
 check(m.items==draft and m.coins==wallet and not m.cancel_decoration_session(),"apply preserves sales and purchases exactly once")
 check(m.save("user://applied-decoration.json"),"apply durable save")
 var loaded=Model.new();check(loaded.load_save("user://applied-decoration.json") and loaded.items==draft and loaded.coins==wallet,"apply reload preserves draft")
 m.begin_decoration_session();check(m.remove(next_id),"later sale")
 check(not m.save("user://absent-directory/save.json") and m.decoration_session_active,"failed baseline persistence retains cancelable draft")
 check(m.cancel_decoration_session() and m.items==draft and m.coins==wallet,"cancel after failed persistence restores applied baseline")
 # A generated empty-room fixture reproduces selling the last object without
 # weakening ordinary essential furniture/custody guards.
 m=fresh();m.items.clear();m.dining_sets.clear();m.items.append({"id":99,"kind":"plant","x":3,"z":6,"rot":0});m._next_item_id=100
 # Clearing the synthetic register also restores its matching pending entitlement.
 m.cashiers=0;m.included_checkout_pending=true;m.duty_targets.cashier=0;m.duty_counts.cashier=0
 original=m.items.duplicate(true);wallet=m.coins;m.begin_decoration_session()
 check(m.remove(99) and m.items.is_empty(),"sell-all generated room empties")
 check(m.save("user://sell-all-interrupted.json"),"save during sell-all: "+m.last_error)
 loaded=Model.new();check(loaded.load_save("user://sell-all-interrupted.json") and loaded.items==original and loaded.coins==wallet,"reload interruption keeps original last item and wallet")
 check(m.cancel_decoration_session() and m.items==original and m.coins==wallet,"cancel restores sell-all")
 m.begin_decoration_session();check(m.remove(99),"sell-all for apply");wallet=m.coins;m.finish_decoration_session()
 check(m.save("user://sell-all-applied.json"),"applied empty room saves: "+m.last_error)
 check(loaded.load_save("user://sell-all-applied.json") and loaded.items.is_empty() and loaded.coins==wallet,"applied sell-all reload stays empty with one refund")
 m=fresh();m.coins=100000;original=m.items.duplicate(true);wallet=m.coins;m.begin_decoration_session()
 check(m.buy_parking() and m.parking_refund()==50000,"parking same-session paid refund unchanged")
 check(m.cancel_decoration_session() and not m.parking_owned and m.coins==wallet,"cancel restores parking and funds")
 m.begin_decoration_session();check(m.buy_parking(),"parking apply purchase");m.finish_decoration_session()
 check(m.parking_owned and m.parking_refund()==25000,"parking apply keeps existing half resale")
