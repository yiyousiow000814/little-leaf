extends RefCounted
## Eight-way search on copied floor geometry. Business claims, door admission
## and docking belong to the callers that will consume the route.
const Walls=preload("res://scripts/gameplay/cafe_walls.gd")
const WallCollision=preload("res://scripts/gameplay/cafe_wall_collision.gd")
const Openings=preload("res://scripts/gameplay/cafe_wall_openings.gd")
const DIRECTIONS = [Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT, Vector2i.UP,
	Vector2i(1,1), Vector2i(-1,1), Vector2i(-1,-1), Vector2i(1,-1)]
const MAX_CELLS = 4096
const MAX_ROUTE = 512

static func center(cell:Vector2i)->Vector2:
	return Vector2(cell)+Vector2(.5,.5)

static func open_cell(snapshot:Dictionary,cell:Vector2i)->bool:
	return snapshot.cells.has(cell) and not bool(snapshot.solids.get(cell,false))

static func crosses(rect:Rect2,a:Vector2,b:Vector2)->bool:
	# Inclusive slab sweep. Touching clearance is blocked, including parallel legs.
	var delta=b-a
	var low=0.0
	var high=1.0
	for axis in 2:
		if absf(delta[axis])<.000001:
			if a[axis]<rect.position[axis] or a[axis]>rect.end[axis]:return false
		else:
			var t0=(rect.position[axis]-a[axis])/delta[axis]
			var t1=(rect.end[axis]-a[axis])/delta[axis]
			low=maxf(low,minf(t0,t1))
			high=minf(high,maxf(t0,t1))
			if low>high:return false
	return high>=0.0 and low<=1.0

static func sweep_clear(snapshot:Dictionary,a:Vector2,b:Vector2)->bool:
	if not a.is_finite() or not b.is_finite():return false
	for rect in snapshot.barriers:
		if crosses(rect,a,b):return false
	return true

static func _cardinal_step(snapshot:Dictionary,a:Vector2i,b:Vector2i)->bool:
	return open_cell(snapshot,a) and open_cell(snapshot,b) and not snapshot.edges.has(Walls.edge_between(a,b)) and sweep_clear(snapshot,center(a),center(b))

static func can_step(snapshot:Dictionary,a:Vector2i,b:Vector2i)->bool:
	var delta=b-a
	if absi(delta.x)+absi(delta.y)==1:return _cardinal_step(snapshot,a,b)
	if absi(delta.x)!=1 or absi(delta.y)!=1:return false
	var across=a+Vector2i(delta.x,0)
	var along=a+Vector2i(0,delta.y)
	# A legal door crossing stays straight until the body clears the frame.
	var supports:Dictionary=snapshot.wall_supports
	if supports.has(Walls.edge_between(a,across)) or supports.has(Walls.edge_between(a,along)) or supports.has(Walls.edge_between(across,b)) or supports.has(Walls.edge_between(along,b)):return false
	return _cardinal_step(snapshot,a,across) and _cardinal_step(snapshot,a,along) and _cardinal_step(snapshot,across,b) and _cardinal_step(snapshot,along,b) and sweep_clear(snapshot,center(a),center(b))

static func heuristic(a:Vector2i,b:Vector2i)->int:
	var dx=absi(a.x-b.x);var dz=absi(a.y-b.y)
	return 14*mini(dx,dz)+10*absi(dx-dz)

static func _before(a:Dictionary,b:Dictionary)->bool:
	if a.f!=b.f:return a.f<b.f
	if a.h!=b.h:return a.h<b.h
	if a.cell.x!=b.cell.x:return a.cell.x<b.cell.x
	return a.cell.y<b.cell.y

static func _push(heap:Array,entry:Dictionary):
	heap.append(entry)
	var at=heap.size()-1
	while at>0:
		var parent=(at-1)>>1
		if not _before(heap[at],heap[parent]):break
		heap[at]=heap[parent]
		heap[parent]=entry
		at=parent

static func _pop(heap:Array)->Dictionary:
	var result:Dictionary=heap[0]
	var tail=heap.pop_back()
	if heap.is_empty():return result
	heap[0]=tail
	var at=0
	while at*2+1<heap.size():
		var child=at*2+1
		if child+1<heap.size() and _before(heap[child+1],heap[child]):child+=1
		if not _before(heap[child],heap[at]):break
		heap[at]=heap[child]
		heap[child]=tail
		at=child
	return result

static func _result(status:String,snapshot:Dictionary,expanded:int=0)->Dictionary:
	return {"status":status,"route":[],"cost":0,"length":0.0,"revision":snapshot.get("revision",[]).duplicate(true),"expanded":expanded}

