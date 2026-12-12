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
	var art=CafeArt.new()
	art.game=context
	var report={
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
