extends Node3D
const Car=preload("res://terrain/leafcar/leaf_six.gd")
const TILE:=Vector3(8954.,61.03635,7096.60)
var host
var car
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

func _process(_dt):
	var eye:Vector3=host.cam.global_position
	var distance:=eye.distance_to(global_position)
	if distance<130. and parked:
		load_car()
	elif distance>160. and car:
		car.queue_free()
		car=null
