extends SceneTree
## Data and ownership checks only. Never display proxy character art.
const Frames = preload("res://scripts/rendering/asset_frames.gd")
const RegionSprite = preload("res://scripts/rendering/atlas_sprite.gd")
const Static = preload("res://scripts/rendering/furniture_static_atlas.gd")
const Baked = preload("res://scripts/rendering/cafe_prebaked_atlas.gd")

func _initialize():
	_check.call_deferred()

func _check():
	var atlas := Static.new()
	assert(Baked.try_load(atlas,"furniture",atlas.size))
	var lib := Frames.new()
	assert(lib.from_static(atlas,"bookshelf"))
	assert(lib.from_static(atlas,"lamp"))
	assert(lib.assets.lamp.directions[0].idle.sample(0)[0].cell == lib.assets.lamp.directions[3].idle.sample(0)[0].cell)
	assert(not lib.from_static(atlas,"lamp"))
	var sprite := RegionSprite.new()
	var cell = lib.assets.bookshelf.directions[0].idle.sample(0)[0].cell
	for i in 1200:
		var current = lib.assets.bookshelf.directions[i % 4].idle.sample(0)[0].cell
		current.bind_to(sprite)
		assert(sprite.texture == atlas.texture and sprite.region_rect == current.region)
		assert(sprite.offset * sprite.scale == current.bounds.position)
		assert(current.bounds == atlas.bounds("bookshelf") and sprite.region_filter_clip_enabled)
	assert(not cell.covers(cell.bounds.end))
	var opaque := false
	var gap := false
	for y in range(-79,15):
		for x in range(-25,25):
			if cell.covers(Vector2(x,y)):opaque = true
			else:gap = true
	assert(opaque and gap)
	sprite.free()
	# Use real decoded atlas bytes only to exercise the data path, outside
	# the scene tree. No rig, painted sprite, generated artwork or game save.
	var image = atlas.texture.get_image().get_region(Rect2i(cell.region))
	var region := Rect2(Vector2.ZERO,image.get_size())
	var spec := {"region":region,"pivot":Vector2(5,9),"pixels_per_unit":2.0,"anchors":{"reach":Vector2(7,5)}}
	var page := {"png":image.save_png_to_buffer(),"cells":{"a":spec,"b":spec}}
	var steps := []
	for id in ["a","b"]:
		steps.append({"duration":.5,"layers":[{"slot":"body","cell":id},{"slot":"coat","cell":id},{"slot":"paw","plane":"reach","attach":"reach","cell":id}]})
	var clip := {"clock":"progress","steps":steps}
	var direction := {"idle":clip,"seated/eating/art_shirt=test":clip,
		"walking/art_shirt=test/art_hat=cap/art_tool=tray/payload=drink/role=waiter":{"steps":steps,"clock":"stride"},
		"standby":{"steps":steps,"clock":"seconds"}}
	var definition := {"id":"test","version":1,"footprint":Vector2i.ONE,"directions":[direction,direction,direction,direction]}
	var pack := {"format":1,"pages":[page],"assets":[definition]}
	var test := Frames.new()
	assert(test.load_pack(pack))
	assert(test.cells.a.texture==test.cells.b.texture and test.cells.a.anchors.reach==Vector2(1,-2))
	var seq = test.assets.test.directions[0].idle
	assert(seq.sample(.499)[0].cell == test.cells.a and seq.sample(.5)[1].cell == test.cells.b)
	assert(seq.sample(1.0)[2].cell == test.cells.b)
	var guest := {"art_species":"test","art_shirt":"test"}
	var staff := {"art_species":"test","art_shirt":"test","art_hat":"cap","art_tool":"tray","role":"waiter"}
	for i in 1200:
		var turn := i%4
		var layers := test.actor_layers(guest,false,turn>=2,turn%2==1,"eating",false,true,"none",.5,0,0)
		assert(is_same(layers,test.assets.test.directions[turn]["seated/eating/art_shirt=test"].frames[1]))
		assert(layers[0].cell==layers[1].cell and layers[1].cell==layers[2].cell)
		assert(test.actor_layers(staff,true,turn>=2,turn%2==1,"idle",true,false,"drink",0,.5,0)[2].cell==test.cells.b)
	assert(test._actor_clips.size()==8)
	assert(test.actor_layers({"art_species":"test"},false,false,false,"standby",false,false,"none",0,0,1.5)[0].cell==test.cells.b)
	staff.art_hat = "missing"
	assert(test.actor_layers(staff,true,false,false,"idle",true,false,"drink",0,.5,0).is_empty())
	guest.art_shirt = "test/art_hat=cap"
	assert(test.actor_layers(guest,false,false,false,"eating",false,true,"none",.5,0,0).is_empty())
	assert(test._actor_clips.size()==9)
	var bad = definition.duplicate(true)
	bad.directions.pop_back()
	assert(not Frames.new().load_pack({"format":1,"pages":[page],"assets":[bad]}))
	spec.region.position.x = -1
	assert(not Frames.new().load_pack(pack))
	spec.region.position.x = 0
	var original = test.cells.a
	var count := test.pixels
	var clip_steps := test.steps
	page.cells = {"additional":spec}
	for i in 3:
		assert(not test.load_pack({"format":1,"pages":[page],"assets":[bad]}))
		assert(test.cells.a == original and not test.cells.has("additional"))
		assert(test.steps == clip_steps and test.pixels == count and test.assets.size() == 1)
	assert(seq.sample(.5)[2].cell == test.cells.b)
	var weak: WeakRef = weakref(original.texture)
	original = null
	seq = null
	test = null
	assert(weak.get_ref() == null)
	print("SHARED FRAMES PASS")
	quit()
