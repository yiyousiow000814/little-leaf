extends SceneTree
func _initialize():call_deferred("run")
func arr(v:Vector3)->Array:return [v.x,v.y,v.z]
func run():
	var names:Array=JSON.parse_string(FileAccess.get_file_as_string("res://model_packets/keys.json"))
	var out:={}
	for no in names.size():
		var data=FileAccess.get_file_as_bytes("res://model_packets/"+str(no)+".bin")
		var shape:=ArrayMesh.new()
		var cur:=0
		var original:=AABB()
		var defined:=false
		while cur<data.size():
			var n:=data.decode_u32(cur+4)
			var ni:=data.decode_u32(cur+8)
			cur+=12
			var arrays:=[];arrays.resize(Mesh.ARRAY_MAX)
			for a in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL]:
				arrays[a]=data.slice(cur,cur+n*12).to_vector3_array();cur+=n*12
			for a in [Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2]:
				arrays[a]=data.slice(cur,cur+n*8).to_vector2_array();cur+=n*8
			arrays[Mesh.ARRAY_INDEX]=data.slice(cur,cur+ni*4).to_int32_array();cur+=ni*4
			for v in arrays[Mesh.ARRAY_VERTEX]:
				if not defined:original=AABB(v,Vector3.ZERO);defined=true
				else:original=original.expand(v)
			preload("res://town/upholstery.gd").new().tailor(arrays,shape,names[no])
			shape.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		var aabb:=shape.get_aabb()
		out[names[no]]={"original":[arr(original.position),arr(original.end)],"adapted":[arr(aabb.position),arr(aabb.end)],"surfaces":shape.get_surface_count()}
		print(names[no], " ",out[names[no]])
	var f=FileAccess.open("res://../chair-bounds.json",FileAccess.WRITE);f.store_string(JSON.stringify(out,"\t"))
	quit(0)
