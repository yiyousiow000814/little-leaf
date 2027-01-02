extends RefCounted
## B36. Join the western wall to the existing curved pavement. The ring road
## is higher at the north end and lower at the south. Keep its kerb on grade.
const WALK=Rect2(9292.40,7077.5,6.3,75.)
const HEIGHT=70.10

static func edge(z:float)->float:
	return 9293.60+1.18*(1.-smoothstep(7083.,7109.,z))-1.20*smoothstep(7135.,7152.,z)

static func lower_old(v:PackedVector3Array):
	for i in v.size():
		var p=v[i]
		if p.z<7077.5 or p.z>7152.5 or p.x<9292.4 or p.x>9298.8 or p.y<68. or p.y>71.5:continue
		if p.z<7112. and p.x>edge(p.z):
			# The old 3 m walk used to extend through the new wall. End
			# it at the outside of the apron instead of tilting the slabs.
			v[i].x=edge(p.z)+.012*(p.x-edge(p.z))
			if p.x>edge(p.z)+.3:v[i].y=minf(p.y,HEIGHT-.045)
		elif p.x>=edge(p.z)-.04:
			v[i].y=minf(p.y,HEIGHT-.045)

static func pave(root):
	var top=SurfaceTool.new()
	top.begin(Mesh.PRIMITIVE_TRIANGLES)
	top.set_material(load("res://terrain/stations/leaf/material/stone.tres"))
	var west=WALK.position.x
	var east=WALK.end.x
	for row in 100:
		var z0=WALK.position.y+.75*row
		var z1=z0+.75
		# Continuous exposed face along the outer edge even when
		# a 75 cm course spans the end of a slab.
		var u=Vector3(edge(z0),HEIGHT,z0)
		var v=Vector3(edge(z1),HEIGHT,z1)
		surface(top,u,v,v-Vector3.UP*2.,u-Vector3.UP*2.,Vector3.LEFT,Color("b09e88").srgb_to_linear())
		for col in 7:
			var x0=west+col-(row%2)*.5
			var x1=minf(east,x0+1.)
			if x1<=minf(edge(z0),edge(z1)) or x0>=east:continue
			var a=Vector3(clampf(edge(z0),x0,x1),HEIGHT,z0)
			var b=Vector3(x1,HEIGHT,z0)
			var c=Vector3(x1,HEIGHT,z1)
			var d=Vector3(clampf(edge(z1),x0,x1),HEIGHT,z1)
			var tone=Color("d5c6ad").srgb_to_linear()*(.97+.045*sin(17.*row+2.*col))
			tone.a=1.
			surface(top,a,b,c,d,Vector3.UP,tone)
			if x1==east:surface(top,c,b,b-Vector3.UP*2.,c-Vector3.UP*2.,Vector3.RIGHT,tone)
			if row==0:surface(top,b,a,a-Vector3.UP*2.,b-Vector3.UP*2.,Vector3.FORWARD,tone)
			if row==99:surface(top,d,c,c-Vector3.UP*2.,d-Vector3.UP*2.,Vector3.BACK,tone)
	var walk=MeshInstance3D.new()
	walk.name="WestPavement"
	walk.mesh=top.commit()
	walk.layers=1024
	root.add_child(walk)
	walk.create_trimesh_collision()

static func surface(top,a,b,c,d,n,tone):
	for p in ([a,b,c] if c==d else ([a,c,d] if a==b else [a,b,c,a,c,d])):
		top.set_normal(n)
		top.set_color(tone)
		top.set_uv2(Vector2.ZERO)
		top.add_vertex(p-Vector3(9333,65.1,7115))
