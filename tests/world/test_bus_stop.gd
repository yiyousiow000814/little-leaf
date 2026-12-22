extends SceneTree
const Stop=preload("res://scripts/world/bus_stop_pedestrians.gd")
const Neighborhood=preload("res://scripts/world/exterior_environment.gd")
const Model=preload("res://scripts/core/cafe_model.gd")
class KerbProjection:
	var scale:float
	func _init(value:float):scale=value
	func iso(x:float,z:float,h:float=0.0)->Vector2:return Vector2((x-z)*39.0,(x+z)*19.5)*scale-Vector2(0,h*scale)
var checks=0
var failures=[]
func check(ok:bool,label:String):
	checks+=1
	if not ok and label not in failures:failures.append(label);printerr("FAIL ",label)
const HALF=Neighborhood.BUS_HALF
const Traffic=preload("res://scripts/world/ambient_road_traffic.gd")
const Parking=Neighborhood.Parking
const ORIGIN=Vector2(800,345)
const TILE=Vector2(33.54,16.77)
const VIEW=Rect2(0,0,1654,951)

# At zero yaw the baked turn and the 4x still share one lighting setup.
# Compare opaque bands across the roof and body, allowing for resampling.
func check_coach_light():
	var turn=Stop.Turn
	for base in Neighborhood.COACHES:
		var main=Image.load_from_file(ProjectSettings.globalize_path(base.resource_path))
		for side in ["In","Out"]:
			for index in [0,turn.ARRIVAL.size()-1]:
				var path=base.resource_path.get_basename()+side+"%02d.png"%floori(index/float(turn.STRIDE))
				var strip=Image.load_from_file(ProjectSettings.globalize_path(path))
				var offset=int(turn.cell(index).position.x)
				for y in range(80,231,15):
					var delta=0.
					var count=0
					for x in range(51,418,2):
						var p=turn.STRAIGHT_CROP.position+(Vector2(x,y)+Vector2(.5,.5))*4./turn.DENSITY
						var a=main.get_pixelv(Vector2i(p))
						var b=strip.get_pixel(x+offset,y)
						if minf(a.a,b.a)<.99:continue
						delta+=a.get_luminance()-b.get_luminance()
						count+=1
					check(count>32 and absf(delta)<count*4./255.,"coach brightness at "+path+" row "+str(y))

func check_steering():
	var turn=Stop.Turn
	for distances in [turn.ARRIVAL,turn.DEPARTURE]:
		check(distances.size()==90 and distances[0]==0. and distances[-1]==(22. if distances==turn.ARRIVAL else 16.),"whole bay sampled")
		var sign_d=-1. if distances==turn.ARRIVAL else 1.
		for i in range(1,distances.size()):
			var delta=absf(turn.rear_pose(sign_d*distances[i]).y-turn.rear_pose(sign_d*distances[i-1]).y)
			check(distances[i]>distances[i-1] and delta<deg_to_rad(.65),"no coarse turn exposures")
	for sign_d in [-1.,1.]:
		var stop=Stop.new()
		for j in range(1,720):
			var d=sign_d*j*(turn.ARRIVAL[-1] if sign_d<0. else turn.DEPARTURE[-1])/720.
			var distance=absf(d)+(Stop.OFFSET.y if sign_d<0. else 0.)
			stop.travel=sign_d*(sqrt(2.*Stop.RAMP*distance/Stop.CRUISE) if distance<Stop.RAMP*Stop.CRUISE*.5 else distance/Stop.CRUISE+Stop.RAMP*.5)
			stop._drive(0.,0.,[])
			var p=stop.position
			var h=stop.heading
			var steer=turn.steering(d)
			check(steer.y==0.,"rear tyres never countersteer")
			stop._drive(.012,.012,[])
			for axle in [0,1]:
				var arm=Vector2(.813,-1.375 if axle==0 else 1.899)*Neighborhood.COACH_SCALE
				var delta=stop.position-p+arm.rotated(Vector2.UP.angle_to(stop.heading))-arm.rotated(Vector2.UP.angle_to(h))
				if delta.length()>.002:
					check(absf(h.rotated(steer[axle]).angle_to(delta))<.02,"tyres track contact patch velocity")

