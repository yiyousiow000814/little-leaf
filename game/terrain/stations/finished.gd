extends "res://terrain/stream_quality.gd"
## The station package owns all its meshes and lifts. The world owns the terrain,
## station approaches, through tracks and the inspection walker's presence.
var here:Vector3
var file:String
var station
var sensor:CharacterBody3D
var minute=-1

func _ready():
	set_process(false)
	set_physics_process(false)

func _stream(eye:Vector3):
	var distance=eye.distance_to(here)
	if station:
		if distance>1900.*horizon_scale+300.:
			set_process(false)
			set_physics_process(false)
			get_parent().walk.cast.exclude=[]
			get_parent().walk.probe.exclude=[]
			station.queue_free()
			station=null
		return
	if distance>1900.*horizon_scale+180.:return
	station=load(file).instantiate()
	station.position=here
	add_child(station)
	plant_trees()
	if file=="res://terrain/stations/leaf/station.tscn":
		preload("res://terrain/stations/leaf_walk.gd").pave(station)
	sensor=CharacterBody3D.new()
	sensor.collision_mask=0
	var shape=CollisionShape3D.new()
	shape.shape=CapsuleShape3D.new()
	shape.shape.radius=.24
	shape.shape.height=1.8
	sensor.add_child(shape)
	station.add_child(sensor)
	sensor.global_position=here-Vector3.UP*40.
	minute=-1
	set_process(true)
	set_physics_process(true)
	_process(0.)

func _physics_process(_dt):
	# Footpath is a ray and shape query walker. Its sensor only overlaps
	# the lift's Areas. Exclude it from all walker support and wall probes.
	var walker=get_parent().walk
	if not walker.enabled:
		sensor.global_position=here-Vector3.UP*40.
		return
	var excluded:Array[RID]=[sensor.get_rid()]
	walker.cast.exclude=excluded
	walker.probe.exclude=excluded
	sensor.global_position=walker.foot+Vector3.UP*.9

func _process(_dt):
	var sky=get_parent().sky
	if sky and minute!=floori(sky.hour*60.):
		minute=floori(sky.hour*60.)
		station.set_hour(sky.hour)

func plant_trees():
	for marker in station.find_children("街树_*","Marker3D",true,false):
		var tree=MeshInstance3D.new()
		tree.mesh=get_parent().get_node("places").tree_model("station_round",posmod(int(marker.global_position.x*10),4),false)
		var size=tree.mesh.get_aabb().size
		var width=4.6/maxf(size.x,size.z)
		tree.scale=Vector3(width,6.4/size.y,width)
		marker.add_child(tree)
