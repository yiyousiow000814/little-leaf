extends "res://scripts/rendering/illustrated_furniture.gd"
## Only the standard range changes its illustration. Keep the original furniture
## painter for other items, custom workstations and unavailable resources.
const Original = preload("res://scripts/rendering/illustrated_furniture.gd")
const AssetFrames = preload("res://scripts/rendering/asset_frames.gd")
const PACK = "res://assets/furniture/stove_b.frames"
const SHA256 = "0c15899096c386e27ba6c6217be14984532f2789a430dc4a14a002233c187b0a"
const StoveLid=preload("res://scripts/gameplay/stove_lid.gd")
const AUTHORED_SECONDS := 45.0
const HZ := 60.0
const END_FRAMES := 24
const RIM_FRAMES := 7
const LAND_TIME := StoveLid.LAND_TIME
const STEAM_TIME := .56
const DROP_HEIGHT := 6.0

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
		if not _bind_details(frames):return null
		library = frames
		var icons := []
		for direction in frames.assets["study.b3.terminal"].directions:
			icons.append(direction.idle.sample(0.0))
		preload("res://scripts/rendering/kitchen_hd.gd").icons["stove"]=icons
	var painter = new()
	painter.cache_enabled = artist.furniture_art.cache_enabled
	artist.furniture_art = painter
	return painter


# Bind once, keeping Stove B's original clips, layer order and animation clocks.
const PAN_SCALE := 1.10
const BURNER := Vector2(0,-25)
const DETAILS := "res://assets/furniture/kitchen/crew/stove_detail.bin"

static func grip_offset(turn:int)->Vector2:
	# Project the beech handle's socket after the Blender rotation and pitch.
	var angle=deg_to_rad(57)
	var arm=23.75*PAN_SCALE
	var offset=Vector2(sin(angle),cos(angle)).rotated(turn*PI/2)*arm*cos(.045)
	var height=25+(5-1.1*sqrt(.75))*PAN_SCALE+arm*sin(.045)*sqrt(.75)
	return Vector2(offset.x-offset.y,(offset.x+offset.y)*.5)*sqrt(.5)-Vector2(0,height)

static func _bind_details(frames):
	var file=FileAccess.open(DETAILS,FileAccess.READ)
	if not file:return false
	var parts={}
	while file.get_position()<file.get_length():
		var key=file.get_buffer(16).get_string_from_ascii()
		var x=file.get_32()
		var y=file.get_32()
		var bounds=Rect2(Vector2i(x,y),Vector2i(file.get_32(),file.get_32()))
		var image=Image.new()
		if image.load_png_from_buffer(file.get_buffer(file.get_32()))!=OK:return false
		var used=image.get_used_rect().grow(2).intersection(Rect2i(Vector2i.ZERO,image.get_size()))
		if used.has_area():
			var unit=bounds.size/Vector2(image.get_size())
			bounds=Rect2(bounds.position+Vector2(used.position)*unit,Vector2(used.size)*unit)
			image=image.get_region(used)
		else:
			image=Image.create(1,1,false,Image.FORMAT_RGBA8)
		image.fix_alpha_edges()
		image.generate_mipmaps()
		var page=CanvasTexture.new()
		page.diffuse_texture=ImageTexture.create_from_image(image)
		page.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		parts[key]=[page,bounds,image if key.begins_with("grip") else null]
	if parts.size()!=4+43+2*RIM_FRAMES+4*END_FRAMES:return false
	for t in 4:
		var prefix="t%d-"%t
		var grip=frames.cells[prefix+"handle"]
		_replace_cell(grip,parts["grip%d"%t])
		grip.anchors.reach=grip_offset(t)
		for part in ["pan","lid"]:
			_scale_vessel(frames.cells[prefix+part])
		for i in 26:_scale_vessel(frames.cells[prefix+"vent-%02d"%i])
		for i in range(1,44):_replace_cell(frames.cells[prefix+"ports-%02d"%i],parts["gas%d"%i])
		_replace_cell(frames.cells[prefix+"ports"],parts.gas5)
		for i in END_FRAMES:
			var cell=frames.cells[prefix+"heat-%02d"%i]
			_replace_cell(cell,parts["end%d-%d"%[t,i]])
			cell.anchors.reach=cell.anchors.pan+grip.anchors.reach
	for i in RIM_FRAMES:
		var cell=frames.cells["pearl-%d"%i]
		_replace_cell(cell,parts["rim%d"%i])
		cell.bounds.position-=BURNER
		var lip=AssetFrames.Cell.new()
		_replace_cell(lip,parts["lip%d"%i])
		lip.bounds.position-=BURNER
		frames.cells["lip-%d"%i]=lip
	return true

