extends SceneTree

class Fixture extends "res://scripts/main.gd":
	func _load_startup():
		save_writes_suppressed = true
		fresh_start = true
		MinimalStart.apply(model)

var output := ""
var failures := 0
var game: Fixture
var art: Node2D

func _initialize():
	run.call_deferred()

func check(ok:bool, why:String):
	print(("PASS " if ok else "FAIL ")+why)
	if not ok:failures+=1

func ready_atlases()->bool:
	return art.furniture_art.static_atlas.is_ready() and art.head_atlas.is_ready() and art.moving_atlas.is_ready()

func aim(ground:Vector2):
	art.pan_offset=Vector2.ZERO
	art.update_projection(false)
	var target:Vector2=art.camera_play_rect().get_center()+Vector2(0,45)
	art.pan_offset += target-art.iso(ground.x,ground.y)
	art.update_projection()

func frame(label:String)->Image:
	art.queue_redraw()
	await process_frame
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var image:=root.get_texture().get_image()
	if not label.is_empty():check(image.save_png(output.path_join(label+".png"))==OK,"wrote "+label)
	return image

func settled(label:String)->Image:
	var previous:=PackedByteArray()
	var image:Image
	var matches:=0
	for i in range(32):
		image=await frame("")
		var data:=image.get_data()
		if not previous.is_empty() and data==previous:
			matches+=1
		else:
			matches=0
		previous=data
		if matches>=2:
			check(image.save_png(output.path_join(label+".png"))==OK,"stable wrote "+label)
			return image
	check(false,"stable control "+label)
	return image

func set_walker(world:Vector2, heading:Vector2, visible:bool):
	if visible:
		art.street_pedestrians.walkers.assign([{"key":"street_0","appearance":112,"position":world,"heading":heading,"speed":0.0}])
	else:
		art.street_pedestrians.walkers.clear()
	art.street_pedestrians.visible_ambient.clear()
	art.street_pedestrians.previous_visible.clear()
	art.street_pedestrians.active_motion.clear()
	art.street_pedestrians.motion.remove("street_0")
	art.character_facings.erase("street_0")

func distance(a:Color,b:Color)->float:
	return absf(a.r-b.r)+absf(a.g-b.g)+absf(a.b-b.b)

func compare_pixels(label:String, center:Vector2, clean:Image, tree:Image, actor:Image, both:Image, actor_front:bool)->bool:
	var tree_only:=0
	var actor_only:=0
	var tree_box:=Rect2i()
	var actor_box:=Rect2i()
	var mask:=0
	var wins:=0
	var loses:=0
	var r:=Rect2i(Vector2i(center)-Vector2i(100,165),Vector2i(200,190)).intersection(Rect2i(Vector2i.ZERO,both.get_size()))
	for y in range(r.position.y,r.end.y):
		for x in range(r.position.x,r.end.x):
			var base:=clean.get_pixel(x,y)
			var t:=tree.get_pixel(x,y)
			var p:=actor.get_pixel(x,y)
			var v:=both.get_pixel(x,y)
			var pixel:=Vector2i(x,y)
			if distance(base,t)>=.11:
				tree_box=Rect2i(pixel,Vector2i.ONE) if tree_only==0 else tree_box.expand(pixel)
				tree_only+=1
			if distance(base,p)>=.11:
				actor_box=Rect2i(pixel,Vector2i.ONE) if actor_only==0 else actor_box.expand(pixel)
				actor_only+=1
			if distance(base,t)<.11 or distance(base,p)<.11 or distance(t,p)<.13:continue
			mask+=1
			var good:=distance(v,p if actor_front else t)
			var bad:=distance(v,t if actor_front else p)
			if good+.06<bad:wins+=1
			elif bad+.06<good:loses+=1
	print("INDEPENDENT_MASKS ",label," tree=",tree_only," bounds=",tree_box," actor=",actor_only," bounds=",actor_box)
	print("MASK ",label," overlap=",mask," correct=",wins," wrong=",loses)
	return mask>=25 and wins>=int(ceil(mask*.68)) and loses<=int(floor(mask*.22))

func run():
	var args:=OS.get_cmdline_user_args()
	if args.size()!=2:
		printerr("expected OUTPUT_DIR normal|controlled")
		quit(2);return
	output=args[0]
	seed(424242)
	root.size=Vector2i(1280,850)
	game=Fixture.new()
	root.add_child(game)
	art=game.illustration
	game.cafe_intro.finish()
	game.set_process(false)
	game.model.operating_open=false
	game.animation_time=1.0
	for i in range(300):
		if ready_atlases():break
		await frame("")
	check(ready_atlases(),"all three stock atlas paths ready")
	if failures>0:
		quit(2);return
	art.set_process(false)
	art.set_physics_process(false)
	if args[1]=="normal":
		await frame("normal_cafe")
		aim(Vector2(-5.5,4.0))
		await frame("normal_street")
		art.street_pedestrians.advance(1.75)
		await frame("normal_street_advanced")
		aim(Vector2(4.2,-5.1))
		await frame("normal_parking")
	elif args[1]=="controlled":
		await create_timer(.75).timeout
		var places:Array[Vector2]=[Vector2(-13.1,1.5),Vector2(-13.1,-5.5)]
		for index in range(places.size()):
			var ground:Vector2=places[index]
			aim(ground)
			var center:Vector2=art.iso(ground.x,ground.y)
			check(Rect2(Vector2(120,180),Vector2(root.size)-Vector2(240,240)).has_point(center),"oak centered "+str(index))
			art.set_meta("qa_oak",ground)
			art.set_meta("qa_hide_oak",true)
			set_walker(ground,Vector2.DOWN,false)
			var clean:Image=await settled("control_%d_clean"%index)
			art.set_meta("qa_hide_oak",false)
			var tree:Image=await settled("control_%d_tree"%index)
			for side in [-1,1]:
				for direction in [-1,1]:
					var label:="control_%d_%s_%s"%[index,str(side),str(direction)]
					var delta:=float(side)*.18
					var actor_pos:=ground+Vector2(delta,delta)
					set_walker(actor_pos,Vector2(0,direction),true)
					art.set_meta("qa_hide_oak",true)
					var actor:Image=await settled(label+"_actor")
					art.set_meta("qa_hide_oak",false)
					var both:Image=await settled(label+"_both")
					check(compare_pixels(label,center,clean,tree,actor,both,side>0),"native foreground "+label)
	else:
		quit(2);return
	quit(0 if failures==0 else 1)