func check_service():
	check_steering()
	var traffic=Traffic.new()
	var stop=Stop.new()
	var stops=0
	var pairs=0
	var tandem_gap=INF
	var passes=0
	var exchanges=0
	var rear_exchanges=0
	var extra_exchanges=0
	var queued=false
	var released=false
	var rolling_together=false
	var lane_cleared=false
	var tail_gap=INF
	var delayed=false
	var dt=1./30.
	var curb=INF
	var clearance=INF
	for frame in range(30*360):
		var previous=stop.position
		var heading=stop.heading
		var travel=stop.travel
		traffic.advance(dt,ORIGIN,TILE,VIEW,[],stop)
		var p=stop.position
		var center=Neighborhood.bus_center(p,stop.heading)
		if travel<0. and stop.travel==0.:
			stops+=1
			if stop.paired():pairs+=1
		if travel==0. and stop.travel>0.:
			check(stop.dwell>=stop.closing,"no departure before the last rider is inside")
		if stop.travel==0. and stop.dwell>=stop.closing+.65:delayed=true
		check(absf(heading.angle_to(stop.heading))<.03,"no abrupt rotation")
		check(wrapf(previous.y-p.y,-84.,84.)>=-.0001 and wrapf(previous.y-p.y,-84.,84.)<.1,"continuous forward travel including lap boundary")
		var buses=[stop]
		if stop.paired():
			var rear=stop.follower
			buses.append(rear)
			if absf(p.y-Stop.BERTH.y)<33.:
				var rear_center=Neighborhood.bus_center(rear.position,rear.heading)
				var lead_size=HALF.y*absf(stop.heading.y)+HALF.x*absf(stop.heading.x)
				var rear_size=HALF.y*absf(rear.heading.y)+HALF.x*absf(rear.heading.x)
				tandem_gap=minf(tandem_gap,rear_center.y-center.y-lead_size-rear_size)
			if stop.dwell>=Stop.FOLLOW_DELAY and stop.travel==0.:
				check(rear.position.is_equal_approx(Stop.BERTH+Stop.OFFSET),"rear berth aligns with second queue")
		var at_extra=stop.extra!=null and stop.extra.travel==0. and stop.extra_exchange==stop.extra_visit
		if stop.extra!=null:
			var extra=stop.extra
			buses.append(extra)
			if stop.held:
				var nose=extra.position.y-Neighborhood.BUS_NOSE*Neighborhood.COACH_SCALE*absf(extra.heading.y)-HALF.x*absf(extra.heading.x)
				check(extra.braking and nose>Neighborhood.STOP_PAD.end.y and Traffic._blocks_lane(extra),"wait outside the rear bay while the tail still obstructs traffic")
				if stop.follower.travel==0.:
					var gap=nose-stop.follower.position.y-Neighborhood.BUS_REAR
					check(gap>=Stop.FOLLOW_GAP and gap<=2.,"close up to the second coach without touching it")
				var cars_waiting=0
				for car in traffic.cars:
					if car.direction<0 and car.position.y>Stop.HOLD_Z and car.get("speed",Stop.CRUISE)==0.:cars_waiting+=1
				if cars_waiting>=2 and stop.travel==0. and stop.follower.travel==0.:queued=true
			if stop.leaving_line and not released:
				check(queued and stop.follower.travel>0. and stop.follower.travel<1.,"third coach responds within a second of the second coach moving")
				check(Stop.ENTRY_Z-stop.follower.position.y>=Stop.PULL_AWAY,"no release before the second coach pulls ahead")
				released=true
			if released and extra.turn_distance>Stop.ENTRY_Z-Stop.HOLD_Z+.25 and stop.follower.position.y+Neighborhood.BUS_REAR>Stop.ENTRY_Z and stop.follower.travel>0.:
				rolling_together=true
			if released and extra.travel<0. and not Traffic._blocks_lane(extra):
				var edge=Neighborhood.bus_center(extra.position,extra.heading).x+HALF.x*absf(extra.heading.y)+HALF.y*absf(extra.heading.x)
				check(Stop.LANE-1.40-edge>=.19,"rear corner clears through traffic before passing")
				lane_cleared=true
			if absf(extra.position.y-Stop.BERTH.y)<42. and stop.follower.position.y<Stop.START_Z:
				tail_gap=minf(tail_gap,extra.position.y-stop.follower.position.y-2.*HALF.y)
		for bus in buses:
			if bus.travel<0. and Stop.BERTH.y<=bus.position.y and bus.position.y<=Stop.ENTRY_Z:
				check(is_equal_approx(bus.position.x,Stop.BERTH.x) and bus.heading.is_equal_approx(Vector2.UP),"straight along curb from common entry")
			var midpoint=Neighborhood.bus_center(bus.position,bus.heading)
			if absf(midpoint.y-Stop.BERTH.y)<45.:
				for i in 33:
					var end=lerpf(-HALF.y,HALF.y,i/32.)
					var edge=midpoint+bus.heading*end+bus.heading.orthogonal()*HALF.x
					curb=minf(curb,edge.x-Neighborhood.pavement_edges(edge.y).y)
			for car in traffic.cars:
				var offset:Vector2=car.position-midpoint
				var separation=maxf(absf(offset.x)-1.40-HALF.x*absf(bus.heading.y)-HALF.y*absf(bus.heading.x),absf(offset.y)-2.71-HALF.y*absf(bus.heading.y)-HALF.x*absf(bus.heading.x))
				clearance=minf(clearance,separation)
				if car.direction<0 and absf(offset.y)<.05:
					check(bus.travel==0.,"through car passes only alongside a stopped bus")
					passes+=1
		for actor in stop.actors:
			for other in stop.actors:
				if actor.visible and other.visible and actor.key<other.key:
					check(actor.position.distance_to(other.position)>.87,"entry and exit have separate walking space")
			if actor.visible and actor.position.x>Neighborhood.pavement_edges(actor.position.y).y:
				var coach=stop.follower if actor.rear else (stop.extra if at_extra else stop)
				var offset=Stop.OFFSET if actor.rear else Vector2.ZERO
				check(coach.position.is_equal_approx(Stop.BERTH+offset) and coach.dwell>=Stop.OPEN and coach.dwell<stop.closing,"doorway occupied only at rest")
				check(actor.position.y in [(Stop.DOOR+offset).y,(Stop.EXIT+offset).y],"cross at the flush door")
			if actor.state=="boarding":
				check(stop.actors.any(func(r):return r.rear==actor.rear and r.state=="alighting" and r.visible),"alight before boarding")
				if actor.seconds>=0 and actor.seconds<dt:
					exchanges+=1
					if actor.rear:rear_exchanges+=1
					elif at_extra:extra_exchanges+=1
	check(queued and released and rolling_together and lane_cleared and extra_exchanges==1 and tail_gap>1.5,"third coach queues with cars then serves the remaining rider")
	check(curb>.40,"long chassis clears the curb throughout both turns")
	check(clearance>.15,"bus clears both traffic streams")
	check(tandem_gap>1.5 and pairs>0 and pairs<stops,"spaced paired coaches and ordinary single visits")
	check(stops>=4 and passes>0 and rear_exchanges==pairs*2 and exchanges==(stops+pairs)*2+extra_exchanges and delayed,"repeated visits, exchanges and yielding to through traffic")
	print("Bus service stops=",stops," pairs=",pairs," gap=",tandem_gap," exchanges=",exchanges," curb=",curb," traffic=",clearance)

