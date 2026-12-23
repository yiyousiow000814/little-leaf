extends RefCounted
const StarterPreset=preload("res://scripts/gameplay/cafe_starter_preset.gd")
# Public fresh profile is intentionally sparse. Historical fixture reset_new()
# stays available for regression tests; saved restaurants are never replaced.
static func apply(model):
	model.reset_new()
	model.first_guest_pending=true
	model.items.assign(StarterPreset.select_public_furniture(model.items))
	model.rebuild_dining_sets()
	# Keep the original clear side aisle when the starter counter is absent.
	model.Checkout.ensure(model,[],1)
	model.last_event="Your small cafe is ready · Decorate to make it yours"
	model.changed.emit()
