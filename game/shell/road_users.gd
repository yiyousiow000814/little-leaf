extends RefCounted
# All motion in map metres. Lane poses refer to the rear axle, not the body centre.
var routes=JSON.parse_string(FileAccess.get_file_as_string("res://shell/junctions.json"))
var active={}
var parking={}
var junction={}
var host
const STEP=1./30.

func setup(scene):
	host=weakref(scene)
	for key in scene.garage:
		var d=scene.garage[key]
		d.beams=[]
		for side in [-1,1]:
			var light=SpotLight3D.new()
			d.car.add_child(light)
			light.position=Vector3(1.54,.59,.53*side)
			light.rotation=Vector3(-.16,-PI*.5,0.)
			light.light_color=Color("ffe5b0")
			light.spot_angle=33.
			light.spot_range=11.
			light.spot_attenuation=1.38
			light.light_energy=0.
			d.beams.append(light)
		d.red=OmniLight3D.new()
		d.car.add_child(d.red)
		d.red.position=Vector3(-1.84,.46,0)
		d.red.light_color=Color("ff321b")
		d.red.omni_range=1.65
		d.red.light_energy=0.
	reset()

func reset():
	active.clear()
	parking={}
	junction={}
	for d in host.get_ref().garage.values():
		d.car.hide()

func pose(path,s):
	var f=clampf(s/path.length,0.,1.)*(path.points.size()-1)
	var i=mini(int(f),path.points.size()-2)
	var a=path.points[i]
	var b=path.points[i+1]
	return [lerpf(a[0],b[0],f-i),lerpf(a[1],b[1],f-i),lerp_angle(a[2],b[2],f-i)]

func xy(p):
	return Vector2(p[0],p[1])

func project(path,pos):
	var best=INF
	var offset=0
	for i in path.points.size():
		var dist=pos.distance_squared_to(xy(path.points[i]))
		if dist<best:
			offset=i
			best=dist
	return offset*path.length/(path.points.size()-1)

func spawn(key,lane,at,speed):
	var d=host.get_ref().garage[key]
	d.car.show()
	d.path=routes.paths[lane]
	d.s=at
	d.pose=pose(d.path,at)
	d.speed=speed
	d.cruise=speed
	d.trace=[]
	d.states=[]
	d.spin=[0.,0.,0.,0.]
	d.signal=0.
	d.committed=false
	active[key]=d
	return d

func turn(key,lane,approach):
	var path=routes.paths[lane]
	junction={key=key,center=xy(pose(path,path.junction)),priority=lane=="north",side=-1. if lane in ["west","north"] else 1.}
	spawn(key,lane,path.junction-approach,3.88)

func approach_road(key,lane,center,gap,speed):
	var path=routes.paths[lane]
	return spawn(key,lane,project(path,center)-gap,speed)

func park(index,destination,from_rest=false):
	var b=routes.bays[index].duplicate(false)
	var opposite=destination!=b.link
	assert(destination==b.link or destination==str(-int(b.link)))
	if opposite:b.cmd=b.cmd.slice(0,int(b.leave))+b.opposite
	var path=routes.paths[b.link]
	var s=project(path,xy(b.space))
	var d=spawn(b.key,b.link,project(path,xy(b.start)),b.cmd[0][0])
	d.pose=b.start.duplicate()
	parking={key=b.key,bay=b,step=0,center=xy(pose(path,s)),delay=0,exit_lane=destination,opposite=opposite}
	if from_rest:
		# For a second departure the car is already in its exact parked pose.
		for i in int(b.stop):
			var input=b.cmd[i]
			preload("res://traffic/left_traffic.gd").advance(d.pose,input[0]*STEP,input[1],d.spec.B)
		parking.step=int(b.stop)
		d.speed=0.
	var normal=Vector2.from_angle(pose(path,s)[2]).orthogonal()
	parking.side=signf((xy(b.space)-parking.center).dot(normal))

# Signed gap along the other driver's tangent. A departing vehicle no
# longer blocks entry once the back bumper has cleared the conflict area.
func occupied(key,center,seconds):
	for k in active:
		if k==key:continue
		var d=active[k]
		var offset=center-xy(d.pose)
		var ahead=offset.dot(Vector2.from_angle(d.pose[2]))
		if offset.length()<4.4 or (ahead>0. and offset.length()<4.8+d.speed*seconds):return true
	return false

func exit_blocked(d):
	# Measure following traffic on the lane itself. The centre point of the
	# opposite lane is several metres away, especially on a bend.
	for k in active:
		var visitor=active[k]
		if visitor==d:continue
		if visitor.path!=d.path and not parking.opposite:continue
		var gap=project(visitor.path,parking.center)-visitor.s
		if gap < -4.:continue
		var seconds=5.4 if parking.opposite else 3.8
		if gap<4.6+visitor.speed*seconds:return true
	return false

