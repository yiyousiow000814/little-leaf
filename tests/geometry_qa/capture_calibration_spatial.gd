extends SceneTree
## Reports production opening, authored head ink and workface/docking geometry.
const Model=preload("res://scripts/core/cafe_model.gd")
const Openings=preload("res://scripts/gameplay/cafe_wall_openings.gd")
const Character=preload("res://scripts/rendering/directional_character_art.gd")
const CafeArt=preload("res://scripts/rendering/illustrated_cafe.gd")
const Furniture=preload("res://scripts/rendering/illustrated_furniture.gd")
const Cooking=preload("res://scripts/rendering/cooking_tool_pose.gd")
const DIRECTIONS={
	"south":Vector2.DOWN,"east":Vector2.RIGHT,"north":Vector2.UP,"west":Vector2.LEFT,
}
const STATIONS={
	"stove":["cooking",false],"sink":["washing",false],
	"beverage":["preparing_drink",false],"counter":["placing_plate",false],
	"register":["taking_payment",true],
}
const JAMB_CASES={"low_touch":5.22,"low_clear":5.24,"center":5.5,"high_clear":5.76,"high_touch":5.78}

class CalibrationContext extends Node:
	var model=Model.new()

# Observe the actual outlined rim after its dish transform, without painting
# to a window. The lifted scrub has neither basin clipping nor a changing tilt.
class RimInk extends CafeArt:
	var outline=PackedVector2Array()

	func ellipse(_p:Vector2,_size:Vector2,_color):
		pass

	func _retained_fill(points:PackedVector2Array,_color:Color):
		outline=points.duplicate()

	func art_polyline(_points:PackedVector2Array,_tint:Color,_width:float):
		pass

class HeadInk extends RefCounted:
	var shapes=[]

	func rounded_poly(points: Array,_radius: float,_color):
		var contour=[]
		for point in points:
			contour.append([point.x,point.y])
		shapes.append(["contour",contour])

	func ellipse(center: Vector2,radii: Vector2,_color):
		shapes.append(["ellipse",[center.x,center.y],[radii.x,radii.y]])

	func line(first: Vector2,last: Vector2,_color,width=1.0):
		shapes.append(["stroke",[first.x,first.y],[last.x,last.y],width])

	func _face_line(first: Vector2,last: Vector2,color,width: float):
		line(first,last,color,width)

	func _face_ellipse(center: Vector2,radii: Vector2,color):
		ellipse(center,radii,color)

func _initialize() -> void:
	_capture.call_deferred()

func _capture() -> void:
	var revision=OS.get_environment("GEOMETRY_QA_SOURCE_REVISION")
	if revision.length()!=40 or not revision.is_valid_hex_number(false):
		printerr("Spatial calibration requires GEOMETRY_QA_SOURCE_REVISION (full Git SHA).")
		quit(2)
		return
	var context=CalibrationContext.new()
	var art=RimInk.new()
	art.game=context
	var report={
		"fallback":_fallback(art),
		"capture_kind":"godot-spatial-functional-calibration-v1",
		"source_revision":revision,
		"godot":Engine.get_version_info().string,
		"door":_door(context.model),
		"heads":_heads(),
		"work":_work(context.model,art),
	}
	art.free()
	context.free()
	print("GEOMETRY_SPATIAL_CALIBRATION ",JSON.stringify(report,"",true,true))
	quit(0)

func _door(model) -> Dictionary:
	var matches=model.wall_openings().filter(func(opening):return opening.kind=="door")
	if matches.size()!=1:
		return {"door_count":matches.size()}
	var door=matches[0]
	var clearance={}
	for key in JAMB_CASES:
		clearance[key]=Openings.point_in_door(
			Vector2(0,JAMB_CASES[key]),door.host,model.built_walls,model.wall_attachments,0.23
		)
	return {
		"door_count":1,"a":_pair(door.a),"b":_pair(door.b),
		"bottom":door.bottom,"top":door.top,"clearance":clearance,
	}

func _heads() -> Dictionary:
	var results={}
	for species in range(3):
		for facing in DIRECTIONS:
			var delta=DIRECTIONS[facing]
			for role in ["neutral","chef"]:
				var art=Character.new()
				var ink=HeadInk.new()
				art.a=ink
				art.back=delta.x+delta.y<0.0
				# The cardinal gameplay painter routes through the three-quarter
				# front/rear head with horizontal mirror, never side profile.
				art.profile=false
				art.chef_hat=role=="chef"
				art.head(species)
				results["%d/%s/%s"%[species,facing,role]]={
					"rear":art.back,"mirrored":delta.x-delta.y<0.0,"ink":ink.shapes,
				}
				art.a=null
	return results