static func _scale_vessel(cell):
	cell.bounds=Rect2(BURNER+(cell.bounds.position-BURNER)*PAN_SCALE,cell.bounds.size*PAN_SCALE)

static func _replace_cell(cell,part):
	cell.texture=part[0]
	cell.bounds=part[1]
	cell.region=Rect2(Vector2.ZERO,cell.texture.get_size())
	cell.hd_mask=null
	cell.alpha=part[2]

func clear_releases() -> void:
	_residual.clear()


# Only the direct cooking completion can start this one-shot. Seeing a ready
# plate after a restore, transfer or redraw can never start the effect.
func on_ready(record: Dictionary, station: Dictionary, time: float) -> void:
	if station.kind != "stove" or record.plate_owner != "station" or not record.meal_ready:return
	if record.meal_station_id != station.id or record.plate_target_id != station.id:return
	_residual[int(station.id)] = {"guest": int(record.guest.id), "token": int(record.token), "time": time}


static func landing_height(age:float)->float:
	# Briefly suspend the cloche, then settle without bouncing.
	return DROP_HEIGHT*(1.0-smoothstep(.055,LAND_TIME,age))

func _release_age(artist, id: int) -> float:
	if not _residual.has(id):return -1
	var edge: Dictionary = _residual[id]
	var record: Dictionary = artist.game.service_guests.get(edge.guest, {})
	var age := float(artist.game.animation_time)-float(edge.time)
	if (age < 0 or age >= STEAM_TIME-.000001 or artist._cooking_reduced_motion()
			or record.is_empty() or record.token != edge.token or record.plate_owner != "station"
			or not record.meal_ready or record.plate_target_id != id or record.meal_station_id != id):
		_residual.erase(id)
		return -1
	return age


func _paint(artist, cell, p: Vector2) -> void:
	var dst := Rect2(p + cell.bounds.position, cell.bounds.size)
	artist.art_draw_texture_rect_region(cell.texture, dst, cell.region, Color(1, 1, 1, artist.opacity))


func _warm(artist, base: Dictionary, p: Vector2, heat: Dictionary, id: int) -> void:
	# Only the articulated pan, handle and lid follow the cook's original grip.
	# The early flame and pressure-release clips replace their own slots; the
	# 24-frame closing clip below is already fully composed in station space.
	var elapsed: float = heat.elapsed
	var motion := CookingFood.vessel(elapsed, heat.remaining, heat.strength)
	var age: float = motion.steam_release_age
	var port := mini(4, floori(elapsed * 20.0 + .000001)) if elapsed < .24 else (
			5 + roundi(fposmod(elapsed, CookingFood.FRY_SECONDS) * 15.0) % 39)
	for layer in base.steady.sample(0.0):
		var cell = layer.cell
		if layer.slot == "ports":
			if port == 0 or heat.remaining<=.000001:continue
			cell = base.ports.sample((port + .5) / 44.0)[1].cell
		elif layer.slot == "lid" and age >= 0.0 and age < 1.30:
			cell = base.vent.sample((floori(age * StoveLid.VENT_HZ + .000001) + .5) / 26.0)[1].cell
		var moving: bool = layer.slot in ["handle", "pan", "lid"]
		_paint(artist, cell, p + motion.pot if moving else p)
		if layer.slot=="handle" and artist.cast_3d!=null:
			artist.cast_3d.grip(artist,id,p,"cooking",cell.anchors.reach+motion.pot)


