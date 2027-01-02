extends Node3D
## Shared bounds for the village door leaves and their open house shells.
## The scene atlas is in metres at High, including its hysteresis margins.
const HOUSE_DETAIL := 160.
const HOUSE_GRACE := 45.
var quality
var scenery_scale := 1.
var horizon_scale := 1.
var stream_eye := Vector3.INF

func _enter_tree():
	# Looking up the autoload on entry also works in preloaded SceneTree probes.
	quality = get_node("/root/Quality")
	if not quality.changed.is_connected(_quality_changed):
		quality.changed.connect(_quality_changed)
	_refresh_scales()

func _refresh_scales():
	scenery_scale = quality.reach("scenery", 1.)
	horizon_scale = quality.reach("horizon", 1.)

func _quality_changed(keys: Array):
	if not ("scenery" in keys or "horizon" in keys):return
	_refresh_scales()
	if stream_eye.is_finite() and is_inside_tree():
		var camera := get_viewport().get_camera_3d()
		focus(camera.global_position if camera else stream_eye)

# Horizontal radius for distant geometry. Street detail still tests 3D range.
func flight_radius() -> float:
	var metres=get_parent().get("aerial_reach")
	return metres if metres!=null else 0.

func focus(point: Vector3):
	stream_eye = point
	_stream(point)

func _stream(_point: Vector3):
	pass
