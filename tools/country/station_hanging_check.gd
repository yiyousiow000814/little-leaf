extends SceneTree
# Verify ranges against the authors' board, paired links, lods and collision
# mesh. --write regenerates the sidecar only after checking every shop.
const DIR:="res://town/station/"
const Hanging=preload("res://town/station/hanging.gd")
var signs:={}
var stats:={"panels":0,"loose":0,"pinned":0,"triangles":0,"lods":0,"sign_lods":0}
var failures:=0

func check(ok:bool,why:String)->void:
	if not ok:
		failures+=1
		push_error(why)

func _initialize():
	var hanging=Hanging.new()
	var d=JSON.parse_string(FileAccess.get_file_as_string(DIR+"street.json"))
	var material:=ShaderMaterial.new()
	material.shader=load(DIR+"shaders/trim.gdshader")
	for h in d["房子"]:
		var id:=str(int(h["编号"]))
		var front:=MeshInstance3D.new()
		front.mesh=load(DIR+"meshes/"+id+"_front.res")
		front.material_override=material
		var tag:=identify(front.mesh,id)
		if tag.is_empty():
			front.free()
			continue
		signs[id]=tag
		hanging.signs[id]=tag
		var hull=hanging.facade(front,id,{})
		check(hull.get_faces().size()==tag[1]-(tag[8]-tag[7]+1032),id+" collision")
		check(front.material_override.get_shader_parameter("pendant")==Vector4i(tag[3],tag[4],tag[5],tag[6]),id+" active")
		check(front.mesh==load(DIR+"meshes/"+id+"_front.res"),id+" keeps LODs")
		front.free()
		var path:=DIR+"meshes/"+id+"_awning.res"
		if ResourceLoader.exists(path):check_hem(load(path),id)
	check(signs.size()==27 and stats.panels==9,"station coverage")
	var json:=JSON.stringify(signs).replace("],","],\n")+"\n"
	if failures==0 and OS.get_cmdline_user_args().has("--write"):
		var file:=FileAccess.open(DIR+"signs.json",FileAccess.WRITE)
		file.store_string(json)
		file.close()
	check(json==FileAccess.get_file_as_string(DIR+"signs.json").replace("\r",""),"stale sign table")
	print("signs=",signs.size()," ",stats," failures=",failures)
	quit(1 if failures else 0)

func identify(mesh: Mesh,id:String) -> Array:
	var a=mesh.surface_get_arrays(0)
	var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	var grain:PackedVector2Array=a[Mesh.ARRAY_TEX_UV2]
	for i in p.size():
		# Near corner of the bevel on the 0.60 m board, wood class 1.1.
		if absf(p[i].y-3.492)>.001 or absf(p[i].z-.765)>.0005 or absf(grain[i].x-1.1)>.01:continue
		var x:=snappedf(p[i].x-.0063,.001)
		var end:=i
		while end<p.size() and absf(p[end].x-x)<.057 and absf(p[end].z-.465)<.310 and absf(p[end].y-3.26)<.249:
			end+=1
		var start:=ix.find(i)
		var stop:=ix.find(end)
		if start<1896 or start%3 or stop<=start or stop%3:break
		var v:=Vector4i(ix[start-1464],ix[start-948],ix[start-516],end)
		for j in ix.size():
			var active:bool=ix[j]>=v.x and ix[j]<v.y or ix[j]>=v.z and ix[j]<v.w
			var loose:bool=j>=start-1464 and j<start-948 or j>=start-516 and j<stop
			if active!=loose:
				check(false,id+" triangle split across hinge")
				break
			if active and j<start:
				var point:=p[ix[j]]
				var z:=.675 if j<start-948 else .255
				if absf(point.x-x)>.006 or absf(point.z-z)>.015 or point.y>3.61 or point.y<3.49:
					check(false,id+" moving upper hook")
					break
		# A simplification can remove the ring, never weld it to the wall.
		for level in RenderingServer.mesh_get_surface(mesh.get_rid(),0).lods:
			var raw:PackedByteArray=level.index_data
			var wide:=p.size()>=65536
			var step:=4 if wide else 2
			var last:=false
			for k in range(0,raw.size(),step):
				var idx:=raw.decode_u32(k) if wide else raw.decode_u16(k)
				var moving:=idx>=v.x and idx<v.y or idx>=v.z and idx<v.w
				if k%(3*step)!=0 and last!=moving:
					check(false,id+" mixed LOD")
					break
				last=moving
			stats.sign_lods+=1
		stats.triangles+=int((stop-start+1032)/3.)
		return [p.size(),ix.size(),x,v.x,v.y,v.z,v.w,start,stop]
	check(false,id+" board not found")
	return []

func check_hem(mesh: Mesh,id: String) -> void:
	var node:=MeshInstance3D.new()
	node.mesh=mesh
	Hanging.hem(node)
	var raw=mesh.surface_get_arrays(0)
	var prepared=node.mesh.surface_get_arrays(0)
	var p:PackedVector3Array=prepared[Mesh.ARRAY_VERTEX]
	var uv:PackedVector2Array=prepared[Mesh.ARRAY_TEX_UV2]
	check(p==raw[Mesh.ARRAY_VERTEX] and prepared[Mesh.ARRAY_INDEX]==raw[Mesh.ARRAY_INDEX],id+" rest pose")
	var old=RenderingServer.mesh_get_surface(mesh.get_rid(),0).lods
	var now=RenderingServer.mesh_get_surface(node.mesh.get_rid(),0).lods
	check(old==now,id+" LOD indices")
	stats.lods+=now.size()
	var loose:=0
	var peak:=0.
	for k in p.size():
		var bar_depth:float=(2.97-uv[k].y)*1.4/.52
		var free:=uv[k].x>0.
		if free!=(p[k].z>bar_depth+.001):
			check(false,id+" moves tensioned cloth")
			break
		if free:loose+=1
		peak=maxf(uv[k].x,peak)
	check(loose*23==7*p.size() and is_equal_approx(peak,1.),id+" seam")
	stats.panels+=1
	stats.pinned+=p.size()-loose
	stats.loose+=loose
	node.free()
