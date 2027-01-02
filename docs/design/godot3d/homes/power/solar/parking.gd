extends SceneTree
## Read every crossing page with a country solar canopy using the live loader.
const PARK=preload("res://terrain/power/solar/parking.gd")
var failures:=0
var stops:=0
var plates:=0
var posts:=0
var gaps:=0
var max_error:=0.
var portal:=0
var fences:=0
var hit_rays:=0
var ramp_min:=INF
var survey:={}
var root3:Node3D

func _initialize():run.call_deferred()
func verify(ok:bool,label:String):
	if not ok:
		failures+=1
		if failures<10:print("FAIL ",label)

func ray(a:Vector3,b:Vector3):
	return root3.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,8))

func key(x:float,z:float):
	return "%d_%d"%[roundi(x*100.),roundi(z*100.)]

func test(item:MeshInstance3D,position:Array,vid:int,sid:int):
	var source=key(position[0],position[2])
	var info:Array=PARK.profiles[source]
	var r:PackedStringArray=survey[source]
	var post_body:StaticBody3D=item.get_child(0)
	var t:=Transform3D(Basis(Vector3.UP,-position[3]),Vector3(position[0],position[1],position[2]))
	var faces:PackedVector3Array=item.mesh.get_faces()
	var panel_data:=t.affine_inverse()*item.global_transform
	var split:=int(info[0])
	var expected:=1 if split==0 else 2
	for j in 4:
		var corner:=Vector3(-1.992 if j%2==0 else 1.992,0,-2.329 if j<2 else 2.329)
		var points:=panel_data*faces.slice(vid,vid+36)
		var foot:=INF
		var head:=-INF
		for v in points:
			foot=minf(foot,v.y)
			head=maxf(head,v.y)
		verify(absf(foot-info[j+1])<.004,"post height "+source)
		var cross=t*(corner+Vector3.UP*(head-.4))
		var hit=ray(cross-t.basis.x*.20,cross+t.basis.x*.20)
		if hit and hit.collider==post_body:posts+=1
		elif stops<12:print("post ",source," ",j," ",cross," ",hit)
		vid+=36
		sid+=1
	for j in expected:
		var component_vertices:=144 if split==2 else 108
		var module_vertices:=120 if split==0 else 60 if split==2 else 48 if j==0 else 72
		var panel:=panel_data*faces.slice(vid+component_vertices,vid+component_vertices+module_vertices)
		var err:=0.
		for vertex in panel:
			err=maxf(err,absf(vertex.y-(info[j+5]+.3295)))
		max_error=maxf(err,max_error)
		verify(err<.002,"panel plane "+source)
		var clearance=info[j+5]+position[1]-float(r[7+j])
		verify(clearance>=2.4,"soffit "+source)
		ramp_min=minf(ramp_min,clearance)
		var owner:int=post_body.get_shape_owners()[sid]
		var mid:=post_body.shape_owner_get_transform(owner).origin+item.global_position
		var hit=ray(mid+Vector3.UP,mid-Vector3.UP)
		if hit and hit.collider==post_body:hit_rays+=1
		sid+=1
		vid+=component_vertices+module_vertices
		plates+=1
	if split!=0:
		var dim:=0 if split==1 else 2
		var radius:=2.14 if split==1 else 2.477
		for j in 2:
			var owner:int=post_body.get_shape_owners()[sid-2+j]
			var pose:Transform3D=panel_data*post_body.shape_owner_get_transform(owner)
			var extent:Vector3=post_body.shape_owner_get_shape(owner,0).size
			verify(absf(absf(pose.origin[dim])-.5*extent[dim]-.15)<.004 and absf(extent[dim]-(radius-.15))<.001,"gap edge "+source)
		if not ray(t*Vector3(0,5,0),t*Vector3.ZERO):gaps+=1
	var lane_height:=maxf(float(r[7]),float(r[8]))+2.4
	var clear:=true
	# Check a centred 3 m wide passage under each eave separately.
	for j in expected:
		lane_height=float(r[7+j])+2.4
		for x in [-1.5,0.,1.5]:
			if split==1 and ((j==0 and x>=0.) or (j==1 and x<=0.)):continue
			var low:=.16 if j==1 and split==2 else -2.47
			var high:=-.16 if j==0 and split==2 else 2.47
			if ray(t*Vector3(x,lane_height-t.origin.y,low),t*Vector3(x,lane_height-t.origin.y,high)):clear=false
	if clear:portal+=1
	stops+=1
	return [vid,sid]

func run():
	var tab=FileAccess.open(OS.get_environment("SOLAR_QA")+"/sections.csv",FileAccess.READ)
	tab.get_csv_line()
	while not tab.eof_reached():
		var rec:=tab.get_csv_line()
		if rec.size()>5:survey[key(float(rec[0]),float(rec[2]))]=rec
	root3=Node3D.new()
	root.add_child(root3)
	var stream=load("res://terrain/crossings/main.gd").new()
	root3.add_child(stream)
	var jobs:=[]
	for name in stream.index.pages:
		var span=stream.index.pages[name]
		stream.pages.seek(span[0])
		var contents=JSON.parse_string(stream.pages.get_buffer(span[1]).get_string_from_utf8())
		if not contents.has("solcan"):continue
		PARK.level(name,contents)
		var page=stream.read_page(name,false)
		var part=page.get_node_or_null("SteppedSolar")
		verify(part!=null,"missing batch "+name)
		if part:jobs.append([part,contents.solcan])
	await physics_frame
	await physics_frame
	for job in jobs:
		var pointer=[0,0]
		for p in job[1]:pointer=test(job[0],p,pointer[0],pointer[1])
		verify(pointer[0]==job[0].mesh.get_faces().size(),"mesh span")
		verify(pointer[1]==job[0].get_child(0).get_shape_owners().size(),"collision span")
	verify(stops==155 and plates==213 and posts==620 and gaps==58 and hit_rays==213 and portal==155,"totals")
	print("BAYS ",stops," sections=",plates," roof_hits=",hit_rays," posts_hit=",posts," gaps=",gaps," clearance_checks=",portal," min=",ramp_min," max_plane_error=",max_error)
	root3.queue_free()
	for i in 6:await process_frame
	print("FAILURES ",failures)
	quit(1 if failures else 0)
