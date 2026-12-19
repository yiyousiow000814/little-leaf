extends RefCounted
## Four signed Basic White Water views. No independent service clock or item mutations.
const Timing = preload("res://scripts/rendering/blink_timing.gd")
const Frames = preload("res://scripts/rendering/asset_frames.gd")
const PACK := "res://assets/furniture/plain_water_t1.frames"
const DIGEST := "27226148019872d4bb9adcb9c95f69b0a7a77457cb5c6960676634a60c949b8b"
const MASTER := "25e3bc68486e9c8d9e96f74f61cd9e54eae4d53a45d4c1f734bda51292918d11"
const PARTS := "712e97e91e6299dc347643989a022d477fd5bef881b3a59cd55d0c4664f5b24e"
const T2_PACK := "res://assets/furniture/plain_water_t2.frames"
const T2_DIGEST := "79eb6b300d9b30f3f45b2a168d6fd7fdaa8c620b642f4eace4492fda284747a9"
const T2_FIRST := 211
const T2_LAST := 252
const T2_TRANSFER := 238
const PACK_T0 := "res://assets/furniture/plain_water_t0.frames"
const T0_DIGEST := "fc13085b00631d4ccf097bfb82ebe83115a3f40c6dc7610bed12ac73e04bebf7"
const T0_AUTHORED := "11f806695074d0617ccb4969a7b9033c0943f0778c73bd1a3dc977a6dc36df3b"
const PACK_T3 := "res://assets/furniture/plain_water_t3.frames"
const T3_DIGEST := "42234ca08f028435c704c64c74f3af993580ab0bab5e2d87d5b971a6fbefe987"
const T3_AUTHORED := "194bd3ba47aca3581492c6f97a9c2c6bb63ff4f7325138d9c8ccf80ee5b48fa1"
const HZ := 60.0
const START := 4464
const READY := 4673
const TAKE := 4701
const END := 4718
const PREPARING := 210.0
const COLLECTING := 42.0

# Only immutable textures and sample tables are shared across views.
static var _library: Dictionary = {}
static var _lift: Array[CanvasTexture] = []
static var _pour: CanvasTexture
static var _levels: Array[CanvasTexture] = []
static var _stationary_t2: Dictionary = {}
var _t2: Dictionary = {}
static var _library_t0: Dictionary = {}
static var _library_t3: Dictionary = {}
var _t0: Dictionary = {}
var _t3: Dictionary = {}
var _tail := {}
var _split := {}
var _served := {}

static var _complete_atlas_checked:=false
static var _complete_atlas_ready:=false

static func has_complete_art()->bool:
	if _complete_atlas_checked:return _complete_atlas_ready
	_complete_atlas_checked=true
	for pair in [[PACK,DIGEST],[PACK_T0,T0_DIGEST],[T2_PACK,T2_DIGEST],[PACK_T3,T3_DIGEST]]:
		if not FileAccess.file_exists(pair[0]) or FileAccess.get_sha256(pair[0])!=pair[1]:return false
	_complete_atlas_ready=true
	return true

