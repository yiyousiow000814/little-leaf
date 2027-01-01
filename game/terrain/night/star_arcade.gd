extends "res://terrain/night/star.gd"
## North-south shopping street. Signs follow the front centre of each house.
const CASES=[
	[6974,8.05,"叉子和盘子","f3e2bd","2f6a4e"],[6974,-5.4,"杯子","e8b04a","4a3020"],
	[7015,2.95,"篮子","c9483b","fbeed2"],[7275,7.35,"衬衫","f3e2bd","7a3f33"],
	[6975,3.05,"叉子和盘子","7a4a88","ffe9c0"],[7016,8.4,"五瓣花","e8b04a","6a2f3a"],
	[6976,-2.4,"打开的书","2f7f8a","fff0cf"],[7017,1.4,"篮子","c9483b","fbeed2"]]
const LIGHTS=[
	[6973,-3.8,2.14,2.72],[6973,.86,2.32,2.72],[6973,-1.96,.73,6.18],
	[7015,1.52,.84,6.18],[7015,-1.9,2.14,2.72],[6974,3.7,1.9,2.72]]
const AMBER=Color("ffd180")

static func recesses(offset:int,raw:Array):
	if offset==27197588 and raw[0].size()==6623*36:
		# Old 7275 case and colour faces at the tail. Its two marks
		# are retired in star_trim with the same district switch.
		for j in 3:raw[j].resize(6607*(48 if j==2 else 36))
		return
	if offset not in [32011560,99767,447665,645806]:return
	var paint=raw[2].to_color_array()
	for j in paint.size():
		if paint[j].to_html(false) in ["c48352","d79a5f"]:
			paint[j]=Color("88604b")
	raw[2]=paint.to_byte_array()

func _init():
	district_rect=Rect2(25301.,10411.,18.,112.)

const FRONTS=["6973","6974","6975","6976","7014","7015","7016","7017","7275"]
var seen_rooms:={}

func tick(eye:Vector3,t:float):
	var old=dark
	super.tick(eye,t)
	if not root:
		seen_rooms.clear()
		return
	var rooms=world.get_node("rooms").active.get("star")
	if not rooms:return
	for id in FRONTS:
		var house=rooms.occupants.get(id)
		if not house:continue
		var p=house.global_position
		if old==dark and seen_rooms.get(id)==house.get_instance_id():continue
		seen_rooms[id]=house.get_instance_id()
		var spill=Vector4(p.x,p.y,p.z,dark)
		# One material per source paint in the shop. Per-instance uniforms
		# would reserve GPU slots for every piece of furniture in the world.
		var stock:Dictionary=house.get_meta("arcade_stock",{})
		var first=stock.is_empty()
		for mat in stock.values():mat.set_shader_parameter("shop_light",spill)
		for batch in house.get_children():
			# Ground floor merchandise uses separate meshes from the room.
			# Keep this local to the nine surveyed fronts and their displays.
			if first and batch is MeshInstance3D and batch.position.y<2.94 and batch.position.z> -7.0 and batch.mesh and batch.mesh.get_surface_count()>0:
				var paint=batch.get_active_material(0)
				if paint is ShaderMaterial and paint.shader==preload("res://town/furnish.gdshader"):
					if not stock.has(paint):
						stock[paint]=paint.duplicate(false)
						stock[paint].set_shader_parameter("shop_light",spill)
					batch.set_surface_override_material(0,stock[paint])
				continue
			if batch is MultiMeshInstance3D and batch.multimesh.mesh.surface_get_material(0) is ShaderMaterial:
				var mat=batch.multimesh.mesh.surface_get_material(0)
				if mat.shader==preload("res://town/interior.gdshader"):
					batch.set_instance_shader_parameter("arcade_spill",spill)
		if first:house.set_meta("arcade_stock",stock)

func surface_wet(dt:float)->float:
	# The rain stops before the paving dries. Read the same weather
	# timeline as the bridge, shell and road, even on a late arrival.
	var moisture=places.materials[0].get_shader_parameter("storm_wet")
	if moisture!=null and moisture>0.:return moisture
	return super.surface_wet(dt)

