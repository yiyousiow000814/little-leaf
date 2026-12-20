extends "res://scripts/rendering/illustrated_furniture.gd"
## Only the standard range changes its illustration. Keep the original furniture
## painter for other items, custom workstations and unavailable resources.
const Original = preload("res://scripts/rendering/illustrated_furniture.gd")
const AssetFrames = preload("res://scripts/rendering/asset_frames.gd")
const PACK = "res://assets/furniture/stove_b.frames"
const SHA256 = "0c15899096c386e27ba6c6217be14984532f2789a430dc4a14a002233c187b0a"
const COOK_SECONDS := 45.0 # Authored clip scope, not a gameplay duration.
const HZ := 60.0
const END_FRAMES := 24
const RIM_FRAMES := 7

# Only immutable decoded cells are shared; never a cafe or an event clock.
static var library
var _residual := {}


static func install(artist):
	if artist.furniture_art.get_script() != Original:return null
	if library == null:
		if not FileAccess.file_exists(PACK) or FileAccess.get_sha256(PACK) != SHA256:return null
		var frames := AssetFrames.new()
		if not frames.load_pack(bytes_to_var(FileAccess.get_file_as_bytes(PACK))):return null
		for turn in 4:
			for part in ["body","pan","lid","handle","dial"]:
				var key := "t%d-%s"%[turn,part]
				if frames.cells.has(key):preload("res://scripts/rendering/kitchen_hd.gd").bind(frames.cells[key],key)
		if not _load_simmer():return null
		library = frames
		var icons := []
		for direction in frames.assets["study.b3.terminal"].directions:
			icons.append(direction.idle.sample(0.0))
		preload("res://scripts/rendering/kitchen_hd.gd").icons["stove"]=icons
	var painter = new()
	painter.cache_enabled = artist.furniture_art.cache_enabled
	artist.furniture_art = painter
	return painter


func clear_releases() -> void:
	_residual.clear()


# Only the direct cooking completion can start this one-shot. Seeing a ready
# plate after a restore, transfer or redraw can never start the effect.
func on_ready(record: Dictionary, station: Dictionary, time: float) -> void:
	if station.kind != "stove" or record.plate_owner != "station" or not record.meal_ready:return
	if record.meal_station_id != station.id or record.plate_target_id != station.id:return
	_residual[int(station.id)] = {"guest": int(record.guest.id), "token": int(record.token), "time": time}


func _rim_index(artist, id: int) -> int:
	if not _residual.has(id):return -1
	var edge: Dictionary = _residual[id]
	var record: Dictionary = artist.game.service_guests.get(edge.guest, {})
	var frame := floori((float(artist.game.animation_time) - edge.time) * HZ + .000001)
	if (frame < 0 or frame >= 26 or artist._cooking_reduced_motion()
			or record.is_empty() or record.token != edge.token or record.plate_owner != "station"
			or not record.meal_ready or record.plate_target_id != id or record.meal_station_id != id):
		_residual.erase(id)
		return -1
	return frame if frame<RIM_FRAMES else -1


func _paint(artist, cell, p: Vector2, factor:=1.0, alpha:=1.0) -> void:
	var dst := Rect2(p + cell.bounds.position*factor, cell.bounds.size*factor)
	artist.art_draw_texture_rect_region(cell.texture, dst, cell.region, Color(1, 1, 1, artist.opacity*alpha))


