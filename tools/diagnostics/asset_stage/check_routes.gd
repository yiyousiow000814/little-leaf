extends SceneTree
# Scoped and direct queries must agree on weighted costs and deterministic routes.
const Main=preload("res://scripts/main.gd")

func _initialize():
	var game=Main.new()
	var m=game.model
	m.reset_new()
	game.staff_states=[{"pos":Vector2.ZERO}]
	m.begin_routing()
	var table=m.active_routes
	m.end_routing()
	assert(table.builds==1)
	var tested=0
	for z in m.depth:
		for x in m.width:
			var origin=Vector2i(x,z)
			var tree=m.path_tree_from(origin)
			for y in m.depth:
				for col in m.width:
					var target=Vector2i(col,y)
					var route=game._static_tree_route(tree,origin,target)
					assert(route==table.service.route(origin,target))
					assert(table.service.distance(origin,target)==(m.RouteTable.cost(origin,route) if not route.is_empty() else -1))
					if route.size()>1:assert(table.service.next_hop(origin,target)==route[1])
					tested+=1
			for target in [Vector2i(4,5),Vector2i(9,1),Vector2i.ZERO,origin]:
				for offset in [Vector2(.5,.5),Vector2(.53,.5)]:
					game.staff_states[0].pos=Vector2(origin)+offset
					var expected=game._staff_route(0,target)
					m.active_routes=table
					assert(var_to_bytes(expected)==var_to_bytes(game._staff_route(0,target)))
					assert(game._work_route_length(game.staff_states[0],0,origin,target)==(m.RouteTable.cost(origin,expected) if not expected.is_empty() or origin==target else -1))
					m.end_routing()
	var cells=m.items.duplicate(true)
	m.coins+=1
	m._notify()
	m.begin_routing()
	assert(m.active_routes.builds==1)
	m.end_routing()
	m.begin_decoration_session()
	m.items.clear()
	m.navigation_cells()
	assert(m.cancel_decoration_session())
	m.begin_routing()
	assert(table.builds==1 and m.items==cells)
	m.end_routing()
	m.items.clear()
	m.begin_routing()
	assert(m.active_routes.builds==2)
	m.end_routing()
	m.items.assign(cells)
	m.begin_routing()
	assert(m.active_routes.builds==3)
	m.end_routing()
	m.owned_parcels.assign(m.PARCEL_IDS)
	m.items.clear()
	m.begin_routing()
	assert(table.staff.distance(Vector2i(1,0),Vector2i(17,17))==234)
	assert(table.service.distance(Vector2i(0,0),Vector2i(17,17))==238)
	assert(table.staff.distance(Vector2i(1,0),Vector2i(0,0))==-1)
	assert(table.service.distance(Vector2i(-1,0),Vector2i.ZERO)==-1)
	assert(table.bytes==839808)
	m.end_routing()
	var base=table.builds
	var a=Vector2i(3,3)
	var b=Vector2i(4,3)
	m.built_walls.append({"id":1,"x":4,"z":3,"axis":"z","height":"full","material":"original","paid_cost":0})
	m.begin_routing()
	assert(table.builds==base+1 and table.staff.distance(a,b)==30 and table.service.distance(a,b)==30)
	m.end_routing()
	m.built_walls.clear()
	m.begin_routing()
	assert(table.builds==base+2 and table.staff.distance(a,b)==10)
	m.end_routing()
	m.items.append({"id":99,"kind":"stove","x":4,"z":3,"rot":0})
	m.begin_routing()
	var faces=table.faces[99]
	assert(table.builds==base+3 and table.staff.distance(a,b)==-1)
	m.end_routing()
	m.items[0].rot=1
	m.begin_routing()
	assert(table.builds==base+4 and table.faces[99]!=faces)
	m.end_routing()
	m.items[0]=m.items[0].duplicate()
	m._notify()
	m.begin_routing()
	assert(table.builds==base+4)
	print("ROUTE TABLE PASS ",tested," starter pairs, expanded pair bytes ",table.bytes)
	m.end_routing()
	game.staff_states.clear()
	game.people.free()
	game.ui.free()
	game.free()
	quit()
