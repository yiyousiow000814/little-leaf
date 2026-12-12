extends RefCounted
const Model=preload("res://scripts/core/cafe_model.gd")
const Minimal=preload("res://scripts/minimal_start.gd")
const Rules=preload("res://scripts/gameplay/cafe_progression.gd")
const Plan=preload("res://scripts/gameplay/cafe_edit_plan.gd")
const Checkout=preload("res://scripts/gameplay/cafe_checkout.gd")
const PATH="user://economy-review.json"

static func fresh(policy:Dictionary):
	var m=Model.new()
	Minimal.apply(m)
	if not policy.is_empty():
		m.enable_economy_review(policy)
	return m

static func run(check:Callable):
	var policy=JSON.parse_string(FileAccess.get_file_as_string("res://tests/fixtures/economy-policy.json"))
	check_basic(policy,check)
	check_development(policy,check)
	var bad=policy.duplicate(true)
	bad.catalog.table_set=827
	check.call(not Model.new().enable_economy_review(bad),"reject awkward retail price")
	var live=fresh({})
	check.call(live.price_of("table_set")==280 and not live.save_data().has("restaurant_progress"),"ordinary save unchanged")
	for entry in live.catalog:
		if not policy.catalog.has(entry.kind):continue
		var m=fresh(policy)
		m.coins=20000
		var cost=int(policy.catalog[entry.kind])
		var id=m._next_item_id
		var card=m.catalog.filter(func(e):return e.kind==entry.kind)[0]
		check.call(card.price==cost and m.price_of(entry.kind)==cost,"display "+entry.kind)
		m.begin_decoration_session()
		var plan=Plan.new()
		var q=plan.prepare(m,entry.kind,-1,0,Vector2i(6,5),[],Plan.Context.DECORATE)
		check.call(q.ok and plan.commit(m,q) and m.coins==20000-cost,"charge "+entry.kind)
		m.finish_decoration_session()
		check.call(m.save(PATH),"candidate save "+entry.kind+" "+m.last_error)
		var reopened=fresh(policy)
		check.call(reopened.load_save(PATH),"candidate reread "+entry.kind+" "+reopened.last_error)
		check.call(reopened.remove(id) and reopened.coins==20000-cost+int(cost/2),"basis "+entry.kind)
		check.call(not reopened.remove(id) and reopened.restaurant.xp==0,"no duplicates "+entry.kind)
		m.begin_decoration_session()
		check.call(m.store_item(id) and m.save_data().size()>0,"candidate storage "+entry.kind)
		m.cancel_decoration_session()
	live.coins=10000
	live.set_operating_open(false)
	check.call(live.expand() and live.remove(1) and live.coins==110 and live.save(PATH),"stranded original")
	var m=fresh(policy)
	check.call(m.load_save(PATH) and m.coins==110 and not m.set_operating_open(true),"migrate without grant")
	m.begin_decoration_session()
	check.call(not Rules.replace_missing(m,"stove",Vector2i(3,3),0,240) and m.coins==110,"blocked cell atomic")
	check.call(Rules.replace_missing(m,"stove",Vector2i(8,1),0,240),"confirmed shortfall")
	check.call(m.cancel_decoration_session() and m.coins==110 and m.restaurant.principal==0,"recovery cancellation")
	m.begin_decoration_session()
	check.call(Rules.replace_missing(m,"stove",Vector2i(8,1),0,240) and m.coins==0,"recover on credit")
	check.call(not Rules.replace_missing(m,"stove",Vector2i(7,1),0,350),"no second loan")
	m.finish_decoration_session()
	check.call(m.save(PATH),"save replacement")
	var financed=m.save_data()
	var decorated=fresh(policy)
	check.call(decorated.load_save(PATH),"read financed fixture")
	decorated.coins=2000
	var decoration=decorated._next_item_id
	check.call(decorated.place("plant",1,1),"unrelated paid receipt")
	var redirected=decorated.save_data().duplicate(true)
	redirected.restaurant_progress.financed=[decoration]
	redirected.restaurant_progress.principal=1
	var corrupt=FileAccess.open(PATH,FileAccess.WRITE)
	corrupt.store_string(JSON.stringify(redirected))
	corrupt.close()
	var before_load=m.coins
	check.call(not m.load_save(PATH) and m.coins==before_load and m.restaurant==financed.restaurant_progress and m.restaurant.principal==240,"refuse decoration collateral atomically")
	var early=Rules.goals(decorated)[1]
	check.call(early.owned and early.accessible and not early.unlocked and Rules.level(decorated)==1,"early purchase retains access without a level grant")
	check.call(m.save(PATH),"restore original debt without decoration")
	check.call(not Model.SaveContract.accepts_header(financed) and not fresh({}).load_save(PATH),"old clients reject outstanding review debt")
	for field in ["restaurant_progress","checkout_format"]:
		var damaged=financed.duplicate(true)
		damaged.erase(field)
		var partial=FileAccess.open(PATH,FileAccess.WRITE)
		partial.store_string(JSON.stringify(damaged))
		partial.close()
		check.call(not fresh(policy).load_save(PATH),"reject incomplete review "+field)
	check.call(m.save(PATH),"restore financed review fixture")
	m=fresh(policy)
	check.call(m.load_save(PATH) and m.restaurant.principal==240 and m.set_operating_open(true),"reopen recovery")
	var before=m.coins
	m._spawn_customer()
	var guest=m.customers[0]
	var register=m.checkout_register()
	var front=m.workface_cell(register)
	guest.phase="checkout_wait"
	guest.seated=false
	guest.checkout_ticket=1
	guest.checkout_token=-1
	guest.checkout_register_id=int(register.id)
	guest.checkout_cell=front
	guest.route=[]
	guest.route_index=0
	guest.x=front.x+.5
	guest.z=front.y+.5
	check.call(Checkout.begin(m,guest.id,1,register.id,19),"begin recovery checkout")
	check.call(Checkout.commit(m,guest.id,1,register.id,19),"commit recovery checkout")
	check.call(not Checkout.commit(m,guest.id,1,register.id,19),"duplicate checkout refused")
	Rules.settle(m,guest)
	check.call(m.restaurant.xp==5 and m.coins==before+150 and m.restaurant.principal==190,"single XP and repayment")
	var locked=fresh(policy)
	check.call(locked.logical_refund(1)==110 and locked.logical_refund(6)==70,"starter receipt basis unchanged")
	locked.set_operating_open(false)
	locked.begin_decoration_session()
	check.call(locked.save(PATH) and fresh(policy).load_save(PATH),"draft snapshot preserves active policy")
	for id in [1,2,3,6]:
		var plan=Plan.new()
		var quote=plan.prepare_sell(locked,id,Plan.Context.DECORATE)
		check.call(not quote.ok and not plan.commit(locked,quote),"last essential cannot sell "+str(id))
	check.call(locked.store_item(1) and locked.place_stored(1,8,1),"free storage retained")
	check.call(not Rules.replace_missing(locked,"stove",Vector2i(7,1),0,1),"no purchase with owned station")
	check.call(Rules.recipe_available(["heat"],["pea"],["heat"],["pea"]) and not Rules.recipe_available(["heat"],["pea"],[],["pea"]),"functional recipe requirements")
	check.call(Rules.level(locked)==1 and not Rules.goals(locked)[1].unlocked,"starter progression")
	var old=fresh({})
	var tile=Vector2i(4,5)
	check.call(old.place_floor(tile,"sage_tile") and old.save(PATH),"old tile purchase")
	var builder=fresh(policy)
	check.call(builder.load_save(PATH) and builder.floor_removal_quote(tile).refund==6,"retain historical tile basis")
	var wallet=builder.coins
	check.call(builder.place_floor(tile,"warm_oak") and builder.coins==wallet+1,"exact floor replacement net")
	check.call(builder.save(PATH) and builder.load_save(PATH) and builder.floor_removal_quote(tile).refund==2,"odd floor basis truncates once")
	old.first_guest_pending=false
	old.served=20
	old.total_earned=4000
	old.coins=1237
	old.wages_due=3
	old.payroll_accrued=3.25
	old.payroll_elapsed=5.0
	check.call(old.save(PATH),"old payroll saves")
	var migrated=fresh(policy)
	check.call(migrated.load_save(PATH) and migrated.restaurant.xp==0 and migrated.coins==1237 and migrated.payroll_accrued==3.25 and migrated.wages_due==3,"no retroactive XP or money rounding")
	var data=migrated.save_data()
	data.restaurant_progress.xp=-1
	var file=FileAccess.open(PATH,FileAccess.WRITE)
	file.store_string(JSON.stringify(data))
	file.close()
	check.call(not migrated.load_save(PATH) and migrated.coins==1237 and migrated.restaurant.xp==0,"invalid XP atomic")