static func install():
	if not has_complete_art():return null
	if _library.is_empty():
		if not FileAccess.file_exists(PACK) or FileAccess.get_sha256(PACK) != DIGEST:return null
		var pack = bytes_to_var(FileAccess.get_file_as_bytes(PACK))
		if not pack is Dictionary or pack.get("format") != "plain-water-t1/1":return null
		if pack.get("source") != MASTER or pack.get("parts") != PARTS:return null
		if pack.samples.size() != END - START + 1 or not pack.at.is_finite():return null
		var pixels := Image.new()
		if pixels.load_png_from_buffer(pack.png) != OK:return null
		var texture := ImageTexture.create_from_image(pixels)
		pixels.convert(Image.FORMAT_LA8)
		var frames := Frames.new()
		for key in pack.cells:
			var cell = pack.cells[key]
			if not frames.add_cell(key,texture,pixels,cell[0],cell[1],4.0,{"cup":cell[1]+pack.at*4.0}):return null
		var timeline := []
		for key in pack.samples:
			if not frames.cells.has(str(key)):return null
			timeline.append(frames.cells[str(key)])
		var body = frames.cells.get("body")
		var front = frames.cells.get("foreground")
		if body == null or front == null or not frames.cells.has("drinking_glass"):return null
		preload("res://scripts/rendering/kitchen_hd.gd").bind(body,"Water1body")
		preload("res://scripts/rendering/kitchen_hd.gd").bind(front,"Water1front")
		for step in range(1,17):
			var rising := CanvasTexture.new()
			rising.diffuse_texture = load("res://assets/furniture/kitchen/Lift%d.png"%step)
			rising.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
			_lift.append(rising)
		_pour=CanvasTexture.new()
		_pour.diffuse_texture=load("res://assets/furniture/kitchen/Pour.png")
		_pour.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		for level in 17:
			var page := CanvasTexture.new()
			page.diffuse_texture = load("res://assets/furniture/kitchen/Glass%d.png"%level)
			page.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
			_levels.append(page)
		_library = {"body":body,"front":front,"timeline":timeline,"at":pack.at,"glass":frames.cells.drinking_glass,
			"edit":[{"slot":"body","cell":body},{"slot":"foreground","cell":front}]}
	var art=new()
	art._t0=_load_t0()
	art._t2=_load_t2()
	art._t3=_load_t3()
	if art._t0.is_empty() or art._t2.is_empty() or art._t3.is_empty():return null
	preload("res://scripts/rendering/kitchen_hd.gd").icons["beverage"]=[art.idle(0),art.idle(1),art.idle(2),art.idle(3)]
	return art
static func _load_t0() -> Dictionary:
	if not _library_t0.is_empty():return _library_t0
	if not FileAccess.file_exists(PACK_T0) or FileAccess.get_sha256(PACK_T0)!=T0_DIGEST:return {}
	var p=bytes_to_var(FileAccess.get_file_as_bytes(PACK_T0))
	if not p is Dictionary or p.get("format")!="plain-water-t0-press/1" or p.get("source")!=T0_AUTHORED:return {}
	if not p.at is Vector2 or not p.at.is_finite() or not p.press is PackedVector2Array or p.press.size()!=24 or p.poses.size()!=255:return {}
	var pixels:=Image.new()
	if pixels.load_png_from_buffer(p.png)!=OK:return {}
	var tex:=ImageTexture.create_from_image(pixels)
	pixels.convert(Image.FORMAT_LA8)
	var frames=Frames.new()
	for key in p.cells:
		var c:Array=p.cells[key]
		if not frames.add_cell(key,tex,pixels,c[0],c[1],4.0,{"cup":c[1]+p.at*4.0}):return {}
	var seq:=[]
	for k in p.poses:
		if not frames.cells.has(str(k)):return {}
		seq.append(frames.cells[str(k)])
	preload("res://scripts/rendering/kitchen_hd.gd").bind(frames.cells.full,"Water0full")
	_library_t0={"full":frames.cells.full,"poses":seq,"press":p.press,"at":p.at,"edit":[{"slot":"body","cell":frames.cells.full}]}
	return _library_t0

static func _load_t3() -> Dictionary:
	if not _library_t3.is_empty():return _library_t3
	if not FileAccess.file_exists(PACK_T3) or FileAccess.get_sha256(PACK_T3)!=T3_DIGEST:return {}
	var p=bytes_to_var(FileAccess.get_file_as_bytes(PACK_T3))
	if not p is Dictionary or p.get("format")!="plain-water-t3-press/1" or p.get("source")!=T3_AUTHORED:return {}
	if not p.at is Vector2 or not p.at.is_finite() or not p.press is PackedVector2Array or p.press.size()!=24 or p.poses.size()!=255:return {}
	var pixels:=Image.new()
	if pixels.load_png_from_buffer(p.png)!=OK:return {}
	var tex:=ImageTexture.create_from_image(pixels)
	pixels.convert(Image.FORMAT_LA8)
	var frames=Frames.new()
	for key in p.cells:
		var c:Array=p.cells[key]
		if not frames.add_cell(key,tex,pixels,c[0],c[1],4.0,{"cup":c[1]+p.at*4.0}):return {}
	var seq:=[]
	for k in p.poses:
		if not frames.cells.has(str(k)):return {}
		seq.append(frames.cells[str(k)])
	preload("res://scripts/rendering/kitchen_hd.gd").bind(frames.cells.full,"Water3full")
	_library_t3={"full":frames.cells.full,"poses":seq,"press":p.press,"at":p.at,"edit":[{"slot":"body","cell":frames.cells.full}]}
	return _library_t3



