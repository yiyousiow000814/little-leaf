extends RefCounted
## Fixed presentation-only pool. Offscreen road and inactive gameplay freeze it.
const Neighborhood=preload("res://scripts/world/exterior_environment.gd")
const Extent=preload("res://scripts/world/exterior_world_extent.gd")
const COUNT=8
const Stop=preload("res://scripts/world/bus_stop_pedestrians.gd")
const LANES=[-4.65,Stop.LANE]
var cars:Array[Dictionary]=[]
var elapsed=0.0
# Texture references live with their street slot or visit. Godot shares
# identical paths, including when the same model is parked and driving.
var road_sheets:Dictionary={}
var visit_sheets:Dictionary={}
func _init():
	# Start the bus halfway between two far-lane cars, leaving a full
	# braking distance before the first through car reaches the bay.
	for i in range(COUNT):
		var z=-65.0+i*19.0+(13. if i%2 else 0.)
		cars.append({"position":Vector2(LANES[i%2],z),"direction":1 if i%2==0 else -1,"style":i,"color":Neighborhood.Cars.paint(i)})
static func road_visible(origin:Vector2,tile:Vector2,viewport:Rect2)->bool:
	var corners=PackedVector2Array()
	for x in [Neighborhood.ROAD_LEFT,Neighborhood.ROAD_RIGHT]:
		for z in [Extent.STREET_Z_MIN,Extent.STREET_Z_MAX]:corners.append(origin+Vector2((x-z)*tile.x,(x+z)*tile.y))
	# Polygon intersection avoids a huge road bounding box falsely staying active.
	var polygon=PackedVector2Array([corners[0],corners[2],corners[3],corners[1]])
	var view=PackedVector2Array([viewport.position,Vector2(viewport.end.x,viewport.position.y),viewport.end,Vector2(viewport.position.x,viewport.end.y)])
	return not Geometry2D.intersect_polygons(polygon,view).is_empty()
const Parking=Neighborhood.Parking
const CRUISE=Stop.CRUISE
# Two 1.1 x .6 half-extents, including the swept corners and a small gutter.
const HEADWAY=2.8
# A through car just inside the stop line needs a full diagonal clearance
# before the exit reaches the bend, plus one coarse simulation step.
const EXIT_APPROACH=HEADWAY*(1.+sqrt(2.))+.55
const MOUTH=Vector2(Parking.CAR_START.x,Parking.AISLE_Z)

# The four cars on one lane share a phase. Reserve one moving gap, keeping
# their spacing even after many laps. The opposite lane is independent.
func _lane_step(delta:float,visits:Array,direction:int)->float:
	var step=CRUISE*delta
	for visit in visits:
		var arriving=visit.phase=="car_arriving"
		if not arriving and visit.phase!="car_departing":continue
		var p:Vector2=visit.car_position
		if p==Parking.CAR_START or p==Parking.bay_point(visit.bay):continue
		var far=not arriving and visit.car_route[-1]==Parking.FAR_END
		if direction<0 and not far:continue
		var lane=MOUTH.x if direction>0 else Parking.FAR_END.x
		var crossing=far and direction>0
		if crossing and (p.x<lane-HEADWAY or visit.car_index==2 and p.y<MOUTH.y-HEADWAY):continue
		if p.x>lane+HEADWAY and (arriving or p.x>lane+EXIT_APPROACH):continue
		# Before an exit, let vehicles inside the junction clear it. Hold
		# upstream traffic back until the turning car has joined the lane.
		var merging=not arriving and (crossing or p.x>lane)
		var z=MOUTH.y if merging else p.y
		for car in cars:
			if car.direction!=direction:continue
			var gap=(car.position.y-z)*direction
			# The start of the route lies just beyond the wrap boundary.
			if gap>-HEADWAY+.001:
				if gap>HEADWAY+7.:continue
				var pace=lerpf(Parking.CAR_SPEED,CRUISE,smoothstep(HEADWAY,HEADWAY+7.,gap))
				var clearance=HEADWAY-gap
				if merging:clearance-=maxf(0.,p.x-lane)
				# On a cold load or at the spawn boundary only the
				# overlapping vehicle needs re-spacing, never the entire lane.
				if clearance>Parking.CAR_SPEED*delta+.001:
					car.position.y+=direction*(clearance-pace*delta)
					car.offset=car.get("offset",0.)+clearance-pace*delta
				return pace*delta
			if merging and gap>-HEADWAY-2.:
				# Brake before the stop line, without rolling backwards.
				return minf(step,maxf(0.,-HEADWAY-gap)*minf(1.,delta*3.))
			if gap>=-HEADWAY-step:return maxf(0.,-HEADWAY-gap)
	return step

