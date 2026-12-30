extends "res://terrain/cape/main.gd"
## Four workshops from the 3.6 m rail plan. No track transforms live here.
const APRONS := {
	"1966": Vector3(.54,.60,1.13),
	"1972": Vector3(.17,-.50,-.47),
	"1975": Vector3(.67,0.,-.34),
}

func _init():
	region = "depots"
	folder = "res://terrain/depots/"

# The two straight sill inserts diverged from the surveyed bend at the
# Oasis door. Page 533 now carries both continuous railheads. The stone
# sill also covers the doorway's flush construction cap.
static func oasis_sill(data:Array):
	if data[Mesh.ARRAY_VERTEX].size()!=4686*3:
		push_error("Recheck 1975 shed threshold")
		return
	for channel in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR]:
		var src=data[channel]
		var dst=src.slice(0,380*3)
		dst.append_array(src.slice(382*3,1216*3))
		dst.append_array(src.slice(1240*3))
		data[channel]=dst

func install(key, models):
	if key=="1975":oasis_sill(models[0][0][1])
	preload("res://terrain/depots/retaining.gd").join(key, models[0])
	super(key, models)
	for gate in doors.gates[key]:
		var row: Array = gate[1]
		# Daytime workshops open the seven rail portals. Personnel doors
		# continue to respond to approach, independently of shift hours.
		gate[4] = row[6] == "lift" and row[4] > 4.
		for leaf in gate[0].get_children():
			var bounds: AABB = leaf.get_aabb()
			var body := StaticBody3D.new()
			body.collision_layer = 8
			body.collision_mask = 0
			var collider := CollisionShape3D.new()
			var shape := BoxShape3D.new()
			shape.size = bounds.size
			collider.shape = shape
			collider.position = bounds.get_center()
			body.add_child(collider)
			leaf.add_child(body)
	if "sky" in get_parent():doors.schedule = get_parent().sky
	if not doors.schedule:doors.daylight = true
