extends SceneTree
## Offline export only. Read installed behavior, including Foundation aliases.
const Model = preload("res://scripts/core/cafe_model.gd")

func _initialize():
	var model = Model.new()
	var rows = []
	for item in model.catalog:
		var key = item.kind
		var role = model.call("service_kind", key) if model.has_method("service_kind") else key
		var size = model.call("furniture_size", key) if model.has_method("furniture_size") else Vector2i.ONE
		if role == key and model.has_method("furniture_art_kind"):
			role = model.call("furniture_art_kind", key)
		if model.is_dining_product(key):
			role = "table_set"
			var parts = model.placement_parts(key, 0, 0, 0)
			size = Vector2i(1 + abs(parts[1].x - parts[0].x), 1 + abs(parts[1].z - parts[0].z))
		rows.append({"kind":key, "role":role, "cells":[size.x, size.y], "live":item.price,
			"hidden":item.get("hidden", false), "pricing":item.get("pricing", {})})
	for key in model.FLOOR_STYLES:
		rows.append({"kind":key, "role":"floor", "cells":[1, 1], "live":model.floor_price(key)})
	print("PRODUCTS ", JSON.stringify(rows))
	quit()
