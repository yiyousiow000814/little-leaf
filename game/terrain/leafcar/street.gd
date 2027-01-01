extends Node3D
const Car=preload("res://terrain/leafcar/leaf_six.gd")
const TILE:=Vector3(8954.,61.03635,7096.60)
var host
var car
var probe:ReflectionProbe
var light_band:=-1
var parked:=true

func setup(world):
	host=world
	position=TILE
	basis=Basis(Vector3.UP,-PI/2.+.1158)*Basis(Vector3.RIGHT,.03425)

func add_car(at:Vector3):
	var c=Car.new()
	c.position=at
	c.sky=host.sky
	c.collision_layer=8
	add_child(c)
	return c

func load_car():
	if car:return
	car=add_car(Vector3.ZERO)
	probe=ReflectionProbe.new()
	probe.size=Vector3(7,4,7)
	probe.position.y=1.25
	probe.max_distance=52.
	probe.intensity=.66
	probe.cull_mask=1
	probe.enable_shadows=true
	add_child(probe)

func refresh_reflection():
	if probe:
		probe.position.x=.01-probe.position.x
		probe.intensity=.18+.44*host.sky.day

func _process(_dt):
	var eye:Vector3=host.cam.global_position
	var distance:=eye.distance_to(global_position)
	if distance<130. and parked:
		load_car()
		var t:=roundi(host.sky.day*4.)
		if t!=light_band:
			light_band=t
			refresh_reflection()
	elif distance>160. and car:
		car.queue_free()
		probe.queue_free()
		car=null
		probe=null
