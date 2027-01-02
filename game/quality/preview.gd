extends RefCounted

## Use the current screen sample count for the one-frame pipeline preview.
## Registering a full game screen here would also allocate a lamp atlas.
static func match_samples(preview: SubViewport, screen_view: Viewport) -> void:
	preview.msaa_3d = screen_view.msaa_3d
