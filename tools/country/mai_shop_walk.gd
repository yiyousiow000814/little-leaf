extends SceneTree
## godot --headless --path game --script ../tools/country/mai_shop_walk.gd
## Walk both ways on the streamed geometry. Finish beyond the last tread.
const REAR = {"11059":3.15,"11063":1.65,"11064":2.15,"11067":.29,"11066":1.62,"11082":2.26,"13607":1.18,"11084":2.42,"11051":.5}
var world
var peak := 0.

func _initialize():
	run.call_deferred()

func walk(waypoints:Array)->bool:
	var start:Vector3 = waypoints[0]
	start.y = world.walk.ground(start)
	world.walk.foot = start
	if world.walk.barrier(start):return false
	peak = 0.
	for end in waypoints.slice(1):
		var origin:Vector3 = world.walk.foot
		var chord:Vector3 = end-origin
		chord.y = 0.
		var steps := ceili(chord.length()/.05)
		for tick in range(1,steps+1):
			var move:Vector3 = origin+chord*tick/steps-world.walk.foot
			move.y = 0.
			var last_y:float = world.walk.foot.y
			if not world.walk.advance(move):return false
			peak = maxf(peak,absf(world.walk.foot.y-last_y))
		if Vector2(world.walk.foot.x-end.x,world.walk.foot.z-end.z).length()>.015:return false
	return peak<.205 and start.distance_to(world.walk.foot)<.015

func run():
	world = preload("res://terrain/world.tscn").instantiate()
	world.manual = true
	root.add_child(world)
	world.set_process(false)
	var places = world.get_node("places")
	var entries = world.get_node("entries").regions.wheat[1]
	var failures := 0
	for id in REAR:
		for side in 2:
			var door = entries[id][side]
			var o := Vector3(door[0],door[1],door[2])
			var axis := Vector3(cos(door[3]),0,sin(door[3]))
			var outwards := axis.cross(Vector3.UP)
			world.cam.position = o+Vector3.UP*1.51
			world.walk.foot = o
			world.update_lod(true)
			for j in 1200:
				for tick in 3:places._process(0.)
				if j>=55 and places.active.size()>=places.wanted.size():break
				await process_frame
			world.walk.refresh()
			for j in 3:await physics_frame
			var inside := o-outwards*(1.65 if id=="11063" and side==0 else .95)
			if id=="11063" and side==0:inside.y+=.34
			var path := [inside,o+outwards*(REAR[id] if side else .95),inside]
			if id=="11082" and side==1:
				# Face the relocated shrub, then pass on the open garden side.
				var bend:=o+outwards*1.45
				var clear:=bend+axis*1.1
				var lawn:Vector3=o+outwards*REAR[id]+axis*1.1
				path=[inside,bend,clear,lawn,clear,bend,inside]
			if id=="11051" and side==0:path=[inside,o+outwards*2.18,inside]
			if id=="11084":
				if side==1:
					var turn:=o+outwards*.54
					path=[inside,turn,turn-axis*2.45,turn,inside]
				else:path=[inside,o+outwards*3.14,inside]
			if id=="11067" and side==1:
				var turn:=o+outwards*.29
				path=[inside,turn,turn+axis*1.86,turn+axis*1.86-outwards*1.7,turn+axis*1.86,turn,inside]
			if id=="11059" and side==0:
				var at := o+outwards*.9
				var turn := o-outwards*2.59
				path = [at,turn,turn+axis*2.02,turn,at]
			var ok:bool = places.active.size()>=places.wanted.size() and not world.walk.attached.is_empty() and walk(path)
			if id=="11082" and side==1:
				for reach in [1.1,1.5,2.1]:
					for offset in [-.5,0.,.5]:
						var sample:Vector3=o+outwards*reach+axis*offset
						var height:float=world.height_at(sample.x,sample.z)
						if absf(height-(o.y-.15))>.02:
							printerr("11082 yard ",sample," height ",height)
							ok=false
			if side==1 and id in ["11064","11066"]:
				var flight=preload("res://terrain/places/wheat_rear.gd").FLIGHTS[id]
				var toe:float=flight[0]+(flight[2]-1)*flight[1]
				# Check the walking line and both shoulders. The two existing
				# retaining walls at 11066 still need their new platform heights.
				var offsets=[-.64,0.,.64]
				if id=="11066":offsets=[-.29,0.,.61] # 90 cm clear, beside the left bank.
				for reach in [.05,.60,1.2]:
					for dx in offsets:
						var p:Vector3=o+outwards*(toe+reach)+axis*dx
						var height:float=world.height_at(p.x,p.z)
						if absf(height-(o.y-flight[3]))>.012:
							printerr(id," yard ",p," height ",height)
							ok=false
					if id=="11066":
						var bank:Vector3=o+outwards*(toe+reach)-axis*.64
						print(id," yard bank rise ",world.height_at(bank.x,bank.z)-o.y+flight[3])
			if not ok:failures+=1
			print(id," rear " if side else " front ",ok," max rise ",snappedf(peak,.001))
			if id=="11059" and side==0:
				var centre:=Vector3(7399.5,70.28,8587.9)
				var across:=Vector3(.514496,0,.857493)*7.1
				var along:=Vector3(.857493,0,-.514496)
				for lane in [-1.,0.,1.]:
					var mid:=centre+along*float(lane)
					var crossed:=walk([mid+across,mid-across,mid+across])
					if not crossed:failures+=1
					print("11059 crossing ",lane," ",crossed," max rise ",snappedf(peak,.001))
	world.queue_free()
	await process_frame
	quit(1 if failures else 0)
