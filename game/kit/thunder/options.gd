extends CanvasLayer
## Use in the independent 3D review scenes that have no game menu yet.
## Only save controls the player changed, never overrides from a capture.
const STORE="user://thunder.cfg"
var preferences=ConfigFile.new()
var calendar
var window:PanelContainer
var dragging:=false


func setup(driver):
	calendar=driver
	layer=7
	name="ThunderSettings"
	if FileAccess.file_exists(STORE):preferences.load(STORE)
	var args=OS.get_cmdline_user_args()
	if not args.has("--dim") and not args.has("--reduced-flashes"):
		calendar.reduced=bool(preferences.get_value("weather","reduce",false))
	if not Array(args).any(func(s):return s.begins_with("--thunder-volume=")):
		calendar.volume=clampf(float(preferences.get_value("weather","volume",1.)),0.,1.)


func _save(key:String,value):
	preferences.set_value("weather",key,value)
	if preferences.save(STORE)!=OK:push_warning("Could not save weather options")
	if is_instance_valid(calendar.storm):
		calendar.storm.reduced_flashes=calendar.reduced
		calendar.storm.thunder_volume=calendar.volume


func _build():
	window=PanelContainer.new()
	add_child(window)
	window.position=Vector2(18,18)
	var margin=MarginContainer.new()
	for side in ["left","right","top","bottom"]:margin.add_theme_constant_override("margin_"+side,14)
	window.add_child(margin)
	var box=VBoxContainer.new()
	margin.add_child(box)
	var chinese=TranslationServer.get_locale().begins_with("zh")
	var title=Label.new()
	title.text="雷雨设置   ·   F8" if chinese else "Thunderstorm   ·   F8"
	box.add_child(title)
	var reduced=CheckButton.new()
	reduced.text="减少闪光" if chinese else "Reduce flashes"
	reduced.button_pressed=calendar.reduced
	reduced.toggled.connect(func(on):
		calendar.reduced=on
		_save("reduce",on))
	box.add_child(reduced)
	var label=Label.new()
	label.text="雷声音量" if chinese else "Thunder volume"
	box.add_child(label)
	var volume=HSlider.new()
	volume.custom_minimum_size=Vector2(228.,28.)
	volume.min_value=0.
	volume.max_value=1.
	volume.step=.01
	volume.value=calendar.volume
	volume.drag_started.connect(func():dragging=true)
	volume.value_changed.connect(func(v):
		calendar.volume=v
		if is_instance_valid(calendar.storm):calendar.storm.thunder_volume=v
		if not dragging:_save("volume",v))
	volume.drag_ended.connect(func(changed):
		dragging=false
		if changed:_save("volume",calendar.volume))
	box.add_child(volume)
	window.hide()


func _unhandled_key_input(event:InputEvent):
	if event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_F8:
		if not window:_build()
		window.visible=not window.visible
		get_viewport().set_input_as_handled()
