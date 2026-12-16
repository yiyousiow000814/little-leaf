extends Node
## One camera and scene-owned actor pool per qualified café.
## Roles lease owned signed casts; they never allocate a render target.
const Gate=preload("res://scripts/characters/shared_actor_slot_admission.gd")
const Dress=preload("res://scripts/characters/daybook_wardrobe.gd")
const Cast=preload("res://scripts/characters/action_cast.gd")
const STATION=&"daybook"
const BODY=&"body"
const MAX_ACTIVE=4
const MAX_CASTS=10
var cell:=Vector2i(128,200)
var viewport:SubViewport
var camera:Camera3D
var game
var admission=Gate.new()
var scene_epoch:=1
var provider_epoch:=1
var atlas_id:=-1
var enabled:=true
var owners:Dictionary={}
var index:Dictionary={}
var anchors:Dictionary={}
var casts:Dictionary={}
var _prepared_serial:=-1
var _staged_members:Dictionary={}
var _pending_bodies:Dictionary={}
var _pending_entries:Array=[]
var rendered:=0
var errors:Array[String]=[]
var sensor:=false

func mount(owner)->bool:
	if not is_instance_valid(owner) or owner.get("shared_actor_pool")!=self or get_parent()!=owner or is_instance_valid(viewport):return false
	if not is_instance_valid(owner.illustration) or owner.save_recovery_blocked:return false
	if not preload("res://scripts/characters/daybook_imported_native_binding.gd").allow():return false
	game=owner
	viewport=SubViewport.new()
	viewport.name="SharedSignedActorSheet"
	viewport.size=Vector2i(cell.x*MAX_ACTIVE,cell.y+96)
	viewport.own_world_3d=true
	viewport.transparent_bg=true
	viewport.msaa_3d=Viewport.MSAA_DISABLED
	viewport.gui_disable_input=true
	viewport.handle_input_locally=false
	viewport.render_target_clear_mode=SubViewport.CLEAR_MODE_ALWAYS
	viewport.render_target_update_mode=SubViewport.UPDATE_DISABLED
	add_child(viewport)
	camera=Camera3D.new()
	viewport.add_child(camera)
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect=Camera3D.KEEP_HEIGHT
	camera.size=viewport.size.y*.5
	camera.near=.05
	camera.far=1200.
	var axis_z=Vector3(sqrt(3./8.),.5,sqrt(3./8.))
	camera.basis=Basis.looking_at(-axis_z,Vector3.UP)
	camera.position=camera.basis.z*540.
	camera.current=true
	var env=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color.TRANSPARENT
	env.ambient_light_source=Environment.AMBIENT_SOURCE_DISABLED
	env.reflected_light_source=Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode=Environment.TONE_MAPPER_LINEAR
	camera.environment=env
	var sun=DirectionalLight3D.new()
	viewport.add_child(sun)
	sun.basis=Basis.looking_at(-Vector3(-.222470805,.788760006,.573030889),Vector3.UP)
	sun.light_color=Color.WHITE
	sun.light_energy=.08
	sun.light_angular_distance=rad_to_deg(.21)
	sun.shadow_enabled=false
	atlas_id=viewport.get_texture().get_rid().get_id()
	return paint_enabled() and admission.bind(self,scene_epoch,provider_epoch,atlas_id,Callable(self,"_publish"))

func signed_cast(fit: StringName,shared:AnimationLibrary,appearance:AnimationLibrary):
	if not paint_enabled() or not Dress.OUTFITS.has(fit) or casts.size()>=MAX_CASTS:return null
	var garment=Dress.new()
	var scene=garment.make(fit)
	if scene==null:return null
	var rig=scene.get_node(Dress.OUTFITS[fit][1])
	var sk:Skeleton3D=rig.get_node("Skeleton3D")
	var actor=Cast.new()
	if sk.get_bone_count()!=16:
		scene.free();return null
	for i in sk.get_bone_count():sk.set_bone_pose(i,Transform3D.IDENTITY)
	if not actor.bind(rig,shared,appearance):
		scene.free();return null
	var anchor=Node3D.new()
	anchor.visible=false
	viewport.add_child(anchor)
	anchor.add_child(scene)
	var id:=anchor.get_instance_id()
	casts[id]=anchor
	anchor.tree_exiting.connect(_cast_exiting.bind(id),CONNECT_ONE_SHOT)
	return {"actor":actor,"sk":sk,"anchor":anchor,"fit":fit,"grip":{},"garment":garment,
		"tag":&"","idx":-1,"facing":-1,"delta":Vector2.ZERO}

func _cast_exiting(id:int):
	if not casts.has(id):return
	var anchor:Node3D=casts[id]
	for tag in owners.keys():
		if is_same(owners[tag],anchor):retire(tag,anchor)
	casts.erase(id)

func foot(i:int)->Vector2:
	return anchors.get(i,Vector2(70,152))

func pin(i:int,origin:Vector2)->bool:
	if i<0 or i>=MAX_ACTIVE or i not in index.values() or anchors.has(i) or not Rect2(Vector2.ZERO,Vector2(cell)).grow(-2.).has_point(origin):return false
	anchors[i]=origin
	return true

func region(i:int)->Rect2:
	return Rect2(Vector2(i*cell.x,0),Vector2(cell))

func target(i:int)->Vector3:
	var offset=region(i).position+foot(i)-Vector2(viewport.size)*.5
	return (camera.basis.x*offset.x-camera.basis.y*offset.y)*.5