# Reproduce a car at the first bay poised to pull across both lanes
# just as the coach approaches the junction from its berth.
func check_bus_tail():
	for hz in [30,60]:
		var traffic=Traffic.new()
		traffic.cars.clear()
		var stop=Stop.new()
		stop.travel=2.
		var v={"id":7,"bay":0,"phase":"car_departing","car_route":Parking.car_route(0,true,true),
			"car_index":1,"car_heading":Vector2.LEFT,"car_position":Vector2(Parking.YIELD_X,Parking.AISLE_Z)}
		var dt=1./hz
		var steered=false
		var crossed=false
		var cleared=false
		for i in range(20*hz):
			traffic.advance(dt,ORIGIN,TILE,VIEW,[v],stop)
			Parking._drive(v,dt,traffic.exit_wait.bind(stop))
			var car=Neighborhood.parking_cars([v])[0]
			if not steered and car.heading.y<-.01:
				steered=true
				var tail=(stop.follower.position.y if stop.paired() else stop.position.y)+Neighborhood.BUS_REAR
				check(tail<Parking.AISLE_Z-2.5,"coach tail visibly clears before steering")
			if not crossed and car.position.x<=Parking.CAR_START.x:
				crossed=true
				check(car.heading.y<-.4 and car.position.y<Parking.AISLE_Z-.4,"already turning across the near lane")
			if car.position.y<Parking.AISLE_Z-6.:
				cleared=true
				break
		check(steered and crossed and cleared,"car completes turn after yielding to coach")

