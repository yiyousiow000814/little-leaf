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
var frame_gap:Array[float]=[]
var render_span:Array[float]=[]
var viewport_cpu:Array[float]=[]
var viewport_gpu:Array[float]=[]
var setup:Array[float]=[]
var draw_counts:Array[float]=[]
var poses:Array[float]=[]
var last_post:=0
var active_view:RID
var calibration_case:=""
const WARM=60
const SAMPLE=120
func stats(xs:Array[float])->Dictionary:
 if xs.is_empty():return {}
 var ordered=xs.duplicate();ordered.sort()
 var total:=0.0
 var positive:=0
 for x in ordered:
  total+=x
  if x>0.0:positive+=1
 return {"n":ordered.size(),"nonzero":positive,"mean":total/ordered.size(),"p50":ordered[ordered.size()/2],"p95":ordered[int(ceil(ordered.size()*0.95))-1],"p99":ordered[int(ceil(ordered.size()*0.99))-1],"max":ordered[-1]}


func _initialize():run.call_deferred()

func pre(): t0=Time.get_ticks_usec()
func post():
 var stop:=Time.get_ticks_usec()
 if n>=WARM and n<WARM+SAMPLE and t0>0:
  render_span.append(float(stop-t0)/1000.0)
  if last_post>0:frame_gap.append(float(stop-last_post)/1000.0)
  viewport_cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(active_view))
  viewport_gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(active_view))
  setup.append(RenderingServer.get_frame_setup_time_cpu())
  draw_counts.append(float(RenderingServer.viewport_get_render_info(active_view,RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)))
 t0=0
 last_post=stop

func run():
 var args:=OS.get_cmdline_user_args()
 var candidate:bool="--qa-retained-walk" in args
 var headless:bool=DisplayServer.get_name()=="headless"
 calibration_case=args[0]
 seed(42619)
 game=Fixture.new()
 root.add_child(game)
 await process_frame
 game.cafe_intro.finish()
 game.set_process(false)
 Engine.max_fps=0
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
  active_view=root.get_viewport_rid()
  RenderingServer.viewport_set_measure_render_time(active_view,true)
  RenderingServer.frame_pre_draw.connect(pre)
  RenderingServer.frame_post_draw.connect(post)
 for i in WARM+SAMPLE:
  n=i
  var u:=Time.get_ticks_usec()
  # Target remains fixed on screen after warmup. A sample driver only feeds
  # the existing renderer's visual motion solver, never the guest route or sort.
  if i<30:
   guest.z=5.5+i*0.018
   game.animation_time=float(i)/60.0
   art.update_motion(1.0/60.0)
  elif calibration_case=="A1":
   var key="guest_%s"%guest.id
   art.motion.update(key,Vector2(5.5,5.5+i*0.018),1.0/60.0)
  if i>=WARM and i<WARM+SAMPLE:poses.append(float(Time.get_ticks_usec()-u)/1000.0)
  if headless:
   if i==79:
    print("GUEST_FIXTURE ",JSON.stringify({"id":guest.id,"visual_guest_count":game.model.visual_customers().size(),"motion":art.motion.sample("guest_%s"%guest.id).blend,"casts":game.model.customers.size()}))
   continue
  art.queue_redraw()
  await process_frame
  await RenderingServer.frame_post_draw
  for node in art.native_object_nodes.values():
   if node.visible and node.generation==art.canvas_stream.frame_id and not node.contacts.is_empty() and int(node.contacts[0].id)==int(guest.id):visual_count+=1
 if headless:quit(0);return
 var counts={"full":art.qa_full_walk_draws,"fixed":art.qa_fixed_walk_draws}
 print("CALIBRATION ",JSON.stringify({"case":calibration_case,"arm":"candidate" if candidate else "stock","method":"llvmpipe Compatibility diagnostic","frame_post_wall_ms":stats(frame_gap),"pre_post_wall_ms":stats(render_span),"setup_cpu_api_ms":stats(setup),"viewport_cpu_api_ms":stats(viewport_cpu),"viewport_gpu_api_ms":stats(viewport_gpu),"draw_calls":stats(draw_counts),"motion_driver_wall_ms":stats(poses),"counts_including_warm":counts,"visible_guest_receipts":visual_count}))
 quit(0 if frame_gap.size()>=SAMPLE-2 and visual_count>WARM+SAMPLE else 7)
