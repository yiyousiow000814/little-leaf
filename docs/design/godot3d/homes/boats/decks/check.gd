extends SceneTree
## x, z and expected model-space top. Probe the first accessible deck and
## one distinct board, seat or top above the main deck by casting downward.
const DECKS := preload("res://terrain/boats/decks.gd")
const SPOTS := {
	"共用_渡轮":[-15.,0.,2.596,-11.,0.,5.50,0.,.2,8.16],
	"星川_水上巴士":[-8.,0.,1.45,2.,0.,3.852],
	"北角渔港_拖网渔船":[-2.5,0,.55, 1.5,0,3.02],
	"千层湾_稻船":[-.2,0,.05, -.62,0,.46],
	"小叶镇_划桨小船":[.4,0,0, -1.6,0,.35],
	"小叶镇_天鹅船":[-.25,0,.1, -.75,0,.4],
	"旧城区_木帆船":[1.44,0,.8, -2.13,0,.92],
	"极光湾_冰海渔船":[0,0,.45, -2.7,0,2.95],
	"樱花小镇_赏花船":[-4.9,0,.16, 1,0,2.24, 1.7,.84,.31, 1.8,0,.57],
	"海边小镇_小渔船":[1.25,0,.12, .67,0,.55],
	"渡口村_竹排":[.01,.08,.08, .4,1.18,.63],
	"湖尾村_小渔船":[-.2,0,-.02, .5,0,.29],
	"灯河港_点灯人的船":[-1,0,.02, -2.65,0,.52],
	"热带岛屿_带浮木的窄船":[.2,0,.02, -.49,0,.4],
	"盐湾_运盐帆船":[-2,0,.30, .4,0,.79],
	"西湾村_正在造的船":[-1,0,-.74, 2.9,2.74,.55],
	"风渡村_帆船":[0,0,.16, -1.2,0,.67],
	"共用_小渡轮":[-8,0,1.392, 2,0,6.38, -6.88,0,4.02, -8.52,1.415,1.886],
	"共用_拖船":[-5.5,0,1.05, 1,0,5.88],
	"共用_救援船":[-3,0,.98, 0,0,2.84],
	"共用_消防船":[-5,0,1.42, .9,0,5.67],
	"共用_货轮":[-30,0,5.50, -37,0,19.60, 15,0,7],
	"共用_驳船":[-11.5,0,1.56, -13.5,0,3.4, 6,0,3.16],
}

func _initialize():
	run.call_deferred()

func match_glb(index: int, name: String):
	var scene:Node3D=load("res://terrain/boats/m%02d_0.scn"%index).instantiate()
	var faces:=PackedVector3Array()
	for part in scene.find_children("*","MeshInstance3D",true,false):
		if part.name=="船身" or part.name=="坐垫":
			faces.append_array(part.transform*part.mesh.get_faces())
	var mesh:=TriangleMesh.new()
	assert(mesh.create_from_faces(faces))
	var result:=[]
	var marks=SPOTS[name]
	for j in range(0,marks.size(),3):
		var p:=Vector3(marks[j],marks[j+2],marks[j+1])
		var v:=Vector3.UP*.018
		var point=mesh.intersect_segment(p+v,p-v)
		assert(point!=null and not point.is_empty(),name+" at "+str(p))
		result.append(point.position)
	scene.free()
	return result

func run():
	var manifest=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/boats/catalog.json"))
	var boats := []
	var reference:={}
	assert(SPOTS.size()==23)
	for j in manifest.size():
		if manifest[j]==null:continue
		var key:String=manifest[j]["船"]
		reference[key]=match_glb(j,key)
	assert(reference.size()==SPOTS.size())
	for name in SPOTS:
		var obj := Node3D.new()
		root.add_child(obj)
		DECKS.attach(obj,name)
		DECKS.attach(obj,name)
		assert(obj.get_child_count()==1 and obj.get_child(0).collision_layer==8)
		obj.position=Vector3(22555+boats.size()*119,72.744,10908)
		boats.append(obj)
	var space:PhysicsDirectSpaceState3D=root.world_3d.direct_space_state
	var n:=0
	var outside:=0
	var max_gap:=0.
	var visual_gap:=0.
	print("model,triangles,maximum_error_m,samples")
	for angle in [0., .053]:
		for boat in boats:
			boat.rotation=Vector3(angle,1.42,-angle)
			boat.position.y+=angle*2.
		await physics_frame
		await physics_frame
		for i in boats.size():
			var obj:Node3D=boats[i]
			var name:String=SPOTS.keys()[i]
			var shaft=SPOTS[name]
			var err:=0.
			for j in range(0,shaft.size(),3):
				var pos:=Vector3(shaft[j],shaft[j+2],shaft[j+1])
				var hit=space.intersect_ray(PhysicsRayQueryParameters3D.create(
					obj.to_global(pos+Vector3.UP*.4),obj.to_global(pos-Vector3.UP*.12),8))
				assert(not hit.is_empty() and hit.collider==obj.get_child(0), name)
				var gap:=obj.to_local(hit.position).distance_to(pos)
				var visual:=obj.to_local(hit.position).distance_to(reference[name][j/3])
				assert(visual<.02,"Visual %s %s"%[name,visual])
				visual_gap=maxf(visual_gap,visual)
				assert(gap<.012,"%s %s %s"%[name,j,gap])
				err=maxf(err,gap)
				n+=1
			var points=obj.get_child(0).get_child(0).shape.get_faces()
			var width:=0.
			for v in points:width=maxf(width,abs(v.z))
			for signum in [-1.,1.]:
				var mid:=Vector3(0,0,signum*(width+.08))
				var hit=space.intersect_ray(PhysicsRayQueryParameters3D.create(obj.to_global(mid+Vector3.UP*25),obj.to_global(mid-Vector3.UP*3),8))
				assert(hit.is_empty(),name)
				outside+=1
			print("%s,%d,%.6f,%d"%[name,points.size()/3,err,shaft.size()/3])
			max_gap=maxf(max_gap,err)
	print("models=",boats.size()," samples=",n," outside=",outside," worst=",max_gap," visual=",visual_gap)
	quit()