func acquire(tag,owner:Node3D)->int:
	if not is_instance_valid(owner) or not casts.has(owner.get_instance_id()) or not is_same(casts[owner.get_instance_id()],owner):return -1
	var key:=StringName(tag)
	if key==&"":return -1
	if owners.has(key):return index[key] if is_same(owners[key],owner) else -1
	for old in owners.values():
		if is_same(old,owner):return -1
	for i in MAX_ACTIVE:
		if not index.values().has(i):
			index[key]=i
			owners[key]=owner
			return i
	return -1

func retire(tag,owner:Node3D)->bool:
	var key:=StringName(tag)
	if not owners.has(key) or not is_same(owners[key],owner):return false
	anchors.erase(index[key])
	index.erase(key)
	owners.erase(key)
	return true

func paint_enabled()->bool:
	return enabled and is_instance_valid(viewport) and viewport.is_inside_tree() and not viewport.disable_3d and not viewport.is_queued_for_deletion() and viewport.get_camera_3d()==camera

func paint_slot_valid(tag,owner:Node3D,i:int)->bool:
	var key:=StringName(tag)
	return is_instance_valid(owner) and casts.has(owner.get_instance_id()) and owner.is_inside_tree() and owner.is_visible_in_tree() and index.get(key,-1)==i and i in anchors and is_same(owners.get(key),owner)

func restore_scene():
	if not paint_enabled():return
	scene_epoch+=1
	_prepared_serial=-1
	_staged_members.clear()
	_pending_bodies.clear()
	_pending_entries.clear()
	admission.restore(self,scene_epoch,provider_epoch,atlas_id)

func stage_role_pose(serial:int,player):
	_prepared_serial=-1
	_staged_members.clear()
	if not paint_enabled() or game.editing or game.paused or game.save_recovery_blocked:return
	if not admission.begin_frame(self,scene_epoch,provider_epoch,serial):return
	var actors:Dictionary=player.follow.roles.duplicate()
	for n in player.active:
		var role=player.active[n].role
		if actors.has(role.tag):return
		actors[role.tag]=role
	if actors.is_empty():return
	var asks=[]
	var views=[]
	var staged={}
	var artist=game.illustration
	for label in actors:
		var cast=actors[label]
		if not paint_slot_valid(label,cast.anchor,cast.idx):return
		var staff:=str(label).begins_with("staff_")
		var id:=int(str(label).get_slice("_",1))
		var model_actor:Dictionary=game.staff_states[id] if staff else game.Checkout.guest_by_id(game.model,id)
		if model_actor.is_empty():return
		var raw:=StringName("staff_%s"%id if staff else "guest_%s"%model_actor.id)
		var pos:Vector2=model_actor.pos if staff else game.Checkout.point(model_actor)
		var inside:=staff or (pos.x>=0. and pos.y>=0.)
		var shown:Vector2=artist._render_position(str(raw),pos) if inside else pos
		var projected:Vector2=artist.iso(shown.x,shown.y)
		var station=game.model.get_item(player.number)
		if station.get("kind")!="register" or int(station.get("rot",-1))!=player.turn:return
		var lease:=StringName(str([raw,cast.anchor.get_instance_id(),player.number,station.x,station.z,station.rot,model_actor.get("checkout_ticket",-1),model_actor.get("checkout_token",model_actor.get("job_token",-1))]))
		var pose:=StringName(str([serial,cast.actor._current,cast.fit,player.pose_tick]))
		var joint:Vector2=player._joint(cast,cast.info.receive if staff else cast.info.offer)
		var basic:Dictionary={"actor_key":raw,"lease":lease,"pose":pose,"anchor":projected,"scene":scene_epoch,"provider":provider_epoch}
		asks.append(basic.merged({"parts":[BODY],"contacts":[&"pouch_contact"]}))
		views.append(basic.merged({"slot":cast.idx,"frame":serial,"atlas":atlas_id,"regions":{BODY:Rect2i(region(cast.idx))},"joints":{&"pouch_contact":joint}}))
		staged[raw]=cast.idx
	if not admission.submit_role_group(serial,STATION,asks) or not admission.offer_role_group(serial,STATION,views):return
	_prepared_serial=serial
	_staged_members=staged

func preview_role_paint(frame:int,serial:int,visible:Array)->bool:
	if not paint_enabled() or serial!=_prepared_serial:return false
	return STATION in admission.preview_visible_frame(self,scene_epoch,provider_epoch,serial,frame,true,visible)

func paint_incomplete(frame:int,serial:int,got:Array,expected:Array):
	errors.append("Visible group incomplete at %d/%d; %s not %s"%[frame,serial,got,expected])

func commit_visible_paint(frame:int,serial:int,group:Dictionary):
	if not paint_enabled() or serial!=_prepared_serial:return
	_pending_bodies=group
	_pending_entries.clear()
	for tag in group:
		var region=group[tag]
		_pending_entries.append({"actor_key":StringName(region.raw),"part":BODY,"anchor":region.root.origin})
	var result=admission.commit_visible_frame(self,scene_epoch,provider_epoch,serial,frame,true,_pending_entries)
	if STATION not in result:errors.append("Actual emission failed the exact staged role-group seal at %d/%d"%[frame,serial])
	_pending_entries.clear()
	_pending_bodies={}

func _publish(_canvas:int,serial:int,groups:Dictionary)->bool:
	if not paint_enabled() or not groups.has(STATION) or groups.size()!=1:return false
	var by_raw:Dictionary=groups[STATION]
	if _pending_bodies.size()!=by_raw.size():return false
	for tag in _pending_bodies:
		var body=_pending_bodies[tag]
		var raw:=StringName(body.raw)
		if not by_raw.has(raw) or body.serial!=serial or body.slot!=by_raw[raw].slot or Rect2i(body.src)!=by_raw[raw].regions[BODY]:return false
	viewport.render_target_update_mode=SubViewport.UPDATE_ONCE
	rendered+=1
	return true

func _exit_tree():
	admission.release(self)
