extends SceneTree
const PARK=preload("res://terrain/power/solar/parking.gd")
var bad:=0
var profiles:=[]
var normal_error:=0.
var wheel_error:=0.
var paints:=0
var support_hits:=0

func _initialize():run.call_deferred()

func inside(pt:Vector3):
	var local:=Vector2(pt.x,pt.z)
	for f in profiles:
		if Geometry2D.point_is_inside_triangle(local,f[0],f[1],f[2]):return true
	return false

func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	var stream=world.get_node("crossings")
	for key in ["13_43","55_21"]:
		var eye=Vector3(3461.63,15,11031.59) if key=="13_43" else Vector3(14225.02,259,5518.18)
		world.walk.enter(eye)
		for i in 10:await process_frame
		var span=stream.index.pages[key]
		stream.pages.seek(span[0])
		var data=JSON.parse_string(stream.pages.get_buffer(span[1]).get_string_from_utf8())
		PARK.level(key,data)
		var page=stream.read_page(key,false)
		var apron=page.get_node_or_null("SolarApron")
		if not apron:
			print("Missing apron ",key)
			bad+=1
			world.walk.leave()
			continue
		var stops=apron.get_node("Stops").mesh.get_faces().size()/3
		var arrays=apron.mesh.surface_get_arrays(0)
		var v:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var uv:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV]
		profiles.clear()
		var min_gap:=10.
		var max_gap:=-10.
		var origin:Vector3=apron.global_position
		for i in range(0,v.size(),3):
			if uv[i].y>.5:
				paints+=1
				continue
			if uv[i].x>.5 or uv[i+1].x>.5 or uv[i+2].x>.5:continue
			var a:=v[i]
			var b:=v[i+1]
			var c:=v[i+2]
			var n:=(c-a).cross(b-a).normalized()
			normal_error=maxf(normal_error,1.-n.y)
			profiles.append([Vector2(a.x,a.z),Vector2(b.x,b.z),Vector2(c.x,c.z)])
			for d in [a,b,c,.5*(a+b),.5*(a+c),.5*(b+c),(a+b+c)/3.]:
				var pt:Vector3=origin+d
				var gap:float=pt.y-world.height_at(pt.x,pt.z)
				min_gap=minf(min_gap,gap)
				max_gap=maxf(max_gap,gap)
		var count:=0
		var checks:=0
		var hits:=0
		for row in PARK.terraces[key]:
			if not(row[0]=="bayg" or row[0].begins_with("car")):continue
			for p in data[row[0]]:
				if p[0]!=row[1] or p[2]!=row[2]:continue
				var basis:=Basis(Quaternion(Vector3.UP,Vector3(-p[5],1.,-p[6]).normalized()))*Basis(Vector3.UP,-p[3])
				var frame:=Transform3D(basis,Vector3(p[0],p[1],p[2])-origin)
				if row[0]=="bayg":
					count+=1
					for x in range(-4,5):
						for z in range(-6,7):
							var pt:=frame*Vector3(x*.55875,0.,z*.514166667)
							if inside(pt):hits+=1
							checks+=1
				else:
					for t in stream.model(row[0]).get_faces():
						if t.y>.001:continue
						var pt:Vector3=frame*t
						if not inside(pt):bad+=1
						support_hits+=1
						wheel_error=maxf(wheel_error,absf(pt.y-p[5]*pt.x-p[6]*pt.z-.038))
				break
		print("APRON ",key," spaces=",count," tris=",int(v.size()/3)," original_stop_faces=",stops," face_height=",min_gap,"...",max_gap," hits=",hits,"/",checks)
		if hits!=checks or stops!=48*count or min_gap<.03 or max_gap>.045:bad+=1
		page.queue_free()
		world.walk.leave()
	if normal_error>.005 or support_hits==0 or wheel_error>.002 or paints!=400:bad+=1
	print("MARKS ",paints," tyre contacts=",support_hits," peak_error=",wheel_error," normal_error=",normal_error," failures=",bad)
	world.queue_free()
	for i in 6:await process_frame
	quit(1 if bad else 0)
