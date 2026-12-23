extends SceneTree
const Model=preload("res://scripts/core/cafe_model.gd")
const Minimal=preload("res://scripts/minimal_start.gd")
const Main=preload("res://scripts/main.gd")
var checks=0
var failures=[]
func _initialize():run.call_deferred()
func check(ok:bool,label:String):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func run():
 check(OS.get_environment("XDG_DATA_HOME")!="" and OS.get_user_data_dir().begins_with(OS.get_environment("XDG_DATA_HOME")),"isolated synthetic profile")
 var model=Model.new()
 Minimal.apply(model)
 check(model.count_kind("bin")==0 and model.price_of("bin")<0,"no retired furniture or price in fresh cafe")
 check(not model.catalog.any(func(entry):return entry.kind=="bin"),"retired furniture absent from catalog")
 var coins=model.coins
 check(not model.place("bin",3,6) and model.coins==coins,"unknown product rejected without charge")
 check(not model.save_data().has("included_bin_pending"),"no obsolete entitlement in new saves")
 # A still-open older client can save its automatically deployed bin.
 var legacy=model.save_data().duplicate(true)
 legacy.items.append({"id":legacy.next_item_id,"kind":"bin","x":11,"z":7,"rot":0})
 legacy.next_item_id+=1
 legacy.included_bin_pending=false
 var path="user://retired-furniture-import-719.json"
 var file=FileAccess.open(path,FileAccess.WRITE)
 file.store_string(JSON.stringify(legacy))
 file.close()
 var loaded=Model.new()
 var ok=loaded.load_save(path)
 DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
 check(ok,"import older client's save: "+loaded.last_error)
 if ok:
  var saved=loaded.save_data()
  check(saved.items==model.save_data().items and saved.coins==coins,"only the retired item is discarded")
  check(saved.next_item_id==legacy.next_item_id and not saved.has("included_bin_pending"),"keep identity sequence without obsolete entitlement")
 var atlas=preload("res://scripts/rendering/moving_art_atlas.gd").new()
 check(atlas.regions.keys()==["tree"],"only the living tree is baked")
 var game=Main.new();game.process_mode=Node.PROCESS_MODE_DISABLED;root.add_child(game)
 check(game.save_writes_suppressed and game.fresh_start,"actual Main fresh-review caller suppresses original-save writes")
 check(game.model.count_kind("bin")==0,"fresh game has no retired furniture")
 game._toggle_edit();game._set_catalog_category("Cleaning");game._update_ui()
 check(not game.catalog_cards.has("bin"),"actual shop omits retired product")
 check(game.model.price_of("register")==0,"existing included checkout remains unchanged")
 for player in game.audio_players.values():player.stop();player.stream=null
 for tween in get_processed_tweens():tween.kill()
 game.queue_free();await process_frame
 print("STARTER_BIN_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"player_save_used":false}))
 quit(0 if failures.is_empty() else 1)