static func check_basic(previous,check):
	var basic=JSON.parse_string(FileAccess.get_file_as_string("res://tests/fixtures/economy-basic.json"))
	var old=fresh(previous)
	var id=old._next_item_id
	old.coins=3000
	check.call(old.place("table_set",6,5) and old.save(PATH),"buy before recalibration")
	var m=fresh(basic)
	check.call(m.load_save(PATH) and m.logical_refund(id)==425 and m.price_of("table_set")==300,"reprice without rewriting receipt "+m.last_error)
	m.begin_decoration_session()
	check.call(m.store_item(id),"pack former quote")
	m.finish_decoration_session()
	check.call(m.save(PATH) and m.load_save(PATH),"old stored receipt survives new policy")
	m.begin_decoration_session()
	check.call(m.place_stored(id,6,5),"restore old set")
	m.finish_decoration_session()
	var before=m.coins
	check.call(m.remove(id) and m.coins==before+425 and not m.remove(id),"old price refund once")
	old=fresh({})
	old.set_operating_open(false)
	var cells={}
	for item_id in [1,2,3]:
		var item=old.get_item(item_id)
		cells[item.kind]=Vector2i(item.x,item.z)
		check.call(old.remove(item_id),"multi-loss original")
	old.coins=0
	old.wages_due=210
	check.call(old.save(PATH),"stranded with arrears")
	m=fresh(basic)
	check.call(m.load_save(PATH) and not m.set_operating_open(true),"no automatic financing")
	m.begin_decoration_session()
	for kind in cells:
		var cost=m.price_of(kind)
		check.call(not Rules.replace_missing(m,kind,cells[kind],0,cost+1),"decline excess principal")
		check.call(Rules.replace_missing(m,kind,cells[kind],0,cost),"recover "+kind)
		check.call(not Rules.replace_missing(m,kind,cells[kind],0,cost),"duplicate recovery")
	check.call(m.restaurant.principal==700 and m.save(PATH),"interrupted recovery writes baseline")
	var copy=fresh(basic)
	check.call(copy.load_save(PATH) and copy.restaurant.principal==0 and copy.wages_due==210 and not copy.set_operating_open(true),"no partial recovery on reload")
	m.finish_decoration_session()
	check.call(m.save(PATH) and copy.load_save(PATH) and copy.restaurant.principal==700 and copy.restaurant.financed.size()==3 and copy.set_operating_open(true),"recover all stations and reopen")
	var financed=copy.restaurant.financed[0]
	check.call(not copy.remove(financed),"outstanding replacement protected")
	var guest={"id":copy._next_customer_id,"paid":false}
	Rules.admit(copy,guest)
	guest.paid=true
	copy.served+=1
	copy.coins+=200
	Rules.settle(copy,guest)
	Rules.settle(copy,guest)
	check.call(copy.coins==200 and copy.restaurant.principal==700 and copy.restaurant.xp==5,"reserve arrears before installments")
	copy.advance_payroll(.1,true)
	check.call(copy.wages_due==10 and copy.coins==0,"wage arrears paid first")
	var pending=fresh(basic)
	pending.set_operating_open(true)
	pending._spawn_customer()
	var abandoned:Array[Dictionary]=[pending.customers[0]]
	pending._remove_departed_guests(abandoned)
	check.call(not pending.restaurant.pending.has(str(abandoned[0].id)) and pending.restaurant.xp==0,"cancelled before settlement")

