extends SceneTree
## Observes the live model in disposable scenes. The offline spatial reference
## owns the expected cell sets, admissibility, geometry and route predicates.
const Model=preload("res://scripts/core/cafe_model.gd")
const Walls=preload("res://scripts/gameplay/cafe_walls.gd")
const DINING_KINDS=["table_set","table_set_cottage","table_set_retro","table_set_refined","table_set_legacy_bench"]

func _initialize() -> void:
	_capture.call_deferred()

func _capture() -> void:
	var revision=OS.get_environment("GEOMETRY_QA_SOURCE_REVISION")
	if revision.length()!=40 or not revision.is_valid_hex_number(false):
		printerr("Spatial capture requires GEOMETRY_QA_SOURCE_REVISION (full Git SHA).")
		quit(2)
		return
	var base=Model.new()
	var floors={
		"initial_owned":_owned(base),
		"initial_finishes":_finish_keys(base),
	}
	base.coins=50000
	floors["buy_front"]=base.buy_parcel("front_0")
	floors["expanded_owned"]=_owned(base)
	floors["expanded_finishes"]=_finish_keys(base)
	var report={
		"capture_kind":"godot-production-spatial-api-v1",
		"source_revision":revision,
		"godot":Engine.get_version_info().string,
		"floor":floors,
		"dining":_dining(),
		"singles":_singles(),
		"clearance":_clearance(),
		"door":_door(),
		"routes":_routes(),
	}
	print("GEOMETRY_SPATIAL_OBSERVATIONS ",JSON.stringify(report,"",true,true))
	quit(0)

func _owned(model) -> Array:
	var cells=[]
	for x in range(-1,19):
		for z in range(-1,19):
			if model.is_floor_owned(Vector2i(x,z)):
				cells.append([x,z])
	return cells

func _finish_keys(model) -> Array:
	var names=model.floor_finishes.keys()
	names.sort()
	return names

func _empty_model():
	var model=Model.new()
	model.items.clear()
	model.dining_sets.clear()
	return model

func _summarize_parts(parts:Array) -> Array:
	var result=[]
	for item in parts:
		result.append([str(item.kind),int(item.x),int(item.z),int(item.rot)])
	return result

func _dining() -> Dictionary:
	var result={}
	var preview_model=_empty_model()
	for kind in DINING_KINDS:
		for turn in range(4):
			var key="%s/%d"%[kind,turn]
			var row={
				"preview":_summarize_parts(preview_model.placement_parts(kind,4,4,turn)),
				"owned_clear":preview_model.can_place(kind,4,4,-1,turn),
			}
			if kind!="table_set_legacy_bench":
				var model=_empty_model()
				model.coins=50000
				row["placed"]=model.place(kind,4,4,turn)
				row["installed"]=_summarize_parts(model.items)
			result[key]=row
	return result

func _singles() -> Dictionary:
	var rows={}
	for definition in Model.new().catalog:
		var kind=str(definition.kind)
		if kind not in ["stove","beverage","sink","counter","bin","plant","lamp","bookshelf","rug","divider"]:
			continue
		for turn in range(4):
			var model=_empty_model()
			model.coins=50000
			var row={
				"preview":_summarize_parts(model.placement_parts(kind,4,4,turn)),
				"edge":model.can_place(kind,4,8,-1,turn),
				"outside":model.can_place(kind,4,9,-1,turn),
			}
			# Test actual staff and guest placement paths separately. Never add
			# the synthetic guest to a model that will be ticked or saved.
			for actor in ["staff","guest"]:
				var decisions=[]
				for point in [Vector2(4.5,4.5),Vector2(3.71,4.5),Vector2(5.31,4.5),
						Vector2(4.5,3.69),Vector2(4.5,5.29),Vector2(5.22,5.22),Vector2(3.8,3.8)]:
					if actor=="guest":model.customers.append({"x":point.x,"z":point.y,"phase":"walking"})
					decisions.append(model.can_place(kind,4,4,-1,turn,[point] if actor=="staff" else []))
					model.customers.clear()
				row[actor]=decisions
			row.placed=model.place(kind,4,4,turn)
			row.installed=_summarize_parts(model.items)
			row.lookup=[]
			row.free=[]
			for z in range(3,6):
				for x in range(3,6):
					row.lookup.append(str(model.item_at(x,z).get("kind","")))
					row.free.append(model.can_place("plant",x,z,-1,0))
			rows["%s/%d"%[kind,turn]]=row
	return rows