static func _load_t2() -> Dictionary:
	if not _stationary_t2.is_empty():return _stationary_t2
	var p = bytes_to_var(FileAccess.get_file_as_bytes(T2_PACK))
	if not p is Dictionary or p.get("format") != "plain-water-t2-signed/1" or p.get("turn") != 2:return {}
	if p.get("master") != MASTER or p.get("parts") != PARTS or p.get("first") != T2_FIRST or p.get("last") != T2_LAST or p.get("owner_flip") != T2_TRANSFER:return {}
	if not p.at is Vector2 or not p.at.is_finite() or not p.poses is PackedVector2Array or p.poses.size()!=int(COLLECTING):return {}
	if p.poses[26]!=Vector2.RIGHT or p.poses[27]!=Vector2.RIGHT or p.poses[41]!=Vector2.ONE:return {}
	var pixels := Image.new()
	if pixels.load_png_from_buffer(p.png) != OK:return {}
	var tex := ImageTexture.create_from_image(pixels)
	pixels.convert(Image.FORMAT_LA8)
	var cells = Frames.new()
	var pivot := Vector2(160,288)
	for part in ["full","body","front"]:
		if not cells.add_cell(part,tex,pixels,p.cells[part],pivot,4.0,{"cup":pivot+p.at*4.0}):return {}
	for name in ["full","body","front"]:preload("res://scripts/rendering/kitchen_hd.gd").bind(cells.cells[name],"Water2"+name)
	_stationary_t2 = {"body":cells.cells.body,"front":cells.cells.front,"full":cells.cells.full,"at":p.at,"poses":p.poses,
		"edit":[{"slot":"body","cell":cells.cells.full}]}
	return _stationary_t2

func _opaque(turn:int)->Dictionary:
	if turn==0:return _t0
	if turn==3:return _t3
	return {}

func can_paint(rotation: int) -> bool:
	return rotation == 1 or (rotation == 2 and not _t2.is_empty()) or not _opaque(rotation).is_empty()

func press_opaque(turn: int, artist, id: int, worker: Dictionary, index: int) -> Dictionary:
	var pack:=_opaque(turn)
	if pack.is_empty() or artist.game.editing or worker.get("art_action")!="preparing_drink" or worker.get("job_kind")!="brew":return {}
	var rec:Dictionary=artist.game.service_guests.get(int(worker.get("job_guest_id",-1)),{})
	if rec.get("drink_owner")!="beverage" or rec.get("token")!=worker.get("job_token") or rec.get("drink_station_id")!=id:return {}
	if artist.game.staff_states[index].get("art_target_id")!=id:return {}
	var phase:=float(worker.get("art_phase",0.0))
	if not is_finite(phase) or phase<0.0:return {}
	var t:=phase*PREPARING
	if t<3.0 or t>30.0:return {}
	var key:=clampi(floori(t+.000001)-1,0,23)
	# Aim for the lower face of the flush disc, within its 2.96 unit radius.
	var pad:Vector2=pack.press[key]
	if pack.full.hd_mask!=null:
		var face:=Vector2(0,22.5).rotated(turn*PI/2.0)
		pad=Vector2((face.x-face.y)/sqrt(2.0),(face.x+face.y)/sqrt(8.0)-33.5)
		pad.y+=2.25 if turn==0 else 1.0
	return {"pad":pad,"frame":key+1,"weight":smoothstep(3.0,14.0,t)*(1.0-smoothstep(19.0,30.0,t))}