# A car leaving across the road turns into the bus lane. Reserve space
# before the turn, including the bus overhang. Move the lane as one, so
# the car behind a braking bus cannot simply continue through it.
func _bus_lane_step(step:float,delta:float,visits:Array,stop)->float:
	const CLEAR=4.5
	for visit in visits:
		if visit.phase!="car_departing" or visit.car_route[-1]!=Parking.FAR_END:continue
		var p:Vector2=visit.car_position
		var to_turn=maxf(0.,p.x-Stop.LANE)+maxf(0.,MOUTH.y-p.y) if visit.car_index<2 else 0.
		if to_turn>10.7:continue
		var gap=(MOUTH.y if visit.car_index<2 else p.y)-stop.position.y
		if gap<=-CLEAR:
			if visit.car_index<2 and gap>-CLEAR-3.:
				return minf(step,(-gap-CLEAR)*minf(1.,delta*1.8))
		elif gap<CLEAR+7.:
			# Already committed to crossing. Clear the junction and keep
			# a safe lead until the faster car has left the visible street.
			return maxf(step,delta*lerpf(Parking.CAR_SPEED,CRUISE,smoothstep(CLEAR,CLEAR+7.,gap)))
	return step

func advance(delta:float,origin:Vector2,tile:Vector2,viewport:Rect2,visits:Array=[],stop=null):
	if not is_finite(delta) or delta<=0.0:return
	if not road_visible(origin,tile,viewport) and (stop==null or not stop.area_visible(origin,tile,viewport)):return
	elapsed+=delta
	var forward=_lane_step(delta,visits,1)
	var backward=_lane_step(delta,visits,-1)
	if stop!=null:
		backward=_bus_lane_step(backward,delta,visits,stop)
		stop.advance(delta,origin,tile,viewport,cars,backward)
	for car in cars:
		var step=forward if car.direction>0 else backward
		# Absorb exceptional spawn spacing far from the shared driveway.
		if car.get("offset",0.)>0. and (car.position.y-MOUTH.y)*car.direction>10.:
			var correction=minf(car.offset,step*.3)
			step-=correction
			car.offset-=correction
		var next_y:float=car.position.y+step*car.direction
		if next_y>=Extent.STREET_Z_MAX or next_y<Extent.STREET_Z_MIN:
			# Reuse the eight actors. Change the model only off the end of the street.
			car.style=posmod(car.get("style",0)-COUNT*car.direction,Neighborhood.Cars.FLEET.size())
			road_sheets.erase(car.color)
			car.color=Neighborhood.Cars.paint(car.style)
		car.position.y=Extent.STREET_Z_MIN+fposmod(next_y-Extent.STREET_Z_MIN,Extent.STREET_Z_MAX-Extent.STREET_Z_MIN)
# Ease off behind a lead car and recover the small presentation offset
# before steering. This never delays the simulation or the driver handoff.
func parking_cars(visits:Array)->Array:
	var entries=Neighborhood.parking_cars(visits)
	# Keep turn textures alive from approach through departure. The road
	# renderer needs only the pair of straight views for the rest of the fleet.
	if not entries.is_empty() or not visit_sheets.is_empty():
		var active:Dictionary={}
		for entry in entries:
			var key=entry.color
			active[key]=visit_sheets[key] if visit_sheets.has(key) else [
				Neighborhood.Cars.road_sheet(key),Neighborhood.Cars.turn_sheet(key)]
		visit_sheets=active
	for entry in entries:
		var p:Vector2=entry.position
		if p.x!=MOUTH.x or p.y>=MOUTH.y-1.5:continue
		for car in cars:
			if car.direction<0:continue
			var gap=car.position.y-p.y
			if gap<=0. or gap>=HEADWAY+5.:continue
			var approach=smoothstep(1.5,7.,MOUTH.y-p.y)
			entry.position.y-=.8*approach*(1.-smoothstep(HEADWAY,HEADWAY+5.,gap))
			break
	return entries

func draw(a,stop=null):
	if stop!=null:stop.draw(a)
	for car in cars:
		# The car renderer owns conservative projected-footprint culling. A fixed
		# anchor box clips edge-visible bodywork, especially at detail zoom.
		if not road_sheets.has(car.color):
			road_sheets[car.color]=Neighborhood.Cars.road_sheet(car.color)
		Neighborhood.draw_car(a,car.position,car.direction,car.color)
