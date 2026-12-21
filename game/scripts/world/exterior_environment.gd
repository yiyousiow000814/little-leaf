extends RefCounted
## Render-only neighbourhood. No land, inventory, wallet or save mutations.
const ShelterArt=preload("res://scripts/rendering/bus_stop_shelter_art.gd")
const Visibility=preload("res://scripts/rendering/cafe_render_visibility.gd")
const Extent=preload("res://scripts/world/exterior_world_extent.gd")
const Parking=preload("res://scripts/world/cafe_parking.gd")
const CameraLandmarks=preload("res://scripts/rendering/cafe_camera_landmarks.gd")
const Greenery=preload("res://scripts/rendering/environment_greenery.gd")
static var greenery=Greenery.new()
const Footprint=preload("res://scripts/gameplay/cafe_footprint.gd")
const ROAD_LEFT=-8.76
const ROAD_RIGHT=-3.0
const OPPOSITE_LEFT=-11.76
const LOT=Rect2(0,-8.7,12.0,4.9)
const MOUTH=Rect2(-3.0,-5.7,3.0,1.8)
const PEDESTRIAN_LINK=Rect2(0,Parking.PATH_Z-.6,12.,1.2)
const BUFFER_PLANTING=[Vector2(2.5,-3.35),Vector2(7.8,-3.35),Vector2(11.9,-2.4)]
# Normal projection: a rear-wall point rises128px while each negative-z tile
# separates ground from its silhouette by39px. z=-3.8 leaves20.2px clearance
# before camera scaling. This exposes the entire lot, not just vehicle roofs.
const BAY_CENTERS=[1.3,4.2,7.1,10.0]
const TREES=[
	{"id":"street_oak","ground":Vector2(-13.1,1.5),"scale":.86,"variant":"oak","occlusion":"street"},
	{"id":"east_airy","ground":Vector2(-.0,18.8),"scale":.95,"variant":"airy","occlusion":"local"},
	{"id":"east_oak","ground":Vector2(7.7,14.0),"scale":1.0,"variant":"oak","occlusion":"local"},
	{"id":"parking_columnar","ground":Vector2(16.0,-6.4),"scale":.90,"variant":"columnar","occlusion":"local"},
	{"id":"east_airy_far","ground":Vector2(20.3,13.8),"scale":.85,"variant":"airy","occlusion":"local"},
	{"id":"east_sapling","ground":Vector2(22.1,14.0),"scale":.62,"variant":"sapling","occlusion":"local"},
]
const SHELTER_ROOF=CameraLandmarks.SHELTER_ROOF
const SHELTER_HEIGHT=CameraLandmarks.SHELTER_HEIGHT
const STOP_PAD=CameraLandmarks.STOP_PAD
const STOP_CURB=CameraLandmarks.STOP_CURB
const STOP_APPROACH=CameraLandmarks.STOP_APPROACH
const STOP_CURVE_STEPS=8
const KERB_WIDTH=.10
const KERB_DROP=3.5
const KERB_RAMP=.30
const BOARDING_GAP=Vector2(9.65,10.7)
static var stop_rows=build_stop_rows()
static var stop_paving=build_stop_paving()
static var stop_grid=build_stop_grid()
static var stop_edges=build_stop_edges()
static var stop_kerb=build_stop_kerb()
const SHELTER_BOARDING=Rect2(-11.55,STOP_PAD.position.y,1.,STOP_PAD.size.y)
const BUS_POSITION=Vector2(-9.55,8.1)
const BUS_DOOR=Vector2(-10.345,10.1)
const STOP_BENCH=Rect2(-13.6375,5.7625,.6875,4.)
const STOP_POSTS=[Vector2(-13.95,5.075),Vector2(-13.95,10.575),Vector2(-12.075,5.075),Vector2(-12.075,10.575)]
const STOP_SIGN=Vector2(-10.7,11.7)
# Low planting clusters stay on grass and share the existing pocket painter.
const GARDEN_POCKETS=[
	[Vector2(.83,9.78),1,.82],[Vector2(1.46,10.05),3,1.05],[Vector2(.57,10.34),0,.58],
	[Vector2(12.60,.46),1,.79],[Vector2(12.83,.91),3,.87],[Vector2(13.31,.62),2,.60],
	[Vector2(7.25,13.74),1,.70],[Vector2(7.86,14.36),3,.86],
	[Vector2(14.13,11.35),0,.62],[Vector2(14.81,11.79),2,.65],
]
const POCKETS=[Vector2(-14.9,4),Vector2(-12,-5),Vector2(.7,17),Vector2(8.9,14.2),Vector2(16,-5.2),Vector2(21.4,15.3),Vector2(15.8,19.7)]

static func inspection_bounds(tile:Vector2)->Rect2:
	return CameraLandmarks.inspection_bounds(tile)

