extends SceneTree
class Probe extends Node3D:
	var graded := true
	var connected := true
	var mats := [null,null]
func _initialize():
	call_deferred("run")

func run():
	var p = load("res://terrain/places/main.gd").new()
	var world = Probe.new()
	root.add_child(world)
	world.add_child(p)
	await process_frame
	var cuts: Dictionary = p.legacy_boats.batches
	var f = {}
	var n = 0
	var total = 0
	for k in cuts:
		var file = -1
		for i in p.paths.size():
			if p.paths[i][0] == k:
				file = i
				break
		assert(file >= 0)
		for key in cuts[k]:
			var t = cuts[k][key]
			var out = p.detailed(PackedInt32Array([file, key, 0, t[0]]),f)
			var visible = 0
			for batch in out:
				visible += batch[0][Mesh.ARRAY_VERTEX].size()/3
			var wanted = int(t[0])
			for i in range(0,t[1].size(),2):
				wanted -= int(t[1][i+1]-t[1][i])
			if k=="town/oldcity/fixtures00.bin" and key==1164868:
				var vertices:PackedVector3Array=out[0][0][Mesh.ARRAY_VERTEX]
				var old_flag:=0
				var new_flag:=0
				for v in vertices:
					if v.y<3.:continue
					if Vector2(v.x-11104.,v.z-10336.).length()<2.:old_flag+=1
					if Vector2(v.x-11107.,v.z-10322.).length()<2.:new_flag+=1
				print("Flag old tall vertices ",old_flag," new ",new_flag)
				assert(old_flag==0 and new_flag>0)
			for span in [["oldcity",18721033,2177,3848],["star",26474673,0,208],["star",26515053,0,1163]]:
				if k=="town/%s/streets00.bin"%span[0] and key==span[1]:
					var covered:=0
					for i in range(0,t[1].size(),2):
						covered+=maxi(0,mini(span[3],t[1][i+1])-maxi(span[2],t[1][i]))
					assert(covered==span[3]-span[2])
					print("Retired ",span[0]," offset ",key," faces ",covered)
			if visible != wanted:push_error(str([k,key,visible,wanted]))
			n += 1
			for i in range(0,t[1].size(),2):
				total += t[1][i+1]-t[1][i]
	print("SEA ",n," retired ", total)
	var rural = load("res://terrain/crossings/main.gd").new()
	world.add_child(rural)
	var count = 0
	for page in rural.legacy_boats.rural:
		var span = rural.index.pages[page]
		rural.pages.seek(int(span[0]))
		var data: Dictionary=JSON.parse_string(rural.pages.get_buffer(int(span[1])).get_string_from_utf8())
		var before = 0
		for key in data:before += data[key].size()
		rural.legacy_boats.retire_page(page,data)
		var after = 0
		for key in data:after += data[key].size()
		if before-after != rural.legacy_boats.rural[page].size():push_error("Rural "+page)
		count += before-after
	print("RURAL ",count)
	var stored = 0
	for lod in 3:
		var boat = Node3D.new()
		for tier in [lod,mini(lod+1,2)]:
			boat.add_child(load("res://terrain/boats/m02_%d.scn"%tier).instantiate())
		preload("res://terrain/boats/oars.gd").stow(boat,205)
		for part in boat.find_children("桨_*","MeshInstance3D",true,false):
			stored += 1
			var box: AABB = part.transform*part.mesh.get_aabb()
			print("OAR ",lod," ",part.name," ",box)
		boat.free()
	print("Stowed ",stored)
	var barge := Node3D.new()
	preload("res://terrain/boats/decks.gd").attach(barge,"共用_驳船")
	preload("res://terrain/boats/logs.gd").attach(barge)
	print("Logs ",barge.get_node("LashedTimber").mesh.get_aabb()," walkable ",barge.has_node("DeckPhysics/LogFeet"))
	barge.free()
	var cape = preload("res://terrain/boats/cape.gd").new()
	cape.install(world)
	var quay = preload("res://terrain/boats/quays.gd").new()
	quay.install(world)
	await physics_frame
	await physics_frame
	var pp = rural.index.pages["17_47"]
	rural.pages.seek(int(pp[0]))
	var data: Dictionary=JSON.parse_string(rural.pages.get_buffer(int(pp[1])).get_string_from_utf8())
	cape.equipment(data)
	var checks = 0
	for key in ["barrel","crate","lifering","bollard","winch","lamp"]:
		for prop in data[key]:
			var v := Vector3(prop[0],prop[1],prop[2])
			if v.distance_to(cape.origin)>32.:continue
			var ray := PhysicsRayQueryParameters3D.create(v+Vector3.UP,v-Vector3.UP,8)
			var hit := root.world_3d.direct_space_state.intersect_ray(ray)
			if hit.is_empty() or absf(v.y-hit.position.y)>.025:push_error(str(["Support",key,v,hit]))
			checks+=1
	print("Cape supports ",checks)
	var count_apron:=0
	var max_error:=0.
	for j in 43:
		for i in 45:
			var pos:Vector3=quay.surface(.2-i*.3,14.95-j*.42)
			if i==0 and j==36:pos=Vector3(.65,quay.BED,0.)
			var v:Vector3=quay.ORIGIN+pos
			var ray:=PhysicsRayQueryParameters3D.create(v+Vector3.UP,v-Vector3.UP,8)
			var hit:=root.world_3d.direct_space_state.intersect_ray(ray)
			if hit.is_empty():push_error(str(["Apron",v]))
			else:max_error=maxf(max_error,absf(hit.position.y-v.y))
			count_apron+=1
	print("Quay ",count_apron," max error ",max_error)
	assert(max_error<.01)
	world.queue_free()
	await process_frame
	quit()
