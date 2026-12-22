extends RefCounted
## steering.py samples both directions at measured distances from the berth.
const Cars=preload("res://scripts/rendering/cafe_car_geometry.gd")
const PathData=preload("res://scripts/rendering/coach_path.gd")
const ARRIVAL=PathData.ARRIVAL
const DEPARTURE=PathData.DEPARTURE
const CELL=Vector2(480,384)
const PIVOT=Vector2(245,268)
const STRIDE=6
const DENSITY=1.2
const STRAIGHT_PIVOT=Vector2(180,240)
const STRAIGHT_SIZE=Vector2(360,336)
# Sample the straight artwork on the same ground pivot as a steering cell.
const STRAIGHT_CROP=Rect2((STRAIGHT_PIVOT-PIVOT/DENSITY)*4.,CELL/DENSITY*4.)
var pages={}
var pending=""

# Recover heading change per tile from the visible front steering angle.
static func yaw_rate(yaw:float,steer:float)->float:
	var a=tan(steer)
	return a/(1.52*(3.274+.813*a)*cos(yaw))

# Signed distance is measured along the street at the fixed rear axle.
# Interpolate its lateral position with the tangent of each baked pose.
static func rear_pose(distance:float)->Vector2:
	var entering=distance<0.
	var samples=ARRIVAL if entering else DEPARTURE
	var offsets=PathData.ARRIVAL_X if entering else PathData.DEPARTURE_X
	var angles=PathData.ARRIVAL_YAW if entering else PathData.DEPARTURE_YAW
	var d=absf(distance)
	if d>=samples[-1]:return Vector2(offsets[-1],0.)
	var i=clampi(samples.bsearch(d),1,samples.size()-1)
	var step=samples[i]-samples[i-1]
	var t=(d-samples[i-1])/step
	var arm=signf(distance)*step/3.
	var offset=bezier_interpolate(offsets[i-1],offsets[i-1]+arm*tan(angles[i-1]),
		offsets[i]-arm*tan(angles[i]),offsets[i],t)
	var wheel=PathData.ARRIVAL_FRONT if entering else PathData.DEPARTURE_FRONT
	var start=angles[i-1]
	var end=angles[i]
	var yaw=bezier_interpolate(start,start+arm*yaw_rate(start,wheel[i-1]),
		end-arm*yaw_rate(end,wheel[i]),end,t)
	return Vector2(offset,yaw)

# Six poses per upload. Retain only the current strip and its neighbour.
# Prefetch in travel order: arrivals count down, departures count up.
func update_page(base:Texture2D,distance:float)->Array:
	var d=absf(distance)
	var approaching=distance<0.
	var distances=ARRIVAL if approaching else DEPARTURE
	var i=clampi(distances.bsearch(d),1,distances.size()-1)
	var paths=[]
	if d<distances[-1]+3.:
		var stem=base.resource_path.get_basename()+("In" if approaching else "Out")
		var block=floori((i if approaching else i-1)/float(STRIDE))
		paths.append(stem+"%02d.png"%block)
		if approaching and block>0:paths.append(stem+"%02d.png"%(block-1))
		if not approaching and block<14:paths.append(stem+"%02d.png"%(block+1))
	if pending!="" and ResourceLoader.load_threaded_get_status(pending)!=ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		pages[pending]=ResourceLoader.load_threaded_get(pending)
		pending=""
	for key in pages.keys():
		if key not in paths:pages.erase(key)
	var moving=d>0. and d<distances[-1]
	var split=i%STRIDE==0
	for path in paths:
		if pages.has(path):continue
		if moving and (path==paths[0] or split):
			if path==pending:
				pages[path]=ResourceLoader.load_threaded_get(pending)
				pending=""
			else:pages[path]=load(path)
		elif pending=="":
			if OS.has_feature("web"):pages[path]=load(path)
			elif ResourceLoader.load_threaded_request(path,"Texture2D")==OK:pending=path
			break
	if not moving:return []
	var first=pages[paths[0]]
	var second=pages[paths[1]] if split else first
	return [second,first,i] if approaching else [first,second,i]

func _notification(what:int):
	if what==NOTIFICATION_PREDELETE and pending!="":
		ResourceLoader.load_threaded_get(pending)

static func cell(i:int)->Rect2:
	return Rect2(Vector2(i%STRIDE,0)*CELL,CELL)

static func steering(distance:float)->Vector2:
	var samples=ARRIVAL if distance<0. else DEPARTURE
	var wheel=PathData.ARRIVAL_FRONT if distance<0. else PathData.DEPARTURE_FRONT
	var d=absf(distance)
	if d>=samples[-1]:return Vector2.ZERO
	var i=clampi(samples.bsearch(d),1,samples.size()-1)
	return Vector2(lerpf(wheel[i-1],wheel[i],inverse_lerp(samples[i-1],samples[i],d)),0.)

static func paint(a,anchor:Vector2,scale:float,straight:Texture2D,pair:Array,distance:float)->Vector2:
	var distances=ARRIVAL if distance<0. else DEPARTURE
	var d=absf(distance)
	var i:int=pair[2]
	var blend=inverse_lerp(distances[i-1],distances[i],d)
	var rect=Rect2(anchor-PIVOT*scale/DENSITY,CELL*scale/DENSITY)
	# Use the actual 4x still at both ends, so sharpness changes continuously
	# even at a crawl. The second sampler clamps to the transparent border.
	if i==1:
		Cars.exposure(a,rect,pair[1],cell(i),straight,STRAIGHT_CROP,1.-blend)
	elif i==distances.size()-1:
		Cars.exposure(a,rect,pair[0],cell(i-1),straight,STRAIGHT_CROP,blend)
	else:
		Cars.exposure(a,rect,pair[0],cell(i-1),pair[1],cell(i),blend)
	return steering(distance)