static func parking_hooks()->Dictionary:
	# Fixed exterior upgrade metadata; ownership and all real admissions live
	# in the model. These anchors never become owned cafe floor tiles.
	var bays:Array[Vector2]=[]
	for x in BAY_CENTERS:bays.append(Vector2(x,-7.15))
	return {"id":"rear_roadside_parking","bounds":LOT,"mouth_bounds":MOUTH,"entrance":MOUTH.get_center(),"road_join":Vector2(ROAD_RIGHT,MOUTH.get_center().y),"aisle_join":Vector2(LOT.position.x,MOUTH.get_center().y),"pedestrian_link_bounds":PEDESTRIAN_LINK,"pedestrian_exit":Vector2(0,Parking.PATH_Z),"bay_centers":bays,"purchase_enabled":true,"customer_parking_enabled":true,"price":Parking.PRICE,"parcel_policy":"fixed_exterior_upgrade"}

static func quad(a,x0:float,z0:float,x1:float,z1:float,color):
	var points=[a.iso(x0,z0),a.iso(x1,z0),a.iso(x1,z1),a.iso(x0,z1)]
	if not screen_visible(a,Visibility.points_bounds(points)):return
	a.poly(points,color)
static func screen_visible(a,bounds:Rect2)->bool:
	return a.render_bounds_visible(bounds) if a.has_method("render_bounds_visible") else Visibility.visible(bounds,a.get_viewport_rect(),6.0)
static func world_bounds(a,footprint:Rect2,height:float)->Rect2:
	var points=[]
	for x in [footprint.position.x,footprint.end.x]:
		for z in [footprint.position.y,footprint.end.y]:
			points.append(a.iso(x,z));points.append(a.iso(x,z,height))
	return Visibility.points_bounds(points).grow(12*a.ui_scale*a.zoom)


static func stop_blend(z:float)->float:
	var t=1.0
	if z<STOP_PAD.position.y:t=clampf((z-STOP_APPROACH.x)/(STOP_PAD.position.y-STOP_APPROACH.x),0,1)
	elif z>STOP_PAD.end.y:t=clampf((STOP_APPROACH.y-z)/(STOP_APPROACH.y-STOP_PAD.end.y),0,1)
	return t*t*(3.0-2.0*t)

static func pavement_edges(z:float)->Vector2:
	var blend=stop_blend(z)
	return Vector2(lerpf(OPPOSITE_LEFT,STOP_PAD.position.x,blend),lerpf(ROAD_LEFT,STOP_CURB,blend))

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
		rows.append({"points":left+right,"color":"dfe0c8" if posmod(z,2)==0 else "d7dcc2"})
	return rows

static func build_stop_paving()->Array[Dictionary]:
	# Square world cells keep the original grid phase/orientation. The same
	# curved outline clips edge cells; it never drags a whole tile sideways.
	var tiles:Array[Dictionary]=[]
	for row in stop_rows:
		var z=floori(row.points[0].y)
		for column in range(floori(STOP_PAD.position.x-OPPOSITE_LEFT),ceili(ROAD_LEFT-OPPOSITE_LEFT)):
			var bounds=Rect2(Vector2(OPPOSITE_LEFT+column,z),Vector2.ONE)
			var square=PackedVector2Array([bounds.position,Vector2(bounds.end.x,bounds.position.y),bounds.end,Vector2(bounds.position.x,bounds.end.y)])
			for polygon in Geometry2D.intersect_polygons(square,PackedVector2Array(row.points)):
				var full=polygon.size()==4
				for corner in square:
					var found=false
					for point in polygon:found=found or point.is_equal_approx(corner)
					full=full and found
				tiles.append({"points":Array(polygon),"color":row.color,"bounds":bounds,"full":full})
	return tiles

static func build_stop_grid()->Array:
	# Only straight fixed-x seams. Integer-z cross seams are drawn by the
	# existing sidewalk row loop. Shared tile edges are cached just once.
	var seams=[];var seen={}
	for tile in stop_paving:
		for i in range(tile.points.size()):
			var p:Vector2=tile.points[i];var q:Vector2=tile.points[(i+1)%tile.points.size()]
			if absf(p.x-q.x)>.00001 or p.distance_to(q)<.00001:continue
			if absf((p.x-OPPOSITE_LEFT)-roundf(p.x-OPPOSITE_LEFT))>.00001:continue
			var low=minf(p.y,q.y);var high=maxf(p.y,q.y)
			var key="%d/%d/%d"%[roundi(p.x*100000),roundi(low*100000),roundi(high*100000)]
			if seen.has(key):continue
			seen[key]=true;seams.append([Vector2(p.x,low),Vector2(p.x,high)])
	return seams

static func build_stop_edges()->Array[Vector2]:
	var points:Array[Vector2]=[]
	var cuts=[STOP_APPROACH.x,STOP_PAD.position.y,STOP_PAD.end.y,STOP_APPROACH.y]
	for segment in range(3):
		var count=ceili((cuts[segment+1]-cuts[segment])*STOP_CURVE_STEPS)
		for i in range(count):
			var z=lerpf(cuts[segment],cuts[segment+1],float(i)/count)
			points.append(Vector2(pavement_edges(z).y,z))
	points.append(Vector2(ROAD_LEFT,STOP_APPROACH.y))
	return points

