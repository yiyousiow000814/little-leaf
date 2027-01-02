extends SceneTree
## Companion to through_walk.gd: stream states and marine hardware, not walking.
const Cape = preload("res://terrain/cape/main.gd")
const Beacon = preload("res://terrain/outland/beacon.gd")
const Harbour = preload("res://terrain/outland/harbour.gd")
var report: FileAccess
var failed := 0

func _initialize():
	call_deferred("run")

func record(kind, key, p:Vector3, ok, detail):
	var row:="%s,%s,%.3f,%.3f,%.3f,%s,%s"%[kind,key,p.x,p.z,p.y,"pass" if ok else "review",detail]
	if not ok:failed+=1
	print(row)
	report.store_line(row)

func run():
	var args:=OS.get_cmdline_user_args()
	if args.size()!=1 or DisplayServer.get_name()!="headless":
		quit(2)
		return
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	report=FileAccess.open(args[0].path_join("fixtures.csv"),FileAccess.WRITE)
	report.store_line("kind,id,x,z,y,status,detail")
	var outer=world.get_node("outland")
	var quays=world.get_node("outland_ground")
	var interior=outer.rooms.rooms
	for key in outer.REGIONAL:
		var p:Array=outer.anchors[key]
		var absent:bool=not outer.streams.has(key) and not quays.rows.has(key)
		absent=absent and not outer.rooms.yards.has(key+"_yard") and not interior.index.any(func(row):return row[0]==key)
		record("district_only",key,Vector3(p[0],p[1],p[2]),absent,"outside shell / room / apron / yard absent")
	for key in Beacon.PLANS:
		var models:=[]
		Cape.decode(outer.streams[key],outer.plans[key],models,outer.folder)
		outer.install(key,models)
		var lamp=outer.active[key].get_node("Beacon_"+key)
		var center:Vector3=lamp.get_aabb().get_center()
		var far:bool=lamp.visible
		interior.focus(center)
		var house=interior.occupants[key]
		var offset:=INF
		for spot in interior.layers[key]:offset=minf(offset,house.to_global(spot).distance_to(center))
		var at_top:=0
		for spot in interior.layers[key]:
			if absf(house.to_global(spot).y-center.y)<1.:at_top+=1
		var single:bool=not lamp.visible and offset<.004 and at_top==1
		interior.focus(center+Vector3.RIGHT*42.)
		await process_frame
		record("beacon",key,center,far and single and lamp.visible,"near/far/return; offset %.4f m"%offset)
	for key in Harbour.DECKS:
		quays.load_site(key)
		var node=quays.active[key]
		var deck:Array=Harbour.DECKS[key]
		var right:=Vector3(deck[2],0,deck[3]).normalized()
		var front:=right.cross(Vector3.UP)
		var base:=Vector3(deck[0],1.589,deck[1])
		var at:=base+front*2.78
		world.walk.foot=base
		world.walk._nearby(node,{})
		await physics_frame
		await physics_frame
		var count:=0
		var posts:=0
		for j in 8:
			var p:=at-Vector3.UP*(.25+.31*j)
			if hit(world,node,p-front*.08,p+front*.08):count+=1
		for side in [-1.,1.]:
			var p:Vector3=base+right*(side*1.99)+front*2.19+Vector3.UP*.475
			if hit(world,node,p+Vector3.UP*.032,p-Vector3.UP*.032):posts+=1
		record("marine",key,at,count==8 and posts==2,"%d rungs; %d bollards; no street required"%[count,posts])
	world.walk.leave()
	var traffic=world.get_node("crossings")
	var span:Array=traffic.index.pages["45_15"]
	traffic.pages.seek(int(span[0]))
	var data:Dictionary=JSON.parse_string(traffic.pages.get_buffer(int(span[1])).get_string_from_utf8())
	var where:=Vector2(11585.57,4023.33)
	var left:=0
	var expected:=0
	for b in data.get("cbay",[]):
		if where.distance_to(Vector2(b[0],b[2]))>=.03:expected+=1
	var page:Node3D=traffic.read_page("45_15",traffic.index.landmarks.has("cbay"))
	for m in page.get_children():
		if m is MultiMeshInstance3D and m.multimesh.mesh==traffic.model("cbay"):
			left+=m.multimesh.instance_count
	record("tunnel","2505",Vector3(where.x,0.,where.y),expected==left,"%d other cbay retained; height not measured"%left)
	report.close()
	world.queue_free()
	for i in 4:await process_frame
	quit(1 if failed else 0)

func hit(world,node,a:Vector3,b:Vector3)->bool:
	var ray:=PhysicsRayQueryParameters3D.create(a,b,8)
	ray.hit_back_faces=true
	var contact:Dictionary=world.get_world_3d().direct_space_state.intersect_ray(ray)
	return not contact.is_empty() and contact.collider.get_parent()==node