static func check_development(policy, check):
	var m=fresh(policy)
	m.coins=440000
	var count=m.expansion_parcels().size()
	for i in count:
		var lot=m.next_parcel()
		if lot.is_empty():
			check.call(false,"unreachable parcel")
			break
		var before=m.coins
		check.call(m.buy_parcel(lot.id) and m.coins==before-lot.cost,"adjacent parcel price")
		check.call(not m.buy_parcel(lot.id) and m.coins==before-lot.cost,"no duplicate parcel")
	check.call(m.coins==0 and m.next_parcel().is_empty(),"all expansion goals exhausted")
	m=fresh(policy)
	m.coins=50000
	m.begin_decoration_session()
	check.call(m.buy_parking() and m.coins==0 and not m.buy_parking(),"parking charge once")
	m.finish_decoration_session()
	m.begin_decoration_session()
	check.call(m.sell_parking() and m.coins==25000 and not m.sell_parking(),"parking basis")
	for kind in ["door","window"]:
		m=fresh(policy)
		check.call(m.place_wall("x",5,4) and m.coins==1145,"wall construction")
		var quote=m.attachment_price(kind)
		check.call(m.place_wall_attachment(kind,str(m.built_walls[-1].id),.5) and m.coins==1145-quote,"opening charge "+kind)
	for role in ["chef","waiter","cleaner"]:
		m=fresh(policy)
		m.coins=10000
		if role=="chef":
			check.call(not m.hire_staff(role) and m.place("stove",7,1),"chef requires stove")
		var before=m.coins
		var rate=m.wage_rate()
		check.call(m.hire_staff(role) and m.coins==before-m.HIRE_FEES[role],"fee "+role)
		check.call(m.wage_rate()==rate+m.WAGE_RATES[role],"wage unchanged "+role)
	for kind in ["table_set","sink","beverage","stove"]:
		m=fresh({})
		m.set_operating_open(false)
		var id={"table_set":6,"sink":3,"beverage":2,"stove":1}[kind]
		var cell=Vector2i(m.get_item(id).x,m.get_item(id).z)
		check.call(m.remove(id),"legacy fixture "+kind)
		m.coins=0
		check.call(m.enable_economy_review(policy),"enable review")
		m.begin_decoration_session()
		check.call(Rules.replace_missing(m,kind,cell,0,m.price_of(kind)),"zero-wallet recovery "+kind)
		m.finish_decoration_session()
		check.call(m.save(PATH) and m.load_save(PATH) and m.set_operating_open(true),"reopen "+kind+" "+m.last_error)
