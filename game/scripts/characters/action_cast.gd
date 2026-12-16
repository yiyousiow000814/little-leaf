# A single sample clock, three independently replaceable resources.
# Animation libraries are shared immutable data. Players and prop ownership are instance-local.
extends RefCounted

var _body: AnimationPlayer
var _appearance: AnimationPlayer
var _equipment: AnimationPlayer
var _holder: Node3D
var _current: StringName
var _held := false

static func _player(node: Node3D, library: AnimationLibrary) -> AnimationPlayer:
	var player := AnimationPlayer.new()
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	node.add_child(player)
	player.add_animation_library(&"", library)
	return player

static func _compatible(rig: Node3D, library: AnimationLibrary, required: AnimationLibrary = null) -> bool:
	if not rig or not library or library.get_animation_list().is_empty():
		return false
	for id in library.get_animation_list():
		var action := library.get_animation(id)
		if required:
			if not required.has_animation(id):
				return false
			var main := required.get_animation(id)
			if main.length != action.length or main.loop_mode != action.loop_mode:
				return false
		for track in action.get_track_count():
			var path := action.track_get_path(track)
			var link := rig.get_node_or_null(NodePath(path.get_concatenated_names()))
			if not link:
				return false
			match action.track_get_type(track):
				Animation.TYPE_POSITION_3D, Animation.TYPE_ROTATION_3D:
					if not link is Node3D:
						return false
					if path.get_subname_count() and (not link is Skeleton3D or link.find_bone(path.get_subname(0)) == -1):
						return false
				Animation.TYPE_BLEND_SHAPE:
					if not link is MeshInstance3D or link.find_blend_shape_by_name(path.get_subname(0)) == -1:
						return false
				_:
					return false
	return true

func bind(rig: Node3D, shared: AnimationLibrary, skin: AnimationLibrary = null, sockets: Node3D = null, equipment: AnimationLibrary = null) -> bool:
	if _body or not _compatible(rig, shared):
		return false
	if skin and (not _compatible(rig, skin, shared) or skin.get_animation_list() != shared.get_animation_list()):
		return false
	if (sockets != null) != (equipment != null) or (equipment and not _compatible(sockets, equipment, shared)):
		return false
	_body = _player(rig, shared)
	if skin:
		_appearance = _player(rig, skin)
	if equipment:
		_equipment = _player(sockets, equipment)
		_holder = sockets
		_holder.visible = false
	return true

func sample(action: StringName, seconds: float, holds_item: bool) -> bool:
	if not _body or not is_finite(seconds) or seconds < 0.0 or not _body.has_animation(action) or \
			(holds_item and (not _equipment or not _equipment.has_animation(action))):
		clear()
		return false
	if action != _current:
		_body.play(action)
		if _appearance:
			_appearance.play(action)
	if holds_item and (not _held or action != _current):
		_equipment.play(action)
	_body.seek(seconds, true)
	if _appearance:
		_appearance.seek(seconds, true)
	if holds_item:
		_equipment.seek(seconds, true)
	elif _held:
		_equipment.stop()
	if _holder and holds_item != _held:
		_holder.visible = holds_item
	_current = action
	_held = holds_item
	return true

func clear() -> void:
	if _holder:
		_holder.visible = false
	for player in [_body, _appearance, _equipment]:
		if player:
			player.stop()
	_current = &""
	_held = false
