extends CanvasLayer
## One disposable presentation per confirmed Decorate save. No simulation clock,
## music transport, persistence or player preferences are owned by this layer.
const PATH := "res://assets/effects/goldleaf.frames"
const FPS := 30
const COUNT := 312
const DING := 8.59 # The approved sample has 110 ms of lead-in before the burst.
const FINISH := float(COUNT) / FPS

var elapsed := 0.0
var frame_number := -1
var file: FileAccess
var offsets := PackedInt32Array()
var texture: ImageTexture
var effect: ShaderMaterial
var chime: AudioStreamPlayer
var settings

func start(audio) -> bool:
	settings = audio
	file = FileAccess.open(PATH, FileAccess.READ)
	if file == null: return false
	offsets = file.get_buffer((COUNT + 1) * 4).to_int32_array()
	if offsets.size() != COUNT + 1 or offsets[-1] != file.get_length(): return false
	layer = 50
	var screen := ColorRect.new()
	screen.mouse_filter = Control.MOUSE_FILTER_IGNORE
	screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	effect = ShaderMaterial.new()
	effect.shader = preload("res://shaders/saving.gdshader")
	screen.material = effect
	add_child(screen)
	chime = AudioStreamPlayer.new()
	chime.stream = preload("res://assets/audio/sfx/save_ding.wav")
	chime.bus = "SFX"
	add_child(chime)
	return _display(0)

func _display(index: int) -> bool:
	if index == frame_number: return true
	var length := offsets[index + 1] - offsets[index]
	if length <= 0 or offsets[index] < (COUNT + 1) * 4: return false
	file.seek(offsets[index])
	var image := Image.new()
	if image.load_webp_from_buffer(file.get_buffer(length)) != OK: return false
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
	var t := elapsed - 20.0 / 60.0
	effect.set_shader_parameter("veil", smoothstep(-0.11, 0.38, t) * (1.0 - smoothstep(8.46, 9.46, t)))
	var down := 0.5 - 0.5 * cos(PI * minf(elapsed / 0.38, 1.0))
	var up := 0.5 + 0.5 * cos(PI * clampf((elapsed - 9.08) / 1.18, 0.0, 1.0))
	settings.set_saving_gain(-8.0 * down * up)
	if previous < DING and elapsed >= DING and settings.sfx_enabled and settings.sfx_volume > 0:
		chime.play(elapsed - DING)
	return true

func _exit_tree():
	if settings != null: settings.set_saving_gain(0.0)

