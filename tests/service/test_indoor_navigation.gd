extends SceneTree
const Nav=preload("res://scripts/gameplay/cafe_indoor_navigation.gd")
const Reception=preload("res://scripts/gameplay/cafe_indoor_reception.gd")
const Model=preload("res://scripts/core/cafe_model.gd")
var checks=0
var failures=[]
const Walls=preload("res://scripts/gameplay/cafe_walls.gd")

func check(ok:bool,label:String):
	checks+=1
	if not ok:failures.append(label);printerr("FAIL ",label)

func grid(width:int=8,height:int=8)->Dictionary:
	var cells={}
	for z in height:
		for x in width:cells[Vector2i(x,z)]=true
	return {"cells":cells,"solids":{},"edges":{},"wall_supports":{},"barriers":[],"revision":[1]}

func oracle(s:Dictionary,start:Vector2i,goal:Vector2i)->int:
	# Independent Dijkstra frontier: no heuristic, heap or predecessor code.
	if not Nav.open_cell(s,start) or not Nav.open_cell(s,goal):return -1
	var distances={start:0};var visited={}
	while true:
		var best=1000000;var found=false;var at=Vector2i.ZERO
		for cell in distances:
			if not visited.has(cell) and int(distances[cell])<best:best=distances[cell];at=cell;found=true
		if not found:return -1
		if at==goal:return best
		visited[at]=true
		for d in Nav.DIRECTIONS:
			var next:Vector2i=at+d
			if visited.has(next) or not Nav.can_step(s,at,next):continue
			var cost=best+(14 if d.x!=0 and d.y!=0 else 10)
			if not distances.has(next) or cost<int(distances[next]):distances[next]=cost
	return -1

func _initialize():run.call_deferred()
func run():
	var s=grid();var a=Vector2i(0,0);var d=Vector2i(1,1)
	var p=Nav.plan(s,a,Vector2i(3,2))
	check(p.status=="found" and p.cost==38,"N01 mixed route octile cost 38")
	check(absf(p.length-(2*sqrt(2)+1))<.000001,"metric length distinct from 10/14 cost")
	check(Nav.plan(s,a,a).status=="found" and Nav.plan(s,a,a).cost==0,"same cell explicitly found")
	check(Nav.plan(s,a,Vector2i(3,3),0).status=="pending","N13 budget is pending")
	check(Nav.plan(s,Vector2i(-1,0),d).status=="invalid_origin","N03 unowned origin")
	s.solids[d]=true
	check(Nav.plan(s,a,d).status=="invalid_goal","N03 solid endpoint rejected without exception")
	s.solids.clear()
	for side in [Vector2i(1,0),Vector2i(0,1)]:
		s.solids[side]=true;check(not Nav.can_step(s,a,d),"N04 blocked side "+str(side));s.solids.clear()
	s.cells.erase(Vector2i(1,0));check(not Nav.can_step(s,a,d),"N09 unowned diagonal side");s=grid()
	for edge in [[a,Vector2i(1,0)],[a,Vector2i(0,1)],[Vector2i(1,0),d],[Vector2i(0,1),d]]:
		s.edges[Walls.edge_between(edge[0],edge[1])]=true
		check(not Nav.can_step(s,a,d),"N05 each of four cardinal wall edges "+str(edge));s.edges.clear()
	check(Nav.can_step(s,a,d),"N04 clear four edges permits diagonal")
	check(not Nav.can_step(s,a,Vector2i(2,2)),"no multigrid shortcut")
	s.barriers=[Rect2(.95,.95,.1,.1)]
	check(not Nav.can_step(s,a,d),"N06 center sweep blocks corner thickness even if edge flags clear")
	check(Nav.crosses(Rect2(1.0,.95,.1,.2),Vector2(.5,.5),Vector2(1.5,1.5)),"N08 door jamb diagonal sweep")
	check(Nav.crosses(Rect2(0,0,1,1),Vector2(-1,.5),Vector2(2,.5)),"parallel slab sweep")
	check(not Nav.crosses(Rect2(0,0,1,1),Vector2(-1,2),Vector2(2,2)),"parallel slab separation")
	s=grid(2,2);s.solids[Vector2i(1,0)]=true;s.solids[Vector2i(0,1)]=true
	check(Nav.plan(s,a,d).status=="no_path","N03 unreachable distinct from invalid/pending")
	# Deterministic seeded maps, all pairs per map. Verify returned legs separately.
	var rng=RandomNumberGenerator.new();rng.seed=11011
	for trial in 12:
		s=grid(5,5)
		for cell in s.cells:
			if rng.randf()<.18:s.solids[cell]=true
			for direction in [Vector2i.RIGHT,Vector2i.DOWN]:
				if rng.randf()<.08:s.edges[Walls.edge_between(cell,cell+direction)]=true
		for sample in 20:
			var start=Vector2i(rng.randi_range(0,4),rng.randi_range(0,4))
			var goal=Vector2i(rng.randi_range(0,4),rng.randi_range(0,4))
			p=Nav.plan(s,start,goal);var expected=oracle(s,start,goal)
			check((p.status=="found" and p.cost==expected) or (p.status!="found" and expected==-1),"N02 Dijkstra cost seed11011 trial%d pair%d"%[trial,sample])
			check(p==Nav.plan(s,start,goal),"N02 deterministic replay")
			for i in range(1,p.route.size()):check(Nav.can_step(s,p.route[i-1],p.route[i]),"N02 every route leg legal")
	check_live_geometry()
	check_reception_geometry()
	check_reception_aisle()
	print("INDOOR_NAVIGATION_RESULT ",JSON.stringify({"checks":checks,"failures":failures}))
	quit(0 if failures.is_empty() else 1)

