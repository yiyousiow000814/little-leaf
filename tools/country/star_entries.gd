extends SceneTree
## Replay every paired shop slider and home swing in the actual entry code.
## godot --headless --path game --script ../tools/country/star_entries.gd
const Gates = preload("res://terrain/places/entries.gd")
var driver := Gates.new()
var errors := 0

func _initialize():
	call_deferred("run")

func expect(value: bool, owner, what: String):
	if not value:
		errors += 1
		if errors < 10:
			printerr("Xingchuan ",owner," ",what)

func block(fp: FileAccess) -> PackedByteArray:
	var n := fp.get_32()
	return fp.get_buffer(fp.get_32()).decompress(n, FileAccess.COMPRESSION_DEFLATE)

func run():
	var body = JSON.parse_string(FileAccess.get_file_as_string("res://town/star/houses.json"))
	var gates := {}
	for i in body.streams.size():
		var file := "town/star/houses%02d.bin"%i
		var fp := FileAccess.open("res://"+file, FileAccess.READ)
		for row in body.streams[i]:
			var offset := fp.get_position()
			var tag: String = row[0]
			if tag in ["StarDoor","StarDoorGlass"]:
				var chunks := [block(fp),block(fp),block(fp)]
				var left = driver.patch(file,offset,chunks,gates,int(tag=="StarDoorGlass"))
				expect(left[0].is_empty(),row[1],"static panel fragments")
			else:
				for j in 3:
					fp.get_32()
					var size := fp.get_32()
					fp.seek(fp.get_position()+size)
			fp.get_32()
			var count := fp.get_32()
			fp.seek(fp.get_position()+count)
	var swings := 0
	var sliders := 0
	for uid in gates:
		var data: Array = gates[uid]
		var p: Array = data[0]
		var mode := int(p[8])
		if mode == Gates.SLIDE_RIGHT:
			continue
		var parent := Node3D.new()
		var keys := [uid]
		if mode == Gates.SLIDE_LEFT:
			keys.append(uid+":right")
			sliders += 1
		else:
			expect(mode==0,p[0],"wrong inward swing mode")
			swings += 1
		var center := Vector3(p[1],p[2],p[3])
		var tangent := Vector3(p[4],0,p[5]).normalized()
		var normal := tangent.cross(Vector3.UP)
		for key in keys:
			var pieces: Dictionary = gates[key][1]
			var sign_x := -1. if key==uid else 1.
			# Five complete boxes per half, including the handle, and one
			# glass quad. No frame triangles or clipped hardware allowed.
			expect(pieces[0][0].size()==60*36 and pieces[1][0].size()==2*36,p[0],"wrong hardware or pane count")
			if keys.size()==2:
				for mat in [0,1]:
					for point in pieces[mat][0].to_vector3_array():
						expect(sign_x*(point-center).dot(tangent)>0.,p[0],"panel straddles centre")
			driver.mount(parent,[gates[key][0],ArrayMesh.new()])
		root.add_child(parent)
		expect(driver.leaves.size()==keys.size(),p[0],"trigger registration")
		# Approach both faces, stop between them, then leave the trigger.
		for side in [-1.,1.]:
			driver.tick(center+side*normal*2.,.15)
			for node in parent.get_children():
				var ratio: float = driver.leaves[node][6]
				expect(ratio>0. and ratio<1.,p[0],"no partial opening")
			driver.tick(center,1.)
			for j in keys.size():
				var node = parent.get_child(j)
				var old = driver.leaves[node][2]
				if keys.size()==2:
					var distance: float = (-.5 if j==0 else .5)*p[6]
					expect(node.position.distance_to(old+tangent*distance)<.004,p[0],"wrong slide travel")
				else:
					expect(absf(node.rotation.y-1.567)<.001,p[0],"wrong swing")
				for mat in [0,1]:
					for point in gates[keys[j]][1][mat][0].to_vector3_array():
						var opened: Vector3 = node.transform*(point-old)
						expect(absf((opened-center).dot(tangent))>.29,p[0],"blocked centre")
			driver.tick(center+side*normal*8.,1.)
			for node in parent.get_children():
				expect(node.position.distance_to(driver.leaves[node][2])<.002 and absf(node.rotation.y)<.001,p[0],"did not close")
		parent.free()
		expect(driver.leaves.is_empty(),p[0],"leaked trigger")
	print("Star entrance cycles: ",sliders," pairs, ",swings," swings, ",errors," failures")
	quit(0 if errors==0 and sliders==1608 and swings==1398 else 1)
