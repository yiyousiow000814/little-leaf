extends CanvasLayer
## One disposable presentation per confirmed Decorate save. No simulation clock,
## music transport, persistence or player preferences are owned by this layer.
const PATH := "res://assets/effects/goldleaf.frames"
const FPS := 30
const COUNT := 312
const DING := 8.59 # The approved sample has 110 ms of lead-in before the burst.
const RESTORE := 9.08
const FINISH := float(COUNT) / FPS

var elapsed := 0.0
var frame_number := -1
var file: FileAccess
var offsets := PackedInt32Array()
var texture: ImageTexture
var effect: ShaderMaterial
var chime: AudioStreamPlayer
var settings
var initial_gain := 0.0
var browser

func start(audio) -> bool:
	settings = audio
	initial_gain = settings.begin_saving_gain()
	file = FileAccess.open(PATH, FileAccess.READ)
	if file == null: return false
	offsets = file.get_buffer((COUNT + 1) * 4).to_int32_array()
	if offsets.size() != COUNT + 1 or offsets[-1] != file.get_length(): return false
	layer = 50
	if OS.has_feature("web"):
		JavaScriptBridge.eval(FileAccess.get_file_as_string("res://web/leaf/saving.js"),true)
		browser = JavaScriptBridge.get_interface("LittleLeafSaving")
	if browser == null: _setup_screen()
	chime = AudioStreamPlayer.new()
	chime.stream = preload("res://assets/audio/sfx/save_ding.wav")
	chime.bus = "SFX"
	add_child(chime)
	return _display(0)

func _setup_screen():
	var screen := ColorRect.new()
	screen.mouse_filter = Control.MOUSE_FILTER_IGNORE
	screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	effect = ShaderMaterial.new()
	effect.shader = preload("res://shaders/saving.gdshader")
	screen.material = effect
	add_child(screen)

func _display(index: int) -> bool:
	if index == frame_number: return true
	var length := offsets[index + 1] - offsets[index]
	if length <= 0 or offsets[index] < (COUNT + 1) * 4: return false
	file.seek(offsets[index])
	var bytes := file.get_buffer(length)
	var t := elapsed - 20.0 / 60.0
	var fade := smoothstep(-0.11, 0.38, t) * (1.0 - smoothstep(8.46, 9.46, t))
	if browser != null:
		if browser.present(Marshalls.raw_to_base64(bytes), fade):
			frame_number = index
			return true
		browser.close()
		browser = null
		_setup_screen()
	effect.set_shader_parameter("veil", fade)
	var image := Image.new()
	if image.load_webp_from_buffer(bytes) != OK: return false
	if texture == null:
		texture = ImageTexture.create_from_image(image)
		effect.set_shader_parameter("frame", texture)
	else:
		texture.update(image)
	frame_number = index
	return true

func advance(delta: float) -> bool:
	var previous := elapsed
	elapsed += delta
	if elapsed >= FINISH or not _display(int(elapsed * FPS)): return false
	if previous < RESTORE:
		var down := 0.5 - 0.5 * cos(PI * minf(elapsed / 0.38, 1.0))
		settings.set_saving_gain(lerpf(initial_gain, -8.0, down))
		if elapsed >= RESTORE: settings.restore_saving_gain()
	if previous < DING and elapsed >= DING and settings.sfx_enabled and settings.sfx_volume > 0:
		chime.play(elapsed - DING)
	return true

func _exit_tree():
	if browser != null: browser.close()
	if settings != null: settings.restore_saving_gain()
