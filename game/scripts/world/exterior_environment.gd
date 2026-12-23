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
const ROAD_LEFT=CameraLandmarks.ROAD_LEFT
const ROAD_RIGHT=CameraLandmarks.ROAD_RIGHT
const OPPOSITE_LEFT=CameraLandmarks.OPPOSITE_LEFT
const LOT=CameraLandmarks.LOT
const MOUTH=CameraLandmarks.MOUTH
const PEDESTRIAN_LINK=CameraLandmarks.PEDESTRIAN_LINK
const BUFFER_PLANTING=[Vector2(2.5,-3.35),Vector2(7.8,-3.35),Vector2(11.9,-2.4)]
# Normal projection: a rear-wall point rises128px while each negative-z tile
# separates ground from its silhouette by39px. z=-3.8 leaves20.2px clearance
# before camera scaling. This exposes the entire lot, not just vehicle roofs.
const BAY_CENTERS=Parking.BAY_X
const TREES=[
	{"id":"street_oak","ground":Vector2(-23.1,-10.4),"scale":.86,"variant":"oak","occlusion":"street"},
	{"id":"east_airy","ground":Vector2(-.0,18.8),"scale":.95,"variant":"airy","occlusion":"local"},
	{"id":"east_oak","ground":Vector2(7.7,14.0),"scale":1.0,"variant":"oak","occlusion":"local"},
	{"id":"parking_columnar","ground":Vector2(21.3,-6.4),"scale":.90,"variant":"columnar","occlusion":"local"},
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
const BERTH_OFFSET=Vector2.DOWN*CameraLandmarks.BERTH_SPACING
const BUS_POSITION=Vector2(-13.35,CameraLandmarks.STOP_CENTER-BERTH_OFFSET.y*.5)
const BOARDING_GAP=Vector2(BUS_POSITION.y-4.42,BUS_POSITION.y+.88+BERTH_OFFSET.y)
static var stop_rows=build_stop_rows()
static var stop_paving=build_stop_paving()
static var stop_grid=build_stop_grid()
static var stop_edges=build_stop_edges()
static var stop_kerb=build_stop_kerb()
const SHELTER_BOARDING=Rect2(STOP_CURB-1.26,STOP_PAD.position.y,1.26,STOP_PAD.size.y)
const COACH_SCALE=1.52
const BUS_DOOR=BUS_POSITION+Vector2(-.93,-2.35)*COACH_SCALE
# Willow.blend uses the same local projection as the three baked layers.
const STOP_UNIT=CameraLandmarks.SHELTER_SCALE*.8
const STOP_ORIGIN=CameraLandmarks.SHELTER_CENTER
const STOP_BENCH_SIZE=Vector2(.6875,3.5)*STOP_UNIT
const STOP_BENCHES=[
	Rect2(STOP_ORIGIN+Vector2(-.625,-8.695)*STOP_UNIT,STOP_BENCH_SIZE),
	Rect2(STOP_ORIGIN+Vector2(-.625,-4.445)*STOP_UNIT,STOP_BENCH_SIZE),
	Rect2(STOP_ORIGIN+Vector2(-.625,.945)*STOP_UNIT,STOP_BENCH_SIZE),
	Rect2(STOP_ORIGIN+Vector2(-.625,5.195)*STOP_UNIT,STOP_BENCH_SIZE)]
const STOP_POSTS=[
	STOP_ORIGIN+Vector2(-.9375,-9.65)*STOP_UNIT,STOP_ORIGIN+Vector2(-.9375,9.65)*STOP_UNIT,
	STOP_ORIGIN+Vector2(.9375,-9.65)*STOP_UNIT,STOP_ORIGIN+Vector2(.9375,9.65)*STOP_UNIT,
	STOP_ORIGIN+Vector2(.9375,0)*STOP_UNIT]
const STOP_SIGN=STOP_POSTS[3]
# Low planting clusters stay on grass and share the existing pocket painter.
const GARDEN_POCKETS=[
	[Vector2(.83,9.78),1,.82],[Vector2(1.46,10.05),3,1.05],[Vector2(.57,10.34),0,.58],
	[Vector2(12.60,.46),1,.79],[Vector2(12.83,.91),3,.87],[Vector2(13.31,.62),2,.60],
	[Vector2(7.25,13.74),1,.70],[Vector2(7.86,14.36),3,.86],
	[Vector2(14.13,11.35),0,.62],[Vector2(14.81,11.79),2,.65],
]
const POCKETS=[Vector2(-21.5,4),Vector2(-22.1,-5),Vector2(.7,17),Vector2(8.9,14.2),Vector2(20.45,-5.2),Vector2(21.4,15.3),Vector2(15.8,19.7)]

static func inspection_bounds(tile:Vector2)->Rect2:
	return CameraLandmarks.inspection_bounds(tile)

static func parking_hooks()->Dictionary:
	# Fixed exterior upgrade metadata; ownership and all real admissions live
	# in the model. These anchors never become owned cafe floor tiles.
	var bays:Array[Vector2]=[]
	for x in BAY_CENTERS:bays.append(Vector2(x,Parking.BAY_Z))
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
	return CameraLandmarks.stop_blend(z)

static func pavement_edges(z:float)->Vector2:
	return CameraLandmarks.pavement_edges(z)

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
		var count=maxi(1,ceili((finish-start)*4.)) if curved else 1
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
		if screen_visible(a,Visibility.points_bounds(plane.face)):a.poly(plane.face,"acaa92")
		if screen_visible(a,Visibility.points_bounds(plane.top)):a.poly(plane.top,"f5e9ce")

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
	quad(a,ROAD_LEFT,Extent.RENDER_STREET_Z_MIN,ROAD_RIGHT,Extent.RENDER_STREET_Z_MAX,"879990")
	for z in range(visible_rows.x,visible_rows.y):
		# Never put pale pavement under the asphalt joint. Inside the bay
		# the clipped tiles below are the only pavement.
		var start=z if z<STOP_APPROACH.x else maxf(z,STOP_APPROACH.y)
		var end=minf(z+1,STOP_APPROACH.x) if z<STOP_APPROACH.x else z+1
		if start<end:quad(a,OPPOSITE_LEFT,start,ROAD_LEFT,end,"eadfc6" if posmod(z,2)==0 else "e7dac0")
		# Extend only the newly visible cafe-side background. Keep the original
		# retained pavement mesh/stroke rebuild workload unchanged.
		if z<Extent.PAVEMENT_Z_MIN or z>=Extent.PAVEMENT_Z_MAX:
			var bounds=world_bounds(a,Rect2(ROAD_RIGHT,z,Footprint.PAVEMENT_END-ROAD_RIGHT,1.0),0.0)
			if screen_visible(a,bounds):
				quad(a,ROAD_RIGHT,z,Footprint.PAVEMENT_END,z+1,"eadfc6" if posmod(z,2)==0 else "e7dac0")
				a.line(a.iso(ROAD_RIGHT,z),a.iso(Footprint.PAVEMENT_END,z),"cdbf9f",.7)
				for column in range(1,3):a.line(a.iso(ROAD_RIGHT+column,z),a.iso(ROAD_RIGHT+column,z+1),"cdbf9f",.7)
	# One underlay extends into the through road and under the curved tiles.
	quad(a,STOP_CURB-.05,STOP_APPROACH.x,ROAD_LEFT+.25,STOP_APPROACH.y,"879990")
	for row in stop_paving:
		var points=projected(a,row.points)
		var bounds=Visibility.points_bounds(points)
		if screen_visible(a,bounds):a.poly(points,row.color)
	var mark_start=Extent.RENDER_MARK_Z_MIN+maxi(0,floori(float(visible_rows.x-Extent.RENDER_MARK_Z_MIN)/3.0))*3
	for z in range(mark_start,mini(Extent.RENDER_MARK_Z_MAX,visible_rows.y+1),3):
		var start=a.iso((ROAD_LEFT+ROAD_RIGHT)*.5,z);var finish=a.iso((ROAD_LEFT+ROAD_RIGHT)*.5,z+.85)
		if Rect2(start,Vector2.ZERO).expand(finish).grow(3).intersects(a.get_viewport_rect()):a.line(start,finish,"eee6cb",2*a.ui_scale)
	if parking_owned:
		# Low sandstone edging, a through aisle and four recessed parking pads.
		quad(a,0,LOT.position.y,LOT.end.x,LOT.end.y,"919f92")
		quad(a,0,-15.2,17.75,-8.44,"a1ac9e")
		quad(a,0,-15.2,17.75,-14.95,"828e82")
		for x in BAY_CENTERS:
			quad(a,x-2.06,-14.86,x+2.06,-8.62,"a8b2a2")
			# Rubber wheel stops with two cream reflectors, inside the stripes.
			quad(a,x-1.05,-14.78,x+1.05,-14.46,"848f82")
			quad(a,x-1.05,-14.78,x+1.05,-14.55,"687f75")
			for offset in [-.75,.55]:
				quad(a,x+offset,-14.77,x+offset+.2,-14.55,"f6df9d")
		for x in [0.,4.4,8.8,13.2,17.6]:a.line(a.iso(x,-14.95),a.iso(x,-8.65),"dce0ca",1.6*a.ui_scale)
		for x in [4.4,8.8,13.2]:
			quad(a,x-.31,-8.7,x+.31,-8.6,"f1edd4")
		a.line(a.iso(0,-14.95),a.iso(17.6,-14.95),"dce0ca",1.6*a.ui_scale)
		# Far end has a raised planted island. The reversing envelope stays clear.
		quad(a,17.74,-15.2,LOT.end.x,-8.68,"d0c7aa")
		quad(a,17.87,-15.2,LOT.end.x,-8.84,"bacb99")
		quad(a,0,LOT.end.y-.12,LOT.end.x,LOT.end.y,"dbd5bb")
		quad(a,LOT.end.x-.13,-8.68,LOT.end.x,LOT.end.y,"dbd5bb")
		quad(a,0,PEDESTRIAN_LINK.position.y,PEDESTRIAN_LINK.end.x,PEDESTRIAN_LINK.end.y,"eadfc6")
		for x in range(1,18):
			a.line(a.iso(x,-16.4),a.iso(x,-15.2),"cdbf9f",.7)
		quad(a,0,-15.34,17.75,-15.2,"fcf1d4")
		quad(a,0,-16.5,17.75,-16.4,"c2b79f")
		# Give way before the pedestrian path.
		quad(a,.32,-7.86,.46,-5.98,"f5ebcf")
	for z in range(visible_rows.x,visible_rows.y):
		var edges=pavement_edges(z)
		var p=a.iso(edges.x,z);var q=a.iso(edges.y,z)
		if Rect2(p,Vector2.ZERO).expand(q).grow(2).intersects(a.get_viewport_rect()):a.line(p,q,"cdbf9f",.7)
	for seam in stop_grid:a.line(a.iso(seam[0].x,seam[0].y),a.iso(seam[1].x,seam[1].y),"cdbf9f",.7)
	# The ordinary field keeps the same fixed square grid on both approaches.
	for x in [OPPOSITE_LEFT+1,OPPOSITE_LEFT+2]:
		for span in [Vector2(Extent.RENDER_PAVEMENT_Z_MIN,STOP_APPROACH.x),Vector2(STOP_APPROACH.y,Extent.RENDER_PAVEMENT_Z_MAX)]:
			a.line(a.iso(x,span.x),a.iso(x,span.y),"cdbf9f",.7)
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
	# Keep each strip wide enough to read at the normal game zoom.
	for i in 10:
		var z=MOUTH.get_center().y+(i-4.5)*.40
		quad(a,MOUTH.position.x+.12,z-.115,MOUTH.end.x-.12,z+.115,"e8e7cf")

static func _parking_garden(a):
	var post=a.iso(18.56,-13.64)
	var scale=a.zoom*a.ui_scale
	if not screen_visible(a,Rect2(post-Vector2(88,117)*scale,Vector2(122,184)*scale)):return
	a.ellipse(post,Vector2(17,7)*scale,"a2b583")
	var center=post+Vector2.UP*74*scale
	a.line(post,center,"526f63",6.*scale)
	a.line(post+Vector2.LEFT*scale,center+Vector2.LEFT*scale,"88a493",2.*scale)
	a.ellipse(center+Vector2.DOWN*2*scale,Vector2(23,23)*scale,"526f63")
	a.ellipse(center,Vector2(22,22)*scale,"fbebc7")
	a.ellipse(center,Vector2(19,19)*scale,"517b76")
	var ink="fff3d7"
	a.ellipse(center+Vector2(1,-4)*scale,Vector2(8,7)*scale,ink)
	a.ellipse(center+Vector2(1,-4)*scale,Vector2(3.8,3.2)*scale,"517b76")
	a.line(center+Vector2(-5.5,-10)*scale,center+Vector2(-5.5,10)*scale,ink,4.4*scale)
	for i in 5:
		greenery.draw_pocket(a,Vector2(18.6,-13.92+.86*i),[3,1,3,1,3][i],.9)

static func draw_props(a,under_roof:Callable=Callable(),front_people:Callable=Callable()):
	if a.has_method("art_draw_polygon"):
		preload("res://scripts/rendering/willow_road.gd").draw(a,a._parking_owned())
	# All low ground plants precede elevated structures. Never paint a ground
	# pocket over the roof just because its projected anchor overlaps the canopy.
	for i in range(POCKETS.size()):draw_pocket(a,POCKETS[i],i%3)
	if a.has_method("_parking_owned") and a._parking_owned():
		_parking_garden(a)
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
	for b in STOP_BENCHES:
		for z in [b.position.y+.25,b.end.y-.3]:
			for x in [b.position.x+.05,b.end.x-.1]:a.line(a.iso(x,z),a.iso(x,z,22),"8f8c6c",2.3*scale)
		quad_height(a,b.position.x,b.position.y,b.end.x,b.end.y,22,"b3a079")
		a.poly([a.iso(b.position.x,b.position.y,24),a.iso(b.position.x,b.end.y,24),a.iso(b.position.x,b.end.y,42),a.iso(b.position.x,b.position.y,42)],"b8a581")
		a.line(a.iso(b.end.x,b.position.y,22),a.iso(b.end.x,b.end.y,22),"948968",2*scale)

static func _draw_shelter_front(a):
	if ShelterArt.draw(a,true):return
	var scale=a.ui_scale*a.zoom
	for z in [STOP_POSTS[0].y,STOP_POSTS[1].y,STOP_POSTS[4].y]:
		a.ellipse(a.iso(STOP_POSTS[2].x,z),Vector2(4,2)*scale,"a8b59b")
		a.line(a.iso(STOP_POSTS[2].x,z),a.iso(STOP_POSTS[2].x,z,SHELTER_HEIGHT),"789270",3*scale)
	# Thin fascia connects the full roof edge to the support tops.
	var r=SHELTER_ROOF
	a.poly([a.iso(r.position.x,r.position.y,SHELTER_HEIGHT-5),a.iso(r.end.x,r.position.y,SHELTER_HEIGHT-5),a.iso(r.end.x,r.position.y,SHELTER_HEIGHT),a.iso(r.position.x,r.position.y,SHELTER_HEIGHT)],"d2c6a7")
	a.poly([a.iso(r.end.x,r.position.y,SHELTER_HEIGHT-5),a.iso(r.end.x,r.end.y,SHELTER_HEIGHT-5),a.iso(r.end.x,r.end.y,SHELTER_HEIGHT),a.iso(r.end.x,r.position.y,SHELTER_HEIGHT)],"c7bb9e")
	a.rounded_poly([a.iso(r.position.x,r.position.y,SHELTER_HEIGHT),a.iso(r.end.x,r.position.y,SHELTER_HEIGHT),a.iso(r.end.x,r.end.y,SHELTER_HEIGHT),a.iso(r.position.x,r.end.y,SHELTER_HEIGHT)],3*scale,"ede2c6")
	# Separate readable stop sign sits beyond the open boarding corridor.
	var top=a.iso(STOP_SIGN.x,STOP_SIGN.y,133.)
	preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_rect(a,Rect2(top-Vector2(9,0)*scale,Vector2(18,16)*scale),Color("879fa4"))
	preload("res://scripts/rendering/cafe_canvas_draw.gd").draw_rect(a,Rect2(top+Vector2(-5,4)*scale,Vector2(10,6)*scale),Color("e5e3cb"))
	for x in [-3,3]:a.ellipse(top+Vector2(x,11)*scale,Vector2(1.1,1.1)*scale,"e5e3cb")

static func quad_height(a,x0:float,z0:float,x1:float,z1:float,h:float,color):
	a.poly([a.iso(x0,z0,h),a.iso(x1,z0,h),a.iso(x1,z1,h),a.iso(x0,z1,h)],color)

# Ground contacts, light positions and wheel axes share a rigid basis.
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
		var point=position+(transverse*x+longitudinal*z)*COACH_SCALE
		return source.iso(point.x,point.y,h*COACH_SCALE)
	func render_bounds_visible(bounds:Rect2)->bool:
		return not source.has_method("render_bounds_visible") or source.render_bounds_visible(bounds)
	func line(start:Vector2,end:Vector2,color,width:float):source.line(start,end,color,width)
	func poly(points:Array,color):source.poly(points,color)
	func rounded_poly(points:Array,radius:float,color):source.rounded_poly(points,radius,color)
	func ellipse(point:Vector2,size:Vector2,color):source.ellipse(point,size,color)

# The rear axle reverses straight, then follows a quarter circle away
# from the exit. The nose swings left and the car stops facing the aisle.
static func _reverse_bay(entry:Dictionary,bay:int):
	var origin=Parking.bay_point(bay)
	var travel=clampf((entry.position.y-origin.y)*Parking.REVERSE_SCALE,0.,Parking.REVERSE_LENGTH)
	var straight=minf(travel,Parking.REVERSE_STRAIGHT)
	var angle=(travel-straight)/Parking.REVERSE_RADIUS
	var axle=origin+Vector2.DOWN*(straight+Parking.REAR_AXLE)
	axle+=Vector2(1.-cos(angle),sin(angle))*Parking.REVERSE_RADIUS
	entry.heading=Vector2(-sin(angle),-cos(angle))
	entry.position=axle+entry.heading*Parking.REAR_AXLE

# The saved route measures distance along two straight legs. Replace the
# inside of the corner by a tangent quarter circle. Match the straight
# speed at both joins and roll the wheels by the shorter arc length.
static func _exit_turn(entry:Dictionary,lane:Vector2):
	var p:Vector2=entry.position
	var radius=Parking.STEER_X-lane.x
	var t=Parking.exit_progress(p,lane)
	if t<=0.:return
	var angle=Parking.exit_angle(t)
	entry.travel+=angle*radius-2.*radius*t
	if t>=1.:return
	var direction=signf(lane.y-Parking.AISLE_Z)
	entry.position=Vector2(Parking.STEER_X-radius*sin(angle),Parking.AISLE_Z+direction*radius*(1.-cos(angle)))
	entry.heading=Vector2(-cos(angle),direction*sin(angle))

static func _round_turn(entry:Dictionary,visit:Dictionary):
	var route:Array=visit.get("car_route",[])
	var index=int(visit.get("car_index",-1))
	if route.size()!=3 or index<0 or index>2:return
	if visit.phase=="car_departing":
		if index==0:
			_reverse_bay(entry,visit.bay)
			return
		if index==1:
			var run=Parking.BAY_X[visit.bay]-entry.position.x
			entry.position.x+=Parking.FORWARD_OFFSET*maxf(0.,1.-run/Parking.PULL_OUT)
			entry.heading=Vector2.LEFT
		_exit_turn(entry,route[2])
		return
	const RADIUS=Parking.TURN_RADIUS
	for corner in range(2):
		if index!=corner and index!=corner+1:continue
		var pivot:Vector2=route[corner]
		var distance=entry.position.distance_to(pivot)
		if distance>=RADIUS:continue
		var incoming=(Parking.CAR_START if corner==0 else route[corner-1]).direction_to(pivot)
		var outgoing=pivot.direction_to(route[corner+1])
		var t=.5+.5*distance/RADIUS*(-1 if index==corner else 1)
		entry.position=pivot+RADIUS*(outgoing*t*t-incoming*(1.-t)*(1.-t))
		# Ease the steering slightly without holding the first and last views.
		# Peak yaw stays below 60 degrees/s (one 2-degree exposure at 30 Hz).
		entry.heading=incoming.slerp(outgoing,lerpf(t,smoothstep(0.,1.,t),.30))
		return

# Signed rolling distance from the parked pose, continuous through the
# change of gear. No reliance on frame count or wall time.
static func _wheel_travel(v:Dictionary)->float:
	var p:Vector2=v.car_position
	var bay=Parking.bay_point(v.bay)
	if v.phase=="car_arriving":
		if v.car_index==2:return bay.y-p.y
		return bay.y-Parking.AISLE_Z+p.x-bay.x+p.y-Parking.AISLE_Z
	if v.phase!="car_departing":return 0.
	if v.car_index==0:return -minf(Parking.REVERSE_LENGTH,(p.y-bay.y)*Parking.REVERSE_SCALE)
	var run=bay.x-p.x
	return -Parking.REVERSE_LENGTH+run+Parking.FORWARD_OFFSET*minf(1.,run/Parking.PULL_OUT)+absf(p.y-Parking.AISLE_Z)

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
		entries.append({"parking_car":true,"arriving":visit.phase=="car_arriving","travel":_wheel_travel(visit) if visit.has("car_index") else 0.,"departing":visit.phase=="car_departing","id":id,"position":position,"heading":heading,"color":Cars.paint(id)})
		if visit.phase in ["car_arriving","car_departing"]:_round_turn(entries.back(),visit)
	return entries

const Cars = preload("res://scripts/rendering/cafe_car_geometry.gd")

static func draw_oriented_car(a,p:Vector2,heading:Vector2,color,travel:float=0.):
	draw_car(a,p,1,color,heading,travel)

static func draw_car(a,p:Vector2,direction:int,color,heading:Vector2=Vector2.ZERO,travel:float=0.):
	var oriented := not heading.is_zero_approx()
	var axis := heading if oriented else Vector2(0,direction)
	var rect := Cars.bounds(a,p)
	if not screen_visible(a,rect):return
	if a.has_method("retain_native_car") and a.retain_native_car(p,axis,color,oriented,travel):return
	Cars.draw(a,rect,axis,color,travel)

const CoachTurn=preload("res://scripts/rendering/coach_turn.gd")
const COACHES=[
	preload("res://assets/exterior/bus_stop_c/Coach.png"),
	preload("res://assets/exterior/bus_stop_c/Woodland.png"),
	preload("res://assets/exterior/bus_stop_c/Marmalade.png"),
	preload("res://assets/exterior/bus_stop_c/Lagoon.png"),
]
const BAKED_HEIGHT=132.
# Pose origin, doors and axles stay fixed. The extra length is entirely aft.
# Round the longest of the four Blender body envelopes outwards.
const BUS_NOSE=3.14
const BUS_TAIL=3.46
const BUS_HALF=Vector2(.95,(BUS_NOSE+BUS_TAIL)*.5)*COACH_SCALE
const BUS_REAR=BUS_TAIL*COACH_SCALE

static func bus_center(anchor:Vector2,heading:Vector2)->Vector2:
	return anchor-heading*(BUS_REAR-BUS_HALF.y)

static func draw_bus(a,p:Vector2,heading:Vector2=Vector2.UP,braking:bool=false,indicator:int=0,travel:Vector2=Vector2.ZERO,route:int=0,sheet:Array=[],distance:float=0.):
	var bounds=BUS_HALF if heading==Vector2.UP else Vector2.ONE*BUS_HALF.length()
	if not screen_visible(a,world_bounds(a,Rect2(bus_center(p,heading)-bounds,bounds*2),BAKED_HEIGHT*COACH_SCALE)):return
	if a.has_method("retain_native_world_object") and a.retain_native_world_object(draw_bus.bind(a,Vector2.ZERO,heading,braking,indicator,travel,route,sheet,distance),p,["bus",route,heading,braking,indicator,travel,sheet,distance]):return
	var texture=COACHES[posmod(route,COACHES.size())]
	var projection=CarProjection.new(a,p,heading)
	var scale=a.ui_scale*a.zoom*COACH_SCALE
	var w=BUS_HALF.x/COACH_SCALE
	projection.rounded_poly([projection.iso(-w,-BUS_NOSE),projection.iso(w,-BUS_NOSE),projection.iso(w,BUS_TAIL),projection.iso(-w,BUS_TAIL)],8.*scale,Color(.24,.32,.25,.17))
	for z in [-1.375,1.899]:
		a.ellipse(projection.iso(.85,z),Vector2(9.,4.)*scale,Color(.22,.29,.22,.19))
	var anchor=a.iso(p.x,p.y)
	var steering=Vector2.ZERO
	if not sheet.is_empty():
		steering=CoachTurn.paint(a,anchor,scale,texture,sheet,distance)
	else:
		Cars.exposure(a,Rect2(anchor-CoachTurn.STRAIGHT_PIVOT*scale,CoachTurn.STRAIGHT_SIZE*scale),texture,Rect2(Vector2.ZERO,texture.get_size()))
	for z in [-1.375,1.899]:
		var angle=steering.x if z<0. else steering.y
		var x=.813+.127*cos(angle)
		var y=z+.127*sin(angle)
		var hub=projection.iso(x,y,16.34)
		if angle+Vector2.UP.angle_to(heading)<PI*.25:
			var rim=projection.iso(x+.217*sin(angle),y-.217*cos(angle),16.34)
			var roll=travel.x if z<0. else travel.y
			Cars.draw_hub(a,hub,rim-hub,Vector2.UP*10.37*scale,roll/(.338*COACH_SCALE))
	for sign_x in [-1,1]:
		var x=sign_x*.65
		if braking:a.ellipse(projection.iso(x,BUS_TAIL-.04,35.7),Vector2(3.0,3.55)*scale,"ff8863")
		if indicator==sign_x:a.ellipse(projection.iso(x,BUS_TAIL-.04,27.4),Vector2(2.5,3.)*scale,"ffda78")

static func draw_pocket(a,p:Vector2,variant:int=0):greenery.draw_pocket(a,p,variant)
