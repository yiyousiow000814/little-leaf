extends SceneTree
## Temporary QA script for the complete authorized Godot project.
## Uses the actual world.tscn and actual footpath.advance for movement.
## Never creates a driver, teleports a car, or rotates the baked gate.
## Do not commit to production. See README for full-world limits.
var world
var spec:Dictionary
var logs:Dictionary={}
var samples_total=0
var space:PhysicsDirectSpaceState3D
var ray=PhysicsRayQueryParameters3D.new()
const STRICT_RISE=.15
func _initialize():run.call_deferred()
func v3(a:Array)->Vector3:return Vector3(float(a[0]),float(a[1]),float(a[2]))
func read_spec():
 var path=OS.get_environment("B23_ROUTES")
 if path.is_empty():
  path=get_script().resource_path.get_base_dir()+"/routes.json"
 assert(FileAccess.file_exists(path))
 spec=JSON.parse_string(FileAccess.get_file_as_string(path))
 assert(spec.routes.size()==8)
 print("B23_ROUTES_READY ",spec.routes.keys())
func points(rows:Array)->Array:
 var result=[]
 for p in rows:result.append(Vector2(float(p[0]),float(p[1])))
 return result
func finish(status:int):
 var path=OS.get_environment("B23_OUT")
 if path.is_empty():path="user://B23-full-world-qa.json"
 logs["total_samples"]=samples_total
 logs["walk_status"]="PASS" if status==0 else "HOLD"
 logs["overall_status"]="HOLD_GATE_AND_VEHICLES"
 var f=FileAccess.open(path,FileAccess.WRITE)
 if f:
  f.store_string(JSON.stringify(logs,"  "));f.close()
 print("B23_FULL_WORLD_OUT ",path," status ",status)
 quit(status)
func support(at:Vector3,above:float,below:float):
 ray.exclude=world.walk.cast.exclude
 ray.from=at+Vector3.UP*above
 ray.to=at-Vector3.UP*below
 var result=space.intersect_ray(ray)
 if result.is_empty() or absf(result.normal.y)<=.48:return null
 return result.position.y
func route(name:String,waypoints:Array)->bool:
 var walk=world.walk
 var samples=0;var max_step=0.;var travelled=0.
 for goal:Vector2 in waypoints:
  var start=Vector2(walk.foot.x,walk.foot.z)
  var count=maxi(1,ceili(start.distance_to(goal)/.08))
  for i in range(1,count+1):
   var at=start.lerp(goal,float(i)/float(count))
   var old:Vector3=walk.foot
   var dest=Vector3(at.x,old.y,at.y)
   # Independent real collider support check disallows a silent DEM fallback.
   var reported=support(dest,walk.STEP,.62)
   if reported==null:
    logs[name]={"pass":false,"reason":"no upward physics support","position":str(dest),"samples":samples}
    print("B23_FULL_HOLD ",name," ",logs[name]);return false
   if absf(float(reported)-old.y)>STRICT_RISE+.0001:
    logs[name]={"pass":false,"reason":"height over 15cm","position":str(dest),"delta":float(reported)-old.y,"samples":samples}
    print("B23_FULL_HOLD ",name," ",logs[name]);return false
   # This is the actual production walker advancement, not a transform substitute.
   if not walk.advance(Vector3(dest.x-old.x,0.,dest.z-old.z)):
    logs[name]={"pass":false,"reason":"actual footpath.advance denied","position":str(dest),"samples":samples}
    print("B23_FULL_HOLD ",name," ",logs[name]);return false
   if absf(walk.foot.y-old.y)>STRICT_RISE+.0001 or absf(walk.foot.y-float(reported))>.03:
    logs[name]={"pass":false,"reason":"actual walker height/support diverged","position":str(walk.foot),"samples":samples}
    print("B23_FULL_HOLD ",name," ",logs[name]);return false
   max_step=maxf(max_step,absf(walk.foot.y-old.y))
   travelled+=Vector2(walk.foot.x-old.x,walk.foot.z-old.z).length()
   samples+=1;samples_total+=1
   world.cam.position=walk.foot+Vector3.UP*walk.EYE
   world.update_lod()
   if samples_total%8==0:
    walk.refresh()
    await physics_frame
    space=world.get_world_3d().direct_space_state
 logs[name]={"pass":true,"position":str(walk.foot),"samples":samples,"max_abs_rise_m":max_step,"travelled_m":travelled,"visual_eye_1_7":str(walk.foot+Vector3.UP*1.7)}
 print("B23_FULL_WALK ",name," ",JSON.stringify(logs[name]))
 return true
