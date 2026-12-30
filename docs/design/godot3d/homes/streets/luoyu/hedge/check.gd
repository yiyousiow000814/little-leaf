extends SceneTree

func _init():
	const SOURCE := "wheat/luoyu/village.bin"
	const OFFSET := 10429184
	var file := FileAccess.open("res://"+SOURCE,FileAccess.READ)
	file.seek(OFFSET)
	var raw := []
	for k in 3:
		var size := file.get_32()
		raw.append(file.get_buffer(file.get_32()).decompress(size,FileAccess.COMPRESSION_DEFLATE))
	var wear = preload("res://terrain/places/wear.gd").new()
	var passage = preload("res://terrain/places/entries.gd").new()
	passage.load_bank("res://terrain/places/passage.bin")
	var original = passage.patch(SOURCE,OFFSET,wear.patch(SOURCE,OFFSET,raw),{},0)
	var actual: Array = original.duplicate(true)
	var start := Time.get_ticks_usec()
	preload("res://terrain/places/luoyu_hedge.gd").trim(actual)
	print("post-passage ",original[0].size()/36," after ",actual[0].size()/36," CPU us ",Time.get_ticks_usec()-start)
	var clips := [[139023,139851,4530,12311],[146195,146779,2752,12313]]
	for channel in 3:
		var stride := 48 if channel==2 else 36
		var src := 0
		var tail: int = original[channel].size()
		for clip in clips:
			var kept: int = clip[0]*stride-src
			assert(original[channel].slice(src,src+kept)==actual[channel].slice(src,src+kept))
			src=clip[1]*stride
			var dst: int = clip[0]*stride
			var extra: int = clip[2]*stride - (src-dst)
			if channel==0:
				var corners=(actual[channel].slice(dst,src)+actual[channel].slice(tail,tail+extra)).to_vector3_array()
				var bounds:=AABB(corners[0],Vector3.ZERO)
				for p in corners:
					assert(p.is_finite())
					bounds=bounds.expand(p)
				print(clip[3]," ",bounds)
			tail+=extra
		assert(original[channel].slice(src)==actual[channel].slice(src,original[channel].size()))
		assert(tail==actual[channel].size())
	print("PASS: unrelated triangles, normals and colors exact")
	quit()
