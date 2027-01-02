extends SceneTree
# Run from game with --headless --script res://terrain/hand/check_courses.gd -- oldcity
func _initialize():
	var args = OS.get_cmdline_user_args()
	var paint = preload("res://terrain/hand/city_courses.gd").new()
	var materials = []
	paint.reserve(materials,Texture2DArray.new())
	var checked = 0
	var triangles = 0
	var restored = 0
	var slots = {}
	for source in paint.books:
		if not args.is_empty() and source.get_slice("/",1) not in args:
			continue
		var file = FileAccess.open("res://"+source,FileAccess.READ)
		for key in paint.books[source]:
			file.seek(key)
			var data = []
			for channel in 3:
				var length = file.get_32()
				var n = file.get_32()
				data.append(file.get_buffer(n).decompress(length,FileAccess.COMPRESSION_DEFLATE))
			var orig = data.duplicate()
			var batches = {}
			paint.split(source,key,data,batches)
			checked+=1
			triangles+=int(orig[0].size()/36)
			if batches.is_empty():
				assert(data==orig)
				continue
			for slot in batches:
				var count = batches[slot][0].size()/12
				assert(batches[slot][3].size()==count and batches[slot][4].size()==count)
				restored+=int(count/3)
				slots[slot]=slots.get(slot,0)+int(count/3)
			# Check all original triangles exactly once with their winding,
			# normals and vertex colours. Include the untouched subset.
			batches[-1]=data
			var counts = {}
			for slot in [-2]+batches.keys():
				var row = orig if slot==-2 else batches[slot]
				assert(row[0].size()%36==0 and row[1].size()==row[0].size() and row[2].size()/4==row[0].size()/3)
				for i in int(row[0].size()/36):
					var face = row[0].slice(i*36,i*36+36)+row[1].slice(i*36,i*36+36)+row[2].slice(i*48,i*48+48)
					counts[face]=counts.get(face,0)+(1 if slot==-2 else -1)
					if counts[face]==0:counts.erase(face)
			if not counts.is_empty():
				push_error("Changed geometry "+source+" "+str(key))
				quit(1)
				return
	print("records ",checked," triangles ",triangles," restored ",restored," groups ",slots)
	quit(0 if checked>0 and restored>0 else 1)
