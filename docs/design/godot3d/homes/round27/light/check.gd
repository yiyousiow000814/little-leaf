extends SceneTree
## #740 6559126a. No extra lights are spawned by the audit.
const Lamps = preload("res://terrain/places/world_lamps.gd")
var failures:=0
var peak:=0
var world
var live
var track:=PackedVector2Array()

func _initialize():call_deferred("run")

func require(ok: bool,reason: String):
	if ok:return
	failures+=1
	push_error(reason)

func count_visible(rig) -> int:
	var count:=0
	for lamp in rig.get_children():
		if lamp is Light3D and lamp.visible:
			count+=1
			require(not lamp.shadow_enabled and lamp in rig.pool,"Shadow or stale pooled light")
	peak=maxi(count,peak)
	require(count<=rig.budget,"Exceeded active lamp budget")
	return count

func distance_to_street(point: Vector2) -> float:
	var d:=INF
	for i in range(1,track.size()):
		d=minf(d,point.distance_to(Geometry2D.get_closest_point_to_segment(point,track[i-1],track[i])))
	return d

func survey():
	var area:=Rect2()
	var first:=true
	for building in JSON.parse_string(FileAccess.get_file_as_string("res://town/station/street.json"))["房子"]:
		var xy:Array=building["门面正中"]
		var point:=Vector2(xy[0],xy[1])
		area=Rect2(point,Vector2.ZERO) if first else area.expand(point)
		first=false
	var path:String=get_script().resource_path.get_base_dir()
	for pt in JSON.parse_string(FileAccess.get_file_as_string(path.path_join("street.json"))):
		track.append(Vector2(pt[0],pt[1]))
	return area.grow(10.)

func view(i: int,uid: int,kind: String):
	var foot:Vector3=live.wall_bases.get(i,live.feet[i])
	var centre:Vector3=live.points[i]
	var wall:bool=live.wall_axes.has(i)
	var axis:Vector3=live.wall_axes.get(i,Vector3.RIGHT)
	world.cam.position=foot+Vector3.UP*1.70+axis*2.
	for extra in world.sky.lights:
		var point:Vector3=extra[0].global_position
		require(Vector2(point.x-foot.x,point.z-foot.z).length()>.25,"Non-pooled overlap "+str(uid))
	var energy:=0.
	for time in [14.,18.8]:
		world.sky.hour=time
		world.sky.advance(0.)
		var count:=count_visible(live)
		if time==14.:
			require(count==0 and not live.dots.visible and live.visible_ground==0,"Daytime lamp "+str(uid))
			continue
		var hit:=0
		for source in live.pool:
			if not source.visible:continue
			var expected:Vector3=centre-Vector3.UP*(.19 if wall else .37)
			if source.position.distance_to(expected)>.01:continue
			hit+=1
			energy=source.light_energy
			if wall:
				require(source is SpotLight3D,"Wall uses omni")
				var facing:Vector3=-source.basis.z
				var rear_limit:float=rad_to_deg(facing.angle_to(axis))+source.spot_angle
				require(facing.y<0. and rear_limit<90.,"Cone crosses mounting wall "+str(uid))
				require(axis.dot(centre-foot)>.15,"Lamp inside wall "+str(uid))
			else:require(source is OmniLight3D,"Freestanding lamp uses spot")
		require(hit==1 and energy>0.,"Missing or duplicate light "+str(uid))
	print(kind," id=",uid," xz=",Vector2(foot.x,foot.z)," 18:48=",snappedf(energy,.001))

func transition(row: Array,walls: Dictionary):
	# Isolate the surveyed mount to distinguish its projection from neighbours.
	var rig=Lamps.new()
	root.add_child(rig)
	rig.setup({"new":[row],"old":[],"wall":walls})
	for trial in [[37.,1.,0.],[41.,.5,.5],[45.,0.,1.],[90.,0.,1.],[142.,0.,1.],[146.,0.,.5],[150.,0.,0.]]:
		rig.update(rig.points[0]+Vector3.RIGHT*trial[0],18.8)
		var ratio:=0.
		for light in rig.pool:
			if light.visible:ratio+=light.light_energy/Lamps.POWER
		require(absf(ratio-trial[1])<.001,"Near source fade "+str(row[10]))
		require(absf(rig.ground_strength-trial[2])<.001,"Ground fade "+str(row[10]))
		require(rig.dots.visible,"Dot group inactive")
		count_visible(rig)
	rig.free()

func changed_lights(items: Array):
	var path:String=get_script().resource_path.get_base_dir()
	var f:=FileAccess.open(path.path_join("changes.csv"),FileAccess.READ)
	f.get_csv_line()
	var by_id:={}
	for i in items.size():
		by_id[int(items[i][10])]=i
	var moved:=0
	var removed:=0
	while f.get_position()<f.get_length():
		var r:=f.get_csv_line()
		if r.size()<8:continue
		var old_map:=Vector2(float(r[2]),float(r[3]))
		var old_foot:=Vector2(float(r[4]),float(r[5]))
		# New row IDs are renumbered. Use geometry, not IDs, to check
		# that neither the old map point nor the old 3D adjustment stayed.
		for foot in live.feet:
			var xz:=Vector2(foot.x,foot.z)
			require(xz.distance_to(old_map)>.01 and xz.distance_to(old_foot)>.01,"Stale lamp "+r[0])
		if r[1]=="":
			removed+=1
			print("removed previous=",r[0]," xz=",old_foot)
			continue
		var id:=int(r[1])
		require(by_id.has(id),"Not installed "+r[1])
		if not by_id.has(id):continue
		var i:int=by_id[id]
		var p:Vector3=live.feet[i]
		var target:=Vector2(float(r[6]),float(r[7]))
		require(target.distance_to(Vector2(p.x,p.z))<=2.003,"Beyond correction allowance "+r[1])
		view(i,id,"relocated")
		moved+=1
		await process_frame
	print("Relocated=",moved," removed=",removed)
	require(moved==15 and removed==9,"Incomplete survey delta")

