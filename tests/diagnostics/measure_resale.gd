extends SceneTree
## Independent receipts for the public catalog. No player save or UI.
const Model = preload("res://scripts/core/cafe_model.gd")
const Minimal = preload("res://scripts/minimal_start.gd")

func _initialize():
	var model = Model.new()
	Minimal.apply(model)
	var args=OS.get_cmdline_user_args()
	if not args.is_empty():
		assert(model.enable_economy_review(JSON.parse_string(FileAccess.get_file_as_string(args[0]))))
	model.coins = 100000
	var events = []
	var failures = []
	for product in model.catalog:
		if product.get("hidden", false) or product.kind == "register":
			continue
		for undo in [false, true]:
			var start = model.coins
			var id = model._next_item_id
			var count = model.items.size()
			if undo:
				model.begin_decoration_session()
			if not model.place(product.kind, 6, 5):
				failures.append([product.kind, model.last_error])
				break
			var paid = start - model.coins
			events.append([id, "buy", paid])
			if paid != product.price or not model.remove(id):
				failures.append([product.kind, "price or removal"])
				break
			var wallet = model.coins
			events.append([id, "undo" if undo else "sell", wallet - start + paid])
			if model.remove(id) or wallet != model.coins or model.items.size() != count:
				failures.append([product.kind, "duplicate sale or ownership"])
			if undo:
				model.finish_decoration_session()
			if model.coins > start or model.served != 0 or model.total_earned != 0:
				failures.append([product.kind, "profitable loop or extra payment"])
	print("RESALE ", JSON.stringify({"events":events, "failures":failures, "catalog":model.catalog}))
	quit(0 if failures.is_empty() else 1)
