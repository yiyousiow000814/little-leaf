extends SceneTree
## Walk the surveyed breakwater from actual dry land and back. Exercise the
## streaming world, not an analytic terrain approximation.
var marks := [
	Vector2(5080,1114),Vector2(5069,1114),Vector2(5057,1110),Vector2(5042,1105),
	Vector2(5020,1102),Vector2(5004,1103.6),Vector2(4986,1107.7),Vector2(4969,1114.4),
	Vector2(4954,1124.2),Vector2(4940,1138.4),Vector2(4929,1158.4),
	Vector2(4919.4,1181.2),Vector2(4911.5,1204.2),Vector2(4906,1225.1),
	Vector2(4904,1245.4),Vector2(4903.6,1275.4),Vector2(4906.245,1289.9)
]

func _initialize():
	call_deferred("check")

func check():
	var world=preload("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.cam.position=Vector3(5057.,7.,1110.)
	world.update_lod(true)
	for i in 200:await process_frame
	var walk=world.walk
	walk.enter(Vector3(4903.6,4.,1250.))
	print("Mole entry ",walk.foot)
	var failed=absf(walk.foot.y-1.6)>.01
	walk.enter(Vector3(marks[0].x,5.,marks[0].y))
	var distance:=0.
	var peak:=0.
	var frames:=0
	var last=walk.foot
	for i in 2:
		for j in range(1,marks.size()):
			var count=ceili(marks[j-1].distance_to(marks[j])/.05)
			for k in range(1,count+1):
				var p=marks[j-1].lerp(marks[j],float(k)/count)
				var delta=Vector3(p.x,walk.foot.y,p.y)-walk.foot
				if frames%50==0:
					world.cam.position=walk.foot+Vector3.UP*1.51
					world.update_lod()
					walk.refresh()
					await physics_frame
				if not walk.advance(delta):
					print("Blocked at ",walk.foot," target ",p," surface ",walk.ground(walk.foot+delta))
					failed=true
					break
				frames+=1
				distance+=walk.foot.distance_to(last)
				peak=maxf(peak,absf(walk.foot.y-last.y))
				last=walk.foot
			if failed:break
		print("Targets ",walk.foot," distance ",distance," max step ",peak," samples ",frames)
		if failed:break
		marks.reverse()
	walk.leave()
	for slug in ["fishnet","resin"]:
		var result = await climb(world,slug)
		if not result:failed=true
	world.queue_free()
	for i in 8:await process_frame
	quit(1 if failed else 0)

func climb(world,slug: String):
	var tower=preload("res://terrain/places/lookout.gd").TOWERS[slug]
	var pose=Transform3D(Basis(Vector3.UP,-tower[3]),tower[2])
	var levels=[1.6,8.6] if slug=="fishnet" else [7.17,19.3]
	var route=[Vector2(3.145,-8.),Vector2(3.145,-1.32),Vector2(4.205,-1.32),Vector2(4.205,-5.86),
		Vector2(3.145,-5.86),Vector2(3.145,1.10),Vector2(0,1.10),Vector2(0,-.85)]
	if slug=="resin":
		route=[Vector2(1.75,2.42),Vector2(-5.68,2.42),Vector2(-5.68,1.20),Vector2(0,1.20),
			Vector2(0,2.42),Vector2(-5.68,2.42),Vector2(-5.68,1.20),Vector2(0,1.20),Vector2(0,-.85)]
	var start=pose*Vector3(route[0].x,levels[0]+1.51,route[0].y)
	world.cam.position=start
	world.update_lod(true)
	for i in 160:await process_frame
	var walk=world.walk
	walk.enter(start)
	var previous=walk.foot
	var dist:=0.
	var peak:=0.
	var samples:=0
	var rooms=world.get_node("rooms")
	var places=world.get_node("places")
	for returning in [false,true]:
		for k in range(1,route.size()):
			var n=ceili(route[k].distance_to(route[k-1])/.05)
			for j in range(1,n+1):
				if samples%8==0:
					world.cam.position=walk.foot+Vector3.UP*1.51
					world.update_lod()
					walk.refresh()
					places.entries.tick(world.cam.position,.12)
					await physics_frame
				var xy=route[k-1].lerp(route[k],float(j)/n)
				var goal=pose*Vector3(xy.x,walk.foot.y,xy.y)
				if not walk.advance(goal-walk.foot):
					print("Blocked ",slug," at ",walk.foot," goal ",goal)
					walk.leave()
					return false
				dist+=walk.foot.distance_to(previous)
				peak=maxf(peak,absf(previous.y-walk.foot.y))
				previous=walk.foot
				samples+=1
		var loaded=rooms.active.has(slug) and rooms.active[slug].occupants.has(tower[0])
		var opened=false
		for leaf in places.entries.leaves.values():
			if leaf[0].distance_to(walk.foot)<1. and leaf[6]>.98:
				opened=true
		print(slug," returning=",returning," room=",loaded," open=",opened," position=",walk.foot," path=",dist," peak=",peak," samples=",samples)
		if (not returning and (not opened or not loaded)) or absf(walk.foot.y-levels[0 if returning else 1])>.12:
			walk.leave()
			return false
		route.reverse()
	walk.leave()
	return true
