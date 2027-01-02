extends RefCounted
## The two retaining-wall backfills between 11740 and 11741 overlap
## in mid-air. Their shared bank already exists in the terrain surface.
## Clip only this double skin after extracting Lane 21's pavement.
static func bank(geometry:Array):
	var points:PackedByteArray=geometry[0]
	var first:=-1
	var last:=floori(points.size()/36.)
	for i in range(last-18,-1,-1):
		if absf(points.decode_float(i*36)-7677.204)>.001:continue
		if absf(points.decode_float(i*36+8)-4937.122)>.001:continue
		if absf(points.decode_float((i+17)*36)-7679.606)>.001:continue
		if absf(points.decode_float((i+17)*36+8)-4936.491)>.001:continue
		first=i
		break
	if first<0:
		push_error("Recheck Qiaotou yards 11740 and 11741")
		return
	for channel in 3:
		var stride:=48 if channel==2 else 36
		var block:PackedByteArray=geometry[channel]
		var keep:=block.slice(0,first*stride)
		keep.append_array(block.slice((first+18)*stride))
		geometry[channel]=keep