static func kerb_drop(z:float)->float:
	# Short dropped-kerb shoulders terminate at a genuinely flush bus door.
	if z>=BOARDING_GAP.x and z<=BOARDING_GAP.y:return 0.0
	var distance=BOARDING_GAP.x-z if z<BOARDING_GAP.x else z-BOARDING_GAP.y
	return KERB_DROP*clampf(distance/KERB_RAMP,0.0,1.0)

static func build_stop_kerb()->Array[Dictionary]:
	var strips:Array[Dictionary]=[]
	# Retain the same boundary right along the straight approaches. Exact
	# ramp and opening endpoints prevent a small sliver across the doorway.
	var cuts=[float(Extent.RENDER_PAVEMENT_Z_MIN),STOP_APPROACH.x,STOP_PAD.position.y,BOARDING_GAP.x-KERB_RAMP,BOARDING_GAP.x,BOARDING_GAP.y,BOARDING_GAP.y+KERB_RAMP,STOP_PAD.end.y,STOP_APPROACH.y,float(Extent.RENDER_PAVEMENT_Z_MAX)]
	for segment in range(cuts.size()-1):
		var start:float=cuts[segment];var finish:float=cuts[segment+1]
		if start>=BOARDING_GAP.x and finish<=BOARDING_GAP.y:continue
		var curved=(start>=STOP_APPROACH.x and finish<=STOP_PAD.position.y) or (start>=STOP_PAD.end.y and finish<=STOP_APPROACH.y)
		var count=maxi(1,ceili((finish-start)*STOP_CURVE_STEPS)) if curved else 1
		for i in range(count):
			var z0=lerpf(start,finish,float(i)/count);var z1=lerpf(start,finish,float(i+1)/count)
			var p=Vector2(pavement_edges(z0).y,z0);var q=Vector2(pavement_edges(z1).y,z1)
			strips.append({"outer":[p,q],"inner":[p-Vector2(KERB_WIDTH,0),q-Vector2(KERB_WIDTH,0)],"drop":Vector2(kerb_drop(z0),kerb_drop(z1))})
	return strips

static func kerb_planes(a)->Array[Dictionary]:
	var planes:Array[Dictionary]=[]
	for span in [Vector2(Extent.RENDER_PAVEMENT_Z_MIN,BOARDING_GAP.x),Vector2(BOARDING_GAP.y,Extent.RENDER_PAVEMENT_Z_MAX)]:
		var outer=[];var inner=[];var lower=[]
		for strip in stop_kerb:
			if strip.outer[0].y<span.x or strip.outer[1].y>span.y:continue
			for i in range(2):
				var p:Vector2=strip.outer[i];var q:Vector2=strip.inner[i]
				var top=a.iso(p.x,p.y)
				if not outer.is_empty() and outer.back()==top:continue
				outer.append(top);inner.push_front(a.iso(q.x,q.y))
				# Do not duplicate flush endpoints in the tapered face polygon.
				if strip.drop[i]>0:lower.push_front(a.iso(p.x,p.y,-strip.drop[i]))
		planes.append({"top":outer+inner,"face":outer+lower})
	return planes

static func draw_kerb(a):
	# Four continuous filled polygons avoid the AA cross-lines that separate
	# tiny outlined quads would leave along a curved kerb.
	for plane in kerb_planes(a):
		if screen_visible(a,Visibility.points_bounds(plane.face)):a.poly(plane.face,"a4b09b")
		if screen_visible(a,Visibility.points_bounds(plane.top)):a.poly(plane.top,"d0d4be")

static func projected(a,points:Array)->Array:
	var result=[]
	for point in points:result.append(a.iso(point.x,point.y))
	return result

static func visible_pavement_rows(a)->Vector2i:
	# Coverage is finite but wider overview must not loop over offscreen rows.
	# Use the artist's projection so native retained and immediate paths agree.
	var origin=a.iso(0,0)
	var inverse=Transform2D(a.iso(1,0)-origin,a.iso(0,1)-origin,origin).affine_inverse()
	var view:Rect2=a.get_viewport_rect().grow(8.0)
	var minimum=INF;var maximum=-INF
	for point in [view.position,Vector2(view.end.x,view.position.y),view.end,Vector2(view.position.x,view.end.y)]:
		var depth=(inverse*point).y;minimum=minf(minimum,depth);maximum=maxf(maximum,depth)
	return Vector2i(maxi(Extent.RENDER_PAVEMENT_Z_MIN,floori(minimum)-1),mini(Extent.RENDER_PAVEMENT_Z_MAX,ceili(maximum)+1))

