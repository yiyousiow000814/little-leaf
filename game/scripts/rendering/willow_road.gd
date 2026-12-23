extends RefCounted
## Blender orthographic plates. The camera is rolled along the street so
## empty sky takes almost no texture space, even on the long curved bay.
const Footprint = preload("res://scripts/gameplay/cafe_footprint.gd")
const Camera = preload("res://scripts/rendering/cafe_camera_landmarks.gd")
const Canvas = preload("res://scripts/rendering/cafe_canvas_draw.gd")
const Extent = preload("res://scripts/world/exterior_world_extent.gd")
const BAY = preload("res://assets/exterior/willow_road/Willow.png")
const APPROACH = preload("res://assets/exterior/willow_road/Approach.png")
const LANE = preload("res://assets/exterior/willow_road/Lane.png")
const DRIVE = preload("res://assets/exterior/willow_road/Driveway.png")
const LANE_PITCH = 12
const START = -24
const END = 36

static func _plate(a, texture:Texture2D, center:Vector2, size:Vector2, start:Vector2, end:Vector2):
	var points=PackedVector2Array()
	var uv=PackedVector2Array()
	var right=Vector2(2,-1).normalized()
	var down=Vector2(-right.y,right.x)
	# Clip in world space without moving the Blender camera or stretching UVs.
	for p in [start,Vector2(end.x,start.y),end,Vector2(start.x,end.y)]:
		points.append(a.iso(p.x,p.y))
		var d=p-center
		var screen=Vector2((d.x-d.y)*39.,(d.x+d.y)*19.5)
		uv.append(Vector2(.5,.5)+Vector2(screen.dot(right),screen.dot(down))/size)
	var bounds=Rect2(points[0],Vector2.ZERO).expand(points[1]).expand(points[2]).expand(points[3])
	if a.render_bounds_visible(bounds):
		Canvas.draw_polygon(a,points,PackedColorArray([a.col(Color.WHITE)]),uv,texture)

static func draw(a,parking:bool):
	# Identical world vertices on each side of every transverse joint.
	_plate(a,BAY,Vector2(-10.5,-9),Vector2(1952,768),Vector2(-21.,START),Vector2(Footprint.PAVEMENT_END,6))
	_plate(a,APPROACH,Vector2(-10.5,21),Vector2(1952,768),Vector2(-21.,6),Vector2(Footprint.PAVEMENT_END,END))
	for z in range(START-LANE_PITCH,Extent.RENDER_PAVEMENT_Z_MIN-LANE_PITCH,-LANE_PITCH):
		_straight(a,z)
	for z in range(END,Extent.RENDER_PAVEMENT_Z_MAX,LANE_PITCH):
		_straight(a,z)
	if parking:
		# Beyond the rear wall, join the purchased parking path to the sidewalk.
		_plate(a,BAY,Vector2(-10.5,-9),Vector2(1952,768),
			Vector2(Footprint.PAVEMENT_END,Camera.PEDESTRIAN_LINK.position.y),Vector2(Camera.LOT.position.x,Camera.LOT.end.y))
		_plate(a,DRIVE,Vector2(7.8,-10),Vector2(1280,848),Vector2(-3.7,-16.7),Vector2(19.7,-2.85))

static func _straight(a,z:int):
	_plate(a,LANE,Vector2(-7.5,z+6),Vector2(1024,576),Vector2(-15.45,z),Vector2(Footprint.PAVEMENT_END,z+LANE_PITCH))