func run():
	var digest:=FileAccess.get_sha256(Lamps.DATA)
	print("world_lamps.json sha256=",digest)
	var data:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(Lamps.DATA))
	var zone:Rect2=survey()
	var populations:=[0,0]
	var active:=0
	var weak:=0
	var ignored:Array=data.get("skip",[])
	var used:={}
	var items:=[]
	var blocked:=[]
	var counts:={}
	for key in ["new","old"]:
		counts[key]=0
		for row in data[key]:
			if row[10] in ignored:
				blocked.append(Vector2i((Vector2(row[0],row[2])*100.).round()))
				continue
			items.append(row)
			counts[key]+=1
	require(blocked.size()==ignored.size(),"Exclusion list mismatch")
	print("active rows=",counts," excluded IDs=",ignored)
	var station_moves:={10370:Vector2(8472.943,7088.768),10371:Vector2(8434.9,7087.26),10715:Vector2(8250.9,7129.18)}
	var rig=Lamps.new()
	root.add_child(rig)
	rig.setup(data)
	require(data["new"].size()==2703 and data["old"].size()==3965,"Wrong survey version")
	require(items.size()==rig.points.size(),"Inconsistent filtered survey")
	var targets:=[]
	for i in items.size():
		var row:Array=items[i]
		var uid:=int(row[10])
		var foot:Vector3=rig.feet[i]
		require(foot==Vector3(row[0],row[1],row[2]),"Lamp foot diverged "+str(uid))
		require(rig.points[i]==Vector3(row[7],row[8],row[9]),"Lamp offset diverged "+str(uid))
		var point:=Vector2(foot.x,foot.z)
		var xy:=Vector2i((point*100.).round())
		require(not used.has(xy),"Duplicated location "+str(xy))
		used[xy]=true
		if station_moves.has(uid):
			require(station_moves[uid].distance_to(point)<.01,"Station lamp not relocated "+str(uid))
			station_moves.erase(uid)
		rig.update(rig.points[i],18.8)
		count_visible(rig)
		require(rig.nearby.has(i)==(rig.strengths[i]>0.),"Incorrect closest light "+str(uid))
		var state:String=data.wear.get(str(uid),"")
		var intensity:=0. if state=="out" else (.55 if state.begins_with("weak") else 1.)
		var bulb:Vector3=rig.points[i]-Vector3.UP*(.19 if rig.wall_axes.has(i) else .37)
		var powered:=0
		for source in rig.pool:
			if not source.visible or source.position.distance_to(bulb)>.01:continue
			powered+=1
			require(absf(source.light_energy-Lamps.POWER*intensity)<.001,"Wrong night energy "+str(uid))
		require(powered==int(intensity>0.),"Unlit or duplicate active source "+str(uid))
		if rig.strengths[i]>0.:active+=1
		if state.begins_with("weak"):weak+=1
		if rig.wall_axes.has(i):
			var mount:Array=data.wall[str(uid)]
			var arm:Vector3=rig.points[i]-rig.wall_bases[i]
			var axis:Vector3=rig.wall_axes[i]
			var side:float=arm.dot(Vector3.UP.cross(axis))
			require(absf(side)<.01 and absf(mount[1]-rig.points[i].y)<.01,"Fixture centre diverged "+str(uid))
			if mount.size()>5:
				require(absf(arm.dot(axis)-mount[5])<.01,"Bracket length "+str(uid))
			targets.append([i,uid,"wall"])
		elif distance_to_street(point)<=14. or zone.has_point(point):
			if zone.has_point(point):populations[int(uid>=10000)]+=1
			targets.append([i,uid,"shop" if zone.has_point(point) else "street"])
	for location in blocked:require(not used.has(location),"Excluded location occupied "+str(location))
	require(station_moves.is_empty() and not used.has(Vector2i(847331,708843)) and not used.has(Vector2i(843840,708730)) and not used.has(Vector2i(825120,712920)),"Old station lamp location retained")
	require(targets.size()-rig.wall_axes.size()==64,"Station survey coverage")
	require(rig.wall_axes.size()==27,"Wall fixtures")
	require(populations==[3,10],"Missing station lamp")
	print("installed=",items.size()," working=",active," weak=",weak," peak=",peak," wall=",rig.wall_axes.size()," street=",targets.size()-rig.wall_axes.size()," shops [new,old]=",populations)
	for i in rig.wall_axes:transition(items[i],data.wall)
	print("Wall transitions=",rig.wall_axes.size()*7)
	rig.free()
	world=load("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	live=world.sky.world_lamps
	for r in targets:
		view(r[0],r[1],r[2])
		await process_frame
	await changed_lights(items)
	world.queue_free()
	for i in 5:await process_frame
	require(digest==FileAccess.get_sha256(Lamps.DATA),"Lamp index changed during check")
	print("Failures=",failures)
	quit(0 if failures==0 else 1)
