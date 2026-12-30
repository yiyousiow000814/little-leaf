extends RefCounted
## Guard the exposed sides of tall flights. Local +Z always points downhill.
## These dimensions come from the same rows used to construct the treads.
var timber := StandardMaterial3D.new()
var trim := StandardMaterial3D.new()

func mount(parent: Node3D, slug: String, rows: Array):
	timber.albedo_color = Color("674635" if slug != "oldcity" else "42404a")
	timber.roughness = .84
	trim.albedo_color = Color("a4764d" if slug != "oldcity" else "7d7059")
	trim.roughness = .77
	for row in rows:
		if not str(row[0]) in ["13175", "13175a", "16619", "16619a", "74", "72"]:
			continue
		var deck := StaticBody3D.new()
		deck.name = "StairGuard" + str(row[0])
		deck.collision_layer = 16
		deck.collision_mask = 0
		deck.transform = Transform3D(Basis(Vector3.UP,-float(row[3])), Vector3(row[1],row[8],row[2]))
		parent.add_child(deck)
		var half:float = row[6] * .5 - .055
		var rise:float = (row[8]-row[7])/(row[9]+1)
		var run:float = row[10]
		var top:float = -row[4] + .09
		var end:float = -row[4] + row[9]*run - .09
		if row[0] == "13175a":
			edge(deck,Vector3(-half,-rise,end),Vector3(half,-rise,end))
			edge(deck,Vector3(half,-rise,end),Vector3(half,-rise,top),false)
		elif row[0] == "16619a":
			edge(deck,Vector3(half,-rise,.04),Vector3(half,-rise,end))
			edge(deck,Vector3(half,-rise,end),Vector3(.17,-rise,end),false)
		else:
			for side in [-half, half]:
				# The uphill edge at the tea shed is right against its wall.
				if row[0] == "13175" and side < 0:continue
				var last:Vector3
				for i in range(0,int(row[9])):
					if i != 0 and i != row[9]-1 and i % 3 != 0:continue
					var at := Vector3(side,-rise*(i+1),-row[4]+(i+.5)*run)
					if i > 0:edge(deck,last,at,is_equal_approx(last.y,-rise))
					last = at

func edge(deck:StaticBody3D,a:Vector3,b:Vector3,first:=true):
	for point in [a,b] if first else [b]:
		part(deck,point-Vector3.UP*.02,point+Vector3.UP*.99,.079,timber)
		part(deck,point+Vector3.UP*.99,point+Vector3.UP*1.023,.104,trim)
	for h in [.46,.94]:
		part(deck,a+Vector3.UP*h,b+Vector3.UP*h,.068,timber)

func part(deck:StaticBody3D,a:Vector3,b:Vector3,width:float,paint:Material):
	var mesh := BoxMesh.new()
	mesh.size=Vector3(width,a.distance_to(b),width)
	var piece := MeshInstance3D.new()
	piece.mesh=mesh
	piece.material_override=paint
	piece.transform=Transform3D(Basis(Quaternion(Vector3.UP,(b-a).normalized())),(a+b)*.5)
	deck.add_child(piece)
	deck.get_node("/root/Quality").distance(piece,"scenery",0.,104.)
	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size=mesh.size
	collision.shape=shape
	collision.transform=piece.transform
	deck.add_child(collision)
