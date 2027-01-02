extends SceneTree
var w
var p
var quay
var walker
var fails:=0
var turns:=0
var steps:=0

func _initialize():run.call_deferred()

func walk(target:Vector3):
	var count:=0
	while true:
		var v=target-walker.foot
		v.y=0.
		if v.length()<.008:return true
		var move=v.limit_length(.065)
		if not walker.advance(move):
			var next=walker.foot+move
			next.y=walker.ground(next)
			walker.probe.transform=Transform3D(Basis.IDENTITY,next+Vector3.UP*.966)
			var hits=w.get_world_3d().direct_space_state.intersect_shape(walker.probe,3)
			print("BLOCK ",walker.foot," -> ",next," target ",target," delta=",next.y-walker.foot.y)
			for h in hits:print(h.collider.get_path())
			fails+=1
			return false
		count+=1
		steps+=1
		if count%18==0:
			w.cam.position=walker.foot+Vector3.UP*walker.EYE
			walker.refresh()
			await physics_frame
		if count>400:
			fails+=1
			return false
	return false

func trip(r):
	var anchor=quay.xyz(r.point)
	var forward=quay.xyz(r.along)
	var normal=quay.xyz(r.water)
	var start=anchor+.8*forward-normal*1.2
	w.cam.position=start+Vector3.UP*1.7
	w.update_lod(true)
	for i in 200:
		quay.tick(w.cam.position,i*.05)
		await process_frame
		if i>75 and not p.waiting_at(w.cam.position):break
	walker.foot=start
	walker.refresh()
	for i in 3:await physics_frame
	walker.foot.y=walker.ground(start)
	var threshold=anchor+.8*forward+1.055*normal
	var bottom=anchor+(r.end-.11)*forward+1.055*normal
	print("STAIR ",r.index," from ",walker.foot," overlays ",quay.coated.size())
	var edge=anchor-forward-normal*.72
	var result=walker.barrier(edge+.41*normal)
	if not result:fails+=1
	print("guard ",result)
	if not await walk(threshold):return
	if not await walk(bottom):return
	print("water ",walker.foot)
	if absf(walker.foot.y-(.55-5.*r.rise))>.004:fails+=1
	if not await walk(threshold):return
	if not await walk(start):return
	print("return ",walker.foot)
	turns+=1

func inspect_gaps():
	var data=FileAccess.open(get_script().resource_path.get_base_dir()+"/openings.csv",FileAccess.READ)
	data.get_csv_line()
	var clear=0
	var guarded=0
	var q=PhysicsShapeQueryParameters3D.new()
	q.collision_mask=16
	q.shape=walker.probe.shape
	while not data.eof_reached():
		var row=data.get_csv_line()
		if row.size()!=9:continue
		var a=Vector3(float(row[2]),float(row[3]),float(row[4]))
		var b=Vector3(float(row[5]),float(row[6]),float(row[7]))
		for f in [-.32,.05,.25,.5,.75,.95,1.32]:
			var pos=a.lerp(b,f)
			var should_block=f<0. or f>1.
			if not should_block:pos=a.lerp(b,clampf(f,.31/a.distance_to(b),1.-.31/a.distance_to(b)))
			q.transform=Transform3D(Basis.IDENTITY,pos+Vector3.UP*.966)
			var hit=false
			for result in w.get_world_3d().direct_space_state.intersect_shape(q):
				if quay.is_ancestor_of(result.collider):hit=true
			if hit!=should_block:
				fails+=1
				print("gap issue ",pos," blocking=",hit)
			elif hit:guarded+=1
			else:clear+=1
	print("rail_collision_checks open=",clear," protected=",guarded)

func run():
	w=load("res://terrain/world.tscn").instantiate()
	w.manual=true
	root.add_child(w)
	w.set_process(false)
	w.sky.hour=22.
	w.sky.rate=0.
	w.sky.advance(0.)
	p=w.get_node("places")
	walker=w.walk
	quay=w.get_node_or_null("night/quay")
	assert(quay!=null)
	w.cam.position=Vector3(23579,8.,13161)
	quay.tick(w.cam.position,0.)
	for r in quay.stairs:await trip(r)
	inspect_gaps()
	var levels=[]
	for preset in ["low","medium","high","best"]:
		root.get_node("Quality").use_preset(preset,false)
		quay.tick(w.cam.position,7.)
		levels.append(quay.peak)
		print(preset," lights=",quay.peak," reflections=",quay.mirror_count)
	assert(levels==[ceili(levels[2]*.25),ceili(levels[2]*.5),levels[2],levels[2]])
	w.sky.rain=1.
	quay.tick(w.cam.position,7.2)
	assert(quay.wet==1.)
	w.sky.rain=0.
	for i in 16:quay.tick(w.cam.position,10.+i*3.)
	assert(quay.wet==0.)
	print("dry after rainfall, reflective overlay=",quay.wet)
	w.sky.hour=12.
	quay.tick(w.cam.position,58.)
	print("day lights=",quay.peak," overlays=",quay.coated.size())
	print("round_trips=",turns," moves=",steps," failures=",fails)
	w.queue_free()
	for i in 6:await process_frame
	quit(fails)