static func draw_ground(a,parking_owned:bool=false):
	var visible_rows=visible_pavement_rows(a)
	quad(a,ROAD_LEFT,Extent.RENDER_STREET_Z_MIN,ROAD_RIGHT,Extent.RENDER_STREET_Z_MAX,"8b9b90")
	for z in range(visible_rows.x,visible_rows.y):
		# Never put pale pavement under the asphalt joint. Inside the bay
		# the clipped tiles below are the only pavement.
		var start=z if z<STOP_APPROACH.x else maxf(z,STOP_APPROACH.y)
		var end=minf(z+1,STOP_APPROACH.x) if z<STOP_APPROACH.x else z+1
		if start<end:quad(a,OPPOSITE_LEFT,start,ROAD_LEFT,end,"dfe0c8" if posmod(z,2)==0 else "d7dcc2")
		# Extend only the newly visible cafe-side background. Keep the original
		# retained pavement mesh/stroke rebuild workload unchanged.
		if z<Extent.PAVEMENT_Z_MIN or z>=Extent.PAVEMENT_Z_MAX:
			var bounds=world_bounds(a,Rect2(ROAD_RIGHT,z,3.0,1.0),0.0)
			if screen_visible(a,bounds):
				quad(a,ROAD_RIGHT,z,ROAD_RIGHT+3.0,z+1,"dfe0c8" if posmod(z,2)==0 else "d7dcc2")
				a.line(a.iso(ROAD_RIGHT,z),a.iso(ROAD_RIGHT+3.0,z),"c7cbae",.7)
				for column in range(1,3):a.line(a.iso(ROAD_RIGHT+column,z),a.iso(ROAD_RIGHT+column,z+1),"c7cbae",.7)
	# One underlay extends into the through road and under the curved tiles.
	quad(a,STOP_CURB-.05,STOP_APPROACH.x,ROAD_LEFT+.25,STOP_APPROACH.y,"8b9b90")
	for row in stop_paving:
		var points=projected(a,row.points)
		var bounds=Visibility.points_bounds(points)
		if screen_visible(a,bounds):a.poly(points,row.color)
	var mark_start=Extent.RENDER_MARK_Z_MIN+maxi(0,floori(float(visible_rows.x-Extent.RENDER_MARK_Z_MIN)/3.0))*3
	for z in range(mark_start,mini(Extent.RENDER_MARK_Z_MAX,visible_rows.y+1),3):
		var start=a.iso(-6.01,z);var finish=a.iso(-6.01,z+.85)
		if Rect2(start,Vector2.ZERO).expand(finish).grow(3).intersects(a.get_viewport_rect()):a.line(start,finish,"c6ceb7",2*a.ui_scale)
	if parking_owned:
		# Flush vehicle crossing across the existing public sidewalk; no access road.
		quad(a,LOT.position.x,LOT.position.y,LOT.end.x,LOT.end.y,"919f92")
		for x in [0.0,2.9,5.8,8.7,11.6]:a.line(a.iso(x,-8.45),a.iso(x,-5.75),"dce0ca",1.3*a.ui_scale)
		a.line(a.iso(0,-8.45),a.iso(11.6,-8.45),"dce0ca",1.3*a.ui_scale)
		# A paved walk behind the bays connects directly to the sidewalk.
		# Only the public zebra crossing intersects moving traffic.
		quad(a,PEDESTRIAN_LINK.position.x,PEDESTRIAN_LINK.position.y,PEDESTRIAN_LINK.end.x,PEDESTRIAN_LINK.end.y,"dfe0c8")
		for x in range(1,int(PEDESTRIAN_LINK.size.x)):
			a.line(a.iso(x,PEDESTRIAN_LINK.position.y),a.iso(x,LOT.position.y),"c7cbae",.7)
		a.line(a.iso(0,LOT.position.y),a.iso(PEDESTRIAN_LINK.end.x,LOT.position.y),"c5cbb3",.9)
	for z in range(visible_rows.x,visible_rows.y):
		var edges=pavement_edges(z)
		var p=a.iso(edges.x,z);var q=a.iso(edges.y,z)
		if Rect2(p,Vector2.ZERO).expand(q).grow(2).intersects(a.get_viewport_rect()):a.line(p,q,"c5cbb3",.7)
	for seam in stop_grid:a.line(a.iso(seam[0].x,seam[0].y),a.iso(seam[1].x,seam[1].y),"c5cbb3",.7)
	# The ordinary field keeps the same fixed square grid on both approaches.
	for x in [OPPOSITE_LEFT+1,OPPOSITE_LEFT+2]:
		for span in [Vector2(Extent.RENDER_PAVEMENT_Z_MIN,STOP_APPROACH.x),Vector2(STOP_APPROACH.y,Extent.RENDER_PAVEMENT_Z_MAX)]:
			a.line(a.iso(x,span.x),a.iso(x,span.y),"c5cbb3",.7)
	# Paving remains at its existing level. A narrow cap occupies only the
	# pavement edge; its road-facing riser drops below that plane, so there is
	# no floating raised strip or change to the authored sidewalk silhouette.
	draw_kerb(a)

static func draw_crossing(a,parking_owned:bool=false):
	# Shared cached and direct ground pass. The continuous stone sill is
	# also the level threshold wherever a player cuts an opening.
	for base in [Footprint.WEST_BASE,Footprint.REAR_BASE]:
		quad(a,base.position.x,base.position.y,base.end.x,base.end.y,"cabb99")
	if not parking_owned:return
	quad(a,MOUTH.position.x,MOUTH.position.y,MOUTH.end.x,MOUTH.end.y,"919f92")
	# A clear continuous pedestrian strip passes over the flush driveway.
	for z in [-5.49,-5.13,-4.77,-4.41,-4.05]:quad(a,-2.85,z,-.15,z+.12,"d3d9c1")

