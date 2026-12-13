extends SceneTree
## Inspect packed pixels after placement on the shared page, including transparent RGB.
const Frames = preload("res://scripts/rendering/asset_frames.gd")

func _initialize():
	var file := FileAccess.open("res://traffic.bin",FileAccess.READ)
	if file == null or not _check(file.get_var(false)):
		push_error("Missing or damaged shift atlas coverage")
		quit(1)
		return
	print("PACKED RING, HEAD AND SHIRT COVERAGE PASS")
	quit()

func _check(pack: Dictionary) -> bool:
	var frames := Frames.new()
	if not frames.load_pack(pack,true) or not frames.cells.has("ring"):return false
	for species in 3:
		for back in [false,true]:
			for blink in [false,true]:
				for hat in [false,true]:
					var fur = preload("res://scripts/rendering/directional_character_art.gd").FUR[species]
					if not frames.cells.has("rig/"+str(["head",species,back,blink,hat,fur])):return false
					if not back and not frames.cells.has("rig/"+str(["head",species,false,blink,hat,fur,true])):return false
			for shirt in ["9cbbbd","c98e83","d6b16b","a9b78a","739c7f","b99578","91b2ad","b68b92"]:
				if not frames.cells.has("rig/"+str(["body",species,back,shirt])):return false
	for id in ["rig/bubble","rig/impatient","rig/blocked"]:
		if not frames.cells.has(id) or frames.cells[id].sample_alpha(Vector2.ZERO)<.95:return false
	for kind in Frames.LITTER_KINDS:
		var ids := {}
		for i in Frames.LITTER_VIEWS:
			var angle := i*TAU/Frames.LITTER_VIEWS
			var id := "rig/"+Frames.litter_view(kind,angle)
			if ids.has(id) or not frames.cells.has(id):return false
			if Frames.litter_view(kind,angle-TAU)!=Frames.litter_view(kind,angle):return false
			ids[id] = true
			var part = frames.cells[id]
			if part.alpha.get_region(Rect2i(part.region)).get_used_rect().get_area()<=0:return false
	var cell = frames.cells.ring
	# Probe beyond the diagonal bilinear footprint (sqrt(2) / 128).
	for quarter in 4:
		for angle in range(0,90):
			var axis := Vector2.RIGHT.rotated(deg_to_rad(90*quarter+angle))
			if cell.sample_alpha(axis*.77) > 0 or cell.sample_alpha(axis*1.012) > 0:return false
			var alpha: float = cell.sample_alpha(axis*.91)
			if angle >= 14 and angle <= 76 and absf(alpha-.82) > .01:return false
			if (angle <= 10 or angle >= 80) and alpha > 0:return false
	for page in pack.pages:
		if not page.cells.has("ring"):continue
		var pixels := Image.new()
		if pixels.load_png_from_buffer(page.png) != OK:return false
		var crop := pixels.get_region(Rect2i(cell.region))
		if not Rect2i(Vector2i.ZERO,crop.get_size()).encloses(crop.get_used_rect().grow(2)):return false
		for y in crop.get_height():
			for x in crop.get_width():
				var c := crop.get_pixel(x,y)
				if minf(c.r,minf(c.g,c.b)) < .99:return false
		return true
	return false
