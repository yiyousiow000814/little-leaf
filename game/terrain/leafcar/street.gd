extends Node3D
const Car=preload("res://terrain/leafcar/leaf_six.gd")
const TILE:=Vector3(8954.,61.03635,7096.60)
var host
var car
var parked:=true
var driver

func setup(world):
	host=world
	driver=preload("res://terrain/leafcar/driver.gd").new(world)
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
	if driver.active() and driver.car == car: return
	if car and car.position!=Vector3.ZERO:
		var pose = car.global_transform
		car.transform=Transform3D.IDENTITY
		global_transform=pose
	var distance:=eye.distance_to(global_position)
	if distance<130. and parked:
		load_car()
	elif distance>160. and car:
		car.queue_free()
		car=null