func _work(model,art) -> Dictionary:
	var results={}
	for kind in STATIONS:
		var action=STATIONS[kind][0]
		var reverse=STATIONS[kind][1]
		for turn in range(4):
			var item={"id":105,"kind":kind,"x":4,"z":4,"rot":turn}
			model.items.clear()
			model.items.append(item)
			var service_item=item.duplicate()
			if reverse:
				service_item.rot=posmod(turn+2,4)
			var workface=model.workface_cell(service_item)
			var center=model.cell_center(workface)
			var target=model.cell_center(Vector2i(4,4))
			var walkable=model.workface_accessible(item,reverse)
			var staff={
				"pos":center,"art_target":target,"art_target_id":105,"art_action":action,
				"job_kind":"cook" if kind=="stove" else "","station_id":105,
			}
			var offset=art._staff_docking(staff,"staff_qa")
			model.items.append({"id":106,"kind":"plant","x":workface.x,"z":workface.y,"rot":0})
			results["%s/%d"%[kind,turn]]={
				"cell":_pair(workface),"center":_pair(center),"target":_pair(target),
				"offset":_pair(offset),"accessible":walkable,
				"accessible_when_blocked":model.workface_accessible(item,reverse),
			}
			if kind=="stove":
				results["stove/%d"%turn]["grips"]=_grips(art,turn,target-center-offset)
				results["stove/%d"%turn]["collecting_plate"]=_joint_samples(art,staff,turn,workface,"collecting_plate")
			if kind=="sink":
				var wash=Sink.geometry(turn,1.,1)
				art._plate_transform=wash.transform
				art.outline.clear()
				art._plate_rim(Vector2.ZERO)
				art._plate_transform=Transform2D.IDENTITY
				var rim=[]
				var delta=target-center-offset
				var flip=Vector2(-1 if delta.x<delta.y else 1,1)
				var ground=Vector2((delta.x-delta.y)*39.0,(delta.x+delta.y)*19.5)
				for point in art.outline:
					rim.append(_pair((ground+point)*flip))
				results["sink/%d"%turn]["lifted_rim"]=rim
				for task in ["washing","dropping_dishes"]:
					results["sink/%d"%turn][task]=_joint_samples(art,staff,turn,workface,task)
	return results

# Sample the production joint solver via the character painter. Suppress both
# paint passes in this headless fixture. This does not establish pixel contact.
func _grips(art,turn:int,delta:Vector2) -> Array:
	var samples=[]
	var actor=Character.new()
	var ground=Vector2((delta.x-delta.y)*39.0,(delta.x+delta.y)*19.5)
	var mirror=-1.0 if ground.x<0 else 1.0
	var handle:Vector2=Furniture.stove_handle_points(turn)[1]
	for species in range(3):
		# Start, opposite vessel excursions, crossing, and return.
		for seconds in [0.0,0.65,1.3,1.95,2.6]:
			var tip:Vector2=handle+Cooking.vessel(seconds).pot
			var settings={
				"action":"cooking","role":"chef","cooking_grip":true,"cooking_elapsed":seconds,
				"reach":(ground+tip)*Vector2(mirror,1),"mirror":mirror,
				"reach_overlay":true,"hide_reach":true,
			}
			var pose:Dictionary=actor.draw(art,Vector2.ZERO,species,ground.y<0,false,0.0,true,false,settings)
			var arm:Dictionary=pose.cooking_pose
			var side="near" if arm.use_near else "far"
			samples.append({
				"species":species,"seconds":seconds,"tip":_pair(tip),"side":side,
				"shoulder":_pair(pose[side+"_shoulder"]),"elbow":_pair(arm.elbow+pose.body),
				"hand":_pair(pose[side+"_hand"]),"solver_hand":_pair(arm.hand+pose.body),
				"near_hip":_pair(pose.near_hip),"near_foot":_pair(pose.near_foot),
				"far_hip":_pair(pose.far_hip),"far_foot":_pair(pose.far_foot),
			})
	return samples

func _pair(value) -> Array:
	return [value.x,value.y]


# Other two-link painter paths. Compact legs and paws have no intermediate pivot.
const Sink=preload("res://scripts/rendering/cafe_sink_wash_art.gd")

