extends RefCounted
## Rear wall plane, real inner door centre and half width from twelve.json.
const PORTALS = {
	"17655":Vector3(4.08,1.16,2.85), "17654":Vector3(3.58,1.16,2.30),
	"17653":Vector3(3.58,-1.16,2.20), "17652":Vector3(3.58,1.01,3.30),
	"17651":Vector3(4.08,1.16,3.30), "17657":Vector3(3.08,1.16,3.10),
	"17656":Vector3(4.08,1.16,2.85), "17448":Vector3(4.28,1.16,2.40),
	"17449":Vector3(4.85,-1.16,2.60), "17450":Vector3(5.28,1.16,2.75),
	"17451":Vector3(4.85,-1.16,3.20), "17452":Vector3(4.78,-1.16,3.05)
}

static func in_shop(id: String, height: float, z: float) -> bool:
	return PORTALS.has(id) and height<3.03 and -z<PORTALS[id].x+.145

static func fit(shop: Node3D, id: String):
	var part: MeshInstance3D=shop.get_node(id+"_goods")
	var portal: Vector3=PORTALS[id]
	# The flower shop mock-up puts the false door opposite the surveyed door.
	part.material_override.set_shader_parameter("portal", Vector3(portal.x,portal.y,1. if id=="17450" else 0.))

static func boxes(h: Dictionary) -> Array:
	var result: Array=[]
	var id:=str(int(h["编号"]))
	var portal: Vector3=PORTALS[id]
	var wall:=portal.x
	var left:=portal.y-.475
	var right:=portal.y+.475
	# Supply the walking surface separately from the .res floorboards.
	result.append([0.,-.085,-wall*.5,portal.z*2.,.17,wall])
	if id=="17651":
		# goods2.py shop_plants places the table at (.15, 2.25) with a
		# 1.70 by .75 footprint. The sampled foliage boxes add .20 m
		# to its right side and close the aisle against the next planter.
		result.append([.15,.49,-2.25,1.70,.98,.75])
		for i in 4:result.append([-.45+.4*i,1.31,-2.2,.33,.68,.36])
	for q in h["挡人的盒子"]:
		var x0: float=q[0]-q[3]*.5
		var x1: float=q[0]+q[3]*.5
		var back: float=-q[2]+q[5]*.5
		var front: float=-q[2]-q[5]*.5
		# Replace just the two exaggerated raster edges with measured bounds.
		# This tree pot is at (1.90, 3.20), radius .20. Keep .12 for foliage.
		if id=="17651" and absf(x0-1.5)<.001 and absf(front-2.85)<.001:
			result.append([(1.58+x1)*.5,q[1],q[2],x1-1.58,q[4],q[5]])
			continue
		# The bakery basket at (.75,.62), radius .19, is close enough
		# to the front threshold that three grid cells block the door.
		if id=="17654" and x0>.39 and x1<1.01 and front>.29 and back<.91:
			if front<.31:result.append([.75,.425,-.62,.44,.85,.44])
			continue
		if id=="17651" and x0>-.91 and x1<1.21 and front>1.79 and back<2.71:continue
		if x0>=right or x1<=left or back<wall-.15 or front<wall-.33:
			result.append(q)
			continue
		# Generated solids coalesce adjacent wall and shelf cells. Leave both
		# sides intact, only releasing the measured rear door opening.
		for span in [Vector2(x0,left),Vector2(right,x1)]:
			if span.y-span.x>.001:
				result.append([(span.x+span.y)*.5,q[1],q[2],span.y-span.x,q[4],q[5]])
	return result