static func draw_props(a,under_roof:Callable=Callable(),front_people:Callable=Callable()):
	# All low ground plants precede elevated structures. Never paint a ground
	# pocket over the roof just because its projected anchor overlaps the canopy.
	for i in range(POCKETS.size()):draw_pocket(a,POCKETS[i],i%3)
	for plant in GARDEN_POCKETS:greenery.draw_pocket(a,plant[0],plant[1],plant[2])
	for i in range(BUFFER_PLANTING.size()):draw_pocket(a,BUFFER_PLANTING[i],i)
	draw_shelter(a,under_roof)
	if front_people.is_valid():front_people.call()

static func draw_shelter(a,under_roof:Callable=Callable()):
	if not screen_visible(a,world_bounds(a,STOP_PAD.grow(.5),SHELTER_HEIGHT+10.)):
		# People keep their own visibility and the same depth-order callback.
		if under_roof.is_valid():under_roof.call()
		return
	# Keep the original back/people/front painter order. Static shelter art
	# uses the same native object retention as the bus and parked vehicles.
	if not a.has_method("retain_native_world_object") or not a.retain_native_world_object(_draw_shelter_back.bind(a),Vector2.ZERO,["shelter-back",ShelterArt.BACK_ID,ShelterArt.SAMPLING_ID]):
		_draw_shelter_back(a)
	if under_roof.is_valid():under_roof.call()
	if not a.has_method("retain_native_world_object") or not a.retain_native_world_object(_draw_shelter_front.bind(a),Vector2.ZERO,["shelter-front",ShelterArt.FRONT_ID]):
		_draw_shelter_front(a)

static func _draw_shelter_back(a):
	if ShelterArt.draw(a,false):return
	var scale=a.ui_scale*a.zoom
	# Ground was drawn with the continuous public sidewalk. Back structure,
	# waiting people, front posts and roof have separate occlusion passes.
	for z in [STOP_POSTS[0].y,STOP_POSTS[1].y]:
		a.ellipse(a.iso(STOP_POSTS[0].x,z),Vector2(4,2)*scale,"a8b59b")
		a.line(a.iso(STOP_POSTS[0].x,z),a.iso(STOP_POSTS[0].x,z,SHELTER_HEIGHT),"789270",3*scale)
	# Quiet back and end glazing remain connected to the posts and roof beam.
	a.poly([a.iso(STOP_POSTS[0].x,STOP_POSTS[0].y,5),a.iso(STOP_POSTS[1].x,STOP_POSTS[1].y,5),a.iso(STOP_POSTS[1].x,STOP_POSTS[1].y,SHELTER_HEIGHT-5),a.iso(STOP_POSTS[0].x,STOP_POSTS[0].y,SHELTER_HEIGHT-5)],Color(.62,.72,.68,.26))
	a.poly([a.iso(STOP_POSTS[0].x,STOP_POSTS[0].y,5),a.iso(STOP_POSTS[2].x,STOP_POSTS[2].y,5),a.iso(STOP_POSTS[2].x,STOP_POSTS[2].y,SHELTER_HEIGHT-5),a.iso(STOP_POSTS[0].x,STOP_POSTS[0].y,SHELTER_HEIGHT-5)],Color(.69,.77,.71,.22))
	a.line(a.iso(STOP_POSTS[0].x,6.05,62),a.iso(STOP_POSTS[0].x,7.05,69),Color(.90,.93,.81,.65),1.5*scale)
	# A wood seat has an actual seat plane, backrest and two grounded leg pairs.
	var b=STOP_BENCH
	for z in [b.position.y+.25,b.end.y-.3]:
		for x in [b.position.x+.05,b.end.x-.1]:a.line(a.iso(x,z),a.iso(x,z,22),"8f8c6c",2.3*scale)
	quad_height(a,b.position.x,b.position.y,b.end.x,b.end.y,22,"b3a079")
	a.poly([a.iso(b.position.x,b.position.y,24),a.iso(b.position.x,b.end.y,24),a.iso(b.position.x,b.end.y,42),a.iso(b.position.x,b.position.y,42)],"b8a581")
	a.line(a.iso(b.end.x,b.position.y,22),a.iso(b.end.x,b.end.y,22),"948968",2*scale)

