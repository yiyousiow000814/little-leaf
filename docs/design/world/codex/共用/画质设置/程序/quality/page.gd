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


func build(owner_quality: Node) -> void:
	quality = owner_quality
	zh = TranslationServer.get_locale().begins_with("zh")
	add_theme_stylebox_override("panel", _box(PAPER, 15, 22, EDGE))
	var all := VBoxContainer.new()
	all.add_theme_constant_override("separation", 12)
	add_child(all)
	all.add_child(_text("画面" if zh else "Graphics", 22, TITLE))

	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 10)
	all.add_child(top)
	var name := _text("画质" if zh else "Quality", 17, INK)
	name.size_flags_horizontal = SIZE_EXPAND_FILL
	top.add_child(name)
	custom = _text(_say(quality.table.presets.names.custom), 14, SOFT)
	top.add_child(custom)
	var strip := _strip(top)
	for id in quality.table.presets.order:
		preset_buttons[id] = _option(strip, _say(quality.table.presets.names[id]), quality.use_preset.bind(id), 78)

	var line := ColorRect.new()
	line.color = EDGE
	line.custom_minimum_size.y = 1
	all.add_child(line)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	all.add_child(scroll)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 6)
	scroll.add_child(list)
	for key in quality.table.settings:
		if quality.supported(key):
			_row(list, key)
	quality.changed.connect(func(_keys): sync())
	sync()


func _row(parent: Node, key: String) -> void:
	var row := HBoxContainer.new()
	row.custom_minimum_size.y = 44
	parent.add_child(row)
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
	button.toggle_mode = true
	button.custom_minimum_size = Vector2(wide, 38)
	button.add_theme_font_size_override("font_size", 14)
	var clear := _box(Color.TRANSPARENT, 9, 8)
	var on := _box(GREEN, 9, 8)
	for state in ["normal", "disabled"]:
		button.add_theme_stylebox_override(state, clear)
	button.add_theme_stylebox_override("hover", _box(Color("dfe0c6"), 9, 8))
	for state in ["pressed", "hover_pressed"]:
		button.add_theme_stylebox_override(state, on)
	button.add_theme_stylebox_override("focus", _box(Color.TRANSPARENT, 9, 8, Color("725237")))
	for state in ["font_color", "font_hover_color", "font_focus_color"]:
		button.add_theme_color_override(state, INK)
	for state in ["font_pressed_color", "font_hover_pressed_color"]:
		button.add_theme_color_override(state, Color("fff3d8"))
	button.pressed.connect(func(): action.call(); sync())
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
