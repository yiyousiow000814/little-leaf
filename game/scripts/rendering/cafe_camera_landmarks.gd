extends RefCounted
## Authored landmarks inside the bounded 64-by-64 neighborhood camera square.
## The camera envelope grants no land, purchases, or simulation-route changes.
const Extent=preload("res://scripts/world/exterior_world_extent.gd")
const ROAD_LEFT=-12.0
const ROAD_RIGHT=-3.0
const OPPOSITE_LEFT=-15.0
const LOT=Rect2(0,-15.2,19.4,11.4)
const MOUTH=Rect2(-3.0,-7.9,3.0,4.1)
const PEDESTRIAN_LINK=Rect2(0,-16.4,17.6,1.2)
const SHELTER_SCALE=1.45
# Leave a clear bypass in front of the canopy. The badge mounts to its post.
const Footprint=preload("res://scripts/gameplay/cafe_footprint.gd")
const STOP_CENTER=Footprint.DEPTH*.5
const BERTH_SPACING=12.
const SHELTER_CENTER=Vector2(-18.4125,STOP_CENTER)
const SHELTER_ROOF=Rect2(SHELTER_CENTER-Vector2(1,8)*SHELTER_SCALE,Vector2(2,16)*SHELTER_SCALE)
const SHELTER_HEIGHT=162.4 # Blender cambered canopy including standing seams
const STOP_PAD=Rect2(-20.85,STOP_CENTER-15.6,5.24,28.)
const STOP_CURB=-15.61
const STOP_APPROACH=Vector2(STOP_PAD.position.y-10.,STOP_PAD.end.y+18.5)
const STOP_CURVE_STEPS=8
static var stop_rows=build_stop_rows()

static func inspection_bounds(tile:Vector2)->Rect2:
	# Bounded authored landmarks may be inspected with normal pan controls.
	# This affects traversal only; Fit continues to frame the owned cafe.
	var bounds=Rect2(Vector2.ZERO,Vector2.ZERO)
	var first=true
	for ground in [Extent.CAMERA_WORLD_BOUNDS,LOT,MOUTH,PEDESTRIAN_LINK,STOP_PAD,SHELTER_ROOF]:
		for point in [ground.position,Vector2(ground.end.x,ground.position.y),ground.end,Vector2(ground.position.x,ground.end.y)]:
			var projected=Vector2((point.x-point.y)*tile.x,(point.x+point.y)*tile.y)
			bounds=Rect2(projected,Vector2.ZERO) if first else bounds.expand(projected)
			first=false
	# Curved approaches extend beyond STOP_PAD. Traverse their actual cached
	# pavement vertices so both ends remain reachable through normal controls.
	for row in stop_rows:
		for point in row.points:
			var projected=Vector2((point.x-point.y)*tile.x,(point.x+point.y)*tile.y)
			bounds=bounds.expand(projected)
	# Include the shelter/people silhouette and a small inspection edge.
	return bounds.grow_individual(24*tile.x/39.0,(SHELTER_HEIGHT+24)*tile.x/39.0,24*tile.x/39.0,24*tile.x/39.0)

static func stop_blend(z:float)->float:
	var t=1.0
	if z<STOP_PAD.position.y:t=clampf((z-STOP_APPROACH.x)/(STOP_PAD.position.y-STOP_APPROACH.x),0,1)
	elif z>STOP_PAD.end.y:
		# Match the rear overhang clearance built by street/stone.py.
		var u=clampf((z-STOP_PAD.end.y)/(STOP_APPROACH.y-STOP_PAD.end.y),0.,1.)
		return 1.-pow(u,3.2)*(4.2-3.2*u)
	return t*t*(3.0-2.0*t)

static func pavement_edges(z:float)->Vector2:
	var blend=stop_blend(z)
	return Vector2(lerpf(OPPOSITE_LEFT,STOP_PAD.position.x,blend*(1.7-.7*blend)),lerpf(ROAD_LEFT,STOP_CURB,blend))

static func build_stop_rows()->Array[Dictionary]:
	# Cached world polygons retain ordinary tile rows while both edges ease
	# into the stop. No disconnected rectangular apron or sharp bay wedges.
	var rows:Array[Dictionary]=[]
	for z in range(floori(STOP_APPROACH.x),ceili(STOP_APPROACH.y)):
		var start=maxf(z,STOP_APPROACH.x);var finish=minf(z+1,STOP_APPROACH.y)
		var left=[];var right=[]
		for i in range(STOP_CURVE_STEPS+1):
			var depth=lerpf(start,finish,float(i)/STOP_CURVE_STEPS);var edges=pavement_edges(depth)
			left.append(Vector2(edges.x,depth));right.push_front(Vector2(edges.y,depth))
		rows.append({"points":left+right,"color":"eadfc6" if posmod(z,2)==0 else "e7dac0"})
	return rows
