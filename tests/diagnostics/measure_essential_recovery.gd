extends "res://tests/diagnostics/measure_progression.gd"

## Test-only consent rehearsal. No production caller, dialog or save format.
class Offer extends RefCounted:
	var model
	var kind:String
	var cell:Vector2i
	var terms:Dictionary
	var spent=false

	func _init(m,k,target):
		model=m
		kind=k
		cell=target
		terms=current()

	func current()->Dictionary:
		if model.review_policy.is_empty() or not model.decoration_session_active or not model.closed_build_ready():
			return {}
		if kind not in Rules.ESSENTIAL or Rules.other_owned(model,kind):return {}
		var price=model.price_of(kind)
		if price<=model.coins:return {}
		return {"revision":model.revision,"kind":kind,"target":cell,"price":price,
			"pay":model.coins,"borrow":price-model.coins,"existing":model.restaurant.principal,
			"wages":model.wages_due,"accrued":model.payroll_accrued}

	func message()->String:
		if terms.is_empty():return ""
		return ("%s costs %d coins. Pay %d now and borrow %d. Total replacement debt will be %d. "+
			"Wages come first. Up to %d coins per paid meal go toward this debt, with no interest. "+
			"You cannot sell financed items until the debt is cleared. Cancel the edit to undo before Apply.")%[
				model.name_of(kind),terms.price,terms.pay,terms.borrow,terms.existing+terms.borrow,Rules.PAYMENT_LIMIT]

	func respond(accept:bool)->bool:
		if spent:return false
		spent=true
		if not accept or terms.is_empty() or current()!=terms:return false
		return Rules.replace_missing(model,kind,cell,0,terms.borrow)

## Serial test stages, each under a disposable profile. Export uses the
## production codec. Import expects the exact same bytes after transport.
func snapshot(g,label):
	g.model.service_snapshot=g._service_save_snapshot()
	assert(g.model.save("user://"+label+".json"),g.model.last_error)

func run():
	if not "saveguard" in OS.get_user_data_dir() or not OS.is_debug_build():
		quit(2)
		return
	seed(540)
	var policy=JSON.parse_string(FileAccess.get_file_as_string("res://tests/fixtures/economy-basic.json"))
	if "returned" in OS.get_cmdline_user_args():
		await returned(policy)
		print("TRANSPORT_OK")
		quit()
		return
	for multiple in [false,true]:
		var label="three" if multiple else "single"
		var g=start({})
		var m=g.model
		m.set_operating_open(false)
		var cells={}
		m.coins=10000
		assert(m.expand())
		for id in ([1,2,3] if multiple else [1]):
			var item=m.get_item(id)
			cells[item.kind]=Vector2i(item.x,item.z)
			assert(m.remove(id))
		if multiple:
			m.coins=0
			m.wages_due=210
		snapshot(g,label+"-legacy")
		await persist(g)
		g=Fixture.new()
		g.policy=policy
		g.resume=true
		root.add_child(g)
		g.set_process(false)
		g.illustration.set_process(false)
		g.settings_controls.sfx_enabled=false
		m=g.model
		assert(not m.set_operating_open(true))
		g._toggle_edit()
		var declined=Offer.new(m,"stove",cells.stove)
		var before=[m.coins,m.wages_due,m.restaurant.duplicate(true),m.items.duplicate(true),m._next_item_id]
		assert(not declined.respond(false) and not declined.respond(true))
		assert(before==[m.coins,m.wages_due,m.restaurant,m.items,m._next_item_id])
		var stale=Offer.new(m,"stove",cells.stove)
		assert(m.cancel_decoration_session())
		m.begin_decoration_session()
		assert(not stale.respond(true))
		assert(before==[m.coins,m.wages_due,m.restaurant,m.items,m._next_item_id])
		for k in cells:
			var offer=Offer.new(m,k,cells[k])
			assert(offer.terms.borrow==m.price_of(k)-m.coins)
			print("CONSENT ",label," ",offer.message())
			assert(offer.respond(true) and not offer.respond(true))
			assert(Offer.new(m,k,cells[k]).message().is_empty())
		# A crash after consent but before Apply still reads the old baseline.
		var draft="user://"+label+"-interrupted.json"
		assert(m.save(draft),m.last_error)
		var reader=m.get_script().new()
		assert(reader.enable_economy_review(policy) and reader.load_save(draft),reader.last_error)
		assert(reader.restaurant.principal==0 and reader.restaurant.financed.is_empty())
		assert(reader.coins==before[0] and reader.wages_due==before[1] and not reader.set_operating_open(true))
		g._toggle_edit()
		var principal=700 if multiple else 40
		assert(not g.editing and m.restaurant.principal==principal and m.coins==0)
		assert(m.set_operating_open(true))
		snapshot(g,label+"-debt")
		advance(g,240)
		assert(m.served==1 and m.restaurant.xp==5)
		assert(m.restaurant.principal==(700 if multiple else 0))
		assert(m.wages_due==(210 if multiple else 40))
		print("FIRST ",multiple," ",m.served," ",m.wages_due," ",m.restaurant.principal)
		await persist(g)
		g=start(policy,true)
		advance(g,3000)
		m=g.model
		assert(m.restaurant.principal==0 and m.wages_due==0 and m.restaurant.financed.is_empty())
		assert(m.coins==m.total_earned-principal-m.total_wages_paid)
		assert(m.restaurant.xp==m.served*5)
		snapshot(g,label+"-paid")
		print("CLEARED ",multiple," ",m.served," ",m.coins," ",m.total_wages_paid)
		await persist(g)
	print("RECOVERY_OK")
	quit()

func returned(policy):
	for label in ["single","three"]:
		var principal=40 if label=="single" else 700
		for channel in ["browser","cloud"]:
			for phase in ["debt","paid"]:
				var source=label+"-"+phase
				var name=label+"-"+channel+"-"+phase
				var text=FileAccess.get_file_as_string("user://"+name+".json")
				assert(not text.is_empty() and text==FileAccess.get_file_as_string("user://"+source+".json"))
				var raw=JSON.parse_string(text)
				var f=FileAccess.open(PATH,FileAccess.WRITE)
				f.store_string(text)
				f.close()
				var g=start(policy,true)
				for i in 3:
					assert(g.model.restaurant.xp==raw.restaurant_progress.xp)
					assert(g.model.restaurant.principal==raw.restaurant_progress.principal)
					assert(g.model.coins==raw.coins and g.model.served==raw.served and g.model.wages_due==raw.wages_due)
					await persist(g)
					g=start(policy,true)
				advance(g,3240 if phase=="debt" else 240)
				var m=g.model
				assert(m.served>raw.served and m.restaurant.xp==m.served*5)
				assert(m.restaurant.principal==0 and m.restaurant.financed.is_empty())
				assert(m.coins==m.total_earned-m.total_wages_paid-principal)
				print("RETURN ",name," ",m.served," ",m.restaurant.xp," ",m.coins)
				await persist(g)