const Clearance=preload("res://tests/world/car_clearance.gd")
func check_driveway():
	var closest=INF
	var smallest=INF
	for phase in 144:
		var traffic=Traffic.new()
		var stop=Stop.new()
		var bay=phase%4
		var route=Parking.car_route(bay,true,true)
		var visit={"id":7,"bay":bay,"phase":"car_departing","car_route":route,"car_index":0,
			"car_heading":Vector2.UP,"car_position":Parking.bay_point(bay)}
		var dt=1./30. if phase%2==0 else 1./60.
		for n in range(135+phase+(185 if phase>=96 else 0)):traffic.advance(.1,ORIGIN,TILE,VIEW,[],stop)
		var seconds=0.
		while visit.car_index<route.size() and seconds<90.:
			seconds+=dt
			Parking._drive(visit,dt,traffic.exit_wait.bind(stop))
			traffic.advance(dt,ORIGIN,TILE,VIEW,[visit],stop)
			var car=Neighborhood.parking_cars([visit])[0]
			closest=minf(closest,car.position.distance_to(Neighborhood.bus_center(stop.position,stop.heading)))
			if stop.paired():
				closest=minf(closest,car.position.distance_to(Neighborhood.bus_center(stop.follower.position,stop.follower.heading)))
			if stop.extra!=null:
				closest=minf(closest,car.position.distance_to(Neighborhood.bus_center(stop.extra.position,stop.extra.heading)))
			for other in traffic.cars:smallest=minf(smallest,Clearance.body_gap(car,other))
		check(visit.car_index==route.size(),"the wait for a bus gap ends")
	print("Driveway clearance bus=",closest," cars=",smallest)
	check(closest>HALF.length()+Vector2(1.40,2.71).length(),"departing car clears the bus through the entire turn")
	check(smallest>.1,"driveway yield keeps ambient cars separated")