func manoeuvre(d):
	var b=parking.bay
	var i=parking.step
	d.signal=0.
	if i==b.leave and exit_blocked(d):
		parking.delay+=1
		return [0.,0.]
	if i>=b.cmd.size():
		if not parking.has("joined"):
			d.path=routes.paths[parking.exit_lane]
			d.s=project(d.path,xy(d.pose))
			d.cruise=3.45
			parking.joined=true
		var target=pose(d.path,d.s+1.55)
		var heading=preload("res://traffic/left_traffic.gd").steering(d.pose,xy(target),d.spec.B)
		var limit=target_speed(parking.key,d)
		var speed=move_toward(d.speed,limit,(1.22 if limit>d.speed else 2.09)*STEP)
		d.s+=speed*STEP
		return [speed,move_toward(d.steer,heading,.047)]
	var cmd=b.cmd[i]
	d.signal=(1. if i<b.stop or parking.opposite else -1.)*parking.side
	if i>=b.stop and i<b.leave:d.signal=0.
	if i>b.leave and absf(cmd[1])<.05 and cmd[0]>0.:d.signal=0.
	parking.step+=1
	return cmd

func approach_speed(gap):
	# Blend the braking curve into a slow release of the brake at rest.
	return minf(sqrt(3.5*maxf(0.,gap)),maxf(0.,gap*2.))

func target_speed(key,d):
	var desired=minf(d.cruise,approach_speed(d.path.length-d.s-4.2))
	var at=xy(d.pose)
	var fwd=Vector2.from_angle(d.pose[2])
	var yaw=d.pose[2]
	for i in 6:
		var next=pose(d.path,d.s+float(i+1))[2]
		var curvature=absf(wrapf(next-yaw,-PI,PI))
		desired=minf(desired,sqrt(1.94/maxf(.001,curvature)+2.3*i))
		yaw=next
	if junction.get("key")==key:
		var delta=d.path.junction-d.s
		d.signal=junction.side if delta<16. and delta>-5. else 0.
		if junction.priority:d.committed=true
		# Rear axle must stay one front overhang + wheelbase and one
		# opposing half-lane clear, even before the turn starts.
		if delta<15. and not d.committed:
			if delta<8.3 and not occupied(key,junction.center,3.):
				d.committed=true
			elif occupied(key,junction.center,3.):
				desired=minf(desired,approach_speed(delta-7.25))
	for k in active:
		if k==key:continue
		var other=active[k]
		# Use distance along the same lane around corners. From the moment
		# a car merges it also follows the car ahead, even if that car stops.
		if other.path==d.path and (parking.get("key")!=k or parking.has("joined")):
			if other.s>d.s:desired=minf(desired,approach_speed(other.s-d.s-5.8))
			continue
		var dif=xy(other.pose)-at
		if parking.get("key")==k:
			if parking.has("joined"):
				if dif.dot(fwd)>0. and absf(dif.cross(fwd))<1.95:
					desired=minf(desired,approach_speed(dif.dot(fwd)-5.6))
			elif parking.step<parking.bay.release and other.path==d.path:
				# The swept body has to clear the lane, not finish parking.
				# Ease off early only if we'll catch it before that happens.
				var approach=project(d.path,parking.center)-d.s
				var clear_in=(parking.bay.release-parking.step)*STEP
				if approach>0.:
					desired=minf(desired,maxf(0.,approach-6.)/(clear_in+.32))
			elif parking.step>parking.bay.leave:
				var approach=project(d.path,parking.center)-d.s
				if approach>0.:desired=minf(desired,approach_speed(approach-6.))
			continue
		if junction.get("key")==k and not other.committed and cos(other.pose[2]-d.pose[2])<.66:continue
		var alignment=cos(other.pose[2]-d.pose[2])
		if alignment<-.55 and dif.length()<13.:
			desired=minf(desired,3.22+.17*maxf(0.,dif.length()-7.))
		if alignment>.66 and dif.dot(fwd)>0. and absf(dif.cross(fwd))<1.95:
			desired=minf(desired,approach_speed(dif.dot(fwd)-5.6))
	return desired

func tick(t,lights):
	var limits={}
	for k in active:
		if parking.get("key")!=k:limits[k]=target_speed(k,active[k])
	for k in active:
		var d=active[k]
		var cmd
		var lane_pose=null
		if not limits.has(k):cmd=manoeuvre(d)
		else:
			var v=move_toward(d.speed,limits[k],STEP*(1.54 if limits[k]>d.speed else 2.09))
			var ds=v*STEP
			d.s+=ds
			lane_pose=pose(d.path,d.s)
			var dyaw=wrapf(lane_pose[2]-d.pose[2],-PI,PI)
			cmd=[v,atan(d.spec.B*dyaw/ds) if ds>.00001 else 0.]
		var brake=float(absf(cmd[0])<.025 or absf(cmd[0])<absf(d.speed)-.006)
		d.steer=cmd[1]
		d.speed=cmd[0]
		host.get_ref().step_car(d,cmd,lane_pose)
		for lamp in d.beams:lamp.light_energy=lights*3.2
		d.red.light_energy=brake*.48
		var signals=Vector4(lights,brake,float(d.speed<-.001),d.signal*float(fposmod(t,.71)<.37))
		d.car.material_override.set_shader_parameter("lights",signals)
		d.states.append([cmd[0],cmd[1],lights,brake,signals.z,signals.w])
