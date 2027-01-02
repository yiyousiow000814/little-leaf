extends Node3D
## V14. Shot through the carved mouth, accelerating into the upper pool.
var shader: ShaderMaterial
var daylight := 1.0

func _ready():
	var survey=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/elder/survey.json"))
	var mouth:=point(survey.mouth)
	var target:=Vector3.ZERO
	for p in survey.hits:target+=point(p)
	target/=survey.hits.size()
	var out: Vector3=(target-mouth)*Vector3(1,0,1)
	out=out.normalized()
	var axis:=out.cross(Vector3.UP)
	shader=ShaderMaterial.new()
	shader.render_priority=2
	shader.shader=preload("res://terrain/elder/water.gdshader")
	var sheet:=SurfaceTool.new()
	sheet.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in survey.hits.size():
		var hit:=point(survey.hits[i])
		hit.y+=.06
		var across:=clampf(axis.dot(hit-target),-10.,10.)
		var start:Vector3=mouth-out*39.+axis*(across*.14)+Vector3.UP*(1.45+across*.06)
		var width:float=2.25 if i in [0,1,2,6,8,10] else .84
		var lip:Vector3=mouth+axis*across+Vector3.UP*(.15+across*.13+.28*sin(.8*i))
		for row in 72:
			for vertex in [0,1,2,2,1,3]:
				var along:float=(row+(vertex>>1)-16.)/56.
				var t:float=maxf(0.,along)
				var u:float=float(vertex%2)
				var q:Vector3=lip.lerp(hit,1.-pow(1.-t,1.48+.24*sin(i*.72)))
				q.y=lerpf(lip.y,hit.y-1.,t*t*t)
				if along<0.:
					q=start.lerp(lip,1.+along*3.5)
				q+=out*(1.3*sin(t*7.+i)*sin(t*PI))
				q+=axis*(width*(u*2.-1.)*(1.+.24*sin(t*8.+i))+.6*sin(t*7.+i)*sin(t*PI))
				sheet.set_uv(Vector2(u,along))
				sheet.set_color(Color((i+.2)/14.,0.,0.))
				sheet.add_vertex(q)
		for j in 3:
			var normal:=Vector3.UP if j==0 else out.rotated(Vector3.UP,.57 if j==1 else -.7)
			var right:=normal.cross(Vector3.FORWARD) if j==0 else normal.cross(Vector3.UP)
			var up:=Vector3.FORWARD if j==0 else Vector3.UP
			for v in [0,1,2,2,1,3]:
				var uv:=Vector2(v%2,v>>1)
				var offset:=right*(uv.x-.5)*width*4.5+up*(uv.y-(.5 if j==0 else .08))*width*4.
				sheet.set_uv(uv)
				sheet.set_color(Color((i+.2)/14.,1.,float(j>0)))
				sheet.add_vertex(hit+offset+Vector3.UP*(.1+i*.014))
	var ribbons:=MeshInstance3D.new()
	ribbons.mesh=sheet.commit()
	ribbons.material_override=shader
	ribbons.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ribbons)
	var buds:=SurfaceTool.new()
	buds.begin(Mesh.PRIMITIVE_TRIANGLES)
	for lamp in survey.lamps:
		var n:=Vector3(lamp[3],lamp[5],lamp[4])
		var anchor:=point(lamp)
		var center:=anchor-.18*n
		var tangent:=Vector3.UP.cross(n)
		for j in 9:
			for r in 6:
				for v in [0,1,2,2,1,3]:
					var angle:=TAU*(j+float(v%2))/9.
					var step:int=r+(v>>1)
					var radius:float=[.015,.09,.165,.177,.135,.096,.04][step]
					var y:=float(step)/6.
					buds.set_color(Color(.59,.87,.34) if step<2 or step>=5 else Color(1.,.83,.42))
					buds.add_vertex(center+Vector3.UP*(y-.5)*.60+n*(radius*cos(angle)+.34*y*y*y)+tangent*radius*sin(angle))
	buds.generate_normals()
	var lanterns:=MeshInstance3D.new()
	lanterns.mesh=buds.commit()
	var forest=get_parent().get_parent().get_node("places")
	lanterns.material_override=forest.materials[forest.sylvan.first+forest.sylvan.WATER.size()+2]
	add_child(lanterns)

func point(p)->Vector3:
	return Vector3(p[0],p[2],p[1])

func _process(_delta):
	var sky=get_parent().get_parent().get("sky")
	if sky and sky.day!=daylight:
		daylight=sky.day
		shader.set_shader_parameter("daylight",daylight)