# Blender emits cropped, straight-alpha passes in the stove's floor coordinates.
static var simmer := {}
static func _load_simmer()->bool:
	var file=FileAccess.open("res://assets/furniture/kitchen/crew/simmer.bin",FileAccess.READ)
	if not file:return false
	var layers={}
	while file.get_position()<file.get_length():
		var key=file.get_buffer(16).get_string_from_ascii()
		var cell=AssetFrames.Cell.new()
		var x=file.get_32()
		var y=file.get_32()
		cell.bounds=Rect2(Vector2i(x,y),Vector2i(file.get_32(),file.get_32()))
		var image=Image.new()
		if image.load_png_from_buffer(file.get_buffer(file.get_32()))!=OK:
			push_error("Cannot load simmer layer "+key)
			return false
		# Discard empty margins before upload and preserve the registered pivot.
		var used=image.get_used_rect().grow(2).intersection(Rect2i(Vector2i.ZERO,image.get_size()))
		if used.has_area():
			var unit=cell.bounds.size/Vector2(image.get_size())
			cell.bounds=Rect2(cell.bounds.position+Vector2(used.position)*unit,Vector2(used.size)*unit)
			image=image.get_region(used)
		else:
			image=Image.create(1,1,false,Image.FORMAT_RGBA8)
		image.fix_alpha_edges()
		image.generate_mipmaps()
		cell.texture=ImageTexture.create_from_image(image)
		cell.region=Rect2(Vector2.ZERO,image.get_size())
		layers[key]=cell
	if layers.size()!=73:return false
	simmer=layers
	return true


func _vessel(artist, layers, p, turn, shift:=Vector2.ZERO, port:=5, age:=-1.0):
	var grip=simmer["grip%d"%turn]
	for layer in layers:
		match layer.slot:
			"ports":
				if port>0:_paint(artist,simmer["gas%d"%port],p)
			"handle":
				continue # Occlusion is baked against the pan for each facing.
			"pan":
				_paint(artist,layer.cell,p+shift)
				_paint(artist,grip,p+shift)
			"lid":
				var pressure=smoothstep(0,.16,age)*(1.0-smoothstep(.43,.82,age))
				var tremor=pressure*(.42+.20*sin(age*37))
				_paint(artist,layer.cell,p+shift+Vector2(0,-tremor))
				if age>=0 and age<1.30:
					var vapor=simmer["vapor%d"%mini(25,floori(age*20))]
					var alpha=smoothstep(0,.16,age)*(1.0-smoothstep(.86,1.30,age))
					_paint(artist,vapor,p+shift,1.0,alpha)
			_:
				_paint(artist,layer.cell,p)


func _warm(artist, base: Dictionary, p: Vector2, heat: Dictionary, turn:int) -> void:
	var elapsed: float = heat.elapsed
	var travel=CookingFood.service_pose(elapsed)[9]*heat.strength
	var forward=Vector2(0,-travel).rotated(turn*PI/2)
	var shift=Vector2(forward.x-forward.y,(forward.x+forward.y)*.5)*.7071
	var port := mini(4, floori(elapsed * 20.0 + .000001)) if elapsed < .24 else (
			5 + roundi(fposmod(elapsed, CookingFood.FRY_SECONDS) * 15.0) % 39)
	var age=CookingFood.release_age(elapsed)
	_vessel(artist,base.steady.sample(0.0),p,turn,shift,port,age)

static var glow:GradientTexture2D
func _cast(artist,at:Vector2,phase:float):
	if absf(phase)>=1.0 or artist._cooking_reduced_motion():return
	if glow==null:
		glow=GradientTexture2D.new()
		glow.width=256
		glow.height=192
		glow.fill=GradientTexture2D.FILL_RADIAL
		glow.fill_from=Vector2(.5,.5)
		glow.fill_to=Vector2(1,.5)
		glow.gradient=Gradient.new()
		glow.gradient.offsets=PackedFloat32Array([0,.58,.71,.82,1])
		glow.gradient.colors=PackedColorArray([Color("fffef2"),Color("fff7d5"),Color("ffe7ac"),Color("ffe4a755"),Color("ffe4a700")])
	var envelope=1.0-smoothstep(.09,1,absf(phase))
	var size=Vector2(39,29)*sqrt(envelope)
	artist.art_draw_texture_rect_region(glow,Rect2(at-size,size*2),Rect2(Vector2.ZERO,glow.get_size()),Color(1,1,1,minf(1,envelope*1.45)))
	for i in 6:
		var angle=i*TAU/6+phase*.55
		var point=at+Vector2(29*cos(angle),18*sin(angle)-phase*6)
		var length=(2.4+.6*(i%2))*envelope
		var color=Color(1,.99,.82,envelope)
		artist.line(point-Vector2(length,0),point+Vector2(length,0),color,.85)
		artist.line(point-Vector2(0,length*1.55),point+Vector2(0,length*1.55),color,.85)

