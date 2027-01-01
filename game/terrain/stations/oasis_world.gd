extends "res://terrain/stream_quality.gd"
## The station package owns all its meshes and lifts. The world owns the terrain,
## station approaches, through tracks and the inspection walker's presence.
const HERE=Vector3(14228,85.95,8192)
const ZONE=Rect2(14130,8148,192,98)
var station
var sensor:CharacterBody3D
var minute=-1

func _ready():
	set_process(false)
	set_physics_process(false)

func _stream(eye:Vector3):
	var distance=eye.distance_to(HERE)
	if station:
		if distance>1900.*horizon_scale+300.:
			set_process(false)
			set_physics_process(false)
			get_parent().walk.cast.exclude=[]
			get_parent().walk.probe.exclude=[]
			station.queue_free()
			station=null
		return
	if distance>1900.*horizon_scale+180.:return
	station=load("res://terrain/stations/oasis/station.tscn").instantiate()
	station.position=HERE
	add_child(station)
	sensor=CharacterBody3D.new()
	sensor.collision_mask=0
	var shape=CollisionShape3D.new()
	shape.shape=CapsuleShape3D.new()
	shape.shape.radius=.24
	shape.shape.height=1.8
	sensor.add_child(shape)
	station.add_child(sensor)
	sensor.global_position=HERE-Vector3.UP*40.
	minute=-1
	set_process(true)
	set_physics_process(true)
	_process(0.)

func _physics_process(_dt):
	# Footpath is a ray and shape query walker. Its sensor only overlaps
	# the lift's Areas. Exclude it from all walker support and wall probes.
	var walker=get_parent().walk
	if not walker.enabled:
		sensor.global_position=HERE-Vector3.UP*40.
		return
	var excluded:Array[RID]=[sensor.get_rid()]
	walker.cast.exclude=excluded
	walker.probe.exclude=excluded
	sensor.global_position=walker.foot+Vector3.UP*.9

func _process(_dt):
	var sky=get_parent().sky
	if sky and minute!=floori(sky.hour*60.):
		minute=floori(sky.hour*60.)
		station.set_hour(sky.hour)

static func road(x:float):
	if x<14177.:return lerpf(89.50,88.50,clampf((x-14149.)/28.,0.,1.))
	return lerpf(88.50,87.75,clampf((x-14177.)/13.,0.,1.))

static func grade(world,origin:Vector2i,im:Image):
	var clip=Rect2i(13895,8152,557,93).intersection(Rect2i(origin,Vector2i(769,769)))
	if not clip.has_area():return
	var lut=FileAccess.get_file_as_bytes("res://terrain/stations/oasis_track.bin").to_float32_array()
	for x in range(clip.position.x,clip.end.x):
		for z in range(clip.position.y,clip.end.y):
			var at=Vector2i(x,z)-origin
			var pos=((x-13895)*93+z-8152)*2
			var weight=lut[pos+1]
			if weight<=0.:continue
			var base=world.height_at(x,z)
			im.set_pixelv(at,Color(lerpf(im.get_pixelv(at).r,lut[pos]-base,weight),0,0))

static func clear_old(batch,box:AABB,kind:int):
	if not ZONE.intersects(Rect2(box.position.x,box.position.z,box.size.x,box.size.z).grow(1.)):return
	if kind==0:
		# One cell, exactly 116 and 16611, including the skyline substitute.
		if absf(box.position.x-14202.86)<.05 and absf(box.position.z-8171.46)<.05:batch.clear()
		return
	if kind==3:
		for trees in batch.values():
			for j in range(trees.size()-1,-1,-1):
				var p=trees[j]
				if Rect2(14188,8163,81,30).has_point(Vector2(p[0],p[2])):trees.remove_at(j)
		return
	for j in range(batch.size()-1,-1,-1):
		var item=batch[j]
		if item.size()!=2 or not item[0] is Array or item[0].size()!=Mesh.ARRAY_MAX:continue
		var a=item[0]
		if a[Mesh.ARRAY_INDEX]!=null:continue
		var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var keep=PackedInt32Array()
		for i in range(0,v.size()-2,3):
			var mid=(v[i]+v[i+1]+v[i+2])/3.
			var p=Vector2(mid.x,mid.z)
			if Rect2(14150,8191,156,47).has_point(p) or Rect2(14187,8171,87,22).has_point(p):continue
			# Keep the northern path. The old access road continued to the
			# middle of the plaza. Trim its entire cross section at the edge.
			var path=mid.x>14225. and mid.z<8164. and absf(mid.x-14228.+(mid.z-8168.)*.88)<3.
			if not path and Rect2(14190,8156,79,16).has_point(p) and minf(v[i].x,minf(v[i+1].x,v[i+2].x))>=14190.:continue
			for k in range(i,i+3):
				var q=v[k]
				if path and q.z>8153.:
					var t=clampf((q.z-8153.)/10.,0.,1.)
					v[k].x=q.x-4.4*t
					v[k].z=minf(q.z,8163.)
					v[k].y-=.15*t
				elif q.x>=14149. and q.x<14214. and absf(q.z-8160.1-(q.x-14149.)*.1)<7.8:
					var x=minf(14190.,q.x)
					var t=smoothstep(14177.,14190.,x)
					var base=lerpf(89.5,88.4,clampf((q.x-14149.)/39.5,0.,1.))-.03*maxf(0.,q.x-14188.5)
					v[k].x=x
					var side=q.z-8160.1-(q.x-14149.)*.1
					# Pull the south curb around the planted date palm at 14182,8168.
					var bend=1.-smoothstep(0.,6.,absf(x-14182.))
					v[k].z=lerpf(q.z,8167.15+side*.53,t)-bend*(1.62+side*.27)
					v[k].y=road(x)+(q.y-base)-t*(.02+.12*smoothstep(4.1,4.6,absf(side)))
				keep.append(k)
		if keep.is_empty():batch.remove_at(j)
		else:
			a[Mesh.ARRAY_VERTEX]=v
			if keep.size()<v.size():a[Mesh.ARRAY_INDEX]=keep