func _build():
	root=Node3D.new()
	add_child(root)
	masks=places.city_marks.material.get_shader_parameter("masks")
	icons=JSON.parse_string(FileAccess.get_file_as_string("res://town/star/marks.json")).icons
	var anchors=JSON.parse_string(FileAccess.get_file_as_string("res://town/star/houses.json")).anchors
	for r in CASES:
		var a=anchors[str(r[0])]
		var face=Basis(Vector3.UP,-a[5])
		# Project 95 cm from the mount. Clear the two projecting
		# window surrounds and return the brackets to the wall.
		var lip={7016:.153,7017:.115}.get(r[0],0.)
		var mid=Vector3(a[0],a[1],a[2])+face*Vector3(r[1],4.5,.475+lip)
		var plate=BoxMesh.new()
		plate.size=Vector3(.188,2.5,.95)
		_show(plate,mid,metal,-a[5])
		var print_mat=_print_face(r[2],r[2],r[3],1.84,Vector2(1,3))
		print_mat.set_shader_parameter("printed",true)
		print_mat.set_shader_parameter("ink",Color(r[4]))
		var board=QuadMesh.new()
		board.size=Vector2(.887,2.427)
		for side in [-1.,1.]:
			_show(board,mid+face.x*.1*side,print_mat,-a[5]+side*PI*.5)
			var pin=BoxMesh.new()
			pin.size=Vector3(.077,.084,.28+lip)
			_show(pin,mid+Vector3.UP*side*.97-face.z*(.59+lip*.5),metal,-a[5])
		mirrors.append([mid,Color(r[3]),1.32,.46])
		_light(mid+face.z*.78,Color(r[3]),1.1,4.5)
	for spec in LIGHTS:
		var a=anchors[str(spec[0])]
		var p=Vector3(a[0],a[1],a[2])+Basis(Vector3.UP,-a[5])*Vector3(spec[1],spec[3],-spec[2])
		_pendant(p,spec[3]>4.)
	# First bay across the road has a pendant in the furnished plan.
	# Match its position even when outside the interior lamp pool's 7 m.
	var corner=anchors["7014"]
	var socket=Vector3(corner[0],corner[1],corner[2])+Basis(Vector3.UP,-corner[5])*Vector3(4.54,2.16,-3.93)
	_light(socket-Vector3.UP*.15,AMBER,1.15,4.15)
	# Use the actual upper emitters, including any future turn of a post.
	for emitter in world.sky.world_lamps.emitters:
		if district_rect.has_point(Vector2(emitter.x,emitter.z)) and emitter.y>18.:
			mirrors.append([emitter,Color("ffcf98"),.86,.32])
	var zone=places.districts.star
	for index in range(zone[1],zone[2]):
		var cell=places.cells[index]
		var box:AABB=cell[0]
		if cell[1]==1 and Rect2(box.position.x,box.position.z,box.size.x,box.size.z).intersects(district_rect):
			tiles.append(index)
	stain=_shader(R)
	stain.set_shader_parameter("grain",world.fields[5])
	stain.set_shader_parameter("area",Vector4(25310.,10467.,9.,56.))

func _pendant(p:Vector3,flush:bool):
	var h=.06 if flush else .36
	_box(p+Vector3.UP*h*.5,Vector3(.024,h+.05,.024))
	var rim=CylinderMesh.new()
	rim.top_radius=.145 if flush else .06
	rim.bottom_radius=.16 if flush else .245
	rim.height=.065 if flush else .15
	_show(rim,p,metal)
	var shade=StandardMaterial3D.new()
	shade.albedo_color=AMBER
	shade.emission_enabled=true
	shade.emission=AMBER
	papers.append([shade])
	var bulb=SphereMesh.new()
	bulb.radius=.14
	bulb.height=.134
	_show(bulb,p-Vector3.UP*rim.height*.5,shade)
	_light(p-Vector3.UP*.26,AMBER,1.24 if flush else 1.35,3.6 if flush else 4.8)

func _select():
	super._select()
	for row in lamp_data:row[0].light_specular=.025
	# This row uses actual luminaires on all tiers, no painted fallback.
	stain.set_shader_parameter("diffuse",false)

func _wash()->Texture2D:
	return null
