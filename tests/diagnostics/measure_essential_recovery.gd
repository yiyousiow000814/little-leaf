extends "res://tests/diagnostics/measure_progression.gd"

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
		for k in cells:
			assert(Rules.replace_missing(m,k,cells[k],0,m.price_of(k)-m.coins))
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
