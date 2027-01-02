extends SceneTree

const Rooms=preload("res://town/station_rooms.gd")
const Decor=preload("res://terrain/rooms/decor/station.gd")
func _initialize():
	var street=JSON.parse_string(FileAccess.get_file_as_string("res://town/station/street.json"))
	var profile=preload("res://terrain/rooms/decor/joinery.gd").new()
	var out=[]
	assert(street["房子"].size()==27)
	assert(Rooms.PORTALS.size()==27)
	assert(Decor.STREET.size()==27)
	for h in street["房子"]:
		var id=str(int(h["编号"]))
		assert(id in Rooms.PORTALS and id in Decor.STREET)
		var door=Rooms.PORTALS[id]
		var lever=profile.knob(id)
		assert(lever is ArrayMesh)
		var floor_seen=false
		var blocks=Rooms.boxes(h)
		for q in blocks:
			if q[1]==-.085 and q[4]==.17:
				assert(abs(q[2]+door.x*.5)<.001)
				floor_seen=true
			elif -q[2]+q[5]*.5>door.x-.005:
				assert(abs(q[0]-door.y)-q[3]*.5>.474)
		assert(floor_seen)
		var meshes=[]
		var rear=-999.
		for ending in ["_goods","_glass","_doorglass"]:
			var path="res://town/station/meshes/"+id+ending+".res"
			if not ResourceLoader.exists(path):
				meshes.append(0)
				continue
			var mesh:Mesh=load(path)
			var tri=0
			for i in mesh.get_surface_count():
				if ending=="_goods":
					var arr=mesh.surface_get_arrays(i)
					var p=arr[Mesh.ARRAY_VERTEX]
					var normals=arr[Mesh.ARRAY_NORMAL]
					for j in p.size():
						if absf(p[j].y)<.001 and normals[j].y>.99:
							rear=maxf(-p[j].z,rear)
				var idx=mesh.surface_get_array_index_len(i)
				tri+=(idx if idx>0 else mesh.surface_get_array_len(i))/3
			meshes.append(tri)
		assert(meshes.min()>0)
		assert(rear>=door.x-.01)
		out.append([id,door.x,door.y,door.z,blocks.size(),meshes,rear])
	var file=FileAccess.open(OS.get_cmdline_user_args()[0]+"/results.json", FileAccess.WRITE)
	file.store_string(JSON.stringify(out))
	file.close()
	print("Checked ",out.size()," showrooms")
	quit()
