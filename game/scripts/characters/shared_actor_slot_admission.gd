extends RefCounted
## Admission/lifetime only. The café's one actor owner supplies pose views,
## actual painter entries and one atomic presentation callback. No Viewport,
## actor, texture, draw override or gameplay authority is created here.
const MAX_ACTORS := 104
const MAX_PARTS := 4
const ANCHOR_ERROR_SQUARED := 0.000001

var _owner: WeakRef
var _scene := -1
var _provider := -1
var _atlas := -1
var _present: Callable
var _frame := -1
var _draw := -1
var _sealed := true
var _requested_count := 0
var _dispatching := false
var _demand := {}
var _staged := {}
var _committed := {}

func _owns(owner: Object) -> bool:
	return is_instance_valid(owner) and _owner != null and is_same(_owner.get_ref(),owner)

func _wipe_frame():
	_sealed=true
	_requested_count=0
	_demand.clear()
	_staged.clear()
	_committed.clear()

## Idempotent for the same live owner. A different owner must not take over.
## present(draw, frame, views_by_group) may publish visible commands then
## arm its shared target once; false must publish no commands and not arm.
func bind(owner: Object, scene_epoch: int, provider_epoch: int, atlas_id: int, present: Callable) -> bool:
	if _dispatching or not is_instance_valid(owner) or not present.is_valid():return false
	if scene_epoch<=0 or provider_epoch<=0 or atlas_id<=0:return false
	if _owner!=null:
		return _owns(owner) and _scene==scene_epoch and _provider==provider_epoch and _atlas==atlas_id and _present==present
	_owner=weakref(owner)
	_scene=scene_epoch
	_provider=provider_epoch
	_atlas=atlas_id
	_present=present
	_frame=-1
	_draw=-1
	_wipe_frame()
	return true

## Restore, board replacement, or graphics loss invalidates every stamp.
## Keep the same owner, and require a genuinely advanced epoch.
func restore(owner: Object, scene_epoch: int, provider_epoch: int, atlas_id: int) -> bool:
	if _dispatching or not _owns(owner) or atlas_id<=0:return false
	if scene_epoch<_scene or provider_epoch<_provider or (scene_epoch==_scene and provider_epoch==_provider):return false
	if atlas_id!=_atlas and provider_epoch==_provider:return false
	_scene=scene_epoch
	_provider=provider_epoch
	_atlas=atlas_id
	_frame=-1
	_draw=-1
	_wipe_frame()
	return true

func release(owner: Object) -> bool:
	if _dispatching or not _owns(owner):return false
	_wipe_frame()
	_owner=null
	_present=Callable()
	_frame=-1
	_draw=-1
	return true

## Staging never arms; a newer scene-process frame may replace an unpainted
## plan. Do not use the retained canvas counter as the stage/animation clock.
func begin_frame(owner: Object, scene_epoch: int, provider_epoch: int, frame_id: int) -> bool:
	if _dispatching or not _owns(owner) or scene_epoch!=_scene or provider_epoch!=_provider or frame_id<=_frame:return false
	_wipe_frame()
	_frame=frame_id
	_sealed=false
	return true

func _open(frame_id: int) -> bool:
	return not _sealed and not _dispatching and _owner!=null and is_instance_valid(_owner.get_ref()) and frame_id==_frame

func _matches_epoch(scene: Variant, provider: Variant) -> bool:
	return scene is int and provider is int and scene==_scene and provider==_provider

static func _key(value: Variant) -> bool:
	return value is StringName and value!=&""

static func _keys(values: Variant, need_body: bool=false) -> bool:
	if not values is Array or values.size()>MAX_PARTS:return false
	var seen := {}
	for value in values:
		if not _key(value) or seen.has(value):return false
		seen[value]=true
	return not need_body or seen.has(&"body")

static func _point(value: Variant) -> bool:
	return value is Vector2 and value.is_finite()

