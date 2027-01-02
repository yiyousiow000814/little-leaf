extends RefCounted
## Workshop doors. Keep the old leaf envelope, lock height and hinge handles.
const SHADER=preload("res://terrain/rooms/decor/joinery.gdshader")
var surfaces:Dictionary={}
var handles:Dictionary={}
var tool:SurfaceTool

func finish(color:Color,axis:int):
	var key=[color,axis]
	if not surfaces.has(key):
		var m=ShaderMaterial.new()
		m.shader=SHADER
		m.set_shader_parameter("axis",axis)
		m.set_shader_parameter("paint",color)
		surfaces[key]=m
	return surfaces[key]

func section(c:Vector3,normal:Vector3,a:float,b:float,metal:Color,prev:Array):
	var v=Vector3.UP if absf(normal.y)<.9 else Vector3.RIGHT
	var u=normal.cross(v).normalized()
	var ring=[]
	for k in 24:
		var t=TAU*k/24.
		var point=c+u*a*cos(t)+v*b*sin(t)
		ring.append([point,metal])
	if prev.size():
		for k in 24:
			var j=(k+1)%24
			for pt in [prev[k],ring[k],ring[j],prev[k],ring[j],prev[j]]:
				tool.set_color(pt[1])
				tool.add_vertex(pt[0])
	return ring

func knob(key:String):
	# The second block has its own exterior doors. Reuse one matching
	# brushed brass lever for the retained interior doors only.
	const HARDWARE=preload("res://terrain/places/station_hardware.gd").HANDLES
	if not HARDWARE.has(key):key="17655"
	if handles.has(key):return handles[key]
	var profile=HARDWARE[key]
	var alloy=Color("d9a055").lerp(Color(profile[0]),.32).srgb_to_linear()
	var recess=alloy*.47
	var edge=alloy*1.13
	tool=SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for side in [-1.,1.]:
		var out=Vector3.BACK*side
		var ring=[]
		# Turned rose, recessed bead and a collar. Bury the back in the stile.
		for pair in [[.025,.032,recess],[.029,.032,alloy],[.030,.030,edge],
				[.0305,.028,recess],[.031,.026,alloy],[.032,.023,alloy],
				[.032,.016,recess],[.036,.015,edge],[.039,.012,alloy],[.043,.012,alloy]]:
			ring=section(out*pair[0],out,pair[1],pair[1],pair[2],ring)
		for y in [-.022,.022]:
			var at=Vector3.UP*y+out*.031
			var head=section(at,out,.0027,.0027,recess,[])
			section(at+out*.0019,out,.00005,.00005,edge,head)
		# Continuous variable-section lever swept around the elbow.
		var radius=.016
		for j in 10:
			var t=PI*.5*j/9.
			var center=out*(.062+radius*sin(t))+Vector3.LEFT*radius*(1.-cos(t))
			ring=section(center,out*cos(t)+Vector3.LEFT*sin(t),.012,.013,alloy,ring)
		var length=float(profile[2])-.013
		for q in [[.24,.010,.011,alloy],[.59,.012,.014,alloy],[.84,.013,.015,edge],
				[.93,.012,.014,alloy],[.98,.008,.01,alloy],[1.,.0001,.0001,recess]]:
			var center=Vector3.LEFT*(length*q[0])+out*(.078-float(profile[3])*q[0]*q[0])
			ring=section(center,Vector3.LEFT,q[1],q[2],q[3],ring)
	tool.generate_normals()
	tool.index()
	var mesh=tool.commit()
	mesh.surface_set_material(0,finish(Color.WHITE,3))
	handles[key]=mesh
	return mesh

# Joined mouldings seated between the raised rails and recessed panels.
# Sweep each profile around a full rectangle to share the mitre endpoints.
func mouldings(w:float,h:float):
	var key=Vector2(w,h)
	if handles.has(key):return handles[key]
	tool=SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)
	for side in [-1.,1.]:
		for opening in [[.1375,h*.48-.0525],[h*.48+.0525,h-.1245]]:
			var outer=[]
			for pair in [[0.,.026],[.003,.0265],[.006,.025],[.008,.0225],[.018,.021],[.019,.0195]]:
				var x=.101+pair[0]
				var y=opening[0]+pair[0]
				var top=opening[1]-pair[0]
				var z=pair[1]*side
				var edge=[Vector3(x,y,z),Vector3(w-x,y,z),Vector3(w-x,top,z),Vector3(x,top,z)]
				if outer.size():
					for i in 4:
						var j=(i+1)%4
						for point in [outer[i],outer[j],edge[j],outer[i],edge[j],edge[i]]:
							tool.add_vertex(point)
				outer=edge
	tool.generate_normals()
	var mesh=tool.commit()
	mesh.surface_set_material(0,finish(Color("945f3a"),0))
	handles[key]=mesh
	return mesh

func fit(leaf:Node3D,key:String,w:float,h:float,y:float):
	for i in 6:
		var board=leaf.get_child(i)
		var color=board.material_override.albedo_color
		board.material_override=finish(color,1 if i>=3 else 0)
	var bead=MeshInstance3D.new()
	bead.mesh=mouldings(w,h)
	leaf.add_child(bead)
	var handle=MeshInstance3D.new()
	handle.mesh=knob(key)
	handle.position=Vector3(w-.078,y,0)
	leaf.add_child(handle)