static func plan(snapshot:Dictionary,start:Vector2i,goal:Vector2i,budget:int=MAX_CELLS)->Dictionary:
	if snapshot.cells.size()>MAX_CELLS:return _result("invalid_snapshot",snapshot)
	if not open_cell(snapshot,start):return _result("invalid_origin",snapshot)
	if not open_cell(snapshot,goal):return _result("invalid_goal",snapshot)
	var g={start:0}
	var previous={}
	var heap=[]
	var expanded=0
	var h=heuristic(start,goal)
	_push(heap,{"cell":start,"g":0,"h":h,"f":h})
	while not heap.is_empty():
		var entry=_pop(heap)
		var at:Vector2i=entry.cell
		if int(entry.g)!=int(g[at]):continue # Duplicate queue entries are stale.
		if expanded>=maxi(0,budget):return _result("pending",snapshot,expanded)
		expanded+=1
		if at==goal:
			var route:Array[Vector2i]=[at]
			var seen={at:true}
			while at!=start:
				if not previous.has(at) or route.size()>=MAX_ROUTE:return _result("route_limit",snapshot,expanded)
				at=previous[at]
				if seen.has(at):return _result("invalid_predecessor",snapshot,expanded)
				seen[at]=true
				route.append(at)
			route.reverse()
			var result=_result("found",snapshot,expanded)
			result.route=route
			result.cost=int(entry.g)
			for i in range(1,route.size()):result.length+=center(route[i-1]).distance_to(center(route[i]))
			return result
		for direction in DIRECTIONS:
			var next:Vector2i=at+direction
			if not can_step(snapshot,at,next):continue
			var cost=int(entry.g)+(14 if direction.x!=0 and direction.y!=0 else 10)
			if g.has(next) and cost>=int(g[next]):continue
			g[next]=cost
			previous[next]=at
			h=heuristic(next,goal)
			_push(heap,{"cell":next,"g":cost,"h":h,"f":cost+h})
	return _result("no_path",snapshot,expanded)


static func reachable(snapshot:Dictionary,start:Vector2i)->Dictionary:
	if not open_cell(snapshot,start):return {}
	var reached={start:true}
	var queue:Array[Vector2i]=[start]
	var cursor=0
	while cursor<queue.size():
		var current=queue[cursor]
		cursor+=1
		for direction in DIRECTIONS:
			var next=current+direction
			if reached.has(next) or not can_step(snapshot,current,next):continue
			reached[next]=true
			queue.append(next)
	return reached

static func snapshot(model,min_x:int=0)->Dictionary:
	# Use the current walkability lookup and copy its floor occupancy.
	var solids:Dictionary=model.navigation_cells().duplicate()
	var cells:Dictionary={}
	for z in range(model.MAX_DEPTH):
		for x in range(min_x,model.MAX_WIDTH):
			var cell=Vector2i(x,z)
			if model.is_floor_owned(cell):cells[cell]=true
	var edges:Dictionary={}
	for cell in cells:
		for direction in [Vector2i.RIGHT,Vector2i.DOWN]:
			var next:Vector2i=cell+direction
			if cells.has(next) and model.edge_blocked(cell,next):edges[Walls.edge_between(cell,next)]=true
	var hosts:Array=model.collision_wall_hosts()
	var wall_supports:Dictionary={}
	for host in hosts:
		var horizontal:bool=host.axis=="x"
		var start:Vector2=host.a
		var finish:Vector2=host.b
		var first=int(minf(start.x,finish.x) if horizontal else minf(start.y,finish.y))
		var last=int(maxf(start.x,finish.x) if horizontal else maxf(start.y,finish.y))
		for coordinate in range(first,last):
			var cell=Vector2i(coordinate,int(start.y)) if horizontal else Vector2i(int(start.x),coordinate)
			var adjacent=cell-(Vector2i.DOWN if horizontal else Vector2i.RIGHT)
			wall_supports[Walls.edge_between(cell,adjacent)]=true
	var collision=WallCollision.new(hosts,model.built_walls,model.wall_attachments)
	var barriers:Array[Rect2]=[]
	for segment in collision.segments:
		barriers.append(Openings.segment_rect(segment).grow(WallCollision.BODY_RADIUS))
	var revision:Array=model.navigation_signature()
	revision.append(min_x)
	return {"cells":cells,"solids":solids,"edges":edges,"wall_supports":wall_supports,"barriers":barriers,"revision":revision}