static func _same_point(value: Variant, expected: Vector2) -> bool:
	return _point(value) and value.distance_squared_to(expected)<=ANCHOR_ERROR_SQUARED

## Each request: actor_key, lease, pose are opaque StringNames; anchor is the
## actual painter-space point, parts includes body, contacts names required joints.
## Requests also carry the current scene/provider epochs, not just a tick.
## Preserve the collector's raw key, e.g. guest_1.0 is not guest_1.
func submit_role_group(frame_id: int, group_key: StringName, requests: Array) -> bool:
	if not _open(frame_id) or group_key==&"" or _demand.has(group_key) or requests.is_empty() or _requested_count+requests.size()>MAX_ACTORS:return false
	var next := {}
	for r in requests:
		if not r is Dictionary or not _key(r.get("actor_key")) or not _key(r.get("lease")) or not _key(r.get("pose")) or not _point(r.get("anchor")):return false
		if not _matches_epoch(r.get("scene"),r.get("provider")):return false
		if not _keys(r.get("parts"),true) or not _keys(r.get("contacts")) or next.has(r.actor_key):return false
		next[r.actor_key]={"lease":r.lease,"pose":r.pose,"anchor":r.anchor,"parts":r.parts.duplicate(),"contacts":r.contacts.duplicate()}
	_demand[group_key]=next
	_requested_count+=next.size()
	return true

## A view describes the prepared pose, atlas slot and finite joints from
## this exact epoch and process serial; it is not proof the parent painted.
## Preparation alone must not activate any slot or mutate the presented pass.
func offer_role_group(frame_id: int, group_key: StringName, views: Array) -> bool:
	if not _open(frame_id) or not _demand.has(group_key) or _staged.has(group_key):return false
	var requests: Dictionary=_demand[group_key]
	if views.size()!=requests.size():return false
	var actual := {}
	var slots := {}
	for v in views:
		if not v is Dictionary or not _key(v.get("actor_key")) or actual.has(v.actor_key) or not requests.has(v.actor_key):return false
		var r: Dictionary=requests[v.actor_key]
		if not _matches_epoch(v.get("scene"),v.get("provider")) or not v.get("frame") is int or v.frame!=_frame or not v.get("atlas") is int or v.atlas!=_atlas:return false
		if not _key(v.get("lease")) or not _key(v.get("pose")) or v.lease!=r.lease or v.pose!=r.pose or not _same_point(v.get("anchor"),r.anchor):return false
		if not v.get("slot") is int or v.slot<0 or slots.has(v.slot):return false
		if not v.get("regions") is Dictionary or v.regions.size()!=r.parts.size() or not v.get("joints") is Dictionary:return false
		var regions := {}
		var joints := {}
		for part in r.parts:
			var crop = v.regions.get(part)
			if not crop is Rect2i or not crop.has_area() or crop.position.x<0 or crop.position.y<0:return false
			regions[part]=crop
		for joint in r.contacts:
			if not _point(v.joints.get(joint)):return false
			joints[joint]=v.joints[joint]
		slots[v.slot]=true
		actual[v.actor_key]={"actor_key":v.actor_key,"slot":v.slot,"lease":r.lease,"pose":r.pose,"anchor":r.anchor,"regions":regions,"joints":joints,"scene":_scene,"provider":_provider,"frame":_frame,"atlas":_atlas}
	_staged[group_key]=actual
	return true

## Cancel only the exact not-yet-committed group. Never retire the provider's
## actor or texture slot; those continue on the existing movement path.
func retire_role_group(owner: Object, scene_epoch: int, provider_epoch: int, frame_id: int, group_key: StringName, leases: Dictionary) -> bool:
	if not _owns(owner) or not _matches_epoch(scene_epoch,provider_epoch) or not _open(frame_id) or not _demand.has(group_key):return false
	var requested: Dictionary=_demand[group_key]
	if leases.size()!=requested.size():return false
	for key in requested:
		if leases.get(key)!=requested[key].lease:return false
	_requested_count-=requested.size()
	_demand.erase(group_key)
	_staged.erase(group_key)
	return true

