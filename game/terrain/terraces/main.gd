extends Node3D
## Local z runs downhill away from the rear of the house. Each piece is
## tapered in plan to keep the public footway clear around irregular turns.
var sites: Array = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/terraces/site.json"))
var active := {}
var blocks := []
var foliage := []
var rng = RandomNumberGenerator.new()
var bed: StaticBody3D
var slab := BoxMesh.new()
var leaves := SphereMesh.new()

func _ready():
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo=true
	mat.roughness=.95
	var finish=ShaderMaterial.new()
	finish.shader=preload("res://terrain/terraces/coursed.gdshader")
	slab.material=finish
	leaves.material=mat
	leaves.radial_segments=8
	leaves.rings=4
	leaves.height=1.0

func focus(eye: Vector3):
	for r in sites:
		var id=int(r[0])
		var q=Vector3(r[1],r[2],r[3])
		var dist=q.distance_to(eye)
		if dist<296. and not active.has(id):
			var node=make_wall(r)
			var z=Vector3(r[4],0,r[5])
			node.transform=Transform3D(Basis(Vector3.UP.cross(z),Vector3.UP,z),q)
			add_child(node)
			active[id]=node
		elif dist>348. and active.has(id):
			active[id].queue_free()
			active.erase(id)

func instances(rows: Array, mesh: Mesh):
	if rows.is_empty():return
	var mm=MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.use_colors=true
	mm.mesh=mesh
	mm.instance_count=rows.size()
	for i in rows.size():
		mm.set_instance_transform(i,rows[i][0])
		mm.set_instance_color(i,rows[i][1].srgb_to_linear())
	var visual=MultiMeshInstance3D.new()
	visual.multimesh=mm
	if mesh==slab:
		var finish=mesh.material.duplicate()
		finish.set_shader_parameter("origin",bed.get_meta("centre"))
		visual.material_override=finish
	bed.add_child(visual)
	rows.clear()

func block(x,y,z,w,h,d,color,slope=0.):
	var basis=Basis(Vector3(w,0.,w*slope),Vector3(0.,h,0.),Vector3(0.,0.,d))
	blocks.append([Transform3D(basis,Vector3(x,y,z)),color])

func solid(left,right,base,top,back,da,db,parallel=false):
	# The walk probe uses the same full-height prism as the stone skin. Do
	# not create an individual collider for each ashlar, leaf or baluster.
	var vertices := PackedVector3Array()
	for y in [base,top]:
		vertices.append_array([Vector3(left,y,da),Vector3(right,y,db),
				Vector3(left,y,da-.09 if parallel else back),Vector3(right,y,db-.09 if parallel else back)])
	var shape=ConvexPolygonShape3D.new()
	shape.points=vertices
	var part=CollisionShape3D.new()
	part.shape=shape
	bed.add_child(part)

func plants(x,y,z):
	var green=Color("395331").lerp(Color("687f3e"),rng.randf())
	for j in 5:
		var offset=Vector3(rng.randf_range(-.16,.16),rng.randf_range(.03,.13),rng.randf_range(-.1,.1))
		var scale=Vector3(.28,.32,.23)*rng.randf_range(.65,1.43)
		var t=Transform3D(Basis.from_scale(scale),Vector3(x,y,z)+offset)
		foliage.append([t,green.lightened(.025*j)])

func ivy(x,y,z,slope):
	var trail=rng.randf_range(.37,1.56)
	for j in range(1+int(trail*10.)):
		var size=(1.-j*.05)*rng.randf_range(.17,.30)
		var dx=sin(j*1.78)*.11
		var p=Vector3(x+dx,y+.02-.09*j,z+.064+dx*slope)
		var b=Basis.from_scale(Vector3(size,size*1.3,.082)).rotated(Vector3.BACK,dx*4.)
		foliage.append([Transform3D(b,p),Color("384b29").lightened(rng.randf()*.16)])