func _authored_base(artist: Node2D, rotation: int, id: int) -> Dictionary:
	var game = artist.game
	var station: Dictionary = artist._presentation_item(id)
	if station.is_empty():
		if not game.editing or game.interaction == null or game.interaction.drag_kind != "stove":return {}
	elif station.kind != "stove" or game.Model.cooking_seconds(game.Model.stove_speed_multiplier(station)) != COOK_SECONDS:
		return {}
	return library.assets["study.b3.terminal"].directions[posmod(rotation, 4)]


func _unlit(artist: Node2D, base: Dictionary, id: int) -> Array:
	return base.held_unlit.sample(0.0) if artist._stove_vessel_motion(id).get("visible", true) else base.idle.sample(0.0)


# Optional read-only provider for both Decorate submissions and picks.
# Only null delegates to the original artist, never a transparent sample.
func decorate_item_layers(artist: Node2D, kind: String, rotation: int, id: int):
	if kind != "stove":return super.decorate_item_layers(artist,kind,rotation,id)
	if not artist.game.editing:return null
	var base := _authored_base(artist, rotation, id)
	return null if base.is_empty() else _unlit(artist, base, id)


func draw_item(artist: Node2D, kind: String, p: Vector2, rotation: int, id = 0):
	if kind != "stove":return super.draw_item(artist, kind, p, rotation, id)
	var game = artist.game
	if game.editing:
		var frozen = decorate_item_layers(artist, kind, rotation, id)
		if frozen == null:return super.draw_item(artist, kind, p, rotation, id)
		for layer in frozen:_paint(artist, layer.cell, p)
		return true
	var base := _authored_base(artist, rotation, id)
	if base.is_empty():return super.draw_item(artist, kind, p, rotation, id)
	var facing := posmod(rotation, 4)
	var heat: Dictionary = artist._stove_heat_state(id)
	var output: bool = not game.editing and artist._has_stove_output(id)
	var layers: Array
	if not output and _residual.has(id):_residual.erase(id)
	if output:
		layers = base.idle.sample(0.0)
	elif heat.is_empty():
		for worker in game.staff_states:
			if worker.art_action!="preparing_food" or worker.art_target_id!=id:continue
			var phase=(worker.art_phase-.44)/.29
			_vessel(artist,(base.held_unlit if phase>=0 else base.idle).sample(0.0),p,facing)
			_cast(artist,p+Vector2(0,-35),phase)
			return true
		layers = _unlit(artist,base,id)
	elif artist._cooking_reduced_motion():
		layers = base.steady.sample(0.0)
	elif heat.remaining<.42:
		_vessel(artist,base.held_unlit.sample(0.0),p,facing)
		_cast(artist,p+Vector2(0,-35),-heat.remaining/.42)
		return true
	else:
		_warm(artist, base, p, heat, facing)
		return true
	_vessel(artist,layers,p,facing)
	if output:
		var plate: Dictionary = library.assets["study.b3.output"].directions[facing]
		var index := _rim_index(artist, id)
		var ready: Array = plate.idle.sample(0.0) if index < 0 else plate.residual.sample((index + .5) / RIM_FRAMES)
		var plate_at: Vector2 = p + artist._stove_plate_point(facing,id)
		artist._covered_plate(plate_at)
		for layer in ready:
			if layer.cell!=library.cells.plate:_paint(artist,layer.cell,plate_at,1.2)
		if _residual.has(id):
			_cast(artist,p+Vector2(0,-35),(game.animation_time-_residual[id].time)/.42)
	return true
