extends SceneTree
class Fixture extends "res://scripts/main.gd":
	func _load_startup():
		save_writes_suppressed=true
		fresh_start=true
		MinimalStart.apply(model)
var game:Fixture
var art:Node2D
var failures:=0
var checks:=0
var wanted:int
func _initialize():run.call_deferred()
func verify(ok:bool,label:String):
	checks+=1
	print(("PASS " if ok else "FAIL ")+label)
	if not ok:failures+=1
func pos(row:Dictionary)->Vector2:
	return Vector2(float(row.x),float(row.z))
func step(m):
	m._arrival_elapsed=0.0
	m.tick(.05)
	art.update_motion(.05)
func settle_image()->Image:
	var prev:=PackedByteArray()
	var im:Image
	var same:=0
	for i in range(32):
		art.queue_redraw()
		await process_frame
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		im=root.get_texture().get_image()
		var pixels:=im.get_data()
		same=same+1 if not prev.is_empty() and prev==pixels else 0
		prev=pixels
		if same>=2:return im
	verify(false,"stable rendered control")
	return im
func aim(p:Vector2)->Vector2:
	art.pan_offset=Vector2.ZERO
	art.update_projection(false)
	art.pan_offset=art.camera_play_rect().get_center()+Vector2(0,35)-art.iso(p.x,p.y)
	art.update_projection()
	return art.iso(p.x,p.y)
func changed(a:Image,b:Image,region:Rect2i)->int:
	var count:=0
	var r:=region.intersection(Rect2i(Vector2i.ZERO,a.get_size()))
	for y in range(r.position.y,r.end.y):
		for x in range(r.position.x,r.end.x):
			var v:=a.get_pixel(x,y)
			var q:=b.get_pixel(x,y)
			if absf(v.r-q.r)+absf(v.g-q.g)+absf(v.b-q.b)>.11:count+=1
	return count
func capture(label:String,row:Dictionary,preseat:bool,require_visible:bool=true)->int:
	var m=game.model
	var p:=aim(pos(row))
	var bounds:=Rect2i(Vector2i(p)-Vector2i(56,98),Vector2i(112,126))
	var visible:Image=await settle_image()
	var old_index:int=-1
	if preseat:m.indoor_trial={}
	else:
		old_index=m.customers.find(row)
		m.customers.remove_at(old_index)
	var control:Image=await settle_image()
	if preseat:m.indoor_trial=row
	else:m.customers.insert(old_index,row)
	var n:=changed(visible,control,bounds)
	var distant:=changed(visible,control,Rect2i(18,180,100,100))
	print("NATIVE_ACTOR ",label," changed=",n," distant=",distant," id=",row.id," ground=",pos(row))
	if require_visible:verify(n>=45 and n<=4900 and distant<25,label+" actor visible against removed-actor control")
	else:verify(n<=4900 and distant<25,label+" capture is spatially stable")
	return n
func run():
	if DisplayServer.get_name()=="headless":
		quit(2);return
	seed(4972)
	root.size=Vector2i(1280,850)
	game=Fixture.new()
	root.add_child(game)
	art=game.illustration
	game.set_process(false)
	game.cafe_intro.finish()
	for i in range(240):
		if not game.cafe_intro.active:break
		await process_frame
		await RenderingServer.frame_post_draw
	verify(not game.cafe_intro.active,"opaque intro removed before scoring")
	if failures:
		quit(1);return
	game.animation_time=1.0
	art.set_process(false)
	var m=game.model
	m.indoor_trial_enabled=true
	m.first_guest_pending=false
	m.first_guest_start=Vector2.INF
	verify(m.set_operating_open(true) and m._seating_pairs().size()==1,"single diner starter")
	m._spawn_walkers(1)
	for i in range(1500):
		step(m)
		if m.customers.size()==1 and m.customers[0].seated:break
	if m.customers.size()!=1 or not m.customers[0].seated:
		verify(false,"seated incumbent");quit(1);return
	m.cooks=0
	wanted=m._next_customer_id
	m._spawn_walkers(1)
	var street_samples:Dictionary={}
	var max_outside:=0
	var threshold:=false
	var held:=false
	for i in range(1600):
		step(m)
		if m.indoor_trial.is_empty():continue
		var row:Dictionary=m.indoor_trial
		var p:=pos(row)
		if p.y>=0.0 and p.x<0.0 and p.x>-3.1:
			var band:=clampi(floori((-p.x)*2.0),0,6)
			if not street_samples.has(band):
				var coverage:int=await capture("outside_depth_band_"+str(band),row,true,false)
				street_samples[band]=coverage
				max_outside=maxi(max_outside,coverage)
		if not threshold and p.x>=.25 and p.x<=.45 and p.y>=0:
			await capture("just_inside_doorway",row,true)
			threshold=true
		if row.phase=="indoor_wait":
			verify(int(row.id)==wanted and m.customers.size()==1,"held row not added to service")
			await capture("standing_hold",row,true)
			held=true
			break
	verify(street_samples.size()>=3 and max_outside>=45 and threshold and held,"outside actor visible somewhere before threshold; report wall occlusion by band")
	if not held:quit(1);return
	# Model-only settlement mode in this visual replay; no production cashier behavior changed.
	m.customers[0].settlement_mode="legacy"
	m.cooks=1
	var seated:=false
	for i in range(3700):
		step(m)
		for row in m.customers:
			if int(row.id)!=wanted or not bool(row.seated) or row.phase!="ordering":continue
			verify(m.indoor_trial.is_empty(),"same ID promoted without waiting duplicate")
			await capture("seated",row,false)
			seated=true
			break
		if seated:break
	verify(seated,"same guest seated after incumbent vacancy")
	print("NATIVE_INDOOR_SUMMARY ",checks," failures=",failures," exterior_pixels_by_half_cell=",street_samples)
	for player in game.audio_players.values():
		player.stop()
		player.stream=null
	game.settings_controls.sfx_player.stop()
	game.settings_controls.sfx_player.stream=null
	art=null
	game.queue_free()
	game=null
	await process_frame
	await process_frame
	quit(0 if failures==0 else 1)
