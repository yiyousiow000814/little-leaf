extends RefCounted
const Site=preload("res://terrain/power/waste/site.gd")
var quality:=preload("res://quality/access.gd").current()

func swarm(parent:Node3D,where:Vector3,label:String,kind:int,count:int,mesh:Mesh,span:float,radius:float):
	var m:=MultiMesh.new()
	m.transform_format=MultiMesh.TRANSFORM_3D
	m.use_custom_data=true
	m.mesh=mesh
	m.instance_count=count
	for i in count:
		m.set_instance_transform(i,Transform3D.IDENTITY)
		m.set_instance_custom_data(i,Color(fposmod(i*.618+where.x*.04,1.),fposmod(i*.403+where.z*.08,1.),float(i)/count,1.))
	var node:=MultiMeshInstance3D.new()
	node.name=label
	node.position=where
	node.multimesh=m
	var mat:=ShaderMaterial.new()
	mat.shader=preload("res://terrain/power/waste/material/life.gdshader")
	mat.set_shader_parameter("kind",kind)
	node.material_override=mat
	node.custom_aabb=AABB(-Vector3.ONE*span,Vector3.ONE*2.*span)
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(node)
	quality.distance(node,"scenery",0.,radius,4.)

func build(parent:Node3D):
	var quad:=QuadMesh.new()
	for u in [127,139,151,170,184]:
		swarm(parent,Site.point(u,65.78,-38.),"Bubbles"+str(u),0,26,quad,3.,96.)
	for u in [35,58,76]:
		swarm(parent,Site.point(u,70.22,-74.),"Steam"+str(u),1,6,quad,5.,135.)
	# Bent primaries with a notched silhouette and a small fanned tail.
	var bird:=SurfaceTool.new()
	bird.begin(Mesh.PRIMITIVE_TRIANGLES)
	for side in [-1.,1.]:
		for p in [Vector3(0,.08,-.38),Vector3(.12,0,.19),Vector3(0,.0,.35),
				Vector3(0,0,.35),Vector3(.12,0,.45),Vector3(.04,0,.17),
				Vector3(0,.05,-.23),Vector3(.45,.14,-.1),Vector3(0,0,.16),
				Vector3(.45,.14,-.1),Vector3(.5,.11,.16),Vector3(0,0,.16),
				Vector3(.45,.14,-.1),Vector3(.89,.04,.22),Vector3(.5,.11,.16),
				Vector3(.45,.14,-.1),Vector3(.8,.02,.31),Vector3(.5,.11,.16)]:
			bird.add_vertex(Vector3(side*p.x,p.y,p.z))
	swarm(parent,Site.point(295.,93.,-79.),"Rooks",2,6,bird.commit(),32.,370.)