func check_live_geometry():
	var model=Model.new()
	model.reset_new()
	model.items.clear()
	var start=Vector2i(5,3)
	var goal=Vector2i(7,5)
	var middle=Vector2i(6,4)
	var guest=Nav.snapshot(model)
	var staff=Nav.snapshot(model,1)
	check(Nav.plan(guest,start,goal).cost==28,"guest floor permits two safe diagonals")
	check(Nav.plan(staff,start,goal).route==[start,middle,goal],"staff floor uses the same safe diagonal route")
	check(Nav.open_cell(guest,Vector2i(0,4)) and not Nav.open_cell(staff,Vector2i(0,4)),"staff and cashier preserve their inner-floor domain")
	var side=Vector2i(6,3)
	model.items.append({"id":100,"kind":"plant","x":side.x,"z":side.y,"rot":0})
	var obstructed=Nav.snapshot(model,1)
	check(Nav.can_step(staff,start,middle),"prior planning snapshot is isolated from a live edit")
	check(not Nav.can_step(obstructed,start,middle),"furniture placement blocks the adjacent diagonal immediately")
	check(Nav.plan(obstructed,start,goal).cost>28,"new route avoids the obstructed corner")
	model.items[0].kind="rug"
	check(Nav.plan(Nav.snapshot(model,1),start,goal).cost==28,"a rug leaves the walking footprint clear")
	check(Nav.plan(Nav.snapshot(model),start,Vector2i(model.MAX_WIDTH-1,model.MAX_DEPTH-1)).status=="invalid_goal","unowned land stays outside routing")
	model.coins=100000
	check(model.place_wall("x",5,4),"fixture installs a real wall across the direct route")
	var closed=Nav.snapshot(model)
	var through=Vector2i(5,4)
	check(not Nav.can_step(closed,start,through),"live wall blocks cardinal transit")
	check(model.place_wall_attachment("door",Walls.identity(model.built_walls[-1]),.5),"fixture cuts a door through the same wall")
	var door=Nav.snapshot(model)
	check(Nav.can_step(door,start,through),"centered cardinal transit clears the door")
	check(not Nav.can_step(door,start,middle),"door crossing stays cardinal through its frame")
	check(Nav.can_step(door,through,Vector2i(6,5)),"turning diagonally is legal once past the door frame")

func check_reception_geometry():
	var model=Model.new()
	model.reset_new()
	var entry:Vector2i=model.boundary_entries()[0].cell
	var snapshot=Nav.snapshot(model)
	var excluded=Reception._protected_cells(model,model.boundary_entries())
	var before=JSON.stringify([model.customers,model.outside_queue,model.items,model.coins,model._next_customer_id])
	var first=Reception.standing_route(model,entry,{})
	check(not first.is_empty(),"a fresh cafe has a reachable indoor waiting spot")
	if first.is_empty():return
	var target:Vector2i=first.waiting_cell
	check(not excluded.has(target) and target.x>0 and first.route[0]==entry and first.route[-1]==target,"standing starts inside the real entrance and clears protected cells")
	check(not model.Checkout.is_door_landing(model,target),"a waiting guest clears the door landing")
	var reached=Nav.reachable(snapshot,entry)
	snapshot.solids[target]=true
	var remaining=Nav.reachable(snapshot,entry)
	check(excluded.keys().all(func(cell):return not reached.has(cell) or remaining.has(cell)),"occupying the waiting spot preserves access to dining and work")
	var second=Reception.standing_route(model,entry,{target:true})
	check(not second.is_empty() and second.waiting_cell!=target,"an existing waiting claim stays out of the next route and destination")
	check(Reception.standing_route(model,Vector2i(-1,0),{}).is_empty(),"an exterior coordinate cannot become a reception entrance")
	check(JSON.stringify([model.customers,model.outside_queue,model.items,model.coins,model._next_customer_id])==before,"planning takes no queue, seat, wallet or identity ownership")

func check_reception_aisle():
	var model=Model.new()
	model.reset_new()
	var entry:Vector2i=model.boundary_entries()[0].cell
	model.items.clear()
	var id=100
	for x in range(model.width):
		for z in range(model.depth):
			if z==entry.y:continue
			var kind="sink" if x==8 and z==entry.y-1 else "plant"
			model.items.append({"id":id,"kind":kind,"x":x,"z":z,"rot":0})
			id+=1
	var approach=Vector2i(8,entry.y)
	var snapshot=Nav.snapshot(model)
	check(Nav.reachable(snapshot,entry).has(approach),"narrow-aisle fixture keeps the sink accessible")
	check(Reception.standing_route(model,entry,{}).is_empty(),"indoor reception never parks a guest in the sole service aisle")
	var pocket=Vector2i(3,entry.y+1)
	model.items.erase(model.item_at(pocket.x,pocket.y))
	var plan=Reception.standing_route(model,entry,{})
	check(plan.get("waiting_cell",Vector2i(-1,-1))==pocket,"opening a side pocket enables safe indoor waiting")
