extends SceneTree
## Small synthetic ceiling bank in the same row-major format as interior_bake.
const Shelter = preload("res://terrain/rooms/shelter.gd")

func data(rows):
	var meta = JSON.stringify([[rows.size(),0,0,0,0]]).to_utf8_buffer()
	var raw := PackedByteArray()
	raw.resize(4)
	raw.encode_u32(0,meta.size())
	raw.append_array(meta)
	for item in rows:
		var row := PackedFloat32Array()
		row.resize(20)
		row[0]=item[0]
		row[10]=item[1]
		row[3]=item[2]
		row[11]=item[3]
		row[7]=item[4]
		row[5]=item[5]
		raw.append_array(row.to_byte_array())
	return raw

func _initialize():
	# Two wings separated by an open court. Roof over the left wing covers
	# the ceiling below it. Ground and an ordinary beam must never bridge them.
	var rows = [[10,10,0,0,0,.17],[4,10,-3,0,2.8,.053],[10,.12,0,0,2.75,.12],
		[4,10,3,0,2.8,.053],[4,10,-3,0,5.7,.053]]
	for i in 2:
		var panels = Shelter.panels(data(rows))
		assert(panels.size()==2)
		var protected := 0
		for slab in panels:
			assert(not slab.has_point(Vector3(0,1.6,0)))
			if slab.has_point(Vector3(-3,5.,0)):protected+=1
			if slab.has_point(Vector3(3,1.6,0)):protected+=1
		assert(protected==2)
		rows.reverse()
	print("Ceiling shelter: upper floor, lower floor, open court and reversed order OK")
	quit()