func _joint_samples(art,staff,turn,workface,action):
	var actor=Character.new()
	var rows={}
	var state=staff.duplicate()
	state.destination=workface
	state.art_action=action
	var delta=state.art_target-state.pos-art._staff_docking(state,"staff_qa")
	var ground=Vector2((delta.x-delta.y)*39.0,(delta.x+delta.y)*19.5)
	var flip=Vector2(-1 if ground.x<0 else 1,1)
	var start=(Character.carry_anchor(ground.y<0)+Vector2(4,0))*flip-ground
	for index in range(21):
		var t=index/20.0
		var settings={"action":action,"progress":t,"mirror":flip.x,"reach_overlay":true,"hide_reach":true}
		settings.role="cleaner" if action=="washing" else "waiter"
		var scrub=Vector2.ZERO
		var key="pickup_pose"
		if action=="collecting_plate":
			settings.pickup_grip=(ground+Furniture.KitchenGeometry.surface(Vector2(0,.27),34,turn))*flip
			settings.pickup_plate=(ground+art._stove_plate_point(turn))*flip
		elif action=="dropping_dishes":
			key="drop_pose"
			settings.sink_drop_center=(ground+Sink.drop_geometry(turn,t,start,0,true).center)*flip
		else:
			key="washing_pose"
			var seconds=[0.,.25,.5,.8,.9,1.,1.1,1.2,1.3,1.4,1.5,1.6,1.7,1.8,1.9,1.95,17.3,18.7,19.45,19.75,20.][index]
			var wash=Sink.geometry(turn,seconds,1)
			var ref=Sink.geometry(turn,1.,1)
			scrub=(ground+wash.scrub)*flip
			settings.reach=(ground+wash.center)*flip
			settings.washing_seconds=seconds
			settings.washing_basis=Transform2D(wash.basis.x*flip,wash.basis.y*flip,Vector2.ZERO)
			settings.washing_grip_reference={"center":(ground+ref.center)*flip,"basis":Transform2D(ref.basis.x*flip,ref.basis.y*flip,Vector2.ZERO)}
		for species in range(3):
			var pose=actor.draw(art,Vector2.ZERO,species,ground.y<0,false,0.,true,false,settings)
			var part=pose[key]
			var sides=["near","far"]
			if key=="pickup_pose":
				sides=["near" if part.use_near else "far"]
			for side in sides:
				var arm=part if key=="pickup_pose" else part[side]
				var slot=side if key!="pickup_pose" else "selected"
				var row={
					"side":side,"mirror":flip.x,"back":ground.y<0,
					"shoulder":_pair(pose[side+"_shoulder"]),"elbow":_pair(arm.elbow+pose.body),
					"hand":_pair(pose[side+"_hand"]),
				}
				if key=="pickup_pose" and index==13:
					row.grip=_pair(settings.pickup_grip)
					row.plate=_pair(part.plate+pose.body)
					row.plate_target=_pair(settings.pickup_plate)
				if key=="washing_pose" and part.use_near==(side=="near"):
					row.scrub=_pair(scrub)
				rows["%d/%d/%s"%[species,index,slot]]=row
	return rows

# No target in illustrated_cafe uses (18,-28). A direct painter caller
# without reach uses (18,-36). Neither path has a stove grip target.
func _fallback(art):
	var actor=Character.new()
	var rows={}
	for facing in DIRECTIONS:
		var delta=DIRECTIONS[facing]
		var back=delta.x+delta.y<0
		var mirror=-1 if delta.x-delta.y<0 else 1
		for mode in ["untargeted","default"]:
			for index in range(21):
				var seconds=2.6*index/20.0
				var settings={
					"action":"cooking","role":"chef","cooking_elapsed":seconds,
					"mirror":mirror,"reach_overlay":true,"hide_reach":true,
				}
				if mode=="untargeted":
					settings.reach=Vector2(18,-28)
				for species in range(3):
					var pose=actor.draw(art,Vector2.ZERO,species,back,false,0.,true,false,settings)
					var arm=pose.cooking_pose
					rows["%s/%s/%d/%d"%[facing,mode,species,index]]={
						"seconds":seconds,"mirror":mirror,"back":back,
						"side":"near" if arm.use_near else "far",
						"shoulder":_pair(pose.near_shoulder),"elbow":_pair(arm.elbow+pose.body),
						"hand":_pair(pose.near_hand),"wrist":_pair(arm.wrist+pose.body),
						"contact":_pair(arm.contact+pose.body),
					}
	return rows
