extends "res://tests/diagnostics/measure_investments.gd"
## Observation only. Never discard a warm result on subcell movement.
const JOURNEY="res://tests/building/storage_workstation_journey.gd"
var journey
var trace=[]
var journal:FileAccess
var states:FileAccess

class Observed extends Fixture:
	var calls=0
	var hits=0
	var fingerprint=0
	var tick=0
	var watch=-1

	func _work_route_length(staff:Dictionary,staff_index:int,from:Vector2i,cell:Vector2i,frame_claims:Dictionary={})->int:
		assert(staff_index>=-1 and staff_index<staff_states.size())
		if staff_index>=0:assert(is_same(staff,staff_states[staff_index]))
		var geometry=frame_claims.get("route_geometry")
		if geometry==null:geometry=model.navigation_signature()
		var warm=staff.get("work_route_key",[])==[geometry,from] and staff.work_route_lengths.has(cell)
		var previous=staff.work_route_lengths[cell] if warm else null
		if tick==watch:
			print("ROUTE_ENTER ",[tick,calls,staff_index,staff.pos,staff.job_kind,from,cell,previous,geometry])
		var result=super._work_route_length(staff,staff_index,from,cell,frame_claims)
		assert(staff.work_route_key==[geometry,from] and staff.work_route_lengths.has(cell))
		assert(typeof(staff.work_route_lengths[cell])==TYPE_INT and staff.work_route_lengths[cell]==result)
		assert(result>=-1 and result<=model.MAX_WIDTH*model.MAX_DEPTH)
		if warm:
			assert(result==previous)
			hits+=1
		else:
			var path=_staff_route(staff_index,cell) if staff_index>=0 else _static_service_path(from,cell)
			assert(result==(path.size() if not path.is_empty() or from==cell else -1))
		fingerprint=hash([fingerprint,tick,staff_index,from,cell,warm,result])
		calls+=1
		if tick==watch:print("ROUTE_EXIT ",[tick,calls,result])
		return result

func make_fixture():
	if ResourceLoader.exists(JOURNEY):
		journey=load(JOURNEY)
		assert(journey!=null)
	journal=FileAccess.open("user://route.jsonl",FileAccess.WRITE)
	states=FileAccess.open("user://route-states.jsonl",FileAccess.WRITE)
	assert(journal!=null and states!=null)
	var g=Observed.new()
	var args=OS.get_cmdline_user_args()
	if args.size()>6:g.watch=int(args[6])
	if "capture-check" in args:stop_tick=601
	if "verify-restart" in args:verify_tick=601
	return g

func route_progress(g)->Dictionary:
	return {"queries":g.calls,"cache_hits":g.hits,"fingerprint":g.fingerprint}

func advance_tick(g):
	g.tick=simulation_tick
	super.advance_tick(g)

func checkpoint(g,events):
	var m=g.model
	var detail=[replay_seed,events,m.restaurant,g.calls,g.hits,g.fingerprint,g._current_service_snapshot(),m.customers]
	var snapshot=JSON.stringify([simulation_tick,m.coins,m.served,m.total_earned,m.total_wages_paid,
		m.wages_due,m.payroll_elapsed,m.payroll_accrued,m.items,m.owned_parcels,m._next_customer_id,detail],"",true,true)
	states.store_line(snapshot)
	states.flush()
	var entry={"tick":simulation_tick,"calls":g.calls,"hits":g.hits,"route":g.fingerprint,
		"state":snapshot.sha256_text()}
	if journey:
		journey.checkpoint(trace,m,"invest",simulation_tick,[entry.state])
		entry.foundation=trace.back().hash
		if trace.size()==1:
			var bad=trace.duplicate(true)
			bad[0].hash="fault"
			assert(journey.first_difference(trace,bad)==0)
	journal.store_line(JSON.stringify(entry))
	journal.flush()
	if g.watch>=simulation_tick and g.watch<simulation_tick+600:
		print("ROUTE_STATE ",JSON.stringify(detail,"",true,true))
