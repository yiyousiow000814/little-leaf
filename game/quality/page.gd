extends PanelContainer
## The "Graphics" page of the one settings window. Rows come from levels.json.
const INK := Color("4d4a3c")
const SOFT := Color("8b937b")
const GREEN := Color("4f7056")
const TITLE := Color("4d6d56")
const PAPER := Color("f8f2df")
const EDGE := Color("d9dcc4")
const BED := Color("ebe8d2")
const HINTS := {
	"resolution": ["画面不够顺，先调低这个", "Lower this first if the game is not smooth"],
	"textures": ["重新进入游戏后生效", "Takes effect after restarting the game"],
}
## Give the page the autoload. Tests can hand in their own.
var quality: Node
var zh := true
var preset_buttons := {}
var rows := {}
var custom: Label


## Accept the settings owner for both the cafe and the standalone world.
signal dismissed
var settings
var close_button: Button
var choices := {}
var adaptive: Array[BoxContainer] = []
var slider: HSlider
var volume: Label
var scroll: ScrollContainer


func build(owner_quality: Node, preferences = null) -> void:
	quality = owner_quality
	settings = preferences
	zh = TranslationServer.get_locale().begins_with("zh")
	add_theme_stylebox_override("panel", _box(PAPER, 15, 16, EDGE))
	var all := VBoxContainer.new()
	all.add_theme_constant_override("separation", 8)
	add_child(all)
	var title := HBoxContainer.new()
	all.add_child(title)
	var heading := _text("画面" if zh else "Graphics", 22, TITLE)
	heading.size_flags_horizontal = SIZE_EXPAND_FILL
	title.add_child(heading)
	close_button = _option(title, "完成" if zh else "Done", dismissed.emit, 76)
	close_button.toggle_mode = false
	close_button.tooltip_text = "Esc · F8"

	scroll = ScrollContainer.new()
	scroll.size_flags_vertical = SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	scroll.scroll_deadzone = 9
	all.add_child(scroll)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 5)
	scroll.add_child(list)
	if settings != null:
		_section(list, "显示" if zh else "Display")
		var toggle := ["关", "开"] if zh else ["Off", "On"]
		_choices(list, "fullscreen", ["全屏","Fullscreen"], toggle, [false,true], settings.set_fullscreen)
		if not OS.has_feature("web"):
			_choices(list, "vsync", ["垂直同步","VSync"], toggle, [false,true], settings.set_vsync)
		var rates: Array = settings.frame_rates()
		var labels := []
		for cap in rates:
			labels.append(str(cap) if cap else ("不限" if zh else "Unlimited"))
		_choices(list, "frame_rate", ["帧率上限","Frame limit"], labels, rates, settings.set_frame_rate)
		_section(list, "雷雨" if zh else "Thunderstorms")
		_choices(list, "reduce_flashes", ["减少闪光","Reduce flashes"], toggle, [false,true], settings.set_reduce_flashes)
		_sound(list)
		_separator(list)

	var top := _line(list)
	var caption := HBoxContainer.new()
	caption.size_flags_horizontal = SIZE_EXPAND_FILL
	top.add_child(caption)
	caption.add_child(_text("画质" if zh else "Quality", 18, TITLE))
	custom = _text(_say(quality.table.presets.names.custom), 14, GREEN)
	caption.add_child(custom)
	var strip := _strip(top)
	for id in quality.table.presets.order:
		preset_buttons[id] = _option(strip, _say(quality.table.presets.names[id]), quality.use_preset.bind(id), 68)
	_separator(list)
	for key in quality.table.settings:
		if quality.supported(key):
			_row(list, key)
	quality.changed.connect(_quality_changed)
	resized.connect(_fit)
	_fit()
	sync()


func _quality_changed(_keys):
	sync()


func _separator(list):
	var line := ColorRect.new()
	line.color = EDGE
	line.custom_minimum_size.y = 1
	list.add_child(line)


func _section(list, title):
	list.add_child(_text(title, 17, TITLE))


func _line(list) -> BoxContainer:
	var row := BoxContainer.new()
	row.custom_minimum_size.y = 44
	list.add_child(row)
	adaptive.append(row)
	return row


func _fit():
	var compact := size.x < 645
	for row in adaptive:
		row.vertical = compact
		var bed = row.get_child(1)
		bed.size_flags_horizontal = SIZE_EXPAND_FILL if compact else SIZE_SHRINK_END
		if bed is PanelContainer:
			for button in bed.get_child(0).get_children():
				button.custom_minimum_size.x = 0 if compact else button.get_meta("width")
				button.size_flags_horizontal = SIZE_EXPAND_FILL


func _choices(list, key, title, labels, values, action):
	var row := _line(list)
	var label := _text(_say(title), 16, INK)
	label.size_flags_horizontal = SIZE_EXPAND_FILL
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row.add_child(label)
	var strip := _strip(row)
	choices[key] = {}
	for i in values.size():
		choices[key][values[i]] = _option(strip, labels[i], action.bind(values[i]), 66)


