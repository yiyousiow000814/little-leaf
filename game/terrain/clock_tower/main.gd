extends "res://terrain/stream_quality.gd"
## B52 author package, tower-only until the matching station-front square ground.
## Do not replace the old square, furniture, terrain or lamps in this step.
const FILE := "res://leaf_clock/clock_square.tscn"
const HERE := Vector3(9056.,64.0339,7131.)
const SQUARE_SHAPES := ["SquareGround","Flowerbed1","Flowerbed2","Flowerbed3","Bench1","Bench2","Bench3","Bench4","Bench5","Bench6","Tree1","Tree2","Tree3","Tree4","RingBench"]
var tower
var minute := -1
var door_progress := 0.

func _ready():
	set_process(false)

func _stream(eye: Vector3):
	# Same horizon as the old skyline; keep the author model at unit scale.
	var distance:=eye.distance_to(HERE)
	var air:=flight_radius()
	var in_sight:=distance<=1700.*horizon_scale or (air>0. and Vector2(eye.x-HERE.x,eye.z-HERE.z).length()<air)
	if tower!=null:
		if distance>1700.*horizon_scale+200. and (air<=0. or Vector2(eye.x-HERE.x,eye.z-HERE.z).length()>air+200.):
			set_process(false)
			tower.queue_free()
			tower=null
		return
	if not in_sight:return
	if not ResourceLoader.exists(FILE):
		push_error("B52: missing authored clock tower package")
		return
	var packed:PackedScene=load(FILE)
	if packed==null:return
	tower=packed.instantiate()
	tower.position=HERE
	tower.rotation.y=-.05
	# The hidden Square group has additional static shapes in a sibling body.
	tower.get_node("Square").hide()
	tower.get_node("Square").process_mode=Node.PROCESS_MODE_DISABLED
	for shape_name in SQUARE_SHAPES:
		tower.get_node("Collision/"+shape_name).disabled=true
	# Leave the author's tower/stair and door-body layers and shapes intact.
	add_child(tower)
	minute=-1
	door_progress=0.
	set_process(true)
	_process(0.)

func _process(dt: float):
	if tower==null:return
	var sky=get_parent().sky
	if sky!=null:
		var next_minute:=floori(sky.hour*60.)
		if minute!=next_minute:
			tower.set_time(sky.hour)
			# Initial load does not strike; a normal hour crossing uses the supplied animation.
			if minute>=0 and floori(next_minute/60.)!=floori(minute/60.) and posmod(next_minute-minute,1440)<=60:
				tower.strike()
			minute=next_minute
	var camera:=get_viewport().get_camera_3d()
	if camera==null:return
	# Existing entry approach radius, hysteresis, easing and opening rates;
	# the two authored pivots, leaf widths and swing are not altered.
	var delta:Vector3=tower.to_local(camera.global_position)-Vector3(0.,.012,-5.06)
	var opening:=delta.y>-.55 and delta.y<2.3+.44 and absf(delta.x)<.865+.4 and absf(delta.z)<(3.05 if door_progress>0. else 2.7)
	var next:=move_toward(door_progress,1. if opening else 0.,dt*(2.45 if opening else 1.72))
	if next!=door_progress:
		door_progress=next
		tower.open_door(smoothstep(0.,1.,door_progress))
