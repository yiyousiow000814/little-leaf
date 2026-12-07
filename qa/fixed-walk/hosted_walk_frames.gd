extends SceneTree

class Fixture extends "res://scripts/main.gd":
 func _load_startup():
  save_writes_suppressed=true
  fresh_start=true
  MinimalStart.apply(model)

var game:Fixture
var art:Node2D
var n:int=0
var t0:int=0
var samples:Array[int]=[]
var visual_count:int=0

func _initialize():run.call_deferred()

func pre(): t0=Time.get_ticks_usec()
func post():
 if n>10 and t0>0: samples.append(Time.get_ticks_usec()-t0)
 t0=0

func run():
 var args:=OS.get_cmdline_user_args()
 var candidate:bool="--qa-retained-walk" in args
 var headless:bool=DisplayServer.get_name()=="headless"
 var output:String=args[0]
 seed(42619)
 game=Fixture.new()
 root.add_child(game)
 await process_frame
 game.cafe_intro.finish()
 game.set_process(false)
 game.set_physics_process(false)
 art=game.illustration
 art.set_process(false)
 game.paused=false
 game.model.operating_open=true
 game.model.outside_queue.clear()
 game.model.customers.clear()
 game.model._spawn_walkers(1)
 if game.model.customers.size()!=1:
  printerr("Expected one actual guest, got ",game.model.customers.size())
  quit(4);return
 var guest=game.model.customers[0]
 guest.admitted=true
 guest.waiting=false
 guest.x=5.5
 guest.z=5.5
 guest.heading=Vector2.DOWN
 art.zoom=1.0
 art.pan_offset=Vector2.ZERO
 art.update_projection(false)
 art.pan_offset+=art.camera_play_rect().get_center()-art.iso(5.5,5.5)+Vector2(0.0,70.0)
 art.update_projection(false)
 if not headless:
  DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
  for i in 90:
   if art.furniture_art.static_atlas.is_ready() and art.head_atlas.is_ready() and art.moving_atlas.is_ready():break
   await process_frame
  if not art.furniture_art.static_atlas.is_ready() or not art.head_atlas.is_ready() or not art.moving_atlas.is_ready():
   printerr("Original atlases not ready");quit(5);return
  RenderingServer.frame_pre_draw.connect(pre)
  RenderingServer.frame_post_draw.connect(post)
 for i in 80:
  n=i
  game.animation_time=float(i)/60.0
  guest.z=5.5+i*0.018
  art.update_motion(1.0/60.0)
  if headless:
   if i==79:
    print("GUEST_FIXTURE ",JSON.stringify({"id":guest.id,"visual_guest_count":game.model.visual_customers().size(),"motion":art.motion.sample("guest_%s"%guest.id).blend,"casts":game.model.customers.size()}))
   continue
  art.queue_redraw()
  await process_frame
  await RenderingServer.frame_post_draw
  for node in art.native_object_nodes.values():
   if node.visible and node.generation==art.canvas_stream.frame_id and not node.contacts.is_empty() and int(node.contacts[0].id)==int(guest.id):visual_count+=1
  if i in [18,27,42,58,70,79]:
   var image:=root.get_texture().get_image()
   if image.save_png(output.path_join("walk-%03d.png"%i))!=OK:quit(6);return
 if headless:quit(0);return
 var sorted=samples.duplicate();sorted.sort()
 var body_counts={"full":art.qa_full_walk_draws,"fixed":art.qa_fixed_walk_draws}
 print("SCREEN_WALK ",JSON.stringify({"frames":80,"visible_guest_receipts":visual_count,"callback_counts":body_counts,"draw_interval_samples":sorted.size(),"draw_interval_median_us":sorted[sorted.size()/2] if not sorted.is_empty() else -1}))
 quit(0 if visual_count>60 and (art.qa_fixed_walk_draws>60 and art.qa_full_walk_draws==0 if candidate else art.qa_full_walk_draws>60 and art.qa_fixed_walk_draws==0) else 7)
