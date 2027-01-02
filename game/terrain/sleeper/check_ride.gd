extends SceneTree
## godot --headless --path game --script res://terrain/sleeper/check_ride.gd

func _initialize():
	run.call_deferred()

# Inspect the runtime mesh rather than the unmodified GLB. Every section
# must retain four edges with height, rather than a zero-thickness cap.
static func roof_sections(room):
	var count=0
	for node in room.find_children("*","MeshInstance3D",true,false):
		for i in node.mesh.get_surface_count():
			var mat=node.get_surface_override_material(i)
			if not mat is ShaderMaterial or mat.get_shader_parameter("rib")!=true:continue
			var v=node.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
			if v.size()%4!=0:return -1
			for j in range(0,v.size(),4):
				if v[j].distance_to(v[j+3])<.04 or v[j].distance_to(v[j+1])<.04:return -1
			count+=v.size()/4
	return count

# Check the geometry after GLTF import, refinement and surface splitting.
static func near_detail(cabin,observation):
	var panes=0
	var other_glass=0
	var plants=0
	var roots=0
	for node in cabin.find_children("*","MeshInstance3D",true,false):
		for i in node.mesh.get_surface_count():
			var m=node.get_surface_override_material(i)
			var data=node.mesh.surface_get_arrays(i)
			var points=data[Mesh.ARRAY_VERTEX]
			if observation:
				if not m is StandardMaterial3D:continue
				for j in data[Mesh.ARRAY_INDEX]:
					var p=points[j]
					if p.x< -8. and p.y<=1.001 and absf(p.z)<=1.56 and absf(p.z)>.41:
						if absf(m.albedo_color.a-.055)<.002:panes|=1 if p.z<0. else 2
					elif m.albedo_color.a>.2:other_glass+=1
			elif node.name.begins_with("动_叶子"):
				if points.size()%17!=0 or data[Mesh.ARRAY_INDEX].size()*17!=points.size()*60:return false
				for p in points:
					p+=node.position
					if p.z<-.31 or p.z>.33 or p.x>-.05 and p.x<.05:return false
				plants+=1
			elif m is ShaderMaterial and m.get_shader_parameter("kind")==6:
				for p in points:
					if p.y<.5675:roots|=1<<roundi((p.x+4.51)/4.29)
	return (panes==3 and other_glass>0) if observation else (plants==4 and roots==15)

# The exterior skin should meet the wall within its 80 mm thickness.
# Sample indexed geometry only: unused source vertices stay in the buffer.
static func clear_end(body, direction):
	var shell=body.find_child("车身",true,false)
	var seam=0
	var outside=0
	for s in shell.mesh.get_surface_count():
		var data=shell.mesh.surface_get_arrays(s)
		var pts=data[Mesh.ARRAY_VERTEX]
		var ix=data[Mesh.ARRAY_INDEX]
		for k in range(0,ix.size(),3):
			var a=pts[ix[k]]
			if direction*a.x<8.34 or a.y<.4 or a.y>.57:continue
			for j in 3:
				var p=pts[ix[k+j]]
				var q=pts[ix[k+(j+1)%3]]
				var radius=preload("res://terrain/sleeper/lounge.gd").end_coord(p,direction).length()
				if radius<.999 or preload("res://terrain/sleeper/lounge.gd").end_coord((p+q)*.5,direction).length()<.98:return false
				if absf(radius-1.)<.001:seam+=1
				if radius>1.02:outside+=1
	return seam>20 and outside>20

# Check all sitting and reclining markers against the rendered furniture,
# independently of the walkable surface used by visit.trial().
static func seat_check(cabin, code):
	var markers=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/sleeper/"+code+".json"))["座位"]
	var fixed=cabin.find_child("固定",true,false)
	var faces=fixed.mesh.get_faces()
	var buckets={}
	for i in range(0,faces.size(),3):
		var a=faces[i]
		var b=faces[i+1]
		var c=faces[i+2]
		var lo=floori(minf(a.x,minf(b.x,c.x))-.06)
		var hi=floori(maxf(a.x,maxf(b.x,c.x))+.06)
		for x in range(lo,hi+1):
			if not buckets.has(x):buckets[x]=[]
			buckets[x].append(i)
	for seat in markers:
		var pos=seat["at"]
		var p=Vector3(pos[0],pos[1],pos[2])-fixed.position
		var found=false
		for i in buckets.get(floori(p.x),[]):
			var a=faces[i]
			var b=faces[i+1]
			var c=faces[i+2]
			if minf(a.y,minf(b.y,c.y))>p.y+.05 or maxf(a.y,maxf(b.y,c.y))<p.y-.05:continue
			for offset in [Vector3.ZERO,Vector3.LEFT,Vector3.RIGHT,Vector3.BACK,Vector3.FORWARD]:
				var q=p+offset*.06
				if Geometry3D.segment_intersects_triangle(q+Vector3.UP*.05,q-Vector3.UP*.05,a,b,c)!=null:
					found=true
					break
			if found:break
		if not found:
			print(code," unsupported marker ",pos)
			return false
	print(code," seats ",markers.size())
	return true

