extends SceneTree

func _init():
	const SOURCE := "wheat/qiaotou/village.bin"
	const OFFSET := 3879743
	var src := FileAccess.open("res://"+SOURCE,FileAccess.READ)
	src.seek(OFFSET)
	var raw := []
	for k in 3:
		var size := src.get_32()
		raw.append(src.get_buffer(src.get_32()).decompress(size,FileAccess.COMPRESSION_DEFLATE))
	var wear = preload("res://terrain/places/wear.gd").new()
	var fm = preload("res://terrain/places/entries.gd").new()
	fm.load_bank("res://terrain/places/answered_steps.bin")
	assert(not fm.banks.has(SOURCE))
	fm.load_bank("res://terrain/places/qiao_walls.bin")
	assert(fm.banks[SOURCE][3].keys()==[OFFSET])
	var original: Array = wear.patch(SOURCE,OFFSET,raw)
	assert(original[0].size()==250087*36)
	var now: Array = fm.patch(SOURCE,OFFSET,original,{},0)
	var xyz: PackedVector3Array = now[0].to_vector3_array()
	assert(xyz.size()==now[1].size()/12 and xyz.size()==now[2].size()/16)
	for v in xyz:assert(v.is_finite())
	print("PASS fences: ",original[0].size()/36," -> ",xyz.size()/3," triangles. Original answered_steps keys disjoint.")
	quit()
