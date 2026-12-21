extends SceneTree
## Record the painter's authored geometry before rasterization. Real production
## code still selects the drink and computes the vessel, fill and stream.
const STATION_ID=53
const GUEST_ID=74
const TOKEN=86
const PHASES={
	"dry":0.0,"shallow":0.16,"quarter":0.25,"half":0.5,"three_quarters":0.75,"filled":1.0,
	"ready":1.0,"stale":0.5,
}

class EmptyFloorTasks extends RefCounted:
	var messes={}

class DrinkContext extends Node:
	const DrinkTiming=preload("res://scripts/rendering/drink_timing.gd")
	func _drink_order(staff):
		return staff.role=="waiter" and staff.job_kind=="brew"
	var editing=false
	var service_guests={}
	var floor_tasks=EmptyFloorTasks.new()
	var staff_states=[]

class DrinkPainter extends "res://scripts/rendering/illustrated_cafe.gd":
	var observed={}

	func reset_records() -> void:
		observed={"round":[],"ellipse":[],"mouth":[],"line":[]}

	func _xy(value: Vector2) -> Array:
		return [value.x,value.y]

	func rounded_poly(points: Array,r: float,_c):
		var vertices=[]
		for point in points:
			vertices.append(_xy(point))
		observed["round"].append([vertices,r])

	func ellipse(p: Vector2,size: Vector2,_c):
		observed["ellipse"].append([_xy(p),_xy(size)])

	func outlined_ellipse(p: Vector2,size: Vector2,_c,_edge,_width=1.0):
		observed["mouth"].append([_xy(p),_xy(size)])

	func art_polyline(_points: PackedVector2Array,_tint: Color,_width: float):
		pass

	func line(a: Vector2,b: Vector2,_c,width=1.0):
		observed["line"].append([_xy(a),_xy(b),width])

func _initialize() -> void:
	_capture.call_deferred()

func _capture() -> void:
	var revision=OS.get_environment("GEOMETRY_QA_SOURCE_REVISION")
	if revision.length()!=40 or not revision.is_valid_hex_number(false):
		printerr("Drink capture requires GEOMETRY_QA_SOURCE_REVISION (full Git SHA).")
		quit(2)
		return
	var context=DrinkContext.new()
	var painter=DrinkPainter.new()
	painter.game=context
	var results={}
	for turn in range(4):
		for phase in PHASES:
			context.service_guests={
				GUEST_ID:{
					"drink_owner":"station" if phase=="ready" else "beverage",
					"drink_station_id":STATION_ID,"drink_target_id":STATION_ID,
					"guest":{"id":GUEST_ID},"token":TOKEN,
				},
			}
			context.staff_states=[{
				"art_target_id":STATION_ID,"art_action":"preparing_drink",
				"art_guest_id":GUEST_ID,"job_token":TOKEN+1 if phase=="stale" else TOKEN,
				"role":"waiter","job_kind":"brew",
				"art_phase":(1.6+2.0*PHASES[phase])/3.6 if phase!="dry" else 0.0,
			}]
			painter.reset_records()
			painter._station_payloads(STATION_ID,"beverage",turn)
			results["%d/%s"%[turn,phase]]=painter.observed
	painter.free()
	context.free()
	var report={
		"capture_kind":"godot-station-drink-geometry-v1",
		"source_revision":revision,"godot":Engine.get_version_info().string,
		"cases":results,
	}
	print("GEOMETRY_DRINK_OBSERVATIONS ",JSON.stringify(report,"",true,true))
	quit(0)
