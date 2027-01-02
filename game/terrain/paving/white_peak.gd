extends Node3D
## White Peak's last high rock pitch. The authored trail does not have space
## for a public stair. Keep the centre line and retain a chain on both sides.
const POINTS="res://terrain/paving/peak.json"
var treads:=PackedVector3Array()
var rail:=PackedVector3Array()
var iron:=PackedVector3Array()
var close_chain:=PackedVector3Array()
var guard:=PackedVector3Array()
var path:=PackedVector3Array()
var sides:=PackedVector3Array()
var ropes:MeshInstance3D
var links:MeshInstance3D

func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,v:PackedVector3Array):
	v.push_back(a)
	v.push_back(b)
	v.push_back(c)
	v.push_back(c)
	v.push_back(d)
	v.push_back(a)

func rod(a:Vector3,b:Vector3,r:float,v:PackedVector3Array,n:=6):
	var axis:=(b-a).normalized()
	var u:=axis.cross(Vector3.FORWARD if abs(axis.y)>.9 else Vector3.UP).normalized()*r
	var w:=axis.cross(u)
	var last:=u
	for i in range(1,n+1):
		var t:=TAU*i/n
		var p:=u*cos(t)+w*sin(t)
		quad(a+last,a+p,b+p,b+last,v)
		if i>=2 and i<n:
			v.append_array(PackedVector3Array([b+u,b+last,b+p,a+u,a+p,a+last]))
		last=p

func chain(a:Vector3,b:Vector3,side:Vector3):
	var delta:=b-a
	var count:=maxi(3,roundi(delta.length()/.117))
	var last:=a
	for j in count:
		var t:=(j+.5)/count
		var p:=a+delta*t+Vector3.DOWN*(.25*t*(1.-t))
		var tangent:=(delta+Vector3.DOWN*(.25-.5*t)).normalized()
		var across:=side if j%2 else tangent.cross(side).normalized()
		var start:=p+tangent*.077
		var prev:=start
		for k in range(1,9):
			var u:=TAU*k/8.
			var tip:=p+tangent*.077*cos(u)+across*.037*sin(u)
			rod(prev,tip,.0105,close_chain,4)
			prev=tip
		if j+1==count or j+1==(count>>1):
			var end:=b if j+1==count else a+delta*.5+Vector3.DOWN*.0625
			rod(last,end,.024,rail)
			last=end
	quad(a-Vector3.UP*1.24,b-Vector3.UP*1.24,b,a,guard)

func display_mesh(points:PackedVector3Array,kind:int,mat:ShaderMaterial)->MeshInstance3D:
	var a:=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=points
	var uv:=PackedVector2Array()
	uv.resize(points.size())
	uv.fill(Vector2(kind,0))
	a[Mesh.ARRAY_TEX_UV]=uv
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	var view:=MeshInstance3D.new()
	view.mesh=mesh
	view.material_override=mat
	add_child(view)
	return view

func build(mat:ShaderMaterial):
	for p in JSON.parse_string(FileAccess.get_file_as_string(POINTS)):
		path.append(Vector3(p[0],p[1],p[2]))
		sides.append(Vector3(p[3],0,p[4]))
	# The old H2 strip has no collision. Continue the approach to the first
	# riser, otherwise the step also includes 14 cm of buried pavement.
	var run:Vector3=path[1]-path[0]
	var foot:=path[0]-run*1.6-Vector3.UP*.148
	var toe:=foot-Vector3.UP*.19
	var edge:=sides[0]*1.5
	var mid:Vector3=foot.lerp(path[0],.45)
	quad(foot-edge,foot+edge,mid+edge,mid-edge,treads)
	var lip:=mid+Vector3.UP*.085
	quad(mid-edge,mid+edge,lip+edge,lip-edge,treads)
	quad(lip-edge,lip+edge,path[0]+edge,path[0]-edge,treads)
	quad(toe-edge,toe+edge,foot+edge,foot-edge,treads)
	for i in range(1,path.size()):
		var a:=path[i-1]
		var b:=path[i]
		var u:=sides[i-1]*1.5
		var w:=sides[i]*1.5
		var rise:=Vector3.UP*(b.y-a.y)
		var nose:=Vector3(b.x-a.x,0,b.z-a.z).normalized()*.013
		var r:=a+rise+nose
		var front:=a+rise-Vector3.UP*.013
		quad(r-u,r+u,b+w,b-w,treads)
		quad(front-u,front+u,r+u,r-u,treads)
		quad(a-u,a+u,front+u,front-u,treads)
		for side in [-1.,1.]:
			var l:Vector3=a+u*side
			var h:Vector3=b+w*side
			quad(l+rise,h,h-Vector3.UP*.55,l-Vector3.UP*.55,treads)
	for sign_side in [-1.,1.]:
		var last:=Vector3.INF
		for i in range(1,path.size()):
			var p:Vector3=path[i]+sides[i]*sign_side*1.352
			if last.is_finite() and p.distance_to(last)<2.04 and i!=path.size()-1:continue
			if i<path.size()-1 and path[i].distance_to(path[-1])<1.:continue
			rod(p-Vector3.UP*.23,p+Vector3.UP*1.03,.044,iron,8)
			rod(p-Vector3.UP*.19,p+Vector3.UP*.085,.084,iron,8)
			rod(p+Vector3.UP*.896,p+Vector3.UP*.984,.064,iron,8)
			if last.is_finite():chain(last+Vector3.UP*.94,p+Vector3.UP*.94,sides[i])
			last=p
	display_mesh(treads,3,mat)
	display_mesh(iron,15,mat)
	ropes=display_mesh(rail,15,mat)
	links=display_mesh(close_chain,15,mat)
	var body:=StaticBody3D.new()
	var shape:=CollisionShape3D.new()
	var model:=ConcavePolygonShape3D.new()
	model.set_faces(treads+guard)
	model.backface_collision=true
	shape.shape=model
	body.collision_layer=8
	body.collision_mask=0
	body.add_child(shape)
	add_child(body)
	close_chain.clear()
	rail.clear()
	iron.clear()
	treads.clear()
	guard.clear()

func _process(_delta):
	var cam:=get_viewport().get_camera_3d()
	if not cam:return
	var detail:float=get_parent().scenery_scale
	var on:=false
	for i in range(0,path.size(),10):
		if path[i].distance_to(cam.global_position)<(34. if links.visible else 27.)*detail:
			on=true
			break
	links.visible=on
	ropes.visible=not on
