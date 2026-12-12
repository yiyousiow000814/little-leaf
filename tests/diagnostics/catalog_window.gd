extends SceneTree
## Run in a staged tests project. Final user argument is 100, 1000 or 10000.
## Controller costs only. Frame intervals require a rendered surface.
const Main=preload("res://scripts/main.gd")
var game
var failures=[]
var metrics={}

func _initialize():
 run.call_deferred()

func check(condition:bool,detail:String):
 if not condition:
  failures.append(detail)
  printerr("FAIL ",detail)

func settle(frames=5):
 for frame in frames:await process_frame

func click(point:Vector2):
 var motion=InputEventMouseMotion.new()
 motion.position=point
 motion.global_position=point
 root.push_input(motion,true)
 for pressed in [true,false]:
  var event=InputEventMouseButton.new()
  event.position=point
  event.global_position=point
  event.button_index=MOUSE_BUTTON_LEFT
  event.pressed=pressed
  root.push_input(event,true)
 game._update_ui()
 await settle()

func floor_click(cell:Vector2i):
 var art=game.illustration
 art.update_projection()
 var point=art.iso(cell.x+.5,cell.y+.5)
 game.interaction._pan_by(art.camera_safe_rect().get_center()-point)
 point=art.iso(cell.x+.5,cell.y+.5)
 check(game._floor_cell(point)==cell and not game.interaction._over_ui(point),"exposed placement target")
 await click(point)

func counts():
 var slots=game.compact_ui.shop_ui.slots
 var images=0
 for slot in slots:
  if is_instance_valid(slot.card.get_child(0).get_child(0).get_child(0)):images+=1
 return {"slots":slots.size(),"art":images,"active":game.catalog_cards.size(),
  "nodes":int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),"bytes":OS.get_static_memory_usage()}

func journey(kind:String):
 var card=game.catalog_cards.get(kind)
 if card==null:
  check(false,"last product missing")
  return
 check(game.catalog_scroll.get_global_rect().grow(.5).encloses(card.get_global_rect()),"last product fully visible")
 check(card.accessibility_name==game.model.name_of(kind) and game.catalog_prices[kind].text=="45","recycled name and price")
 var wallet=game.model.coins
 var id=game.model._next_item_id
 await click(card.get_global_rect().get_center())
 check(game.selected_kind==kind,"pointer chose the current product")
 await floor_click(Vector2i(8,6))
 check(game.model.get_item(id).get("kind")==kind and game.model.coins==wallet-45,"one purchase")
 if game.model.get_item(id).is_empty():return
 game._cancel_selection()
 game.selected_id=id
 game._update_ui()
 await settle()
 await click(game.compact_ui.store_button.get_global_rect().get_center())
 check(game.model.stored_ids(kind)==[id] and game.model.coins==wallet-45,"pack once")
 game._set_catalog_mode("Storage")
 await settle()
 if not game.catalog_cards.has(kind):
  check(false,"stored product missing")
  return
 check(game.catalog_stock.get(kind)==1 and game.compact_ui.shop_ui.stock_counts[kind].text=="1","live quantity")
 await click(game.catalog_cards[kind].get_global_rect().get_center())
 check(game.selected_stored_id==id,"same identity from stock")
 await floor_click(Vector2i(7,6))
 check(game.model.get_item(id).get("x")==7 and game.model.stored_ids(kind).is_empty(),"restore at new location")
 check(game.model.coins==wallet-45 and not game.catalog_cards.has(kind),"no double charge or stale badge")
 game._set_catalog_mode("Shop")
 game._set_catalog_category("Decor")
 game._toggle_edit()
 check(not game.editing,"Apply completed: "+game.model.last_error)
 await create_timer(.4).timeout
 game._toggle_edit()
 await create_timer(.4).timeout
 game._cancel_selection()
 game.selected_id=id
 game._update_ui()
 await settle()
 check(game.compact_ui.remove_button.is_visible_in_tree() and not game.compact_ui.remove_button.disabled,"sale enabled: "+game.model.last_error)
 metrics.sale_quote=game._sell_quote()
 await click(game.compact_ui.remove_button.get_global_rect().get_center())
 check(game.model.get_item(id).is_empty() and game.model.coins==wallet-45+22,"sell at half paid cost after Apply: "+str([game.model.coins,wallet,game.model.get_item(id),game.model.last_error]))

