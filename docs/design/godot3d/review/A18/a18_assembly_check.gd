extends SceneTree
var checks := []
var data := {}
var r
var slope
var sample
func _initialize():
	call_deferred("run")

func verify(label: String, ok: bool, info = null):
	checks.append({"name":label,"ok":ok,"info":info})
	print("PASS " if ok else "FAIL ", label, " ", info)

func vs(v: Vector3) -> Array:
	return [v.x,v.y,v.z]

func layers(n: Node3D) -> Dictionary:
	var counts := {}
	for body in n.find_children("*","CollisionObject3D",true,false):
		var k := str(body.collision_layer) + ":" + str(body.collision_mask)
		counts[k] = counts.get(k,0) + 1
	return counts

func pose(leaf: Node3D) -> Dictionary:
	var cs: Array = []
	for c in leaf.find_children("*","CollisionShape3D",true,false):
		var sz = c.shape.size if c.shape is BoxShape3D else str(c.shape)
		cs.append({"position":vs(c.global_position),"size":vs(sz) if sz is Vector3 else sz,"layer":c.get_parent().collision_layer})
	return {"pivot":vs(leaf.global_position),"basis":[vs(leaf.global_basis.x),vs(leaf.global_basis.y),vs(leaf.global_basis.z)],"colliders":cs}

func wait_ticks():
	await process_frame
	await physics_frame
	await physics_frame

