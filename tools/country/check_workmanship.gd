extends SceneTree
## Regression checks on the same meshes and furnishing records as the game.
var failures=0

func verify(ok:bool,label:String):
	if not ok:
		failures+=1
		printerr(label)

func _initialize():call_deferred("run")
func run():
	var design=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/outland/index.json"))
	var tower=[]
	var shell=preload("res://terrain/cape/main.gd")
	shell.decode(design.streams["2511"],design.doors["2511"],tower,"res://terrain/outland/")
	var part=tower[0][0][1]
	var p:PackedVector3Array=part[Mesh.ARRAY_VERTEX]
	var n:PackedVector3Array=part[Mesh.ARRAY_NORMAL]
	var hits=0
	for i in p.size():
		var z=p[i].y-2.8
		if z<-.001 or z>3.461:continue
		var radial=Vector2(p[i].x-1268.5,p[i].z-10939.6)
		if absf(radial.length()-(5.-.2*z/3.46))>.0015 or absf(n[i].y-.058)>.001:continue
		hits+=1
		verify(radial.normalized().dot(Vector2(n[i].x,n[i].z).normalized())>.999999,"Faceted external plaster")
	verify(hits>1400,"Missing rounded shell")
	print("Tower radial samples ",hits)
	var station=[]
	shell.decode(design.streams["16633"],design.doors["16633"],station,"res://terrain/outland/")
	preload("res://terrain/outland/station_jamb.gd").shell(station)
	var door=design.doors["1932"][0]
	var axis=Vector2.from_angle(door[3])
	var gap=INF
	var height=0.
	for v in station[0][0][1][Mesh.ARRAY_VERTEX]:
		var q=Vector2(v.x-door[0],v.z-door[2])
		if absf(q.cross(axis))>.35 or v.y-door[1]<.04 or v.y-door[1]>2.39:continue
		gap=minf(gap,absf(q.dot(axis))-door[4]*.5)
		height=maxf(height,v.y-door[1])
	verify(gap>.12 and gap<.6,"Side post overlaps the clear entrance or sample missing")
	print("Portal minimum vertex margin ",gap," m, local height ",height)
	var f=preload("res://town/furnish.gd").new()
	f._load_plan("outland")
	var shapes={}
	var sites=0
	for key in f.homes:
		var props=JSON.parse_string(f._read(f.plans,f.homes[key]).get_string_from_utf8())[0]
		for prop in props:
			if not prop[0].begins_with("粮食堆_"):continue
			sites+=1
			var model=f.model(prop[0])
			if shapes.has(prop[0]):
				verify(model==shapes[prop[0]],"Lost shared mesh")
				continue
			shapes[prop[0]]=model
			var size=model.get_aabb().size
			verify(size.x<2.64 and size.z<2.64 and size.y<1.36, "Outside grain envelope")
			var samples=model.surface_get_arrays(1)[Mesh.ARRAY_VERTEX]
			verify(samples.size()>40000, "Missing individual husks")
			for v in samples:verify(v.is_finite(),"Non-finite kernel")
			print(prop[0]," ",samples.size()/10," kernels, size ",size)
	verify(sites==21 and shapes.size()==3,"Wrong grain store coverage")
	print("Stores ",sites," failures ",failures)
	quit(int(failures>0))