func _clearance() -> Dictionary:
	var model=_empty_model()
	var result={
		"dining_unowned_seat":model.can_place("table_set",4,8,-1,0),
		"dining_owned_seat":model.can_place("table_set",4,8,-1,2),
		"plant_body_penetration":model.can_place("plant",6,4,-1,0,[Vector2(7.29,4.5)]),
		"plant_body_clear":model.can_place("plant",6,4,-1,0,[Vector2(7.31,4.5)]),
		"plant_body_corner_clear":model.can_place("plant",6,4,-1,0,[Vector2(7.22,5.22)]),
		"rug_body_overlap":model.can_place("rug",6,4,-1,0,[Vector2(6.5,4.5)]),
	}
	model.items.append({"id":701,"kind":"plant","x":4,"z":5,"rot":0})
	result["dining_occupied_seat"]=model.can_place("table_set",4,4,-1,0)
	result["dining_free_seat"]=model.can_place("table_set",4,4,-1,2)
	return result

func _door() -> Dictionary:
	var model=Model.new()
	var apertures=[]
	for opening in model.wall_openings():
		apertures.append([str(opening.kind),opening.a.x,opening.a.y,opening.b.x,opening.b.y,opening.bottom,opening.top,opening.width])
	var entrances=[]
	for entry in model.boundary_entries():
		entrances.append([entry.cell.x,entry.cell.y,entry.outside.x,entry.outside.y])
	return {
		"apertures":apertures,
		"entrances":entrances,
		"door_grid":model.edge_blocked(Vector2i(-1,5),Vector2i(0,5)),
		"wall_grid":model.edge_blocked(Vector2i(-1,4),Vector2i(0,4)),
		"wall_grid_reverse":model.edge_blocked(Vector2i(0,4),Vector2i(-1,4)),
		"wall_cross":model.segment_blocked(Vector2(-2,4.5),Vector2(2,4.5)),
		"wall_cross_reverse":model.segment_blocked(Vector2(2,4.5),Vector2(-2,4.5)),
		"wall_ends_before_point":model.segment_blocked(Vector2(-2,9.2),Vector2(2,9.2)),
		"door_cross":model.segment_blocked(Vector2(-2,5.5),Vector2(2,5.5)),
		"door_diagonal_into_jamb":model.segment_blocked(Vector2(-2,3.5),Vector2(2,6.25)),
	}

func _routes() -> Dictionary:
	var model=_empty_model()
	model.items.append({"id":701,"kind":"plant","x":3,"z":2,"rot":0})
	model.items.append({"id":702,"kind":"rug","x":6,"z":2,"rot":0})
	var start=Vector2i(2,2)
	var target=Vector2i(7,2)
	var result={
		"surface":model.floor_style,
		"detour":_as_cells(model.path_between(start,target)),
		"blocked_target":_as_cells(model.path_between(start,Vector2i(3,2))),
		"rug_target":_as_cells(model.path_between(start,Vector2i(6,2))),
		"outside_target":_as_cells(model.path_between(start,Vector2i(12,2))),
	}
	for z in range(9):
		model.built_walls.append(Walls.installed("qa-partition:%d"%z,Walls.make("z",4,z),0,0))
	result["closed_partition"]=_as_cells(model.path_between(start,target))
	model.wall_attachments.append({"id":701,"kind":"door","wall_ids":["qa-partition:3"],"offset":0.5,"width":1.0})
	result["open_partition"]=_as_cells(model.path_between(start,target))
	return result

func _as_cells(route:Array) -> Array:
	var cells=[]
	for cell in route:
		cells.append([cell.x,cell.y])
	return cells
