extends SceneTree
const MAIN:=preload("res://scripts/main.gd")
const REQUESTED={"seats":30,"guests":30,"staff":22,"litter":12,"cars":64}
const SAVE:="user://little_leaf_cafe_layout_motion_v15.json"
const WARM:=32
const COUNT:=480
const STEP:=1.0/60.0
var game
var report:Dictionary={}
var errors:Array[String]=[]
var prev:Dictionary={}
var old_leaves:Dictionary={}
const SHAPE=preload("res://scripts/rendering/cafe_shape_2d.gd")
const NATIVE=preload("res://scripts/rendering/cafe_native_draw_node.gd")
var tot:Dictionary={}
var sampled:=0
var output:="user://retained-order-normal-census.json"
func _initialize():run.call_deferred()
func require(ok:bool,why:String)->bool:
 if not ok and not errors.has(why):errors.append(why)
 return ok
func add(d:Dictionary,k:String,n:=1):
 d[k]=int(d.get(k,0))+n
func finish(stage:String)->void:
 var out:=FileAccess.open(output,FileAccess.WRITE)
 report["stage"]=stage
 report["errors"]=errors
 report["samples"]=sampled
 report["all"]=tot
 report["game_save_absent"]=not FileAccess.file_exists(SAVE)
 if out!=null:
  out.store_string(JSON.stringify(report,"  "));out.close()
 print("RET_ORDER_CENSUS ",JSON.stringify(report))
 quit(0 if stage=="done" and errors.is_empty() and report.game_save_absent else 1)
func family(id:String)->String:
 return "indoor_staff" if id.begins_with("inside|staff_") else ("indoor_guest" if id.begins_with("inside|guest_") else ("street" if id.begins_with("street|") else ("bus" if id.begins_with("bus|") else "unqualified")))
func plain(v:Variant)->Variant:
 if v is Array:
  var values:Array=[]
  for child in v:values.append(plain(child))
  return values
 if v is Mesh:
  var surfaces:Array=[]
  for i in v.get_surface_count():surfaces.append([v.surface_get_primitive_type(i),v.surface_get_format(i),plain(v.surface_get_arrays(i))])
  return ["mesh",surfaces]
 if v is Texture2D:return ["texture",v.resource_path if not v.resource_path.is_empty() else str(v.get_instance_id()),v.get_size()]
 if v is ShaderMaterial:
  var uniforms:Dictionary={}
  for field in v.get_property_list():
   var name:String=field.name
   if name.begins_with("shader_parameter/"):uniforms[name]=plain(v.get_shader_parameter(name.trim_prefix("shader_parameter/")))
  return ["shader",v.shader.resource_path if v.shader!=null and not v.shader.resource_path.is_empty() else (str(v.shader.get_instance_id()) if v.shader!=null else ""),uniforms]
 # Keep unsupported dynamic resources distinct; never assert their payloads are equivalent.
 if v is Resource:return ["opaque_resource",str(v.get_instance_id())]
 return v
func leaves(n,root_node:bool)->Array:
 var nested:Array=[]
 for x in n.shapes:
  if not x.visible:continue
  if x.get_script()==NATIVE:nested.append(leaves(x,false))
  elif x.get_script()==SHAPE:nested.append(["shape",x.draw_method,plain(x.draw_arguments),x.transform,x.self_modulate,x.modulate,plain(x.material)])
  else:nested.append(["unknown",x.get_instance_id()])
 return ["group",null if root_node else n.transform,n.self_modulate,n.modulate,plain(n.material),plain(n.resources),nested]
func paint_key(n)->String:
 var h:=HashingContext.new()
 h.start(HashingContext.HASH_SHA256)
 h.update(var_to_bytes(leaves(n,true)))
 return h.finish().hex_encode()
func without_progress(input:Array)->Array:
 var a:=input.duplicate(true)
 var payload:Array=a[0]
 if payload.size()<13:return a
 payload[9]=0
 if payload[12] is Dictionary:payload[12].erase("progress")
 return a