func navigate(n:int):
 var shop=game.compact_ui.shop_ui
 var scroll=game.catalog_scroll
 var bar=scroll.get_h_scroll_bar()
 check(game.catalog_products.size()==n+5,"complete ordered Decor category")
 for i in n:
  if game.catalog_products[5+i]!="qa_leaf_"+str(i):
   check(false,"catalog order diverged at "+str(i))
   return
 check(bar.max_value>bar.page and game.catalog_cards.has("plant"),"first window")
 if not game.catalog_cards.has("plant"):return
 var previous=Input.emulate_touch_from_mouse
 Input.emulate_touch_from_mouse=true
 var point=scroll.get_global_rect().get_center()
 var down=InputEventScreenTouch.new()
 down.position=point
 down.index=0
 down.pressed=true
 Input.parse_input_event(down)
 Input.flush_buffered_events()
 await process_frame
 for step in 7:
  var drag=InputEventScreenDrag.new()
  drag.relative=Vector2(-35,0)
  point+=drag.relative
  drag.position=point
  drag.index=0
  Input.parse_input_event(drag)
  Input.flush_buffered_events()
  await process_frame
 await settle(16)
 var up=InputEventScreenTouch.new()
 up.position=point
 up.index=0
 up.pressed=false
 Input.parse_input_event(up)
 Input.flush_buffered_events()
 await create_timer(.65).timeout
 Input.emulate_touch_from_mouse=previous
 metrics.touch_scroll=scroll.scroll_horizontal
 check(scroll.scroll_horizontal>0 and game.selected_kind=="","touch drag scrolls without purchase")
 scroll.scroll_horizontal=0
 await settle()
 game.catalog_cards.plant.grab_focus()
 for i in 14:
  for pressed in [true,false]:
   var key=InputEventKey.new()
   key.pressed=pressed
   key.keycode=KEY_RIGHT
   root.push_input(key,true)
  await process_frame
 var focused=root.gui_get_focus_owner()
 check(focused!=null and focused==game.catalog_cards.get(game.catalog_products[14]),"focus across recycled slots")
 scroll.scroll_horizontal=roundi(15.7*shop.product_stride)
 await create_timer(.6).timeout
 check(scroll.scroll_horizontal==roundi(16*shop.product_stride),"rest on a whole card")
 for size in [Vector2i(844,390),Vector2i(390,844),Vector2i(1360,880)]:
  root.size=size
  await settle(8)
  check(shop.product_stride>0 and bar.max_value>bar.page,"scroll extent "+str(size))
  var first=roundi(scroll.scroll_horizontal/shop.product_stride)
  var kind=game.catalog_products[first]
  check(game.catalog_cards.has(kind) and scroll.get_global_rect().grow(.5).encloses(game.catalog_cards[kind].get_global_rect()),"visible anchor "+str(size))
 var limit=bar.max_value-bar.page
 metrics.jump_us=[]
 for fraction in [.5,1.0,0.0,1.0]:
  var t=Time.get_ticks_usec()
  scroll.scroll_horizontal=roundi(limit*fraction)
  metrics.jump_us.append(Time.get_ticks_usec()-t)
  await settle()
  check(game.catalog_cards.size()<=shop.product_page_items+5,"bounded active range")
 await journey("qa_leaf_"+str(n-1))

func run():
 var args=OS.get_cmdline_user_args()
 var profile=OS.get_environment("XDG_DATA_HOME")
 if not profile.contains("saveguard-") or not OS.get_user_data_dir().begins_with(profile+"/") or not "--visual-qa" in args or not "--fresh-review" in args or not "--skip-intro" in args or not "--skip-tutorial" in args or not args[-1] in ["100","1000","10000"]:
  quit(2)
  return
 root.size=Vector2i(1360,880)
 var n=int(args[-1])
 var pressure="--texture-pressure" in args
 if pressure and n!=10000:
  quit(2)
  return
 metrics.definitions=n
 var memory=OS.get_static_memory_usage()
 var nodes=Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
 var t=Time.get_ticks_usec()
 game=Main.new()
 for i in n:
  game.model.catalog.append({"kind":"qa_leaf_"+str(i),"name":"Leaf "+str(i),"price":45,"decor_art":ART[i%4] if pressure else "plant"})
 metrics.construct_us=Time.get_ticks_usec()-t
 t=Time.get_ticks_usec()
 root.add_child(game)
 game.set_process(false)
 metrics.startup_us=Time.get_ticks_usec()-t
 metrics.initial_nodes=Performance.get_monitor(Performance.OBJECT_NODE_COUNT)-nodes
 metrics.initial_bytes=OS.get_static_memory_usage()-memory
 t=Time.get_ticks_usec()
 game._toggle_edit()
 metrics.open_us=Time.get_ticks_usec()-t
 await create_timer(.4).timeout
 metrics.category_us=[]
 for category in ["Decor","Kitchen","Decor"]:
  t=Time.get_ticks_usec()
  game._set_catalog_category(category)
  metrics.category_us.append(Time.get_ticks_usec()-t)
  await settle()
 metrics.opened=counts()
 if pressure:await stress()
 await navigate(n)
 metrics.reopen_us=[]
 for i in 3:
  game._toggle_edit()
  await settle()
  t=Time.get_ticks_usec()
  game._toggle_edit()
  metrics.reopen_us.append(Time.get_ticks_usec()-t)
  await settle()
 metrics.final=counts()
 check(metrics.final.slots==metrics.opened.slots and metrics.final.art==metrics.opened.art,"stable pool across three reopens")
 for player in game.audio_players.values():
  player.stop()
  player.stream=null
 game.settings_controls.sfx_player.stop()
 game.settings_controls.sfx_player.stream=null
 for tween in get_processed_tweens():tween.kill()
 if pressure:
  for slot in game.compact_ui.shop_ui.slots:
   var holder=slot.card.get_node("ResourcePressure")
   if holder.texture!=null:retired.append(weakref(holder.texture))
 game.queue_free()
 await settle(2)
 for ref in retired:check(ref.get_ref()==null,"teardown retained a texture")
 metrics.failures=failures
 print("CATALOG_WINDOW ",JSON.stringify(metrics))
 quit(0 if failures.is_empty() else 1)