static func _draw_shelter_front(a):
	if ShelterArt.draw(a,true):return
	var scale=a.ui_scale*a.zoom
	for z in [STOP_POSTS[0].y,STOP_POSTS[1].y]:
		a.ellipse(a.iso(STOP_POSTS[2].x,z),Vector2(4,2)*scale,"a8b59b")
		a.line(a.iso(STOP_POSTS[2].x,z),a.iso(STOP_POSTS[2].x,z,SHELTER_HEIGHT),"789270",3*scale)
	# Thin fascia connects the full roof edge to all four support tops.
	var r=SHELTER_ROOF
	a.poly([a.iso(r.position.x,r.position.y,SHELTER_HEIGHT-5),a.iso(r.end.x,r.position.y,SHELTER_HEIGHT-5),a.iso(r.end.x,r.position.y,SHELTER_HEIGHT),a.iso(r.position.x,r.position.y,SHELTER_HEIGHT)],"d2c6a7")
	a.poly([a.iso(r.end.x,r.position.y,SHELTER_HEIGHT-5),a.iso(r.end.x,r.end.y,SHELTER_HEIGHT-5),a.iso(r.end.x,r.end.y,SHELTER_HEIGHT),a.iso(r.end.x,r.position.y,SHELTER_HEIGHT)],"c7bb9e")
	a.rounded_poly([a.iso(r.position.x,r.position.y,SHELTER_HEIGHT),a.iso(r.end.x,r.position.y,SHELTER_HEIGHT),a.iso(r.end.x,r.end.y,SHELTER_HEIGHT),a.iso(r.position.x,r.end.y,SHELTER_HEIGHT)],3*scale,"ede2c6")
	# Separate readable stop sign sits beyond the open boarding corridor.
	var sign=a.iso(STOP_SIGN.x,STOP_SIGN.y)
	a.line(sign,a.iso(STOP_SIGN.x,STOP_SIGN.y,58),"7a8c72",2.2*scale)
	var top=a.iso(STOP_SIGN.x,STOP_SIGN.y,66)
	preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_rect(a,Rect2(top-Vector2(9,0)*scale,Vector2(18,16)*scale),Color("879fa4"))
	preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_rect(a,Rect2(top+Vector2(-5,4)*scale,Vector2(10,6)*scale),Color("e5e3cb"))
	for x in [-3,3]:a.ellipse(top+Vector2(x,11)*scale,Vector2(1.1,1.1)*scale,"e5e3cb")

static func quad_height(a,x0:float,z0:float,x1:float,z1:float,h:float,color):
	a.poly([a.iso(x0,z0,h),a.iso(x1,z0,h),a.iso(x1,z1,h),a.iso(x0,z1,h)],color)

# The existing passenger-car illustration is shared with ambient road traffic.
# Parking routes turn between the road, transverse aisle and longitudinal bays;
# transform world anchors, not the finished isometric image, so height stays up.
class CarProjection extends RefCounted:
	var source
	var position:Vector2
	var transverse=Vector2.RIGHT
	var longitudinal=Vector2.DOWN
	var direction=1
	var ui_scale:float
	var zoom:float
	func _init(artist,at:Vector2,heading:Vector2):
		source=artist;position=at;ui_scale=artist.ui_scale;zoom=artist.zoom
		# Keep the visible side windows and wheels on the camera-facing side.
		var axis=heading.normalized() if not heading.is_zero_approx() else Vector2.DOWN
		direction=-1 if axis.x+axis.y<0 else 1
		longitudinal=axis*direction
		transverse=longitudinal.orthogonal()
		if transverse.x+transverse.y<0:transverse=-transverse
	func iso(x:float,z:float,h:float=0.0)->Vector2:
		var point=position+transverse*x+longitudinal*z
		return source.iso(point.x,point.y,h)
	func render_bounds_visible(bounds:Rect2)->bool:
		return not source.has_method("render_bounds_visible") or source.render_bounds_visible(bounds)
	func line(start:Vector2,end:Vector2,color,width:float):source.line(start,end,color,width)
	func poly(points:Array,color):source.poly(points,color)
	func rounded_poly(points:Array,radius:float,color):source.rounded_poly(points,radius,color)
	func ellipse(point:Vector2,size:Vector2,color):source.ellipse(point,size,color)

# Round the two corners in presentation space only. The saved route, cardinal
# headings, bay ownership and time of arrival remain authoritative.
static func _round_turn(entry:Dictionary,visit:Dictionary):
	var route:Array=visit.get("car_route",[])
	var index=int(visit.get("car_index",-1))
	if route.size()!=3 or index<0 or index>2:return
	var leaving=visit.phase=="car_departing"
	var start=Parking.bay_point(visit.bay) if leaving else Parking.CAR_START
	# Reverse out of the bay without flipping the chassis when the diner returns.
	if leaving and index==0:entry.heading=Vector2.UP
	const RADIUS=1.45
	for corner in 2:
		if index!=corner and index!=corner+1:continue
		var pivot:Vector2=route[corner]
		var distance=entry.position.distance_to(pivot)
		if distance>=RADIUS:continue
		var incoming=(start if corner==0 else route[corner-1]).direction_to(pivot)
		var outgoing=pivot.direction_to(route[corner+1])
		var t=.5+.5*distance/RADIUS*(-1 if index==corner else 1)
		entry.position=pivot+RADIUS*(outgoing*t*t-incoming*(1.-t)*(1.-t))
		if leaving and corner==0:incoming=-incoming
		entry.heading=incoming.slerp(outgoing,smoothstep(0.,1.,t))
		return