## Only the real visible parent _draw may call this, after collecting stock
## entries but before consuming them. Entries contain raw actor_key, part and
## anchor. An omitted/cull/"no parent redraw" group never invokes present.
## The presenter must transactionally consume the complete batch: finish all
## validation before any output, emit exact regions, and arm after all present.
## Private preflight is a read, not a seal or proof of presentation.
func preview_visible_frame(owner: Object,scene_epoch: int,provider_epoch: int,frame_id: int,canvas_draw: int,parent_visible: bool,entries: Array)->Array:
	if not _owns(owner) or not _matches_epoch(scene_epoch,provider_epoch) or not _open(frame_id) or canvas_draw<=_draw:return []
	if not parent_visible or _staged.is_empty() or not _present.is_valid():return []
	return _visible_views(entries).keys()

func _visible_views(entries:Array)->Dictionary:
	var visible := {}
	var repeated := {}
	for item in entries:
		if not item is Dictionary or not _key(item.get("actor_key")) or not _key(item.get("part")):continue
		var key: StringName=item.actor_key
		if not visible.has(key):visible[key]={}
		if visible[key].has(item.part):repeated[key]=true
		visible[key][item.part]=item.get("anchor")
	var usable := {}
	var actor_claims := {}
	var slot_claims := {}
	var conflicts := {}
	for group in _staged:
		var views: Dictionary=_staged[group]
		var plans: Dictionary=_demand[group]
		var whole=true
		for key in views:
			if repeated.has(key) or not visible.has(key) or visible[key].size()!=plans[key].parts.size():
				whole=false
				break
			for part in plans[key].parts:
				if not _same_point(visible[key].get(part),plans[key].anchor):
					whole=false
					break
			if not whole:break
		if not whole:continue
		usable[group]=views
		for key in views:
			if actor_claims.has(key):
				conflicts[group]=true
				conflicts[actor_claims[key]]=true
			else:actor_claims[key]=group
			var slot: int=views[key].slot
			if slot_claims.has(slot):
				conflicts[group]=true
				conflicts[slot_claims[slot]]=true
			else:slot_claims[slot]=group
	for group in conflicts:usable.erase(group)
	return usable

func commit_visible_frame(owner: Object, scene_epoch: int, provider_epoch: int, frame_id: int, canvas_draw: int, parent_visible: bool, entries: Array) -> Array[StringName]:
	var accepted: Array[StringName]=[]
	if not _owns(owner) or not _matches_epoch(scene_epoch,provider_epoch) or not _open(frame_id) or canvas_draw<=_draw:return accepted
	_draw=canvas_draw
	_sealed=true
	if not parent_visible or _staged.is_empty() or not _present.is_valid():return accepted
	var usable:Dictionary=_visible_views(entries)
	if usable.is_empty():return accepted
	_dispatching=true
	var written = _present.call(canvas_draw,frame_id,usable.duplicate(true))
	_dispatching=false
	if not written is bool or not written or not is_instance_valid(owner):return accepted
	_committed=usable
	for group in usable:accepted.append(group)
	return accepted

func get_committed_role_view(frame_id: int, group_key: StringName, actor_key: StringName, scene_epoch: int, provider_epoch: int, lease: StringName) -> Dictionary:
	if _owner==null or not is_instance_valid(_owner.get_ref()) or not _matches_epoch(scene_epoch,provider_epoch) or frame_id!=_frame or not _committed.has(group_key):return {}
	var view: Dictionary=_committed[group_key].get(actor_key,{})
	if view.get("lease")!=lease:return {}
	var snapshot: Dictionary=view.duplicate(true)
	snapshot["canvas_draw"]=_draw
	return snapshot
