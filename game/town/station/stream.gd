extends "res://terrain/stream_quality.gd"
## Keep the new shops in lockstep with the original side walls, floors and roof.
## A distant shell already has an opaque facade and must not get a second front.
const CENTRE := Vector3(8945.,61.,7105.)
var street
var cells := {}
var places
var hours_state := -1

func _ready():
	set_process(false)

func _find_shells():
	var atlas := FileAccess.open(places.ATLAS,FileAccess.READ)
	var region: Array = places.districts.leaf
	for key in range(region[1],region[2]):
		var cell: Array = places.cells[key]
		if cell[1]!=0:continue
		atlas.seek(cell[2]+cell[3])
		var rows:=atlas.get_buffer(16*cell[4]).to_int32_array()
		for i in range(0,rows.size(),4):
			if places.paths[rows[i]][0] != places.shop_skin.SOURCE:continue
			var id=places.shop_skin.owners.get(rows[i+1])
			if id==null:continue
			if not cells.has(key):cells[key]={}
			cells[key][id]=street.get_node("shop_"+id)

func _process(_delta):
	var sky=get_parent().sky
	if sky:
		# Same service hours as the other shops in this world.
		var serving:bool=sky.hour>=7. and sky.hour<18.5
		var wet:bool=sky.rain>.05
		var state:=int(serving)+2*int(wet)
		if state!=hours_state:
			street.set_trading(serving,wet)
			hours_state=state
	for key in cells:
		var active:bool=places.active.has(key)
		for shop in cells[key].values():
			if shop.visible!=active:shop.visible=active

func _stream(eye: Vector3):
	var distance := eye.distance_to(CENTRE)
	# Include the whole run of trees, both ends of the pavement, and the
	# previous cell through the 48 m focus interval.
	var reach := 425.*scenery_scale + 320.
	if street:
		if distance > reach + 100.:
			set_process(false)
			cells.clear()
			street.queue_free()
			street=null
		return
	if distance > reach:return
	places=get_parent().get_node("places")
	street = preload("res://town/station/street.gd").new()
	street.name = "FirstBlock"
	add_child(street)
	street.build()
	preload("res://terrain/places/station_lights.gd").porches(street,get_parent().sky)
	places.materials[places.west_trim]=street.shared["trim"]
	hours_state=-1
	preload("res://town/station/pavement.gd").solid(street)
	street.plant(get_parent().height_at)
	street.solid()
	_find_shells()
	_process(0.)
	set_process(true)
