extends SceneTree
const PARK = preload("res://terrain/power/solar/parking.gd")
var bad:=0
func _initialize():run.call_deferred()
func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	var lamps=world.sky.world_lamps
	var lamp_hits:=0
	var max_lamp_error:=0.
	var stream=world.get_node("crossings")
	for key in ["13_43","55_21"]:
		var eye=Vector3(3461.63,15,11031.59) if key=="13_43" else Vector3(14225.02,259,5518.18)
		world.walk.enter(eye)
		for i in 10:await process_frame
		var span=stream.index.pages[key]
		stream.pages.seek(span[0])
		var data=JSON.parse_string(stream.pages.get_buffer(span[1]).get_string_from_utf8())
		PARK.level(key,data)
		var count:=0
		var parked:=0
		var peak:=0.
		var worst:=0.
		var wheels:=0.
		for row in PARK.terraces[key]:
			if row[0]=="lamp":
				for base in lamps.feet:
					if absf(base.x-row[1])>.002 or absf(base.z-row[2])>.002:continue
					max_lamp_error=maxf(max_lamp_error,absf(base.y-world.height_at(base.x,base.z)))
					lamp_hits+=1
			if not(row[0]=="bayg" or row[0].begins_with("car")):continue
			for p in data[row[0]]:
				if p[0]!=row[1] or p[2]!=row[2]:continue
				if p[1]!=row[3]:bad+=1
				var slope:=sqrt(p[5]*p[5]+p[6]*p[6])
				peak=maxf(peak,slope)
				var basis:=Basis(Quaternion(Vector3.UP,Vector3(-p[5],1.,-p[6]).normalized()))*Basis(Vector3.UP,-p[3])
				var frame:=Transform3D(basis,Vector3(p[0],p[1],p[2]))
				if row[0]=="bayg":
					count+=1
					for x in range(-4,5):
						for z in range(-6,7):
							var pt:=frame*Vector3(x*.55875,0.,z*.514166667)
							worst=maxf(worst,absf(world.height_at(pt.x,pt.z)-pt.y))
				else:
					parked+=1
					for v in stream.model(row[0]).get_faces():
						if v.y>.001:continue
						var pt:Vector3=frame*v
						wheels=maxf(wheels,absf(world.height_at(pt.x,pt.z)+.038-pt.y))
				break
		print("PAD ",key," bays=",count," parked=",parked," peak=",peak," ground=",worst," tyre=",wheels)
		if peak>.05 or worst>.025 or wheels>.01 or count!=(8 if key=="13_43" else 4) or parked!=(5 if key=="13_43" else 2):bad+=1
		world.walk.leave()
	print("LAMPS ",lamp_hits," grade_error=",max_lamp_error)
	if lamp_hits!=3 or max_lamp_error>.003:bad+=1
	world.queue_free()
	for i in 6:await process_frame
	print("FAILURES ",bad)
	quit(1 if bad else 0)
