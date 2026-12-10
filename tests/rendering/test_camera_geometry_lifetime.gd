extends SceneTree

const Background = preload("res://scripts/rendering/cafe_background_cache.gd")
const Body = preload("res://scripts/rendering/cafe_native_draw_node.gd")
const Shape = preload("res://scripts/rendering/cafe_shape_2d.gd")
const BodyGeometry = preload("res://scripts/rendering/scalable_body_geometry.gd")

class TestGame extends "res://scripts/main.gd":
	func _load_startup():
		save_writes_suppressed = true
		fresh_start = true
		model = Model.new()
		MinimalStart.apply(model)
	func _save(): return true
	func _setup_music(): pass

var checks = 0
var failures = []

func check(ok: bool, label: String):
	checks += 1
	if not ok:
		failures.append(label)
		push_error(label)

func _initialize(): run.call_deferred()

func run():
	root.size = Vector2i(1278, 1222)
	var game = TestGame.new()
	root.add_child(game)
	game.set_process(false)
	game.cafe_intro.finish()
	game.paused = true
	var artist = game.illustration
	artist.set_process(false)
	for tween in get_processed_tweens(): tween.kill()
	artist.update_projection()
	artist.ground_art.prepare(game.model)
	artist._presentation_offset = Vector2.ZERO
	artist._art_transform = Transform2D.IDENTITY
	var cache = Background.new()
	check(cache.update(artist), "initial background is eligible")
	var builds = cache.rebuilds
	var retained = cache.meshes.duplicate()
	for scale in [.7, 1.15, 2.0, 4.0, 13.0, .7]:
		artist.zoom = scale
		artist.tile = Vector2(39, 19.5) * artist.ui_scale * scale
		artist.origin += Vector2(43, -17)
		check(cache.update(artist), "camera update remains eligible")
		check(cache.rebuilds == builds, "pan and zoom reuse background geometry")
		check(cache.meshes == retained, "camera motion preserves mesh resources")
	cache.release()
	check(not cache.canvas.is_valid() and cache.meshes.is_empty(), "release clears retained resources")
	check(cache.previous_scale == -1.0 and cache.previous_grass == null and cache.material == null,
		"release clears transform and material state")
	check(cache.update(artist), "released cache can be reused at the same camera pose")
	check(cache.material != null and is_equal_approx(cache.previous_scale, artist.tile.x / 39.0),
		"reuse initializes the shader scale")
	cache.release()

	var invalid = Background.Painter.new()
	invalid.poly([Vector2.ZERO, Vector2.ONE], Color.WHITE)
	check(not invalid.valid and invalid.mesh() == null, "invalid geometry rejects the complete optimized mesh")
	var unsupported = Shape.new()
	unsupported.draw_method = &"draw_rect"
	unsupported.draw_arguments = [Rect2(0, 0, 10, 10), Color.WHITE]
	check(BodyGeometry.build([unsupported], 1).is_empty(), "unsupported command rejects the complete body")
	unsupported.free()
	var appearance = ["torso", "unsupported-regression"]
	check(Body.can_retain_scalable_body(appearance), "new body can attempt retained geometry")
	Body.unsupported_body_shapes[appearance] = true
	check(not Body.can_retain_scalable_body(appearance), "rejected body uses scale-aware native fallback")
	Body.unsupported_body_shapes.erase(appearance)

	# The world and object painters keep independent slots at the same order.
	# Aging either slot must release its CanvasItems without evicting current art.
	var stale := Body.new()
	var stale_child := Shape.new()
	stale.add_child(stale_child)
	var still_current := Shape.new()
	var unused_shape := Shape.new()
	artist.add_child(stale)
	artist.add_child(still_current)
	artist.add_child(unused_shape)
	var frame: int = artist.PACKED_NATIVE_IDLE_FRAMES + 5
	stale.generation = 2
	unused_shape.set_meta(&"generation", 2)
	still_current.set_meta(&"generation", frame)
	artist.native_object_nodes[90000] = stale
	artist.native_world_shapes[90000] = still_current
	artist.native_world_shapes[90001] = unused_shape
	artist._collect_idle_native_nodes(frame)
	check(not artist.native_object_nodes.has(90000), "old native group leaves the painter pool")
	check(not artist.native_world_shapes.has(90001), "old loose command leaves the painter pool")
	check(artist.native_world_shapes.get(90000) == still_current, "current command survives at the same order")
	await process_frame
	check(not is_instance_valid(stale) and not is_instance_valid(stale_child), "retired group releases its child tree")
	check(not is_instance_valid(unused_shape), "retired loose command releases its canvas item")
	artist.native_world_shapes.erase(90000)
	still_current.free()

	artist.queue_redraw()
	await process_frame
	await process_frame
	var prior_slots: Array[Node] = artist.get_children().filter(func(node): return int(node.get_meta(&"native_painter_order", -1)) >= 0)
	check(not prior_slots.is_empty(), "late packed opt-in starts with existing native painter siblings")
	artist.use_packed_actors = true
	artist.queue_redraw()
	await process_frame
	await process_frame
	var target: Node2D = artist._packed_actor_target
	check(target != null and not target.visible, "packed encoder is present and hidden after late opt-in")
	if target != null:
		for slot in prior_slots:
			if is_instance_valid(slot):
				check(target.get_index() < slot.get_index(), "hidden encoder does not shift ranked canvas insertion past an existing painter sibling")
				break

	game.queue_free()
	await process_frame
	print("CAMERA_GEOMETRY_LIFETIME_RESULT ", JSON.stringify({"checks": checks, "failures": failures}))
	quit(0 if failures.is_empty() else 1)