static func parking_cars(visits:Array)->Array[Dictionary]:
	# No decorative stand-ins: one visible vehicle follows each live visit from
	# arrival until the authoritative return drive releases the bay.
	var entries:Array[Dictionary]=[]
	for visit in visits:
		if str(visit.get("phase","")) not in Parking.PHASES:continue
		var position=visit.get("car_position")
		var heading=visit.get("car_heading",Vector2.DOWN)
		if not position is Vector2 or not heading is Vector2:continue
		if not position.is_finite() or not heading.is_finite():continue
		var id=int(visit.id)
		entries.append({"parking_car":true,"id":id,"position":position,"heading":heading,"color":"a2b3b3" if posmod(id,3)==0 else "ddcdb0"})
		if visit.phase in ["car_arriving","car_departing"]:_round_turn(entries.back(),visit)
	return entries

static func draw_oriented_car(a,p:Vector2,heading:Vector2,color):
	if a.has_method("retain_native_car") and a.retain_native_car(p,heading,color,true):return
	var projection=CarProjection.new(a,p,heading)
	# draw_car's conservative bounds pass through the same world transform;
	# horizontal cars cannot disappear because of a vertical-only culling box.
	draw_car(projection,Vector2.ZERO,projection.direction,color)

static func draw_car(a,p:Vector2,direction:int,color):
	if a.has_method("retain_native_car") and a.retain_native_car(p,Vector2(0,direction),color,false):return
	if not screen_visible(a,world_bounds(a,Rect2(p-Vector2(.75,1.25),Vector2(1.5,2.5)),42)):return
	var half=.60;var length=1.1
	quad(a,p.x-half,p.y-length,p.x+half,p.y+length,Color(.35,.42,.33,.14))
	for z in [-length*.67,length*.67]:
		a.ellipse(a.iso(p.x-half,p.y+z,5),Vector2(4.6,5.8)*a.ui_scale*a.zoom,"657569")
	var corners=[Vector2(p.x-half,p.y-length),Vector2(p.x+half,p.y-length),Vector2(p.x+half,p.y+length),Vector2(p.x-half,p.y+length)]
	var body=Color(color)
	for side in 4:
		var u:Vector2=corners[side];var v:Vector2=corners[(side+1)%4]
		var tone=body.darkened(.12 if side%2==1 else .06)
		a.poly([a.iso(u.x,u.y,5),a.iso(v.x,v.y,5),a.iso(v.x,v.y,22),a.iso(u.x,u.y,22)],tone)
	a.rounded_poly([a.iso(p.x-half,p.y-length,22),a.iso(p.x+half,p.y-length,22),a.iso(p.x+half,p.y+length,22),a.iso(p.x-half,p.y+length,22)],5*a.ui_scale*a.zoom,color)
	# Small inset cabin, sloping windscreens and soft roof use 2D ink shapes.
	var cabin=length*.58
	a.poly([a.iso(p.x-half*.85,p.y-cabin,22),a.iso(p.x+half*.85,p.y-cabin,22),a.iso(p.x+half*.72,p.y-cabin*.65,34),a.iso(p.x-half*.72,p.y-cabin*.65,34)],"9aafb0")
	a.poly([a.iso(p.x+half*.85,p.y-cabin,22),a.iso(p.x+half*.85,p.y+cabin,22),a.iso(p.x+half*.72,p.y+cabin*.65,34),a.iso(p.x+half*.72,p.y-cabin*.65,34)],"9aafb0")
	a.poly([a.iso(p.x-half*.85,p.y+cabin,22),a.iso(p.x+half*.85,p.y+cabin,22),a.iso(p.x+half*.72,p.y+cabin*.65,34),a.iso(p.x-half*.72,p.y+cabin*.65,34)],"a6b8b6")
	a.rounded_poly([a.iso(p.x-half*.72,p.y-cabin*.65,34),a.iso(p.x+half*.72,p.y-cabin*.65,34),a.iso(p.x+half*.72,p.y+cabin*.65,34),a.iso(p.x-half*.72,p.y+cabin*.65,34)],3*a.ui_scale*a.zoom,color)
	for z in [-length*.67,length*.67]:
		a.ellipse(a.iso(p.x+half,p.y+z,5),Vector2(4.6,5.8)*a.ui_scale*a.zoom,"657569")
	var scale=a.ui_scale*a.zoom
	for z in [-length*.67,length*.67]:
		a.ellipse(a.iso(p.x+half,p.y+z,5),Vector2(1.95,2.55)*scale,"b6bca7")
	# A narrow body-coloured mullion defines the two side windows.
	a.poly([a.iso(p.x+half*.85,p.y-.031,22),a.iso(p.x+half*.85,p.y+.031,22),a.iso(p.x+half*.72,p.y+.022,34),a.iso(p.x+half*.72,p.y-.022,34)],body.darkened(.16))
	var front=p.y+length*direction
	var rear=p.y-length*direction
	for x in [-half*.6,half*.6]:
		a.ellipse(a.iso(p.x+x,front,14),Vector2(2.5,2)*scale,"eee4c8")
		a.ellipse(a.iso(p.x+x,rear,14),Vector2(2,1.7)*scale,"b27864")
static func bus_point(a,p:Vector2,x:float,z:float,h:float)->Vector2:
	# Leave wheels at street level. Give the cabin headroom for the live cast.
	return a.iso(p.x+x,p.y+z,h+maxf(h-13.,0.)*.625)

