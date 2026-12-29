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
	# Split the descent around a full-width landing. The upper flight
	# leaves the bench clear and the lower flight misses the path rail.
	var y=-4.453
	var top=2.75
	var rise=.1668
	var wood=Color("573d2f")
	for j in 3:
		var h=y-.57*j
		for side in [[4.8,6.16,4.22],[6.16,7.55,top]]:
			var edge=side[2]+j*.24
			var x=(side[0]+side[1])*.5
			var w=side[1]-side[0]
			solid(side[0],side[1],h-1.34,h,1.35,edge,edge)
			block(x,h-.72,(edge+1.35)*.5,w,1.24,edge-1.35,Color("685849"))
			block(x,h-.05,(edge+1.35)*.5,w,.10,edge-1.35,Color("947c63"))
	# Set the masonry return outside the stair, keyed into the bank.
	for j in 6:
		var front=1.03+j*.9
		var cap=-1.45-.54*floori(j/2)
		solid(7.66,8.65,-7.32,cap,front,front+.9,front+.9)
		block(8.155,(cap-7.4)*.5,front+.45,.97,cap+7.24,.9,Color("64584c"))
		block(8.155,cap-.055,front+.45,1.07,.11,.90,Color("988471"))
		for k in int((cap+7.06)/.34):
			var tint=Color("726558").lightened(.018*((3*j+5*k)%6))
			block(7.66,cap-.28-k*.34,front+.45,.062,.329,.886,tint)
		if j in [0,1,3,5]:
			plants(8.04,cap,front+.43)
			ivy(7.585,cap,front+.42,0.)
	var z=top
	for i in 15:
		var h=y-(i+1)*rise
		var run=1.2 if i==6 else .30
		var left=4.81 if i>=6 else 6.16
		var right=7.55 if i<=6 else 6.16
		solid(left,right,-7.35,h,z,z+run,z+run)
		block((left+right)*.5,(h-7.35-.066)*.5,z+run*.5,right-left,h+7.35-.066,run,Color("67594f"))
		if i!=6 and i!=14:
			for edge in [left+.033,right-.033]:
				solid(edge-.032,edge+.032,h,h+1.12,z,z+run,z+run)
		block((left+right)*.5,h-.033,z+run*.5,right-left,.066,run,Color("a58e79"))
		z+=run
	var mid=y-7*rise
	for edge in [6.193,7.517]:
		handrail(Vector3(edge,y,top),Vector3(edge,mid,top+1.8),wood)
	for edge in [4.843,6.127]:
		handrail(Vector3(edge,mid,top+3.),Vector3(edge,y-15*rise,z-.3),wood)
	for edge in [4.843,7.517]:
		handrail(Vector3(edge,mid,top+1.8),Vector3(edge,mid,top+3.),wood,edge>7.,edge<5.)
		solid(edge-.032,edge+.032,mid,mid+1.15,top+1.8,top+3.,top+3.)
	for pos in [[4.85,4.16,y],[6.19,top+2.96,mid]]:
		for j in 3:
			block(pos[0]+j*.63,pos[2]+.56,pos[1],.071,1.15,.071,wood)
		for d in [.42,1.11]:
			block(pos[0]+.63,pos[2]+d,pos[1],1.34,.08,.08,wood)
		solid(pos[0]-.04,pos[0]+1.30,pos[2],pos[2]+1.15,pos[1]-.04,pos[1]+.04,pos[1]+.04)
	handrail(Vector3(7.517,y,1.40),Vector3(7.517,y,top),wood,false,true)
	solid(7.48,7.55,y,y+1.15,1.4,top,top)

func handrail(a,b,wood,skip_first=false,skip_last=false):
	var span=b-a
	var count=ceili(span.z/1.05)
	for k in range(int(skip_first),count+1-int(skip_last)):
		var p=a.lerp(b,float(k)/count)
		block(p.x,p.y+.49,p.z,.076,1.29,.077,wood)
	for rail in [.45,1.11]:
		blocks.append([Transform3D(Basis(Vector3(.07,0.,0.),Vector3(0,.067,0),span),a+Vector3.UP*rail+span*.5),wood])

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
