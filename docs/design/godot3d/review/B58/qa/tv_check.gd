extends SceneTree
const L=preload("res://park_methods.gd")
var failures:=0
var checks:=0
var report:=[]
func _initialize():call_deferred("run")
func ok(label: String, pass_test: bool, details = null):
	checks+=1
	if not pass_test:failures+=1
	report.append({"test":label,"pass":pass_test,"details":details})
	print("PASS " if pass_test else "FAIL ",label," ",details)
func run():
	var q=preload("res://quality_stub.gd").new();q.name="Quality";root.add_child(q)
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://manifest.json"))
	var by={"leaf":"park","wheat":"mai","qiaotou":"qiaotou","luoyu":"luoyu"}
	var libs:={}
	for bank in by.values():
		libs[bank]=L.new(bank)
		var l=libs[bank]
		for key in data.screen_models[bank]:
			var model=data.screen_models[bank][key]
			var screen_uvs:={}
			for s in 7:
				var variant=key+"#screen_"+str(s)
				var shapes=l._shape(variant);var tri:=0
				for a in shapes:tri+=a.surface_get_array_index_len(0)/3
				var screen=shapes.back().surface_get_arrays(0)
				var variant_parts=l.manifest.models[variant]
				var ink=l._material(variant_parts.back(),["#aaaabb","#ccbbaa","#999999","#776655","#eeeeee"],"412")
				var shader_value=ink.get_shader_parameter("shine")
				var material_name=variant_parts.back()[0]
				var emissive=0. if not material_name.ends_with("发光") else 1.15
				var expected=model.variant_triangles
				var uvs=screen[Mesh.ARRAY_TEX_UV]
				if s>0:screen_uvs[str(uvs)]=true
				ok(bank+"/"+variant,tri==expected and shapes.back().surface_get_array_index_len(0)==6 and (emissive==0. if s==0 else absf(emissive-1.15)<.0001),{"triangles":tri,"screen_triangles":shapes.back().surface_get_array_index_len(0)/3,"material":material_name,"emission_source_branch":emissive,"headless_shader_param":shader_value})
			ok(bank+"/"+key+" six exact atlas UV sets",screen_uvs.size()==6,screen_uvs.size())
	for row in data.reviewed_houses:
		var l=libs[by[row.region]]
		var plan=l.manifest.plans[row.house]
		var item=row.new
		var group:=Node3D.new();root.add_child(group)
		l._items(group,{"items":[item],"colors":plan.colors},true)
		var meshes:=0;var bodies:=0;var body_pose:=true;var screen_count:=0
		var expected_pose=Transform3D(Basis(Vector3.UP,deg_to_rad(item[4])),Vector3(item[1],item[2],item[3]))
		for n in group.get_children():
			if n is MultiMeshInstance3D:
				meshes+=1
				var pose=n.get_meta("diagnostic_poses")[0]
				if not pose.is_equal_approx(expected_pose):body_pose=false
				if n.multimesh.mesh.surface_get_array_index_len(0)==6:screen_count+=1
			elif n is StaticBody3D:
				bodies+=1
				if not n.transform.is_equal_approx(expected_pose):body_pose=false
				var box=item[6]
				var solid=n.get_child(0)
				if not solid.shape.size.is_equal_approx(Vector3(box[3]-box[0],box[5]-box[2],box[4]-box[1])):body_pose=false
		ok("mount "+row.house,screen_count==1 and body_pose and bodies==(1 if item[6] else 0),{"one_screen":screen_count,"parts":meshes,"bodies":bodies,"pose_sync":body_pose})
		# Replacement chair uses existing park._items with one common pose.
		for t in row.turns:
			if not t.has("retained_replace"):continue
			var chair=t.new
			var seat=Node3D.new();root.add_child(seat)
			l._items(seat,{"items":[chair],"colors":plan.colors},true)
			var good=true;var nbody:=0
			var pose=Transform3D(Basis(Vector3.UP,deg_to_rad(chair[4])),Vector3(chair[1],chair[2],chair[3]))
			for n in seat.get_children():
				if n is StaticBody3D:nbody+=1;good=good and n.transform.is_equal_approx(pose)
				elif n is MultiMeshInstance3D:good=good and n.get_meta("diagnostic_poses")[0].is_equal_approx(pose)
			ok("replacement chair "+row.house,good and nbody==1,{"pose_sync":good,"bodies":nbody})
			seat.queue_free()
		group.queue_free()
	for reg in data.furniture:
		var a=reg.split("/");var district=a[0];var house=a[1]
		var idx=JSON.parse_string(FileAccess.get_file_as_string("res://town/furnish/"+district+".json"))
		var f=FileAccess.open("res://town/furnish/"+district+".bin",FileAccess.READ);var span=idx[house]
		f.seek(span[0]);var layout=JSON.parse_string(f.get_buffer(span[1]).decompress(span[2],FileAccess.COMPRESSION_DEFLATE).get_string_from_utf8())
		for change in data.furniture[reg].changes:
			var row=layout[0][change[0]]
			var boolsame=row==change[2]
			ok("furnish exact pose "+reg+" "+row[0],boolsame,row)
	var f=FileAccess.open("res://../tv-check-result.json",FileAccess.WRITE);f.store_string(JSON.stringify({"checks":checks,"failures":failures,"tests":report},"\t"))
	print("B58 CHECKS=",checks," FAILURES=",failures)
	quit(0 if failures==0 else 1)