static func bus_face(a,p:Vector2,x:float,z0:float,z1:float,h0:float,h1:float,color,radius:float=2.0):
	a.rounded_poly([bus_point(a,p,x,z0,h0),bus_point(a,p,x,z1,h0),bus_point(a,p,x,z1,h1),bus_point(a,p,x,z0,h1)],radius*a.ui_scale*a.zoom,color)

static func draw_bus(a,p:Vector2,heading:Vector2=Vector2.UP,braking:bool=false,indicator:int=0):
	# Test the world-space bounds before entering the local retained painter.
	# That painter deliberately disables culling while recording a full object.
	var bounds=Vector2(1,2.85) if heading==Vector2.UP else Vector2(2.1,2.85)
	if not screen_visible(a,world_bounds(a,Rect2(p-bounds,bounds*2),84)):return
	if a.has_method("retain_native_world_object") and a.retain_native_world_object(draw_bus.bind(a,Vector2.ZERO,heading,braking,indicator),p,["bus",heading,braking,indicator]):return
	if heading!=Vector2.UP:
		a=CarProjection.new(a,p,heading)
		p=Vector2.ZERO
	# A dedicated original 2D illustration, not an elongated passenger car.
	var scale=a.ui_scale*a.zoom;var half=.77;var length=2.60
	quad(a,p.x-.85,p.y-2.7,p.x+.85,p.y+2.7,Color(.35,.42,.33,.16))
	for z in [-1.72,1.66]:
		a.ellipse(bus_point(a,p,-half,z,8),Vector2(6.8,9.0)*scale,"627064")
	# The curb-side door is drawn behind the visible body, never on the
	# through-road side. Boarding people pass behind the bus at this same edge.
	bus_face(a,p,-half,-length,length,8,53,"d7d2b4",4)
	bus_face(a,p,-half-.025,1.65,2.37,14,47,"6f857b",2)
	for z in [1.72,2.05]:bus_face(a,p,-half-.03,z,z+.25,18,45,"bbc8b8",1)
	# Cream body, sage lower skirt, rounded rear and shallow cream roof.
	bus_face(a,p,half,-length,length,8,53,"e1d9bb",4)
	bus_face(a,p,half,-length,length,7.8,26,"8ca17d",3)
	var rear=[bus_point(a,p,-half,length,8),bus_point(a,p,half,length,8),bus_point(a,p,half,length,54),bus_point(a,p,-half,length,54)]
	a.rounded_poly(rear,5*scale,"e9dfbd")
	a.rounded_poly([bus_point(a,p,-half,length,8),bus_point(a,p,half,length,8),bus_point(a,p,half,length,26),bus_point(a,p,-half,length,26)],3*scale,"90a47d")
	a.rounded_poly([bus_point(a,p,-half,-length,53),bus_point(a,p,half,-length,53),bus_point(a,p,half,length,53),bus_point(a,p,-half,length,53)],6*scale,"eee4c8")
	# Five distinct passenger windows, with quiet reflection and cream mullions.
	for z in [-2.27,-1.31,-.35,.61,1.57]:
		bus_face(a,p,half+.012,z,z+.77,30,47,"748d88",2)
		bus_face(a,p,half+.018,z+.07,z+.70,33,45,"b1c0b5",1.5)
		a.line(bus_point(a,p,half+.025,z+.13,43),bus_point(a,p,half+.025,z+.55,43),"cdd6c1",.8*scale)
	# The far lane travels toward -Z. The camera sees the rear window and tail lamps.
	a.rounded_poly([bus_point(a,p,-.61,length+.01,29),bus_point(a,p,.61,length+.01,29),bus_point(a,p,.61,length+.01,45),bus_point(a,p,-.61,length+.01,45)],3*scale,"748d88")
	a.rounded_poly([bus_point(a,p,-.55,length+.02,31),bus_point(a,p,.55,length+.02,31),bus_point(a,p,.55,length+.02,43),bus_point(a,p,-.55,length+.02,43)],2*scale,"afc0b4")
	for x in [-.54,.54]:
		a.ellipse(bus_point(a,p,x,length+.035,21),Vector2(3,2.7)*scale,"ff8964" if braking else "ac6952")
		var blink=indicator==signf(x)
		a.ellipse(bus_point(a,p,x,length+.04,16),Vector2(2.8,2.3)*scale if blink else Vector2(1.6,1.4)*scale,"ffdc83" if blink else "c3a26f")
	a.line(bus_point(a,p,-.61,length+.04,11),bus_point(a,p,.61,length+.04,11),"aeb99a",2*scale)
	# Grounded wheels and muted hubs overlap the body, never the roof.
	for z in [-1.72,1.66]:
		a.ellipse(bus_point(a,p,half+.045,z,8),Vector2(6.8,9.0)*scale,"627064")
		a.ellipse(bus_point(a,p,half+.06,z,8),Vector2(3.1,4.4)*scale,"adb79c")
		a.ellipse(bus_point(a,p,half+.075,z,8),Vector2(1.3,1.7)*scale,"819179")

static func draw_pocket(a,p:Vector2,variant:int=0):greenery.draw_pocket(a,p,variant)
