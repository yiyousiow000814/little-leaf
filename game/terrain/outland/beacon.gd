extends MeshInstance3D
## Exterior stand-in for the one off-axis lantern. The room draws the complete
## fitting up close. Do not attach the old shell sphere over the spiral stair.
const PLANS = preload("res://terrain/rooms/junctions.gd").TOWERS
var room_name: String

static func extract(key: String, surfaces: Array, anchor: Array) -> Array:
	if not PLANS.has(key):
		return []
	for i in surfaces.size():
		if surfaces[i][0]!=3:continue
		var arrays: Array=surfaces[i][1]
		var v: PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		if v.size()!=288:continue
		var box:=AABB(v[0],Vector3.ZERO)
		for p in v:box=box.expand(p)
		var center:=box.get_center()
		var depth:float=PLANS[key]
		if Vector2(center.x-anchor[0],center.z-anchor[2]+depth).length()>.006:continue
		# All nine seaward towers face south. Match the local coordinates
		# and 36 cm radius of the lamp on its stand, at floor +1.40 m.
		var offset:=Vector3(-1.19 if depth==3. else -1.22,-.10,-1.10)
		for j in v.size():
			v[j]=center+offset+(v[j]-center)*(.36/.42)
		arrays[Mesh.ARRAY_VERTEX]=v
		surfaces.remove_at(i)
		return arrays
	return []

func setup(key:String, arrays:Array, finish:Material, rooms:Node3D):
	var globe:=ArrayMesh.new()
	globe.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	globe.surface_set_material(0,finish)
	mesh=globe
	name="Beacon_"+key
	room_name="Interior_"+key
	visible=not rooms.rooms.occupants.has(key)
	rooms.child_entered_tree.connect(_arrived)
	rooms.child_exiting_tree.connect(_departed)

func _arrived(node:Node):
	if node.name==room_name:hide()

func _departed(node:Node):
	if node.name==room_name:show()

# The old general-purpose ceiling fitter also placed a brass pendant in
# the lantern room. Strip just its stem, two collars, glass and shade from
# drawing. Keep the original buffers for all solid indices (none of these
# five ornaments is structural) and all living-floor lights.
static func unhang(key:String, rows:PackedFloat32Array, kind:int, lights:Array) -> PackedFloat32Array:
	if kind not in [1,3,4]:return rows
	var depth:float=PLANS[key]
	for spot in lights:
		if absf(spot[0])>.001 or absf(spot[2]+depth)>.001:continue
		var stem:=float(spot[1])
		var delta:Array={1:[.585,.31,.16],3:[.16],4:[.228]}[kind]
		for at in range(0,rows.size()-20*(delta.size()-1),20):
			var match_fixture:=true
			for j in delta.size():
				var i:=at+j*20
				if absf(rows[i+3])>.001 or absf(rows[i+11]+depth)>.001 or absf(rows[i+7]-stem-delta[j])>.001:
					match_fixture=false
					break
			if match_fixture:
				if kind==4:lights.erase(spot)
				return rows.slice(0,at)+rows.slice(at+20*delta.size())
	return rows
