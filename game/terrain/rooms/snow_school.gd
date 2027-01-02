extends RefCounted

# 2218's nominal 9 x 16 m lot misses both staircases. The local wall
# envelope is [-14.802,14.682] x [.258,21.222]. Include the entrance.
static func fit(plans:Array) -> int:
	for i in plans.size():
		var plan:Array=plans[i]
		if plan[0]!="2218":continue
		plan[15]=minf(plan[15],-14.81)
		plan[17]=maxf(plan[17],14.69)
		plan[18]=maxf(plan[18],21.23)
		return i
	return -1

# Match room_stream.py's 10 m pad for the corrected footprint, including
# the western wall which crosses into the next cell by nearly 30 cm.
static func cover(table:Dictionary,step:int):
	var bank:=FileAccess.open("res://town/interior_data/snow.bin",FileAccess.READ)
	var plans:Array=JSON.parse_string(bank.get_buffer(bank.get_32()).get_string_from_utf8())
	var id:=fit(plans)
	if id<0:return
	var plan:Array=plans[id]
	var centre:=Vector2(plan[1],plan[3])
	var right:=Vector2(plan[4],plan[5])
	var inward:=Vector2(plan[5],-plan[4])
	var area:=Rect2(centre,Vector2.ZERO)
	for u in [plan[15],plan[17]]:
		for v in [plan[16],plan[18]]:
			area=area.expand(centre+right*u+inward*v)
	var lo:=Vector2i((area.grow(10.).position/step).floor())
	var hi:=Vector2i((area.grow(10.).end/step).floor())
	var bottom:float=plan[2]-3.
	var top:float=plan[2]+5.+4.*plan[11]
	for x in range(lo.x,hi.x+1):
		for z in range(lo.y,hi.y+1):
			var key:=Vector2i(x,z)
			var cell:Array=table.get(key,[x,z,bottom,top,[]])
			if cell[4].has(float(id)):continue
			cell[2]=minf(cell[2],bottom)
			cell[3]=maxf(cell[3],top)
			cell[4].append(float(id))
			table[key]=cell
