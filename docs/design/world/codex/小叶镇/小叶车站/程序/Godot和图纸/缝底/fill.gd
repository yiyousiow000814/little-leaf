extends SceneTree
# 缝底：/tmp/x/fill.json 的小片，加石阶最下面一级底下的垫块
func _init():
	var s=SurfaceTool.new();s.begin(Mesh.PRIMITIVE_TRIANGLES);s.set_material(load("res://terrain/stations/leaf/material/rough.tres"))
	var put=func(v,n):
		for k in [0,1,2,0,2,3]:
			s.set_color(Color(.263,.212,.173,.42));s.set_normal(n);s.set_uv(Vector2.ZERO);s.add_vertex(v[k])
	for q in JSON.parse_string(FileAccess.get_file_as_string("/tmp/x/fill.json")):
		put.call([Vector3(q[0],q[1],q[2]),Vector3(q[3],q[1],q[2]),Vector3(q[3],q[1],q[4]),Vector3(q[0],q[1],q[4])],Vector3.UP)
	# 垫块：南头石阶最下一级底下、它左边到石墩、北头挡土墙的端面
	for q in [[9294.04,68.0,7154.5,9296.0,68.36,7155.115],[9294.08,68.0,7154.6,9294.305,68.5,7155.115],[9296.05,70.0,7075.44,9296.42,71.19,7075.56],[9296.42,70.0,7075.44,9297.55,71.24,7075.56]]:
		var a=Vector3(q[0]-9333,q[1]-65.1,q[2]-7115);var b=Vector3(q[3]-9333,q[4]-65.1,q[5]-7115)
		put.call([Vector3(a.x,b.y,b.z),Vector3(b.x,b.y,b.z),Vector3(b.x,a.y,b.z),Vector3(a.x,a.y,b.z)],Vector3.BACK)
		put.call([Vector3(b.x,b.y,a.z),Vector3(a.x,b.y,a.z),Vector3(a.x,a.y,a.z),Vector3(b.x,a.y,a.z)],Vector3.FORWARD)
		put.call([Vector3(a.x,b.y,a.z),Vector3(a.x,b.y,b.z),Vector3(a.x,a.y,b.z),Vector3(a.x,a.y,a.z)],Vector3.LEFT)
		put.call([Vector3(b.x,b.y,b.z),Vector3(b.x,b.y,a.z),Vector3(b.x,a.y,a.z),Vector3(b.x,a.y,b.z)],Vector3.RIGHT)
		put.call([Vector3(a.x,b.y,a.z),Vector3(b.x,b.y,a.z),Vector3(b.x,b.y,b.z),Vector3(a.x,b.y,b.z)],Vector3.UP)
	s.index();s.generate_tangents();print(ResourceSaver.save(s.commit(),"res://terrain/stations/leaf/mesh/walk_west_joint.res"));quit()