func collect_t2(artist, id: int, worker: Dictionary, index: int) -> Dictionary:
	# Only signed stationary keys. Never copy the source Fox departure
	# heading or couple this retargeting to authoritative service rules.
	if _t2.is_empty() or artist.game.editing or worker.get("art_action")!="collecting_drink" or worker.get("job_kind")!="brew":return {}
	var r:Dictionary=artist.game.service_guests.get(int(worker.get("job_guest_id",-1)),{})
	if r.get("drink_station_id")!=id or r.get("token")!=worker.get("job_token"):return {}
	var occupied:bool=r.get("drink_owner")=="station" and r.get("drink_target_id")==id
	var held:bool=r.get("drink_owner")=="staff" and r.get("drink_staff_index")==index
	if not occupied and not held:return {}
	var phase:=float(worker.get("art_phase",-1.0))
	if not is_finite(phase) or phase<0.0 or phase>1.000001:return {}
	# Use the owner's side of the discrete authored grip at non-60 Hz too:
	# the existing contact threshold may land between adjacent source keys.
	var border:=T2_TRANSFER-T2_FIRST
	var lo:=border if held else 0
	var hi:=int(COLLECTING)-1 if held else border-1
	var at:=clampf(phase*COLLECTING-1.0,float(lo),float(hi))
	var i:=mini(floori(at+.000001),hi)
	var j:=mini(i+1,hi)
	var p:Vector2=_t2.poses[i].lerp(_t2.poses[j],clampf(at-i,0.0,1.0))
	return {"key":T2_FIRST+i,"reach":p.x,"withdraw":p.y}

func begin_frame(artist) -> void:
	_split.clear()
	# The simulation retires work-station IDs after delivery. Keep only a
	# presentation lease for the same order, without reviving a workstation.
	for guest_id in _served.keys():
		var record: Dictionary = artist.game.service_guests.get(guest_id,{})
		if (record.get("drink_owner") not in ["staff","table"] or record.get("dishes_collected",false)
			or not _leased(guest_id,record)):
			_served.erase(guest_id)
	# Moving a cabinet during a paused edit must not replay its previous shutter.
	for id in _tail.keys():
		var item: Dictionary = artist.game.model.get_item(id)
		var edge: Dictionary = _tail[id]
		if item.get("kind") != "beverage" or item.get("rot") != edge.turn or item.x != edge.x or item.z != edge.z:
			_tail.erase(id)
		elif artist.game.animation_time < edge.time or artist.game.animation_time > edge.time + (END-TAKE)/HZ:
			_tail.erase(id)

func owns(artist, rotation: int, id: int) -> bool:
	if not can_paint(posmod(rotation,4)) or not is_instance_valid(artist.game):return false
	var item: Dictionary = artist._presentation_item(id)
	if not item.is_empty():return item.kind == "beverage"
	return artist.game.editing and artist.game.interaction != null and artist.game.interaction.drag_kind == "beverage"

func defer_face(id: int) -> bool:
	if _split.has(id):return false
	_split[id] = true
	return true

func idle(turn: int) -> Array:
	var opaque:=_opaque(turn)
	if not opaque.is_empty():return opaque.edit
	return _t2.edit if turn==2 and not _t2.is_empty() else _library.edit

func pickup(turn: int) -> Vector2:
	var opaque:=_opaque(turn)
	# Project the top centre of the Blender tray rest for both drawing and pickup.
	var cell = opaque.full if not opaque.is_empty() else (_t2.front if turn==2 and not _t2.is_empty() else _library.front)
	if cell.hd_mask!=null:
		var rest:=Vector2(0,22).rotated(turn*PI/2.0)
		return Vector2((rest.x-rest.y)/sqrt(2.0),(rest.x+rest.y)/sqrt(8.0)-17.97)
	if not opaque.is_empty():return opaque.at
	return _t2.at if turn==2 and not _t2.is_empty() else _library.at

func _paint(artist, cell, p: Vector2) -> void:
	var dst := Rect2(p + cell.bounds.position,cell.bounds.size)
	artist.art_draw_texture_rect_region(cell.texture,dst,cell.region,Color(1,1,1,artist.opacity))

func foreground(artist, p: Vector2, turn: int) -> void:
	if not _opaque(turn).is_empty():return
	_paint(artist,_t2.front if turn==2 else _library.front,p)

