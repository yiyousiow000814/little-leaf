extends "res://tests/diagnostics/measure_progression.gd"
## Continue the same live service clock across purchases, without resetting jobs.
const First=preload("res://scripts/gameplay/cafe_first_guest.gd")
var simulation_tick=0
var replay_seed=540
var slots=[]
var sequence=0
var commands=[]
var settlements=[]
var stop_tick=-1
var verify_tick=-1

func route_progress(_g)->Dictionary:
	return {}

# Keep the last two boundaries, even if the process dies while replacing one.
# No normal game path installs these diagnostics or writes a player save.
func record_boundary(g,phase:String):
	var m=g.model
	var state={"sequence":sequence,"seed":replay_seed,"tick":simulation_tick,"phase":phase,
		"step_ms":100,"commands":commands,"payments":settlements.size(),
		"last_payment":settlements.back() if not settlements.is_empty() else null,
		"wallet":m.coins,"served":m.served,"wages_due":m.wages_due,"accrued":m.payroll_accrued,
		"arrival":m._arrival_elapsed,"next_guest":m._next_customer_id,"progress":m.restaurant,
		"customers":m.customers,"service":g._current_service_snapshot(),
		"navigation":m.navigation_signature(),"routing":route_progress(g)}
	var line=JSON.stringify(state,"",true,true)
	var digest=line.sha256_text()
	if simulation_tick==verify_tick and phase=="staff":print("STAFF_BOUNDARY ",digest)
	var f=slots[sequence%2]
	f.seek(0)
	f.store_line(digest+" "+line)
	f.flush()
	assert(f.get_error()==OK)
	sequence+=1

func checkpoint(_g,_events):
	pass

func purchase(g,key:String):
	var m=g.model
	var old=m.coins
	if key=="resell":
		g._toggle_edit()
		assert(m.remove(m.item_at(1,1).id),m.last_error)
		g._toggle_edit()
		assert(not g.editing,m.last_error)
	elif key=="parcel":
		assert(m.expand(),m.last_error)
	elif key=="waiter":
		g._hire_staff(key)
	else:
		g._toggle_edit()
		var cell={"plant":Vector2i(1,1),"table_set":Vector2i(6,5),"stove":Vector2i(7,1),"beverage":Vector2i(7,1),"sink":Vector2i(7,1)}[key]
		assert(m.place(key,cell.x,cell.y,0),m.last_error)
		g._toggle_edit()
		assert(not g.editing,m.last_error)
	return old-m.coins

func run():
	if not "saveguard" in OS.get_user_data_dir() or not OS.is_debug_build():
		quit(2)
		return
	var args=OS.get_cmdline_user_args()
	var policy=JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	var path=Array(args[1].split(",",false))
	if int(args[2])>0:policy.catalog.table_set=int(args[2])
	if args.size()>5:replay_seed=int(args[5])
	seed(replay_seed)
	for i in 2:
		var slot=FileAccess.open("user://investment-%d.slot"%i,FileAccess.WRITE)
		assert(slot!=null)
		slots.append(slot)
	print("INVEST_START ",JSON.stringify([replay_seed,args,Engine.get_version_info().hash]))
	var g=start(policy)
	var m=g.model
	var costs=policy.catalog.duplicate()
	costs.merge({"parcel":10000,"waiter":2200,"resell":-int(m.price_of("plant")/2)})
	var events=commands
	var samples=[]
	var payments=[]
	var clock=Time.get_ticks_msec()
	var timeline=settlements
	m.meal_completed.connect(func(id,amount):
		payments.append([id,amount])
		timeline.append([simulation_tick,id,amount]))
	for minute in range(int(args[3])+1):
		while not path.is_empty() and m.coins-m.wages_due>=int(costs[path[0]])+int(args[4]):
			var key=path.pop_front()
			record_boundary(g,"purchase:"+key)
			var charge=purchase(g,key)
			assert(charge==int(costs[key]))
			events.append([minute,key,charge,m.coins])
		samples.append([minute,m.served,m.total_earned,m.total_wages_paid,m.wages_due,m.coins,m.restaurant.xp])
		checkpoint(g,events)
		if minute==int(args[3]):break
		for tick in 600:
			if m.first_guest_pending and m._arrival_elapsed+.100001>=m.ARRIVAL_INTERVAL:
				m.first_guest_start=First.offscreen_start(g)
			simulation_tick+=1
			record_boundary(g,"service")
			advance_tick(g)
			if simulation_tick==stop_tick:
				print("CONTROLLED_STOP ",simulation_tick)
				g.queue_free()
				await process_frame
				await process_frame
				quit(3)
				return
	print("INVEST ",JSON.stringify({"seat":m.price_of("table_set"),"plan":args[1],"events":events,"buffer":int(args[4]),
		"samples":samples,"payments":payments,"timeline":timeline,"seed":replay_seed,
		"ms":Time.get_ticks_msec()-clock}))
	g.queue_free()
	await process_frame
	await process_frame
	quit()

func advance_tick(g):
	g._sync_staff_duty()
	g._tick_live_service(.1)
	record_boundary(g,"staff")
	if simulation_tick==stop_tick:return
	g._animate_staff(.1,true)
	g.animation_time+=.1