## Test-only pressure on real shelf slots. Original artwork remains procedural.
## A separate ImageTexture per binding models distinct 256 x 256 resources.
const ART=["plant","lamp","bookshelf","divider"]
var image_sources=[]
var retired=[]
var loaded=0
var pool_ids=[]
var seen_art={}

func binding_changed(slot,holder):
 if holder.texture!=null:
  retired.append(weakref(holder.texture))
  holder.texture=null
 if slot.kind=="" or not slot.card.is_visible_in_tree():return
 var index=ART.find(game.model.furniture_art_kind(slot.kind))
 if index<0:return
 holder.texture=ImageTexture.create_from_image(image_sources[index])
 holder.set_meta("product",slot.kind)
 loaded+=1

func pressure_setup():
 for source in ["wallet","staff","sign","music"]:
  var pixels=Image.new()
  check(pixels.load_png_from_buffer(FileAccess.get_file_as_bytes("res://assets/ui/wood_hud/"+source+".png"))==OK,"source")
  if pixels.is_compressed():pixels.decompress()
  pixels.resize(256,256)
  image_sources.append(pixels)
 for slot in game.compact_ui.shop_ui.slots:
  pool_ids.append(slot.card.get_instance_id())
  var holder=TextureRect.new()
  holder.mouse_filter=Control.MOUSE_FILTER_IGNORE
  holder.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
  # Carry a separate live resource without covering the original thumbnail.
  holder.visible=false
  slot.card.add_child(holder)
  holder.name="ResourcePressure"
  slot.card.visibility_changed.connect(binding_changed.bind(slot,holder))
  binding_changed(slot,holder)

func audit_pool():
 var shop=game.compact_ui.shop_ui
 var ids={}
 check(shop.slots.size()==pool_ids.size(),"pool grew after desktop warmup")
 for slot in shop.slots:
  check(slot.card.get_instance_id() in pool_ids,"card allocation after warmup")
  var icon=slot.card.get_child(0).get_child(0).get_child(0)
  var holder=slot.card.get_node("ResourcePressure")
  if slot.kind=="" or not slot.card.is_visible_in_tree():
   check(holder.texture==null,"inactive texture retained")
   continue
  var key=game.model.furniture_art_kind(slot.kind)
  check(icon.icon_kind==key,"recycled artwork identity")
  if key not in ART:continue
  seen_art[key]=true
  check(holder.texture!=null and holder.get_meta("product","")==slot.kind,"wrong texture binding")
  if holder.texture==null:continue
  var rid=holder.texture.get_instance_id()
  check(not ids.has(rid),"aliased resource")
  ids[rid]=true
  var bounds=icon.get_meta("thumbnail_visual_bounds",Rect2())
  check(bounds.has_area() and icon.get_meta("thumbnail_padded_slot",Rect2()).grow(.01).encloses(bounds),"out of slot "+slot.kind)
 for ref in retired:check(ref.get_ref()==null,"evicted resource still alive")
 retired.clear()
 metrics.peak=maxi(metrics.peak,ids.size())

func stress():
 metrics.peak=0
 metrics.cycles=[]
 pressure_setup()
 var scroll=game.catalog_scroll
 var bar=scroll.get_h_scroll_bar()
 for size in [Vector2i(844,390),Vector2i(390,844),Vector2i(1360,880)]:
  root.size=size
  await settle(8)
  for cycle in 4:
   for category in ["Kitchen","Decor"]:
    game._set_catalog_category(category)
    await settle(3)
    audit_pool()
   for fraction in [.0,.242,.5,.87,1.0,.51,.01,.0]:
    scroll.scroll_horizontal=roundi((bar.max_value-bar.page)*fraction)
    await settle(3)
    audit_pool()
   metrics.cycles.append([size.x,size.y,cycle,loaded,Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT),OS.get_static_memory_usage()])
 check(seen_art.size()==4 and loaded>400,"insufficient resource churn")
 metrics.bindings=loaded
 metrics.distinct=seen_art.keys()
 metrics.slots=pool_ids.size()
