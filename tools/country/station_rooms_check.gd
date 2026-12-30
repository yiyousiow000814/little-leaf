extends SceneTree
# Load actual interior collision rows + supplied fixture grid. Sweep a 50 cm
# diameter capsule from inside the entry to the first doorway and landing.
# --front also installs the 27 animated frontages and uses footpath.gd's
# real 37 cm controller. It tests the open door, not the opening animation.
const S=preload("res://town/station_rooms.gd")
const FRONT={"17655":1.26,"17654":1.09,"17653":-1.02,"17652":1.50,"17651":1.50,"17657":1.42,"17656":-.04,"17448":1.24,"17449":-1.33,"17450":1.38,"17451":-1.54,"17452":-1.48,
	"17376":2.3,"17374":-0.03,"17375":-2.29,"17373":1.21,"17372":1.22,"17370":0.04,"17371":2.42,"17646":-1.17,"17645":0.04,"17647":-2.18,"17400":-0.03,"17401":-2.27,"17404":-2.34,"17402":0.0,"17403":2.2}
func _initialize():
	call_deferred("check")

func check():
	var world=Node3D.new()
	root.add_child(world)
	var complete="--front" in OS.get_cmdline_user_args()
	if complete:
		var street=preload("res://town/station/street.gd").new()
		world.add_child(street)
		street.build()
		street.solid()
		for panel in street.panels:
			for i in 90:panel.approach(panel.get_parent().to_global(Vector3(panel.centre,1.5,0.)),1./60.)
	var rooms=preload("res://town/interiors.gd").new()
	rooms.setup(world,"leaf")
	var decor=preload("res://terrain/rooms/decor/park.gd").new()
	var configs: Dictionary={}
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://town/station/street.json"))
	for h in data["房子"]:
		var key=str(int(h["编号"]))
		configs[key]=h
	for r in rooms.index:
		var id=r[0]
		if not S.PORTALS.has(id):continue
		assert(abs(r[2]-configs[id]["地板海拔"])<.0001)
		assert(decor.payload(id).is_empty())
		rooms._bind(r,world)
		var house=rooms.occupants[id]
		decor.decorate(house,id,rooms.layers[id])
		if complete:continue
		var b=StaticBody3D.new()
		house.add_child(b)
		for q in S.boxes(configs[id]):
			var c=CollisionShape3D.new()
			var s=BoxShape3D.new()
			s.size=Vector3(q[3],q[4],q[5])
			c.shape=s
			c.position=Vector3(q[0],q[1],q[2])
			b.add_child(c)
	await physics_frame
	await physics_frame
	var space=world.get_world_3d().direct_space_state
	var shape=CapsuleShape3D.new()
	shape.radius=.185 if complete else .25
	shape.height=1.27 if complete else 1.70
	var params=PhysicsShapeQueryParameters3D.new()
	params.shape=shape
	var passed=0
	for id in rooms.occupants:
		var house=rooms.occupants[id]
		var p=S.PORTALS[id]
		var queue=[Vector2i(roundi(FRONT[id]*20),2)]
		var seen={queue[0]:true}
		var endpoints=0
		var far=0
		var n=0
		while n<queue.size():
			var cell=queue[n]
			n+=1
			var v=house.global_transform*Vector3(cell.x*.05,.87,-cell.y*.05)
			var floorhit=space.intersect_ray(PhysicsRayQueryParameters3D.create(v,v-Vector3.UP*.90))
			if floorhit.is_empty():continue
			# The front stone sill rises 25 mm above the level floor.
			var rise:float=floorhit.position.y-house.global_position.y
			if absf(rise)>.002 and not (cell.y<9 and absf(rise-.025)<.002):continue
			v.y=floorhit.position.y+(.966 if complete else .87)
			params.transform=Transform3D(Basis(),v)
			if not space.intersect_shape(params,1).is_empty():continue
			far=maxi(far,cell.y)
			if cell.y*.05>p.x+.45:
				endpoints+=1
				break
			for off in [Vector2i.UP,Vector2i.DOWN,Vector2i.LEFT,Vector2i.RIGHT]:
				var next=cell+off
				if seen.has(next) or absf(next.x*.05)>p.z-.31 or next.y<2 or next.y*.05>p.x+.62:continue
				if next.y<8 and absf(next.x*.05-FRONT[id])>.225:continue
				seen[next]=true
				queue.append(next)
		if endpoints:passed+=1
		print("STATION_ROOM ",id," ",house.global_position.y," ",far*.05," / ",p.x," ",endpoints)
	print("PASSED ",passed)
	quit(0 if passed==27 else 1)