static func cushion_contact(room):
	var touched={}
	var fixed=room.find_child("固定",true,false)
	for s in fixed.mesh.get_surface_count():
		var data=fixed.mesh.surface_get_arrays(s)
		for v in data[Mesh.ARRAY_VERTEX]:
			if absf(v.y-.358)>.0001:continue
			for j in 4:
				var center=-6.335+4.29*j
				for k in [-1,0,1]:
					var target=Vector2(center+.86*k,.725 if k else .105)
					if target.distance_to(Vector2(v.x,v.z))<.15:touched[3*j+k]=true
	print("Tatami contacts ",touched.size())
	return touched.size()==12

# The mirror has metallic=1 in the GLB too. Exclude it from the
# satin finish and inspect actual surface overrides after the splits.
static func metal_check(room, code):
	var grades={}
	var bases=false
	var mirror=false
	var cookware={}
	for node in room.find_children("*","MeshInstance3D",true,false):
		for s in node.mesh.get_surface_count():
			var m=node.get_active_material(s)
			if not m is ShaderMaterial or m.get_shader_parameter("kind")!=1:continue
			var alloy=m.get_shader_parameter("alloy")
			if alloy==null:return false
			if alloy==0:
				mirror=true
				continue
			grades[alloy]=true
			if node.name=="ChairBases" and alloy==1:bases=true
			if code=="1_3" and node.mesh.surface_get_name(s).begins_with("Cookware_"):
				if node.mesh.surface_get_array_index_len(s)<3000:return false
				cookware[alloy]=true
	var expected={"1_2":[1,2,4],"1_3":[1,2,3,4],"2_4":[3,4]}.get(code,[1,2] if code.left(1)=="1" else [3])
	print(code," metal grades ",grades.keys()," bases ",bases," mirror ",mirror," cookware ",cookware)
	return grades.size()==expected.size() and grades.has_all(expected) and bases==(code in ["1_1","1_2","1_3","1_6"]) and mirror==(code in ["1_4","1_5"]) and (code!="1_3" or cookware.has_all([3,4]))

func run():
	var visit=load("res://terrain/sleeper/visit.tscn").instantiate()
	root.add_child(visit)
	visit.capturing=true
	var ok=visit.cycle_check()
	for line in 2:
		visit.board(line)
		visit.tick_train(4.)
		ok=visit.trial() and ok
		visit.board(line,true)
		ok=ok and visit.foot.is_finite() and visit.foot.y<=.2
		var initial=visit.viewpoint()
		var peak=0.
		for i in 650:
			visit.tick_train(.05)
			ok=ok and not visit.rig.cycle.can_cross() and visit.viewpoint().is_finite()
			for car in visit.rig.count:
				var pose=visit.rig.get_child(car).transform
				for end in [-7.6,7.6]:
					var at=visit.rig.anchor+visit.spacing*car-visit.rig.cycle.distance+end
					var axle=pose*Vector3(end,0,0)-Vector3.UP*1.12
					peak=maxf(peak,axle.distance_to(visit.rig.along(at)))
		print("Line ",line+1," rail error ",peak," m, travel ",visit.viewpoint().distance_to(initial))
		ok=ok and peak<.025 and visit.viewpoint().distance_to(initial)>72.
		for car in visit.rig.count:
			visit.rig.refresh(car)
			visit.rig.sync()
			var code=str(line+1)+"_"+str(car+1)
			var room=visit.rig.parts[code+"_near"]
			ok=seat_check(room,code) and ok
			ok=metal_check(room,code) and ok
			if code=="2_2":ok=cushion_contact(room) and ok
			if line==0 and car in [0,1,2,5]:
				var bases=room.find_child("ChairBases",true,false)
				ok=ok and bases!=null and bases.get_aabb().size.y>.32
			if line==0 and car==0 or line==1 and car==1:
				var key="1_1_near" if line==0 else "2_2_near"
				var details_ok=near_detail(visit.rig.parts[key],line==0)
				print(key," details ",details_ok)
				ok=ok and details_ok
			if line==1:
				var sections=roof_sections(visit.rig.parts["2_"+str(car+1)+"_near"])
				print("Car ",car+1," rib sections ",sections)
				ok=sections==[143,138,88,126][car]*51 and ok
			for panel in visit.rig.portals:ok=ok and panel[0].position.is_zero_approx()
			for node in visit.rig.get_child(car).find_children("*","MeshInstance3D",true,false):
				if node.is_visible_in_tree():ok=ok and node.get_aabb().is_finite()
		if line==0:
			for end in ["1_1","1_6"]:
				for lod in ["near","far"]:
					var clear=clear_end(visit.rig.parts["body"+end+"_"+lod],-1. if end=="1_1" else 1.)
					print(end," ",lod," shell clear ",clear)
					ok=clear and ok
	print("RIDE PASS ",ok)
	visit.effects.music.stop()
	visit.effects.player.stop()
	visit.queue_free()
	await process_frame
	quit(0 if ok else 1)