func _init():
	check_coach_light()
	check_bus_tail()
	check_service()
	check_driveway()
	var model=Model.new()
	var before=JSON.stringify({"customers":model.customers,"coins":model.coins,"items":model.items,"owned":model.owned_parcels,"floors":model.floor_finishes})
	var stop=Stop.new();var origin=Vector2(800,345);var tile=Vector2(33.54,16.77);var view=Rect2(0,0,1654,951)
	check(stop.actors.size()==Stop.COUNT,"fixed two-berth presentation pool")
	check(Neighborhood.STOP_PAD.size.x>5. and is_equal_approx(Neighborhood.STOP_PAD.end.x,Neighborhood.STOP_CURB),"widened shelter pad reaches its curb")
	check(Neighborhood.STOP_PAD.size.y==28. and Neighborhood.STOP_ORIGIN.y==Neighborhood.Footprint.DEPTH*.5,"two berths opposite the starter cafe")
	check(Neighborhood.BUS_REAR>=3.45*Neighborhood.COACH_SCALE,"bounds include the full rear bumper")
	var roof=Neighborhood.SHELTER_ROOF
	check(roof.position.y<Stop.BERTH.y-Neighborhood.BUS_NOSE*Neighborhood.COACH_SCALE and roof.end.y>Stop.BERTH.y+Stop.OFFSET.y+Neighborhood.BUS_REAR,"canopy extends past the stopped bus at both ends")
	check(Neighborhood.STOP_BENCHES.size()==4 and Neighborhood.STOP_BENCHES[0].end.y<Neighborhood.STOP_BENCHES[1].position.y,"separate seats under the longer canopy")
	for bench in Neighborhood.STOP_BENCHES:check(roof.encloses(bench),"seats protected by the canopy")
	check(Neighborhood.STOP_SIGN==Neighborhood.STOP_POSTS[3],"no detached sign in walking lane")
	var previous_edge=Neighborhood.pavement_edges(Neighborhood.STOP_APPROACH.x)
	for n in range(1,roundi((Neighborhood.STOP_APPROACH.y-Neighborhood.STOP_APPROACH.x)*100)+1):
		var edge=Neighborhood.pavement_edges(Neighborhood.STOP_APPROACH.x+n*.01)
		check(edge.x<previous_edge.y-2.98 and edge.y>previous_edge.x+2.98,"adjacent slices maintain a continuous walk")
		previous_edge=edge
	check(Neighborhood.BUS_DOOR.x<Neighborhood.BUS_POSITION.x and Neighborhood.BUS_DOOR.y>Neighborhood.BOARDING_GAP.x and Neighborhood.BUS_DOOR.y<Neighborhood.BOARDING_GAP.y,"curb-facing bus door meets flush boarding opening")
	check(Neighborhood.SHELTER_BOARDING.size.x>=.88,"continuous full pedestrian-width bypass outside canopy posts")
	for z in [Neighborhood.STOP_APPROACH.x,Neighborhood.STOP_APPROACH.y]:
		var edges=Neighborhood.pavement_edges(z)
		check(is_equal_approx(edges.x,Neighborhood.OPPOSITE_LEFT) and is_equal_approx(edges.y,Neighborhood.ROAD_LEFT),"both flare ends rejoin original sidewalk without gaps")
		var slope=(Neighborhood.pavement_edges(z+.001)-Neighborhood.pavement_edges(z-.001))/.002
		check(slope.length()<.003,"both curved connections have tangent continuity at original sidewalk")
	for z in [Neighborhood.STOP_PAD.position.y,Neighborhood.STOP_PAD.end.y]:
		var slope=(Neighborhood.pavement_edges(z+.001)-Neighborhood.pavement_edges(z-.001))/.002
		check(slope.length()<.003,"curves ease into shelter rectangle without sharp shoulders")
	for n in range(roundi((Neighborhood.STOP_APPROACH.y-Neighborhood.STOP_APPROACH.x)*100)):
		var edges=Neighborhood.pavement_edges(Neighborhood.STOP_APPROACH.x+n*.01)
		check(edges.y-edges.x>=2.999 and edges.y<=Neighborhood.ROAD_LEFT,"flare preserves full sidewalk width and through-road lane")
	for row in Neighborhood.stop_paving:check(Geometry2D.triangulate_polygon(PackedVector2Array(row.points)).size()>0,"cached curved tile polygons triangulate without crossing")
	check(Geometry2D.triangulate_polygon(PackedVector2Array(Neighborhood.stop_edges)).size()>0,"curved bus bay triangulates without crossing")
	check(Neighborhood.POCKETS[0].x<Neighborhood.pavement_edges(Neighborhood.POCKETS[0].y).x-.35,"existing low planting stays on lawn beyond new curved paving")
	var full_tiles=0
	for tile_data in Neighborhood.stop_paving:
		var bounds:Rect2=tile_data.bounds
		check(bounds.size==Vector2.ONE and is_equal_approx(bounds.position.x-Neighborhood.OPPOSITE_LEFT,roundf(bounds.position.x-Neighborhood.OPPOSITE_LEFT)) and is_equal_approx(bounds.position.y,roundf(bounds.position.y)),"every tile uses fixed original one-by-one world grid")
		for point in tile_data.points:check(bounds.grow(.00002).has_point(point),"curve clips tile inside square cell instead of stretching it")
		if tile_data.full:
			full_tiles+=1
			for projection in [Vector2(33.54,16.77),Vector2(78,39)]:
				var projected_bounds=Rect2(Vector2((tile_data.points[0].x-tile_data.points[0].y)*projection.x,(tile_data.points[0].x+tile_data.points[0].y)*projection.y),Vector2.ZERO)
				for point in tile_data.points:projected_bounds=projected_bounds.expand(Vector2((point.x-point.y)*projection.x,(point.x+point.y)*projection.y))
				check(projected_bounds.size.distance_to(projection*2)<.003,"uncut tiles retain original isometric dimensions at normal and close-up scales")
	check(full_tiles>0,"actual interior includes complete original square tiles")
	for seam in Neighborhood.stop_grid:
		check(is_equal_approx(seam[0].x,seam[1].x) and seam[1].y-seam[0].y<=1.00002,"straight clipped seams never bend or stretch with transition")
	check(Neighborhood.SHELTER_BOARDING.size.x-Neighborhood.KERB_WIDTH>=.88,"kerb leaves a full pedestrian-width clear boarding bypass")
	check(Neighborhood.stop_kerb.size()<135,"cached kerb samples only curves rather than subdividing entire street")
	for strip in Neighborhood.stop_kerb:
		check(strip.outer[1].y<=Neighborhood.BOARDING_GAP.x or strip.outer[0].y>=Neighborhood.BOARDING_GAP.y,"no kerb top or face crosses flush bus doorway")
		for i in range(2):
			var point:Vector2=strip.outer[i]
			check(is_equal_approx(point.x,Neighborhood.pavement_edges(point.y).y),"kerb preserves existing pavement and road boundary")
			check(is_equal_approx(strip.inner[i].x,point.x-Neighborhood.KERB_WIDTH) and is_equal_approx(strip.inner[i].y,point.y),"kerb cap stays inside paving without drifting grid or widening bay")
			check(strip.drop[i]>=0 and strip.drop[i]<=Neighborhood.KERB_DROP,"road face is bounded beneath original pavement plane")
	for z in [Neighborhood.BOARDING_GAP.x,Neighborhood.BUS_DOOR.y,Neighborhood.BOARDING_GAP.y]:check(is_zero_approx(Neighborhood.kerb_drop(z)),"boarding opening remains genuinely flush")
	for scale in [.86,2.0]:
		var planes=Neighborhood.kerb_planes(KerbProjection.new(scale))
		check(planes.size()==2,"kerb has just two continuous runs split by doorway")
		for plane in planes:
			for surface in [plane.top,plane.face]:
				check(Geometry2D.triangulate_polygon(PackedVector2Array(surface)).size()>0,"filled cap and road face triangulate at both review scales")
			check(plane.top!=plane.face,"kerb top and side are distinct coherent filled planes")
	var still=stop.actors.duplicate(true)
	for invalid in [0.0,-1.0,NAN,INF]:stop.advance(invalid,origin,tile,view)
	check(stop.actors==still and stop.elapsed==0,"pause/invalid delta keeps all people unchanged")
	stop.advance(2,Vector2(100000,100000),tile,view)
	check(stop.actors==still and stop.elapsed==0,"offscreen stop and people freeze")
	var seen={};var obstacles=Stop.obstacles()
	for n in range(14400):
		stop.advance(.25,origin,tile,view)
		for actor in stop.actors:
			seen[actor.state]=true
			check(actor.position.is_finite() and Stop.walkable(actor.position),"hour of routes stays on connected sidewalk/pad or door opening")
			check(actor.position.x<0 and actor.position.y>=-82 and actor.position.y<=82,"presentation never enters cafe or escapes finite pavement")
			if actor.visible:
				for obstacle in obstacles:check(not obstacle.grow(.35).has_point(actor.position),"pedestrian foot clearance from bench/glass/posts/sign")
		check(stop.actors.size()==Stop.COUNT and stop.motion._actors.size()<=Stop.COUNT,"clock never grows actors or animated rigs")
	for state in ["approaching","waiting","boarding","reserve","shuffling","alighting"]:check(seen.has(state),"cycle demonstrates "+state)
	var whole=Stop.new();var sliced=Stop.new();whole.advance(31.75,origin,tile,view)
	for n in range(127):sliced.advance(.25,origin,tile,view)
	for i in range(Stop.COUNT):check(whole.actors[i].position.distance_to(sliced.actors[i].position)<.001 and whole.actors[i].state==sliced.actors[i].state,"frame slicing preserves presentation routes/waits")
	check(before==JSON.stringify({"customers":model.customers,"coins":model.coins,"items":model.items,"owned":model.owned_parcels,"floors":model.floor_finishes}),"stop presentation cannot change customer/land/economy state")
	print("BUS_STOP_RESULT ",JSON.stringify({"checks":checks,"failures":failures}));quit(0 if failures.is_empty() else 1)