func paint(artist, p: Vector2, id: int, turn: int) -> void:
	var opaque:=_opaque(turn)
	if not opaque.is_empty():
		_paint(artist,opaque.full,p)
		if artist.game.editing:return
		# Legacy press frames contain a rectangle of the original cabinet.
		# Only overlay the moving liquid and glass on the high-density body.
		if opaque.full.hd_mask!=null:
			_draw_fill(artist,id,turn,p)
			return
		var key:=_sample(artist,id)
		if key<START:
			# Retain one stationary filled glass after reload/detour even when
			# the active collector is temporarily absent from the draw snapshot.
			for record in artist.game.service_guests.values():
				if record.get("drink_owner")=="station" and record.get("drink_target_id")==id:
					key=READY
					break
		if key>=START and key<=END:_paint(artist,opaque.poses[key-START],p)
		return
	if turn==2:
		# Exact full combined idle source. Body and foreground separate only
		# when the existing actor occlusion path interleaves the forearm.
		_paint(artist,_t2.body if _split.has(id) else _t2.full,p)
		return
	_paint(artist,_library.body,p)
	if not artist.game.editing:artist._station_payloads(id,"beverage",1)
	if not _split.has(id):foreground(artist,p,turn)

func _continuation(artist, id: int) -> int:
	if not _tail.has(id):return -1
	var edge: Dictionary = _tail[id]
	var game = artist.game
	var r: Dictionary = game.service_guests.get(edge.guest,{})
	if (r.get("token") != edge.token or r.get("drink_station_id") != id or r.get("drink_owner") != "staff"
		or r.get("drink_staff_index") != edge.staff or edge.staff >= game.staff_states.size()):
		_tail.erase(id)
		return -1
	var w: Dictionary = game.staff_states[edge.staff]
	if w.get("job_token") != edge.token or w.get("job_guest_id") != edge.guest or w.get("art_action") != "carrying_drink":
		_tail.erase(id)
		return -1
	var tick := TAKE + floori((float(game.animation_time)-edge.time)*HZ + .000001)
	return tick if tick >= TAKE and tick <= END else -1

# The fixture owns the upright glass only up to the actual game handoff.
# Later samples close the empty lift. Never claim the staff/table order here.
func _sample(artist, id: int) -> int:
	var game = artist.game
	var chosen: Dictionary = {}
	var row_index := -1
	var occupied := 0
	for record in game.service_guests.values() + game.floor_tasks.messes.values():
		if artist._station_drink_fill(record,id) >= 0.0:
			occupied += 1
			if occupied > 1 or record.get("drink_station_id") != id:return -1
		if record.get("drink_station_id") != id or not record.get("guest") is Dictionary:continue
		var owner = record.get("drink_owner")
		if owner not in ["beverage","station","staff"]:continue
		for i in game.staff_states.size():
			var w: Dictionary = game.staff_states[i]
			if (w.get("job_kind") != "brew" or w.get("art_target_id") != id
				or w.get("art_guest_id") != record.guest.get("id") or w.get("job_token") != record.get("token")):continue
			if owner == "staff" and record.get("drink_staff_index") != i:continue
			if row_index != -1:return -1
			chosen = record
			row_index = i
	if row_index == -1:
		if occupied != 0:return -1 # Resume without a collector: retain the original full cup.
		return _continuation(artist,id)
	var worker: Dictionary = game.staff_states[row_index]
	var phase := float(worker.get("art_phase",-1.0))
	if not is_finite(phase) or phase < 0 or phase > 1.000001:return -1
	var action = worker.get("art_action")
	var owner = chosen.drink_owner
	if owner == "staff" and occupied == 0 and action == "collecting_drink":
		var item: Dictionary = artist._presentation_item(id)
		var since := clampf(phase * COLLECTING - 28.0,0.0,14.0)
		_tail[id] = {"guest":chosen.guest.id,"staff":row_index,"token":chosen.token,
			"x":item.x,"z":item.z,"turn":item.rot,"time":float(game.animation_time)-since/HZ}
		return TAKE + floori(since + .000001)
	_tail.erase(id)
	if occupied != 1:return -1
	if owner == "beverage" and action == "preparing_drink":
		return START + clampi(floori(phase * PREPARING + .000001)-1,0,READY-START)
	if owner == "station" and chosen.get("drink_target_id") == id and action in ["preparing_drink","collecting_drink"]:
		return READY
	return -1

