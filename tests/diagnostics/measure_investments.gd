extends "res://tests/diagnostics/measure_progression.gd"
## Continue the same live service clock across purchases, without resetting jobs.
const First=preload("res://scripts/gameplay/cafe_first_guest.gd")
var simulation_tick=0
var replay_seed=540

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
	var g=start(policy)
	var m=g.model
	var costs=policy.catalog.duplicate()
	costs.merge({"parcel":10000,"waiter":2200,"resell":-int(m.price_of("plant")/2)})
	var events=[]
	var samples=[]
	var payments=[]
	var clock=Time.get_ticks_msec()
	var timeline=[]
	m.meal_completed.connect(func(id,amount):
		payments.append([id,amount])
		timeline.append([simulation_tick,id,amount]))
	for minute in range(int(args[3])+1):
		while not path.is_empty() and m.coins-m.wages_due>=int(costs[path[0]])+int(args[4]):
			var key=path.pop_front()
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
			advance_tick(g)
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
	g._animate_staff(.1,true)
	g.animation_time+=.1