func consume(a,measure:bool,headless:bool)->void:
 var now:Dictionary=a.qa_order_rows
 var local:Dictionary={}
 var next_leaves:Dictionary={}
 var previous_slots:Dictionary={}
 for old_id:String in prev:
  previous_slots[prev[old_id][0]]=old_id
 for id:String in now:
  var q:Array=now[id]
  var n=q[1]
  var slot:int=q[0]
  var is_new:=not prev.has(id)
  var stationary:bool=not is_new and prev[id][0]==slot
  var appearance_same:bool=not is_new and prev[id][2]==q[2]
  var placement_same:bool=not is_new and prev[id][3]==q[3]
  var actor_key_same:bool=not is_new and prev[id][2][0]==q[2][0]
  var request:bool=q[4]!=q[5]
  # Independent present proof: no stamping painted revisions, no 'predicted draw' in graphical results.
  var drawn:=int(n.draw_count)-int(q[6]) if not headless else 0
  if not headless:
   require(n.generation==a.qa_order_generation and n.painted_revision==q[5] and drawn>=0,"actor was not certified in the current rendered generation")
  var reason: String
  if not request:
   reason="reused_placement_change" if appearance_same and not placement_same else "reused"
  elif id.begins_with("!"):
   reason="request_unqualified"
  elif is_new:
   reason="request_new_or_returning"
  elif not stationary and appearance_same:
   reason="request_order_only_known_displacement" if previous_slots.has(slot) and previous_slots[slot]!=id else "request_order_only_empty_or_nonactor_slot"
  elif not stationary:
   reason="request_order_and_content"
  elif not appearance_same:
   reason="request_content_same_slot"
  else:
   reason="request_same_identity_order_and_content"
  var f:=family(id)
  if not headless and f.begins_with("indoor_"):
   var tree_key:String=paint_key(n)
   next_leaves[id]=tree_key
   if drawn>0 and reason=="request_content_same_slot" and old_leaves.has(id):
    add(local,"leaf_comparable_same_slot")
    var unchanged:bool=old_leaves[id]==tree_key
    if unchanged:add(local,"leaf_unchanged_same_slot")
    if without_progress(prev[id][2])==without_progress(q[2]):
     add(local,"progress_only_same_slot")
     if unchanged:add(local,"progress_only_leaf_unchanged")
    add(local,f+".leaf_comparable_same_slot")
    if unchanged:add(local,f+".leaf_unchanged_same_slot")
  for scope in ["",f+"."]:
   add(local,scope+"actor_submissions")
   add(local,scope+reason)
   if request:
    add(local,scope+"total_requested")
    if not is_new and not appearance_same:
     add(local,scope+("changed_actor_key" if not actor_key_same else "changed_renderer_context_only"))
   if drawn>0:
    add(local,scope+"draw_total",drawn);add(local,scope+"draw_"+reason,drawn)
  if not headless and request and drawn==0:add(local,"requested_not_drawn")
 if measure:
  var visible:int=int(local.get("actor_submissions",0))
  report["max_submitted"]=maxi(report.get("max_submitted",0),visible)
  report["min_submitted"]=mini(report.get("min_submitted",99999),visible)
  for k in local:add(tot,k,local[k])
  sampled+=1
 prev=now
 old_leaves=next_leaves
func run():
 if not require("retained-order-normal-census" in OS.get_user_data_dir() and "--visual-qa" in OS.get_cmdline_user_args() and not FileAccess.file_exists(SAVE),"isolated synthetic no-save profile"):finish("profile");return
 var headless:=DisplayServer.get_name()=="headless"
 report["envelope"]={"display":DisplayServer.get_name(),"renderer":RenderingServer.get_current_rendering_driver_name(),"adapter":RenderingServer.get_video_adapter_name(),"native_completed":not headless}
 root.size=Vector2i(1360,880)
 seed(13017)
 game=MAIN.new()
 root.add_child(game)
 game.set_process(false);game.illustration.set_process(false)
 game.set_music_enabled(false);game.settings_controls.sfx_enabled=false
 if not headless:
  for i in range(360):
   if not game.startup_preparation_report.is_empty():break
   await RenderingServer.frame_post_draw
  var atlas:Dictionary=game.startup_preparation_report
  report["atlas"]=atlas
  if not require(atlas.get("ready",0)==3 and atlas.get("terminal_draws",0)>=4 and not atlas.get("timed_out",true),"three ready stock atlases"):finish("atlas");return
 # Let native introductory preparation finish before taking over the replay clock.
 for ready_frame in range(120):
  if not game.cafe_intro.preparing:break
  await process_frame
 if not require(not game.cafe_intro.preparing,"native intro preparation completed"):finish("prepare");return
 game.cafe_intro.finish()
 game.cafe_intro.set_process(false)
 if not build_fixture():finish("fixture");return
 for settle_frame in range(4):await process_frame
 game.paused=false
 var a=game.illustration
 a.qa_order_enabled=true
 for i in range(WARM+COUNT):
  await process_frame
  var old:int=a.canvas_stream.frame_id
  var before:float=game.animation_time
  game._process(STEP);a._process(STEP)
  if not require(absf(game.animation_time-before-STEP)<.0000002,"one active simulation tick per sample"):
   report["clock_diagnostic"]={"advanced":game.animation_time-before,"delta":game.effective_frame_delta(STEP),"paused":game.paused,"editing":game.editing,"save_recovery_blocked":game.save_recovery_blocked,"viewport_too_small":game.compact_ui.viewport_too_small,"intro_active":game.cafe_intro.active,"intro_preparing":game.cafe_intro.preparing}
   finish("clock");return
  if headless:a._draw()
  else:await RenderingServer.frame_post_draw
  if not require(a.canvas_stream.frame_id==old+1 and a.qa_order_generation==a.canvas_stream.frame_id and not a.canvas_stream.active,"one actual stock renderer stream for adjacent frame"):
   finish("frame_join");return
  if not require(not a.qa_order_rows.is_empty(),"native actor configurations observed"):finish("empty");return
  if i>0:consume(a,i>=WARM,headless)
 finish("done")