func _authored_base(artist: Node2D, rotation: int, id: int) -> Dictionary:
	var game = artist.game
	var station: Dictionary = artist._presentation_item(id)
	if station.is_empty():
		if not game.editing or game.interaction == null or game.interaction.drag_kind != "stove":return {}
	elif station.kind != "stove":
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
		layers = _unlit(artist, base, id)
	elif artist._cooking_reduced_motion():
		layers = (base.steady if heat.remaining>.000001 else base.held_unlit).sample(0.0)
	elif heat.seconds == AUTHORED_SECONDS and heat.remaining <= END_FRAMES / HZ + .000001:
		if heat.remaining<=.000001:
			_settle(artist,base,p,facing,heat.elapsed-heat.seconds)
			return true
		# A pause fades the worker but does not rewind this composed lid/flame
		# sequence. Its pan offset is already baked at the signed grip point.
		var k := clampi(END_FRAMES - ceili(heat.remaining * HZ - .000001), 0, END_FRAMES - 1)
		layers = base.last24.sample((k + .5) / END_FRAMES)
	else:
		_warm(artist, base, p, heat, id)
		return true
	for layer in layers:
		_paint(artist, layer.cell, p)
		if layer.slot=="handle" and artist.cast_3d!=null:
			artist.cast_3d.grip(artist,id,p,"cooking",layer.cell.anchors.reach)
	if output:
		if artist.cast_3d!=null:artist.cast_3d.grip(artist,id,p,"collecting_plate")
		var age := _release_age(artist,id)
		var plate_at: Vector2 = p + artist._stove_plate_point(facing,id)
		if age<0:
			artist._covered_plate(plate_at)
			return true
		# All seven authored steam cells follow the same moving plate origin.
		plate_at.y-=landing_height(age)
		var opacity=artist.opacity
		# Leave the opaque kettle under the rising steam until the larger
		# plate covers it. The burner must not show through two fading layers.
		var reveal=smoothstep(.012,.088,age)
		if reveal<1.0:
			artist.opacity=opacity*(1.0-smoothstep(.048,.088,age))
			# The last heat cell still has a raised lid. Keep the closed
			# unlit pot under the dish until the handoff is opaque.
			for layer in base.held_unlit.sample(0.0):
				if layer.slot in ["pan","handle","lid"]:_paint(artist,layer.cell,p)
		# Each pair of frames shares one moving seam. Only the rear
		# half goes behind the plate. Rise and drift are baked in.
		var progress=age/STEAM_TIME
		var steam=opacity*reveal*(1.0-smoothstep(.55,1.0,progress))
		_draw_vapor(artist,plate_at,"pearl-",progress,steam)
		artist.opacity=opacity*reveal
		artist._covered_plate(plate_at)
		_draw_vapor(artist,plate_at,"lip-",progress,steam)
		artist.opacity=opacity
	return true

# The terminal Blender take ends level, 1.704 units above the pan. Continue
# that descent instead of cutting to the mid-air tilt of a regular vent.
func _settle(artist,base:Dictionary,p:Vector2,facing:int,age:float)->void:
	var duration := StoveLid.ready_at(AUTHORED_SECONDS)-AUTHORED_SECONDS
	var lift := 1.704*PAN_SCALE*sqrt(.75)*pow(1.0-clampf(age/duration,0,1),3)
	for layer in base.held_unlit.sample(0.0):
		_paint(artist,layer.cell,p-Vector2(0,lift) if layer.slot=="lid" else p)
	if age<.15:
		var opacity=artist.opacity
		artist.opacity=opacity*(1.0-smoothstep(0.0,.15,age))
		_paint(artist,library.cells["t%d-heat-23"%facing],p)
		artist.opacity=opacity

func _draw_vapor(artist,at:Vector2,prefix:String,progress:float,alpha:float):
	if alpha<=0:return
	var sample=progress*(RIM_FRAMES-1)
	var first=floori(sample)
	for index in [first,first+1]:
		var weight=1.0-absf(sample-index)
		if weight<=0:continue
		artist.opacity=alpha*weight
		_paint(artist,library.cells[prefix+str(index)],at)