func _sound(list):
	var row := _line(list)
	var label := _text("雷声音量" if zh else "Thunder volume", 16, INK)
	label.size_flags_horizontal = SIZE_EXPAND_FILL
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row.add_child(label)
	var controls := HBoxContainer.new()
	controls.custom_minimum_size = Vector2(237, 42)
	row.add_child(controls)
	slider = HSlider.new()
	slider.name = "ThunderVolume"
	slider.accessibility_name = label.text
	slider.size_flags_horizontal = SIZE_EXPAND_FILL
	slider.size_flags_vertical = SIZE_SHRINK_CENTER
	slider.custom_minimum_size.y = 36
	slider.add_theme_stylebox_override("slider", settings._rail(EDGE))
	slider.add_theme_stylebox_override("grabber_area", settings._rail(GREEN))
	var thumb: Texture2D = settings._thumb()
	for state in ["grabber", "grabber_highlight"]:
		slider.add_theme_icon_override(state, thumb)
	controls.add_child(slider)
	volume = _text("", 14, GREEN)
	volume.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	volume.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	volume.custom_minimum_size.x = 50
	controls.add_child(volume)
	slider.value_changed.connect(func(value):
		volume.text = "%d%%" % roundi(value)
		settings.set_thunder_volume(value / 100.))
	slider.drag_ended.connect(func(_changed): settings.flush_preferences())


func _row(parent: Node, key: String) -> void:
	var row := _line(parent)
	var words := VBoxContainer.new()
	words.size_flags_horizontal = SIZE_EXPAND_FILL
	words.alignment = BoxContainer.ALIGNMENT_CENTER
	words.add_theme_constant_override("separation", 0)
	row.add_child(words)
	words.add_child(_text(_say(quality.table.settings[key].name), 16, INK))
	if HINTS.has(key):
		words.add_child(_text(_say(HINTS[key]), 12, SOFT))
	var strip := _strip(row)
	rows[key] = []
	var options: Array = quality.table.settings[key].options
	for i in options.size():
		rows[key].append(_option(strip, _say(options[i]), quality.choose.bind(key, i), 66))


func sync() -> void:
	if settings != null:
		for key in choices:
			var value = settings.is_fullscreen() if key=="fullscreen" else settings.get(key)
			for option in choices[key]:
				choices[key][option].set_pressed_no_signal(value == option)
		slider.set_value_no_signal(settings.thunder_volume * 100.)
		volume.text = "%d%%" % roundi(slider.value)
	var now: String = quality.preset()
	custom.visible = now == "custom"
	for id in preset_buttons:
		preset_buttons[id].set_pressed_no_signal(id == now)
	for key in rows:
		for i in rows[key].size():
			rows[key][i].set_pressed_no_signal(i == quality.level[key])


func _say(pair: Array) -> String:
	return pair[0] if zh else pair[1]


func _text(words: String, size_px: int, color: Color) -> Label:
	var label := Label.new()
	label.text = words
	label.add_theme_font_size_override("font_size", size_px)
	label.add_theme_color_override("font_color", color)
	return label


func _strip(parent: Node) -> HBoxContainer:
	var bed := PanelContainer.new()
	bed.add_theme_stylebox_override("panel", _box(BED, 11, 3))
	bed.size_flags_vertical = SIZE_SHRINK_CENTER
	parent.add_child(bed)
	var strip := HBoxContainer.new()
	strip.add_theme_constant_override("separation", 2)
	bed.add_child(strip)
	return strip


func _option(strip: Node, words: String, action: Callable, wide: int) -> Button:
	var button := Button.new()
	button.text = words
	button.set_meta("width", wide)
	button.toggle_mode = true
	button.custom_minimum_size = Vector2(wide, 38)
	button.add_theme_font_size_override("font_size", 14)
	var clear := _box(Color.TRANSPARENT, 9, 6)
	var on := _box(GREEN, 9, 6)
	for state in ["normal", "disabled"]:
		button.add_theme_stylebox_override(state, clear)
	button.add_theme_stylebox_override("hover", _box(Color("dfe0c6"), 9, 6))
	for state in ["pressed", "hover_pressed"]:
		button.add_theme_stylebox_override(state, on)
	button.add_theme_stylebox_override("focus", _box(Color.TRANSPARENT, 9, 6, Color("725237")))
	for state in ["font_color", "font_hover_color", "font_focus_color"]:
		button.add_theme_color_override(state, INK)
	for state in ["font_pressed_color", "font_hover_pressed_color"]:
		button.add_theme_color_override(state, Color("fff3d8"))
	button.pressed.connect(func():
		action.call()
		if is_inside_tree(): sync())
	strip.add_child(button)
	return button


func _box(fill: Color, corner: int, pad: int, edge := Color.TRANSPARENT) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = fill
	box.set_corner_radius_all(corner)
	box.set_content_margin_all(pad)
	if edge.a > 0.:
		box.border_color = edge
		box.set_border_width_all(1)
	return box