func run():
	slope=load("res://slope_homes/slope_homes.tscn").instantiate()
	slope.position=Vector3(7302.87,63.50,8640.87)
	slope.rotation_degrees.y=154.58
	root.add_child(slope)
	sample=load("res://house_11082/house_11082.tscn").instantiate()
	sample.position=Vector3(7287.26,64.20,8528.13)
	sample.rotation_degrees.y=231.34
	root.add_child(sample)
	sample.get_node("Outside/gate_latch").reparent(sample.get_node("Outside/gate_G2_right"))
	for h in [slope,sample]:
		for b in h.find_children("*","CollisionObject3D",true,false):
			b.collision_layer=8
			b.collision_mask=0
	var old := []
	for n in ["Near/inside_51","lamp_corridor","lamp_store","lamp_store_2"]:
		if slope.has_node(n): old.append(n)
	for c in slope.get_node("Solid").get_children():
		if String(c.name).begins_with("inside_") or c.name == "stairs_164": old.append("Solid/"+str(c.name))
	verify("old slope nodes present", old.size()==21,old)
	r=load("res://rooms/place_rooms.gd").new()
	r.put(slope,sample)
	await wait_ticks()
	var nroom := 0
	for h in r.inside:
		var room = r.inside[h]
		nroom+=room.plan.rooms.size()
		var counts: Array = []
		for k in room.plan.rooms:
			var node = room._room(k)
			counts.append({"room":k,"collisions":layers(node),"merged_meshes":node.get_node("合起来画的").get_child_count(),"floor_height":room.plan.rooms[k][4]})
		data[h]={"origin":vs(room.global_position),"basis":[vs(room.global_basis.x),vs(room.global_basis.y),vs(room.global_basis.z)],"rooms":counts,"outer":room.plan.outer,"doors":room.plan.doors}
		print("HOUSE ",h," ",data[h])
	verify("17 rooms mounted",nroom==17,nroom)
	var remaining:=0
	for n in old:
		if slope.has_node(n): remaining+=1
	verify("exact old nodes removed",remaining==0,remaining)
	verify("both fake window rooms hidden",not slope.get_node("window_rooms").visible and not sample.get_node("window_rooms").visible,slope._inside)
	# Existing window spill methods should remain valid after old lamp removal.
	slope.set_lamps(1.0,1.0)
	slope.set_lamps(0.0,0.0)
	sample.set_lamps(1.0)
	sample.set_lamps(0.0)
	data["outer_door_poses"]={}
	for name in r.OUTER:
		var o: Array=r.OUTER[name]
		var out=sample if o[0]=="11082" else slope
		var key: String=o[1] if o[0]=="11082" else name
		var owner=r.inside[o[0]]
		var expect_angle:=82.0
		if o[1]=="M3": expect_angle=-95.0 if name.ends_with("左") else 95.0
		var leaf=out._leaf[key]
		var rec={"closed":pose(leaf)}
		r.set_open(name,true,.04)
		await create_timer(.10).timeout
		await wait_ticks()
		var angle=rad_to_deg(angle_difference(out._base[key],leaf.rotation.y))
		rec["open"]=pose(leaf)
		rec["angle"]=angle
		verify("outer open "+name,absf(angle-expect_angle)<.01 and owner.open[o[1]] and out.is_open(key),angle)
		r.set_open(name,false,.04)
		await create_timer(.10).timeout
		await wait_ticks()
		angle=rad_to_deg(angle_difference(out._base[key],leaf.rotation.y))
		verify("outer closed "+name,absf(angle)<.01 and not owner.open[o[1]] and not out.is_open(key),angle)
		data.outer_door_poses[name]=rec
	# Each of ten interior doors must retain the exact author's hinge and collider.
	data["inner_door_poses"]={}
	for h in r.inside:
		var owner=r.inside[h]
		for d in owner.plan.doors:
			var leaf=owner._leaf(d)
			var base: float=owner.plan.doors[d].leaf[2]
			var expected: float=owner.plan.doors[d].leaf[3] if owner.plan.doors[d].leaf.size()>3 else -88.0
			var rec={"closed":pose(leaf)}
			r.set_door(h,d,true,0.0)
			await wait_ticks()
			var a=rad_to_deg(angle_difference(deg_to_rad(base),leaf.rotation.y))
			rec["open"]=pose(leaf)
			rec["angle"]=a
			verify("inner open "+h+"/"+d,absf(a-expected)<.01 and owner.open[d] and not owner._gap[d].visible,a)
			r.set_door(h,d,false,0.0)
			await create_timer(.04).timeout
			await wait_ticks()
			verify("inner closed "+h+"/"+d,absf(angle_difference(deg_to_rad(base),leaf.rotation.y))<.001 and not owner.open[d] and owner._gap[d].visible,leaf.rotation_degrees.y)
			data.inner_door_poses[h+"/"+d]=rec
	# Verify shared cellar portal when operated sequentially, then rapid crossing handoff.
	var h=r.inside["11051"]
	r.set_open("11051_库房_左",true,.04)
	r.set_open("11051_库房_右",true,.04)
	await create_timer(.10).timeout
	r.set_open("11051_库房_左",false,.04)
	await create_timer(.10).timeout
	verify("cellar one leaf stays open",h.open.M3 and slope.is_open("11051_库房_右"),h.open.M3)
	r.set_open("11051_库房_右",false,.04)
	await create_timer(.10).timeout
	verify("cellar both closed",not h.open.M3,h.open.M3)
	r.set_open("11051_库房_左",true,.04)
	await create_timer(.08).timeout
	r.set_open("11051_库房_左",false,.3)
	await create_timer(.1).timeout
	r.set_open("11051_库房_右",true,.04)
	await create_timer(.35).timeout
	verify("cellar rapid close/open other leaf keeps portal",h.open.M3 and slope.is_open("11051_库房_右"),{"portal":h.open.M3,"right":slope.is_open("11051_库房_右")})
	data["lighting"]={}
	for phase in ["早上","白天","傍晚","晚上"]:
		r.set_time(phase)
		r.set_tonemap(1.0,false)
		var v=[]
		for hh in r.inside:
			for id in r.inside[hh].plan.rooms:
				var nn=r.inside[hh]._room(id)
				v.append(nn.day)
		var want:=.5 if phase=="傍晚" else 0.0 if phase=="晚上" else 1.0
		var match_day:=true
		for x in v:
			if x!=want:match_day=false
		verify("all 17 rooms light phase "+phase,v.size()==17 and match_day,want)
		data.lighting[phase]=v
	data["checks"]=checks
	var f=FileAccess.open("res://../assembly-result.json",FileAccess.WRITE)
	f.store_string(JSON.stringify(data,"\t"))
	var fails:=0
	for c in checks:
		if not c.ok: fails+=1
	print("ASSEMBLY=",checks.size()," FAIL=",fails)
	quit(0 if fails==0 else 1)