# Project the inset on the vertical face, independent of the reach target.
func _button_light(artist,p:Vector2,turn:int,seconds:float):
	var u:=seconds-Timing.PRESS
	var power:=smoothstep(0.0,.09,u)*(1.0-smoothstep(Timing.PREP-.30,Timing.PREP,seconds))
	if not artist._cooking_reduced_motion():
		power*=1.0-.20*smoothstep(Timing.RISE,Timing.SETTLE,seconds)
	var pad:=Vector2(0,22.545).rotated(turn*PI/2.0)
	var center:=p+Vector2((pad.x-pad.y)/sqrt(2.0),(pad.x+pad.y)/sqrt(8.0)-33.5)
	if not _lights.has(turn):_lights[turn]=_make_light(turn)
	var texture:CanvasTexture=_lights[turn]
	artist.art_draw_texture_rect_region(texture,Rect2(center-Vector2(5,6),Vector2(10,12)),
		Rect2(Vector2.ZERO,Vector2(texture.get_size())),Color(1,1,1,power*artist.opacity))

# Project one smooth enamel ring and the inset droplet onto the face.
# Cache both orientations so the only per-frame change is intensity.
static var _lights:Dictionary={}
static func _make_light(turn:int)->CanvasTexture:
	var img=Image.create(240,288,false,Image.FORMAT_RGBA8)
	var slope=.5 if turn==0 else -.5
	for y in img.get_height():
		for x in img.get_width():
			var px=(x+.5)/24.0-5.0
			var py=(y+.5)/24.0-6.0
			var point=Vector2(px*sqrt(2.0),(py-px*slope)/.8660254)
			var r=point.length()
			var bloom=exp(-.5*pow(maxf(r-2.4,0.0)/.93,2))
			var band=exp(-.5*pow((r-2.36)/.26,2))
			var tint=Color(.085,.51,.46).lerp(Color(.55,1.0,.90),band)
			var drop=point.distance_to(Vector2(0,.47))-1.02
			if point.y<.0:drop=(absf(point.x)-.54*(point.y+1.67))*.88
			tint=tint.lerp(Color(.93,1.0,.98),1.0-smoothstep(-.07,.07,drop))
			var surface=1.0-smoothstep(2.52,2.99,r)
			tint=tint.lerp(Color(.45,1,.88),1.0-surface)
			tint.a=lerpf(.36*bloom,1.0,surface)
			img.set_pixel(x,y,tint)
	img.generate_mipmaps()
	var page:=CanvasTexture.new()
	page.diffuse_texture=ImageTexture.create_from_image(img)
	page.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	return page

func _draw_fill(artist, id:int, turn:int, p:Vector2) -> void:
	for orders in [artist.game.service_guests,artist.game.floor_tasks.messes]:
		for record in orders.values():
			var fill:float=artist._station_drink_fill(record,id)
			if fill<0.0:continue
			var at:=p+pickup(turn)
			# The button bottoms out first. Blender holdouts hide the part
			# below the circular opening throughout the upward stroke.
			if record.get("drink_owner")=="beverage":
				var tick:=_sample(artist,id)-START
				if tick<0:return
				var step:=roundi(17.0*smoothstep(17.0,55.0,float(tick)))
				var live_seconds:float=-1.0
				if artist.game.get("blink_review")==true:
					for worker in artist.game.staff_states:
						if worker.art_action=="preparing_drink" and worker.art_target_id==id and worker.art_guest_id==record.guest.id and worker.job_token==record.token and artist.game._blink_order(worker):
							live_seconds=worker.art_phase*Timing.PREP
							step=Timing.lift_step(live_seconds)
							if live_seconds>=Timing.PRESS and turn in [0,3]:
								_button_light(artist,p,turn,live_seconds)
							break
				if step==0:return
				if step<17:
					_draw_glass_page(artist,at,_lift[step-1])
					return
				# Delay only the water effect. Preserve service and pickup clocks.
				fill=Timing.fill(live_seconds) if live_seconds>=0 else clampf((tick-59.0)/119.0,0.0,1.0)
			var phase=roundi(fill*120.0)
			if phase>0 and phase<120 and turn in [0,3]:
				# Cycles rendered the stream and ripples inside the actual glass.
				# The far lip is behind the stream and the near lip covers it.
				var index=phase-1
				var origin=Vector2(index%17,floori(index/17.0))*Vector2(160,320)
				artist.ellipse(at+Vector2(.5,.5),Vector2(4.2,1.6),Color(.34,.39,.25,.14))
				artist.art_draw_texture_rect_region(_pour,Rect2(at-Vector2(4,14),Vector2(8,16)),
					Rect2(origin,Vector2(160,320)),Color(1,1,1,artist.opacity))
			else:
				glass(artist,at,true,fill)
			return

