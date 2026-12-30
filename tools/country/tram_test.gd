extends SceneTree
## Exercise both arrival orders and two waiting tokens, without spawning vehicles.
func _initialize():
	check.call_deferred()

func check():
	if not OS.is_debug_build():
		push_error("Use a debug build to run assertions")
		quit(1)
		return
	var tram = preload("res://terrain/tram/main.gd").new()
	root.add_child(tram)
	var indices := 0
	for tile in tram.pages:
		var node = tram.load_tile(tile)
		for surface in node.mesh.get_surface_count():
			indices += node.mesh.surface_get_array_index_len(surface)
		node.free()
	assert(tram.pages.size()==45 and indices>0)
	tram.focus(Vector3(25410.,12.,10350.))
	assert(tram.active.size()>0)
	print("tiles ",tram.pages.size()," triangles ",indices/3," crossroad ",tram.active.size())
	tram.focus(Vector3.ZERO)
	assert(tram.active.is_empty())
	var signal_box = tram.interlock
	assert(signal_box.sections.size() == 6)
	for k in signal_box.sections:
		var section := int(k)
		for first in 2:
			var bounds: Array = signal_box.sections[k][first]
			var far: Array = signal_box.sections[k][1-first]
			var entry := float(bounds[0])-7.
			var leave := float(bounds[1])+7.
			var opposite := float(far[1])+7.
			assert(signal_box.allow(section, first, 11, entry-1., entry))
			assert(not signal_box.allow(section, 1-first, 22, opposite+1., opposite))
			assert(not signal_box.allow(section, first, 33, entry-1., leave+2.))
			assert(signal_box.allow(section, first, 11, entry, leave-1.))
			assert(signal_box.allow(section, first, 11, leave-1., leave-1.))
			assert(signal_box.allow(section, first, 11, leave-1., leave))
			assert(not signal_box.allow(section, 1-first, 22, opposite+1., opposite))
			assert(signal_box.allow(section, first, 11, leave, leave+.01))
			assert(not signal_box.allow(section, first, 33, entry-1., entry))
			assert(signal_box.allow(section, 1-first, 22, opposite+1., opposite-.1))
			assert(signal_box.allow(section, 1-first, 22, opposite-.1, opposite+.1))
			assert(signal_box.allow(section, first, 33, entry-1., leave+.1))
			assert(signal_box.owners.is_empty())
			assert(signal_box.waiting[section].is_empty())
		print("PASS ",section," both queues; 14m clearance and reversal")
	quit()
