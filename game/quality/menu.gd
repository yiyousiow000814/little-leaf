extends CanvasLayer
## Shared graphics page. The cafe supplies its own preferences owner.
const Page = preload("res://quality/page.gd")
var settings
var page
var backdrop: ColorRect
var previous_mouse := Input.MOUSE_MODE_VISIBLE
var previous_pause := false
var previous_focus: WeakRef
var previous_panel: WeakRef
var samples := PackedInt64Array()
var elapsed := 0
var previous_tick := 0
var prompt: ConfirmationDialog


func _ready():
	layer = 114
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_process(false)
	get_tree().scene_changed.connect(_scene_changed)
	get_viewport().size_changed.connect(_resize)


func preferences():
	if settings == null:
		settings = load("res://scripts/ui/cafe_settings.gd").new()
	return settings


func _world() -> bool:
	var scene = get_tree().current_scene
	return scene is Node3D and not get_viewport().disable_3d and scene.scene_file_path != "res://main.tscn"


func _scene_changed():
	if is_open(): close()
	set_process(false)
	if not _world():
		settings = null
		return
	var prefs = preferences()
	prefs.quality.writer = prefs.save_preferences
	if get_tree().current_scene.scene_file_path != "res://terrain/world.tscn": return
	if DisplayServer.get_name() == "headless" or prefs.performance_prompted: return
	if prefs._capture() or prefs._review_mode() or prefs._forced_quality() or "--script" in OS.get_cmdline_args(): return
	elapsed = 0
	previous_tick = 0
	samples.clear()
	set_process(true)


func is_open() -> bool:
	return is_instance_valid(backdrop)


func _input(event):
	if not event is InputEventKey or not event.pressed or event.echo: return
	if event.keycode not in [KEY_F8, KEY_ESCAPE]: return
	if is_open():
		close()
	elif _world():
		open(preferences())
	elif event.keycode == KEY_F8 and get_tree().current_scene != null and get_tree().current_scene.scene_file_path == "res://main.tscn":
		var owner_settings = get_tree().current_scene.settings_controls
		if owner_settings == null: return
		open(owner_settings)
	else:
		return
	get_viewport().set_input_as_handled()


func open(owner_settings):
	if is_open() or is_instance_valid(prompt): return
	var focus := get_viewport().gui_get_focus_owner()
	previous_focus = weakref(focus) if focus else null
	previous_panel = null
	if is_instance_valid(owner_settings.panel) and owner_settings.panel.visible:
		previous_panel = weakref(owner_settings.panel)
		owner_settings.panel.hide()
	previous_pause = get_tree().paused
	previous_mouse = Input.mouse_mode
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	backdrop = ColorRect.new()
	backdrop.color = Color(0.055, 0.09, 0.075, 0.38)
	backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(backdrop)
	page = Page.new()
	backdrop.add_child(page)
	page.build(owner_settings.quality, owner_settings)
	page.dismissed.connect(close)
	_resize()
	page.close_button.grab_focus.call_deferred()


func _resize():
	if not is_open(): return
	var viewport := get_viewport().get_visible_rect().size
	var requested := (viewport - Vector2(16,16)).min(Vector2(704,840))
	page.size = requested
	# The old horizontal layout can keep a larger minimum width for one
	# container pass after rotating a tablet into portrait orientation.
	if page.size.x > requested.x and requested.x >= 288:
		page.set_deferred("size", requested)
		page.set_deferred("position", ((viewport - requested) * .5).floor())
	page.position = ((viewport - page.size) * .5).floor()
	page.sync()


func close():
	if not is_open(): return
	page.settings.flush_preferences()
	backdrop.hide()
	backdrop.queue_free()
	backdrop = null
	page = null
	get_tree().paused = previous_pause
	Input.mouse_mode = previous_mouse
	if previous_panel and is_instance_valid(previous_panel.get_ref()): previous_panel.get_ref().show()
	if previous_focus and is_instance_valid(previous_focus.get_ref()): previous_focus.get_ref().grab_focus()


# Measure actual presented frame intervals. Exclude loading and time in menus.
func _process(_delta):
	if get_tree().paused or not get_window().has_focus():
		previous_tick = 0
		return
	var now := Time.get_ticks_usec()
	if previous_tick > 0:
		_record_interval(now - previous_tick)
	previous_tick = now


func _record_interval(interval: int):
	elapsed += interval
	samples.append(interval)
	if elapsed < 60000000: return
	set_process(false)
	if _slow(samples, settings.frame_rate) and settings.quality.preset() != "low":
		_offer_lower()
	samples.clear()


func _slow(times: PackedInt64Array, cap: int) -> bool:
	if times.is_empty(): return false
	times.sort()
	var threshold := 25 if cap == 30 else 45
	return times[ceili(.95 * times.size()) - 1] * threshold > 1000000


func _offer_lower():
	if settings.performance_prompted: return
	settings.performance_prompted = true
	settings.save_preferences()
	var zh := TranslationServer.get_locale().begins_with("zh")
	prompt = ConfirmationDialog.new()
	prompt.process_mode = Node.PROCESS_MODE_ALWAYS
	prompt.title = "画面" if zh else "Graphics"
	prompt.dialog_text = "画面有点卡，要调低一档吗？" if zh else "The game seems slow. Lower graphics quality by one level?"
	prompt.ok_button_text = "调低一档" if zh else "Lower quality"
	prompt.cancel_button_text = "保持不变" if zh else "Keep settings"
	prompt.confirmed.connect(_lower)
	prompt.visibility_changed.connect(_prompt_visibility)
	previous_mouse = Input.mouse_mode
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	get_tree().paused = true
	add_child(prompt)
	prompt.popup_centered()


func _prompt_visibility():
	if prompt.visible: return
	get_tree().paused = false
	Input.mouse_mode = previous_mouse
	prompt.queue_free()
	prompt = null


func _lower():
	var q = settings.quality
	var order: Array = q.table.presets.order
	var index := order.find(q.preset())
	if index > 0:
		q.use_preset(order[index - 1])
	elif index < 0:
		# A custom profile may already contain values below the Low preset.
		for key in q.level:
			var floor_level := int(q.table.presets.low[key])
			if q.supported(key) and q.level[key] > floor_level:
				q.choose(key, q.level[key] - 1, false)
		q.save()