func landing():
	# The bench keeps its surveyed footprint. Seat the feet on the same
	# shelf and run a short, guarded flight down to the public footpath.
	var y=-4.453
	var top=4.22
	for j in 3:
		var h=y-.57*j
		var edge=top+j*.24
		solid(4.8,7.55,h-1.34,h,1.35,edge,edge)
		block(6.175,h-.72,(edge+1.35)*.5,2.75,1.24,edge-1.35,Color("685849"))
		block(6.175,h-.05,(edge+1.35)*.5,2.78,.10,edge-1.25,Color("947c63"))
	for i in 13:
		var h=y-(i+1)*.187
		var z=top+i*.273
		solid(4.81,6.16,-7.35,h,z,z+.273,z+.273)
		block(5.485,(h-7.35-.066)*.5,z+.1365,1.35,h+7.35-.066,.273,Color("67594f"))
		for edge in [4.843,6.127]:
			solid(edge-.032,edge+.032,h,h+1.,z,z+.273,z+.273)
			if i%3==0:
				block(edge,h+.49,z+.136,.076,1.08,.077,Color("573d2f"))
		block(5.485,h-.033,z+.1365,1.35,.066,.273,Color("a58e79"))
	for edge in [4.843,6.127]:
		for rail in [.45,1.]:
			var vector=Vector3(0,-.187*12,.273*12)
			var start=Vector3(edge,y-.187+rail,top+.136)
			blocks.append([Transform3D(Basis(Vector3(.07,0.,0.),Vector3(0,.067,0),vector),start+vector*.5),Color("573d2f")])
	for j in 5:
		block(7.46,y+.5,1.5+j*.62,.071,1.05,.071,Color("573d2f"))
	for d in [.42,1.]:
		block(7.46,y+d,2.75,.08,.08,2.56,Color("573d2f"))
	solid(7.42,7.50,y,y+1.,1.47,4.03,4.03)

func make_wall(r):
	bed=StaticBody3D.new()
	bed.collision_layer=8
	bed.collision_mask=0
	bed.set_meta("source","terrace")
	bed.set_meta("house",int(r[0]))
	bed.set_meta("centre",Vector3(r[1],r[2],r[3]))
	rng.seed=int(r[0])
	var stone=Color("946544" if int(r[0])==5796 else "655e53")
	var wood=Color("4c3830")
	for piece in r[6]:
		var left=piece[0]
		var right=piece[1]
		var back=piece[2]
		var width=right-left
		var x=(left+right)*.5
		var count=int(piece[5])
		var rise=piece[6]
		var step=piece[7]
		var slope=(piece[4]-piece[3])/width
		for i in count:
			var y=-rise*i
			var da=piece[3]-(count-1-i)*step
			var db=piece[4]-(count-1-i)*step
			var z=(da+db)*.5
			var depth=maxf(da,db)-back+1.14
			solid(left,right,y-rise,y,back-.73,da+.025,db+.025)
			block(x,y-rise*.5-.06,z-depth*.5,width,rise-.10,depth,stone,slope)
			block(x,y-.065,z+.013,width+.021,.13,.096,stone.lightened(.21),slope)
			# Cover the coping and planting recess. The scarf extends under
			# the building but never beyond the mapped rear setback.
			block(x,y-.055,z-depth*.5,width,.11,depth,stone.lightened(.095),slope)
			var rows=ceili((rise-.145)/.36)
			var dy=(rise-.145)/rows
			for j in rows:
				var x0=left
				while x0<right-.008:
					var size=minf(rng.randf_range(.58,1.16),right-x0)
					if right-x0-size<.21:size=right-x0
					var xc=x0+size*.5
					var tint=stone.lightened(rng.randf_range(.04,.145))
					block(xc,y-.14-dy*(j+.5),z+(xc-x)*slope,size-.015,dy-.014,.055,tint,slope)
					x0+=size
			if i==0:
				var posts=ceili(width/1.38)
				for j in posts+1:
					var px=left+.056+j/float(posts)*(width-.112)
					block(px,.55,z-.06+(px-x)*slope,.079,1.1,.079,wood)
				for ry in [.32,.61,1.06]:
					block(x,ry,z-.06,width,.076,.062,wood,slope)
				solid(left,right,0.,1.10,minf(da,db)-.12,da-.015,db-.015,true)
			# Projecting bond stones interrupt the tall narrow street plinths.
			if step<.37 and width>4.:
				for end in [left+.20,right-.20]:
					var dz=z+(end-x)*slope
					for j in rows:
						var size=.39 if j%2==0 else .29
						block(end,y-.14-dy*(j+.5),dz+.027,size,dy-.019,.075,stone.lightened(.18),slope)
			if step>.37 or i==0:
				for j in range(int(width*1.7)):
					var xx=rng.randf_range(left+.26,right-.26)
					var zz=z+(xx-x)*slope
					if zz-back>.62:plants(xx,y,zz-.29)
					if zz-back>.48 and rng.randf()<.3 and int(r[0])!=5796:ivy(xx,y,zz,slope)
	if int(r[0])==11219:
		var stair=preload("res://terrain/terraces/stair.gd").new()
		stair.build()
		bed.add_child(stair)
	if int(r[0])==11495:landing()
	instances(blocks,slab)
	instances(foliage,leaves)
	return bed
