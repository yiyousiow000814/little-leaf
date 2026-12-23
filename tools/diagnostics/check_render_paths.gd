extends SceneTree
## In a disposable, imported test project, run with a graphical driver:
## --fixed-fps 30 --audio-driver Dummy --script res://check_render_paths.gd -- --visual-qa --fresh-review
## Engine geometry counts cover the whole scene. Lookup misses and actual
## paint callbacks are separate because retained objects can skip the latter.
const Game = preload("res://scripts/main.gd")

var failed := false

func require(ok: bool, reason: String):
	if not ok:
		failed = true
		push_error(reason)

func _initialize():
	run.call_deferred()

func sample(view, phase: String, frames: int):
	view.frame_signed_stations.clear()
	view.frame_fallbacks.clear()
	view.frame_legacy.clear()
	var item_start: int = view.frame_item_passes
	var shape_start: int = view.frame_geometry
	var primitives := 0
	var calls := 0
	for i in frames:
		await RenderingServer.frame_post_draw
		primitives += RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
		calls += RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
	print("RENDER_PATHS ", JSON.stringify({
		"phase":phase, "frames":frames, "total_primitives":primitives, "total_draw_calls":calls,
		"atlas_items":view.frame_item_passes-item_start, "new_world_shapes":view.frame_geometry-shape_start,
		"signed_stations":view.frame_signed_stations, "misses":view.frame_fallbacks, "legacy":view.frame_legacy
	}))
	require(primitives > 0 and calls > 0, "No submitted geometry during " + phase)
	for key in ["item/sink/item", "item/beverage/item"]:
		require(view.frame_signed_stations.get(key, 0) > 0, phase + " missing " + key)
		require(not view.frame_fallbacks.has(key) and not view.frame_legacy.has(key), phase + " misclassified " + key)

func run():
	var args := OS.get_cmdline_user_args()
	if not ("--visual-qa" in args and "--fresh-review" in args) or DisplayServer.get_name() == "headless":
		push_error("A graphical test project with --visual-qa --fresh-review is required.")
		quit(2)
		return
	root.size = Vector2i(1360,880)
	seed(653)
	var game := Game.new()
	root.add_child(game)
	var view = game.illustration
	if not game.save_writes_suppressed or view.frame_library == null:
		push_error("Inactive test profile or atlas")
		quit(2)
		return
	await sample(view,"startup",45)
	game._toggle_business()
	await sample(view,"open",120)
	view.pan_offset += Vector2(80,25)
	view.zoom *= 1.35
	view.queue_redraw()
	await sample(view,"pan-zoom",20)
	game._toggle_edit()
	await sample(view,"decorate",20)
	# Hold a simulated pointer over the floor, independent of the OS cursor.
	game.set_process(false)
	game.selected_kind = "lamp"
	game.interaction.refresh(view.iso(4.5,4.5))
	require(game.interaction.preview_active and game.interaction.drag_cell == Vector2i(4,4), "Missing lamp preview")
	view.queue_redraw()
	await sample(view,"preview",20)
	var misses: int = view.frame_fallbacks.get("item/lamp/item", 0)
	var paints: int = view.frame_legacy.get("item/lamp/item", 0)
	require(paints > 0 and misses > paints, "Expected a retained preview with fewer paints than misses")
	game.interaction.cancel()
	game._toggle_edit()
	game.set_process(true)
	for i in 30:await RenderingServer.frame_post_draw
	game.queue_free()
	await process_frame
	if not failed:print("RENDER PATHS PASS")
	quit(1 if failed else 0)
