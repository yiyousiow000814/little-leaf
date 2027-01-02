extends RefCounted
## Shared map-space driver. Coordinates are east/south in metres. Pose uses
## double precision until the final mesh transform (important offshore).
const DATA = "res://traffic/roads.json"
var roads: Dictionary
var blocked: Dictionary
var claims := {}

func load_map() -> void:
	var map = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	roads = map.roads
	blocked = map.blocked

func lane(id: String, reverse: bool) -> PackedVector2Array:
	var path := PackedVector2Array()
	if roads.has(id):
		for p in roads[id].lanes[int(reverse)]:
			path.append(Vector2(p[0], p[1]))
	return path

func track(id: String, reverse: bool) -> Curve2D:
	var path := Curve2D.new()
	path.bake_interval = 2.
	for point in lane(id,reverse):
		path.add_point(point)
	return path

# Call on entry to a narrow section between passing places. A convoy may
# follow, but an opposing vehicle must wait behind the entrance. Release
# only when the tail has cleared. Each vehicle may own one direction.
func enter(id: String, reverse: bool, car: int) -> bool:
	if not roads.has(id):
		return false
	if not roads[id].shared:
		return true
	if claims.has(id) and claims[id].reverse != reverse:
		return false
	if not claims.has(id):
		claims[id] = {"reverse": reverse, "cars": {}}
	claims[id].cars[car] = true
	return true

func leave(id: String, car: int) -> void:
	if claims.has(id):
		claims[id].cars.erase(car)
		if claims[id].cars.is_empty():
			claims.erase(id)

# Apply to any visible obstacle, yield point or denied lane entry. Distance
# is measured from the bumper; remote cars do not trigger braking.
static func approach(speed: float, cruise: float, distance: float, dt: float) -> float:
	var target := minf(cruise, sqrt(2.0 * 1.8 * maxf(distance - 1.2 - speed * dt, 0.0)))
	return move_toward(speed, target, (1.05 if target > speed else 1.8) * dt)

# Rear axle tracking, usable with both directed polylines and turn connectors.
static func steering(pose: Array, goal: Vector2, wheelbase: float) -> float:
	var delta := goal - Vector2(pose[0],pose[1])
	var lateral := delta.dot(Vector2(-sin(pose[2]),cos(pose[2])))
	return clampf(atan(2.0 * wheelbase * lateral / maxf(delta.length_squared(),.001)), -.73, .73)

static func advance(pose: Array, ds: float, steer: float, wheelbase: float) -> float:
	var curvature := tan(steer) / wheelbase
	var yaw := ds * curvature
	pose[0] += ds * cos(pose[2] + .5 * yaw)
	pose[1] += ds * sin(pose[2] + .5 * yaw)
	pose[2] += yaw
	return curvature
