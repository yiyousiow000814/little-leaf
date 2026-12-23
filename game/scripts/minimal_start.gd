extends RefCounted

# Only fresh profiles and the read-only recovery screen use this preset.
static func apply(model):
	model.reset_new(true)