func payload(artist, id: int, turn: int) -> bool:
	# For this exact T2 lighting/camera the opaque source occludes the lift
	# and station glass. Do not draw the amber fallback through the hood.
	if turn==2:return not _t2.is_empty()
	if turn==1 and _library.front.hd_mask!=null:
		_draw_fill(artist,id,turn,Vector2.ZERO)
		return true
	var tick := _sample(artist,id)
	if tick < START or tick > END:return false
	# No opacity shortcuts: the opaque T1 overhang genuinely occludes the mechanism.
	_paint(artist,_library.timeline[tick - START],Vector2.ZERO)
	return true

# Only the presentation lease survives retirement. No workstation, service or
# recipe is reconstructed from the current layout or the order of the guests.
static func _glass_key(guest_id: int, record: Dictionary) -> String:
	if (record.get("drink_owner") != "table" or record.get("drink_station_id") != -1
		or record.get("drink_staff_index") != -1 or record.get("drink_ready") != true
		or record.get("drink_done") != true or record.get("dishes_collected") != false
		or record.get("recipes",{}).has("drink")):return ""
	var guest: Dictionary = record.get("guest",{})
	var table_id := int(record.get("drink_target_id",-1))
	if (guest_id < 1 or guest.get("id") != guest_id or table_id < 1
		or guest.get("table_id") != table_id or int(record.get("token",-1)) < 1):return ""
	return "%d:%d:%d" % [guest_id,int(record.token),table_id]

func _leased(guest_id: int, record: Dictionary) -> bool:
	return (_served.has(guest_id) and is_same(_served[guest_id].order,record)
		and _served[guest_id].token == record.get("token"))

func save_glasses(visits: Dictionary, snapshot: Dictionary) -> void:
	var keys := []
	for guest_id in _served:
		var record: Dictionary = visits.get(guest_id,{})
		if not _leased(guest_id,record):continue
		var key := _glass_key(guest_id,record)
		if not key.is_empty():keys.append(key)
	if not keys.is_empty():
		keys.sort()
		snapshot["plain_water_glasses"] = keys

func restore_glasses(visits: Dictionary, snapshot: Dictionary) -> void:
	_served.clear()
	# The codec has validated at most 60 visits. Match canonical keys exactly,
	# not loosely parsed integers. Ignore malformed or partial sets as a unit.
	var keys = snapshot.get("plain_water_glasses",[])
	if not keys is Array or keys.is_empty() or keys.size() > visits.size():return
	var remaining := {}
	for key in keys:
		if not key is String or key.is_empty() or remaining.has(key):return
		remaining[key] = true
	var restored := {}
	for guest_id in visits:
		var record: Dictionary = visits[guest_id]
		if remaining.erase(_glass_key(guest_id,record)):
			restored[guest_id] = {"order":record,"token":record.token}
	if remaining.is_empty():_served = restored

func serves(artist, record: Dictionary) -> bool:
	var station_id := int(record.get("drink_station_id",-1))
	var guest_id := int(record.get("guest",{}).get("id",-1))
	if station_id < 0:
		return (record.get("drink_owner")=="table" and not record.get("dishes_collected",false)
			and _leased(guest_id,record))
	var item: Dictionary = artist._presentation_item(station_id)
	if item.get("kind")!="beverage" or not can_paint(int(item.get("rot",-1))):return false
	if guest_id >= 0 and record.get("drink_owner") in ["staff","table"] and not _served.has(guest_id):
		_served[guest_id] = {"order":record,"token":record.get("token")}
	return true

func glass(artist, base: Vector2, shadow: bool, fill:=1.0) -> void:
	if shadow:artist.ellipse(base+Vector2(.5,.5),Vector2(4.2,1.6),Color(.34,.39,.25,.14))
	var page:=_levels[clampi(roundi(fill*16.0),0,16)]
	_draw_glass_page(artist,base,page)

func _draw_glass_page(artist, base:Vector2, page:CanvasTexture) -> void:
	artist.art_draw_texture_rect_region(page,Rect2(base-Vector2(6,14),Vector2(12,20)),
		Rect2(Vector2.ZERO,page.get_size()),Color(1,1,1,artist.opacity))
