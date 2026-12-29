extends SceneTree
func _initialize():
	var rooms=preload("res://town/interiors.gd").new()
	var table=FileAccess.open(OS.get_environment("CAFE_OUT")+"/risers.csv",FileAccess.WRITE)
	table.store_line("district,id,treads,gap_min_mm,gap_max_mm")
	var plans=0
	var homes=0
	var total=0
	for file in DirAccess.get_files_at("res://town/interior_data"):
		if not file.ends_with(".bin"):continue
		rooms.district=file.get_basename()
		rooms.bank=FileAccess.open("res://town/interior_data/"+file,FileAccess.READ)
		rooms.index=JSON.parse_string(rooms.bank.get_buffer(rooms.bank.get_32()).get_string_from_utf8())
		rooms.offset=rooms.bank.get_position()
		for plan in rooms.index:
			plans+=1
			var data=rooms._payload(plan)
			var cursor=4+data.decode_u32(0)
			var config=JSON.parse_string(data.slice(4,cursor).get_string_from_utf8())
			var rows=data.slice(cursor,cursor+int(config[0][0])*80).to_float32_array()
			var visual=rooms._seat_flights(rows)
			if visual==rows:continue
			var low:=1.
			var high:=0.
			var n:=0
			for i in range(0,rows.size(),20):
				if rows[i+5]==visual[i+5]:continue
				var gap=visual[i+5]-rows[i+5]
				assert(absf(rows[i+7]-visual[i+7]-gap*.5)<.000005)
				low=minf(low,gap)
				high=maxf(high,gap)
				n+=1
			table.store_line("%s,%s,%d,%.4f,%.4f"%[rooms.district,plan[0],n,low*1000,high*1000])
			homes+=1
			total+=n
	print(plans," ",homes," ",total)
	quit()