func run():
 read_spec()
 if OS.get_cmdline_user_args().has("--b23-self-check"):
  print("B23_QA_SCRIPT_PARSE_ONLY")
  quit(0);return
 var scene=load("res://terrain/world.tscn")
 if scene==null:logs["startup"]="missing real world";finish(1);return
 world=scene.instantiate()
 root.add_child(world)
 # Suppress free-flight/route autoplay only; child streams keep their actual processing.
 world.set_process(false)
 assert(world.connected and world.has_node("places"),"Use actual connected /terrain/world.tscn, not town preview")
 var from=v3(spec.outside)
 world.manual=true
 world.cam.look_at_from_position(from+Vector3.UP*world.walk.EYE,v3(spec.gate)+Vector3.UP*world.walk.EYE)
 world.update_lod(true)
 var parking
 for i in 360:
  await process_frame
  parking=world.get_node_or_null("places/SnowgateParking")
  if parking and parking.find_children("*","StaticBody3D",true,false).size()>=4:
   if i>=30:break
 if parking==null:
  logs["startup"]="SnowgateParking not streamed";finish(1);return
 await physics_frame;await physics_frame
 space=world.get_world_3d().direct_space_state
 # Check the actual existing target interfaces rather than manufacturing them.
 var driveables={}
 for key in spec.car_anchors:
  var found=[]
  var at=v3(spec.car_anchors[key])
  for node in get_nodes_in_group("leaf_drivable"):
   if world.is_ancestor_of(node) and Vector2(node.global_position.x-at.x,node.global_position.z-at.z).length()<=.75:
    found.append(str(node.get_path()))
  driveables[key]=found
 var gates=[]
 for node in parking.find_children("*","Node3D",true,false):
  for pivot in spec.gate_pivots:
   if node.global_position.distance_to(v3(pivot))<.15:
    gates.append(str(node.get_path()))
 logs["capabilities"]={"nearby_leaf_drivable":driveables,"nodes_at_gate_pivots":gates,"driving":"HOLD: no matching authored working vehicle kit/control registration demonstrated; no test via teleport.","gate":"HOLD: baked leaves at fixed daytime pose; authored closed gap passes static actual-size capsule."}
 print("B23_REAL_INTERFACES ",JSON.stringify(logs["capabilities"]))
 var walk=world.walk
 assert(absf(walk.EYE-1.51)<.0001)
 assert(absf(walk.probe.shape.radius-.185)<.0001 and absf(walk.probe.shape.height-1.27)<.0001)
 walk.enter(from+Vector3.UP*walk.EYE)
 await physics_frame;await physics_frame
 walk.refresh()
 await physics_frame
 space=world.get_world_3d().direct_space_state
 ray.collision_mask=1|8;ray.hit_back_faces=true
 var initial=support(from,.4,1.)
 if initial==null or absf(float(initial)-from.y)>.15:
  logs["startup"]="initial real pavement collider differs; no spawn/teleport workaround";finish(1);return
 # Single, qualified initial spawn only. All following movement is actual advance().
 walk.foot=Vector3(from.x,float(initial),from.z)
 walk.spawn_retry=0.
 walk.remainder=Vector3.ZERO
 world.cam.position=walk.foot+Vector3.UP*walk.EYE
 var gate=v3(spec.gate);var bottom=v3(spec.bottom)
 if not await route("gate_in",[Vector2(gate.x,gate.z),Vector2(bottom.x,bottom.z)]):finish(1);return
 for key in spec.routes:
  var path=points(spec.routes[key])
  if not await route(key+"_in",path):finish(1);return
  var back=path.duplicate();back.reverse();back.pop_front();back.append(Vector2(bottom.x,bottom.z))
  if not await route(key+"_out",back):finish(1);return
 if not await route("gate_out",[Vector2(gate.x,gate.z),Vector2(from.x,from.z)]):finish(1);return
 print("B23_FULL_WALK_FINISHED (actual walker); gate and vehicle functional tests remain HOLD")
 finish(0)
